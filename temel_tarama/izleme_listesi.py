"""
İzleme listesi: 5 yıldır kârlı ama 5 yıl kesintisiz temettü vermemiş şirketler.

Yayıncının 5 yıl kuralı bu şirketleri ana taramadan çıkarır. Bu liste alım
adayı değil, en fazla TAKİP adayı üretir (bkz. METODOLOJI.md, bölüm 7).

    python temel_tarama/izleme_listesi.py <veri_klasoru> [cikti_klasoru]

Beklenen dosyalar:
  izleme.csv           k,nakit,fin_yat,fin_borc,net_borc,geri_alinan,diger_alacak,azinlik,
                       np_ttm,cfo_ttm,t25,minq26,pd,sektor
  izleme_temettu.csv   k,y,m,n
  usdtry_aylik.csv     y,m,kur

Gruplar, 2026'da biten kesintisiz ödeme serisine göre (pencere 2022-2026):
  YENİ DÜZENLİ  Seri ≥ 3 yıl. Ana yöntem uygulanır; büyüme kısa kayıttan
                hesaplanır (ana taramayla aynı −%10…+%15 sınırı).
  YENİ BAŞLAYAN Seri 2 yıl (2025-2026), öncesinde pencerede ödeme yok. Taban =
                2026 temettüsü, g = 0, nakit katsayısı 0,5.                     [V]
  İLK TEMETTÜ   Seri 1 yıl (yalnızca 2026), öncesinde ödeme yok. Taban = 2026
                temettüsü, g = 0, nakit katsayısı 0,5 (tek temettü güven vermez). [V]
  DÜZENSİZ      Seri kırılmış: seriden önce de ödeme var ya da 2026'da ödeme yok.
                Taban = 2022-26 ortalaması (sıfırlar dahil), g = 0, nakit ×0,5.  [V]
  HİÇ VERMEMİŞ  Temettü yok. Nakit katsayısı 0,1 (yayıncı: "10'u 1 sayarım").     [Y]
                Geri ödeme hesaplanamaz; DD / net kâr gösterilir: kârın TAMAMINI
                dağıtsa bile şirketin kendini kaç yılda geri ödeyeceği.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from mental_tarama import (  # noqa: E402
    BAYRAK_CFO_KAR, BAYRAK_DIGER_ALACAK, BAYRAK_FIN_YAT_PD, BAYRAK_NET_BORC,
    BUGUN_YIL, BUYUME_TABAN, BUYUME_TAVAN, ELLE_SEKTORLER, ESIK_YIL, ESIK_YIL_ESNEK, FIN_YAT_KATSAYI,
    _geri_odeme_yili, alarm_hesapla, borc_carpani, nakit_katsayisi, temettu_ozet,
)

NAKIT_KATSAYI_HIC = 0.10       # [Y] temettü vermeyen: 10'u 1 say
NAKIT_KATSAYI_DUZENSIZ = 0.50  # [V]


def grup(r) -> str:
    yillar = [r.get(f"tem_usd_{y}", 0) > 0 for y in range(BUGUN_YIL - 4, BUGUN_YIL + 1)]
    if not any(yillar):
        return "HİÇ VERMEMİŞ"
    seri = 0  # 2026'da biten kesintisiz ödeme serisi
    for odedi in reversed(yillar):
        if not odedi:
            break
        seri += 1
    if seri >= 3:
        return "YENİ DÜZENLİ"
    oncesi = any(yillar[:len(yillar) - seri])
    if seri == 2 and not oncesi:
        return "YENİ BAŞLAYAN"
    if seri == 1 and not oncesi:
        return "İLK TEMETTÜ"
    return "DÜZENSİZ"


def hesapla(firma: pd.DataFrame, tem: pd.DataFrame, fx: pd.DataFrame) -> pd.DataFrame:
    df = firma.set_index("k")
    num = [c for c in df.columns if c != "sektor"]
    df[num] = df[num].fillna(0)
    df = df.join(temettu_ozet(tem, fx)).fillna({c: 0 for c in temettu_ozet(tem, fx).columns})
    kur = fx.iloc[-1]["kur"]
    usd_kol = [f"tem_usd_{y}" for y in range(BUGUN_YIL - 4, BUGUN_YIL + 1)]
    df["odeme_yil_sayisi"] = (df[usd_kol] > 0).sum(axis=1)
    df["grup"] = df.apply(grup, axis=1)

    # Taban temettü (USD) ve büyüme
    df["tem_ttm_usd"] = np.where(
        df["grup"].isin(["YENİ DÜZENLİ", "YENİ BAŞLAYAN", "İLK TEMETTÜ"]), df[f"tem_usd_{BUGUN_YIL}"], df[usd_kol].mean(axis=1)
    )
    # Yeni düzenli: kısa kayıttan büyüme (ana taramayla aynı sınırlar); diğerleri g = 0
    y0, y1, y2 = (f"tem_usd_{BUGUN_YIL - i}" for i in (2, 1, 0))
    yo = f"tem_usd_{BUGUN_YIL - 3}"
    son = (df[y1] + df[y2]) / 2
    bas = np.where(df[yo] > 0, (df[yo] + df[y0]) / 2, df[y0])
    sure = np.where(df[yo] > 0, 2.0, 1.5)
    g = np.where(bas > 0, (son / np.where(bas > 0, bas, 1)) ** (1 / sure) - 1, 0)
    df["tem_buyume_usd"] = np.where(df["grup"] == "YENİ DÜZENLİ", np.clip(g, BUYUME_TABAN, BUYUME_TAVAN), 0.0)
    df["dagitim_orani"] = np.where(df["t25"] > 0, df[f"tem_try_{BUGUN_YIL}"] / df["t25"], 0)

    df["k_nakit"] = np.select(
        [df["grup"] == "HİÇ VERMEMİŞ", df["grup"].isin(["DÜZENSİZ", "YENİ BAŞLAYAN", "İLK TEMETTÜ"])],
        [NAKIT_KATSAYI_HIC, NAKIT_KATSAYI_DUZENSIZ],
        df["dagitim_orani"].apply(nakit_katsayisi),
    )
    df["pd_duz"] = df["pd"] - df["geri_alinan"].abs()
    df["fd"] = df["pd_duz"] - df["nakit"] + df["fin_borc"]
    df["net_borc_kar"] = np.where(df["np_ttm"] > 0, df["net_borc"] / df["np_ttm"], np.inf)
    df["c_borc"] = df["net_borc_kar"].apply(borc_carpani)
    df["fin_yat_buyuk"] = df["fin_yat"] > BAYRAK_FIN_YAT_PD * df["pd"]
    fin_yat_k = np.where(df["fin_yat_buyuk"], 0, df["k_nakit"] * FIN_YAT_KATSAYI)  # büyükse hiç düşme
    df["dd"] = (
        df["pd_duz"] - df["nakit"] * df["k_nakit"] - df["fin_yat"] * fin_yat_k
        + df["fin_borc"] * df["c_borc"] + df["azinlik"].clip(lower=0)
    )
    df["dd_usd"] = df["dd"] / kur
    df["dd_netkar"] = np.where(df["np_ttm"] > 0, df["dd"] / df["np_ttm"], np.inf)
    df["geri_odeme_yili"] = df.apply(_geri_odeme_yili, axis=1)
    df.loc[df["grup"] == "HİÇ VERMEMİŞ", "geri_odeme_yili"] = np.nan
    df = alarm_hesapla(df, fx)  # Video 4 "eyvah" alarmları

    bay = []
    for _, r in df.iterrows():
        f = []
        if r["minq26"] < 0:
            f.append("2026'da zararlı çeyrek")
        if r["np_ttm"] <= 0:
            f.append("TTM zarar")
        elif r["cfo_ttm"] / r["np_ttm"] < BAYRAK_CFO_KAR:
            f.append("Para nerede? (FNA/kâr düşük)")
        if r["np_ttm"] > 0 and r["diger_alacak"] / r["np_ttm"] > BAYRAK_DIGER_ALACAK:
            f.append("Diğer alacak > kâr (ilişkili taraf?)")
        if r["net_borc_kar"] > BAYRAK_NET_BORC:
            f.append("Borç yükü yüksek")
        if r["geri_alinan"] != 0:
            f.append("Geri alınmış pay var")
        if r["sektor"] in ELLE_SEKTORLER or r["azinlik"] > 0.5 * r["pd"]:
            f.append("Konsolidasyon: elle incele")
        if r["fin_yat_buyuk"]:
            f.append("Finansal yatırımlar büyük (düşülmedi)")
        if r["dagitim_orani"] > 1.2:
            f.append("Dağıtım > kâr (tek seferlik olabilir)")
        if r["alarm"]:
            f.append(r["alarm"])
        bay.append(f)
    df["bayraklar"] = ["; ".join(x) for x in bay]
    df["bayrak_sayisi"] = [len(x) for x in bay]

    def karar(r):
        if r["np_ttm"] <= 0:
            return "ELENDİ (zarar)"
        if r["grup"] == "HİÇ VERMEMİŞ":
            return "TAKİP (DD/kâr ≤10)" if r["dd_netkar"] <= ESIK_YIL else "-"
        y = r["geri_odeme_yili"]
        if y <= ESIK_YIL:
            return "TAKİP (≤10 yıl)"
        if y <= ESIK_YIL_ESNEK:
            return "SINIRDA (10-15 yıl)"
        return "-"

    df["karar"] = df.apply(karar, axis=1)
    gsira = {"YENİ DÜZENLİ": 0, "YENİ BAŞLAYAN": 1, "İLK TEMETTÜ": 2, "DÜZENSİZ": 3, "HİÇ VERMEMİŞ": 4}
    ksira = {"TAKİP (≤10 yıl)": 0, "TAKİP (DD/kâr ≤10)": 0, "SINIRDA (10-15 yıl)": 1, "-": 2, "ELENDİ (zarar)": 3}
    df["_g"], df["_k"] = df["grup"].map(gsira), df["karar"].map(ksira)
    df["_y"] = df["geri_odeme_yili"].fillna(df["dd_netkar"])
    return df.sort_values(["_g", "_k", "bayrak_sayisi", "_y"]).drop(columns=["_g", "_k", "_y"])


def rapor(df: pd.DataFrame, cikti: Path):
    cikti.mkdir(parents=True, exist_ok=True)
    kol = ["grup", "sektor", "karar", "odeme_yil_sayisi", "geri_odeme_yili", "dd_netkar",
           "dagitim_orani", "k_nakit", "c_borc", "pd", "fd", "dd", "np_ttm", "bayraklar"]
    df[kol].round(3).to_csv(cikti / "izleme_listesi.csv")

    def f(x):
        return "-" if pd.isna(x) else (">40" if not np.isfinite(x) else f"{x:.1f}")

    md = [
        "# İzleme listesi: kârlı ama 5 yıl kesintisiz temettü vermemiş şirketler",
        "",
        "Metodoloji: [METODOLOJI.md](../METODOLOJI.md), bölüm 7. Veri: Fintables (bilanço 2026/9, fiyatlar 12.12.2026).",
        "",
        "Temettüler: 12.12.2026'ya kadar ödenenler + Aralık 2026 içinde ödenmek üzere açıklanmış olanlar. "
        "2027 tarihli açıklanmış temettüler (örn. ENKAI 6 milyar TL, Ocak 2027) sonraki döneme ait sayılır, dahil değildir.",
        "",
        "Yayıncının ölçüsüne göre bunlar **alım adayı değil**: \"Hiç dağıtmamış şirketlerin temettüye geçme oranı yüksek değil; "
        "dağıtmazlarsa kurduğun bütün sistem gider.\" Liste yalnızca takip içindir.",
        "",
        "- **Geri ödeme**: Düzeltilmiş değer (USD), taban temettüyle %8 iskontoyla kaç yılda geri ödenir. "
        "Yeni düzenlilerde kısa kayıttan büyüme kullanılır; düzensizlerde büyüme yok.",
        "- **DD/Net kâr**: Kârın tamamı dağıtılsa kaç yıl. Hiç vermemişlerde tek ölçü bu; nakit 10'da 1 sayılır.",
        "",
    ]
    for g, aciklama in [
        ("YENİ DÜZENLİ", "2026'da biten en az 3 yıllık kesintisiz ödeme serisi; temettüye yeni başlamış olabilir"),
        ("YENİ BAŞLAYAN", "2025 ve 2026'da ödemiş, öncesinde (2022–2024) ödeme yok; taban = 2026 temettüsü, nakit ×0,5"),
        ("İLK TEMETTÜ", "Yalnızca 2026'da ödemiş ya da açıklamış; temettüye geçiş sinyali, taban = 2026 temettüsü, nakit ×0,5"),
        ("DÜZENSİZ", "Ödeme serisi kırılmış (arada boş yıl var ya da 2026'da ödeme yok); taban = 5 yıllık ortalama, nakit ×0,5"),
        ("HİÇ VERMEMİŞ", "2022–2026 arasında hiç nakit temettü yok; nakit ×0,1"),
    ]:
        alt = df[df["grup"] == g]
        md += [f"## {g} ({len(alt)})", "", aciklama + ".", "",
               "| Kod | Sektör | Ödeme yılı (5'te) | Geri ödeme (yıl) | Temettü büyümesi (USD) | DD/Net kâr | Karar | Bayraklar |",
               "|---|---|---|---|---|---|---|---|"]
        for k, r in alt.iterrows():
            md.append(f"| {k} | {r['sektor']} | {r['odeme_yil_sayisi']} | **{f(r['geri_odeme_yili'])}** | "
                      f"{'%' + format(r['tem_buyume_usd'] * 100, '.0f') if r['grup'] == 'YENİ DÜZENLİ' else '-'} | "
                      f"{f(r['dd_netkar'])} | {r['karar']} | {r['bayraklar'] or '-'} |")
        md.append("")
    (cikti / "izleme_listesi.md").write_text("\n".join(md), encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    v = Path(sys.argv[1])
    cikti = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "sonuc"
    df = hesapla(pd.read_csv(v / "izleme.csv"), pd.read_csv(v / "izleme_temettu.csv"),
                 pd.read_csv(v / "usdtry_aylik.csv"))
    rapor(df, cikti)
    print(df[["grup", "karar", "geri_odeme_yili", "dd_netkar", "bayrak_sayisi"]].round(1).to_string())


if __name__ == "__main__":
    main()
