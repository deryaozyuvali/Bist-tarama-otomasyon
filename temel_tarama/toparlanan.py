"""
Toparlanan şirketler: son yıl ve son 12 ay kârlı, ama 2021-2024'te en az bir zarar yılı var.

Bu grup yayıncının yönteminde YOKTUR [V]. Yayıncının evreni 5 yıl kesintisiz kâr
ister; ardışık zarar ve bedelli artırım onun kırmızı bayraklarıdır. Liste yalnızca
"toparlanma hikâyesi" olan şirketleri görünür kılmak için vardır ve en fazla TAKİP
üretir (bkz. METODOLOJI.md, bölüm 8).

    python temel_tarama/toparlanan.py <veri_klasoru> [cikti_klasoru]

Beklenen dosyalar:
  toparlanan.csv           izleme.csv sütunları + nzarar,y21,y22,y23,y24,donem
  toparlanan_temettu.csv   k,y,m,n
  toparlanan_bedelli.csv   k,t,ihrac_orani   (2022 sonrası bedelli artırımlar)
  usdtry_aylik.csv         y,m,kur

Hesap izleme listesiyle aynıdır (temettü serisine göre gruplar, aynı katsayılar).
Ek bayraklar: zarar yılı sayısı, bedelli artırım, eski bilanço.
Ek kural: 2021-2024'te 3 ya da daha fazla zarar yılı olan şirketin kararı en fazla
SINIRDA olur (yayıncı: ardışık zarar kırmızı bayrak).                        [V]
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from izleme_listesi import hesapla  # noqa: E402
from mental_tarama import BUGUN_YIL  # noqa: E402

ZARAR_SINIRI = 3  # [V] bu kadar zarar yılı varsa TAKİP verilmez


def toparlanan_hesapla(firma, tem, fx, bedelli) -> pd.DataFrame:
    df = hesapla(firma, tem, fx)
    df.loc[df["odeme_yil_sayisi"] == 5, "grup"] = "DÜZENLİ (5/5)"
    bed = bedelli.groupby("k")["t"].apply(lambda s: ", ".join(sorted({x[:4] for x in s})))
    df["bedelli_yillar"] = df.index.map(bed).fillna("")

    def zarar_yillari(r):
        return ", ".join(str(y) for y in range(2021, 2025) if r[f"y{y % 100}"] <= 0)

    df["zarar_yillari"] = df.apply(zarar_yillari, axis=1)
    ek = []
    for k, r in df.iterrows():
        f = [f"{int(r['nzarar'])} zarar yılı ({r['zarar_yillari']})"]
        if r["bedelli_yillar"]:
            f.append(f"Bedelli artırım ({r['bedelli_yillar']})")
        if r["donem"] < BUGUN_YIL * 100 + 9:
            f.append(f"Son bilanço eski ({int(r['donem']) // 100}/{int(r['donem']) % 100})")
        ek.append(f)
    df["bayraklar"] = ["; ".join(e + ([b] if b else [])) for e, b in zip(ek, df["bayraklar"])]
    df["bayrak_sayisi"] = df["bayrak_sayisi"] + [len(e) - 1 for e in ek]  # zarar yılı zaten evrenin tanımı

    cok_zarar = df["nzarar"] >= ZARAR_SINIRI
    df.loc[cok_zarar & df["karar"].str.startswith("TAKİP"), "karar"] = "SINIRDA (çok zarar yılı)"

    gsira = {"DÜZENLİ (5/5)": 0, "YENİ DÜZENLİ": 1, "YENİ BAŞLAYAN": 2, "İLK TEMETTÜ": 3, "DÜZENSİZ": 4, "HİÇ VERMEMİŞ": 5}
    ksira = {"TAKİP (≤10 yıl)": 0, "TAKİP (DD/kâr ≤10)": 0, "SINIRDA (10-15 yıl)": 1, "SINIRDA (çok zarar yılı)": 1,
             "-": 2, "ELENDİ (zarar)": 3}
    df["_g"], df["_k"] = df["grup"].map(gsira), df["karar"].map(ksira)
    df["_y"] = df["geri_odeme_yili"].fillna(df["dd_netkar"])
    return df.sort_values(["_g", "_k", "bayrak_sayisi", "_y"]).drop(columns=["_g", "_k", "_y"])


def rapor(df: pd.DataFrame, cikti: Path):
    cikti.mkdir(parents=True, exist_ok=True)
    kol = ["grup", "sektor", "karar", "nzarar", "zarar_yillari", "bedelli_yillar", "odeme_yil_sayisi",
           "geri_odeme_yili", "dd_netkar", "dagitim_orani", "k_nakit", "c_borc", "pd", "fd", "dd", "np_ttm", "bayraklar"]
    df[kol].round(3).to_csv(cikti / "toparlanan.csv")

    def f(x):
        return "-" if pd.isna(x) else (">40" if not np.isfinite(x) else f"{x:.1f}")

    md = [
        "# Toparlanan şirketler: son yıl kârlı ama 2021–2024'te zarar yılı olanlar",
        "",
        "Metodoloji: [METODOLOJI.md](../METODOLOJI.md), bölüm 8. Veri: Fintables (son bilanço, çoğunlukla 2026/9; fiyatlar 12.12.2026).",
        "",
        "**Bu grup yayıncının yönteminde yok; benim eklememdir.** Yayıncının evreni 5 yıl kesintisiz kâr ister. "
        "Ardışık zarar ve bedelli artırım onun kırmızı bayraklarıdır. Liste alım adayı değil, en fazla takip içindir.",
        "",
        "Evren: 2025 yıllık ve son 12 ay ana ortaklık kârı > 0, 2021–2024'te en az bir zarar yılı, standart bilanço şablonu.",
        "Hesap izleme listesiyle aynı. 3 ya da daha fazla zarar yılı olan şirket en fazla SINIRDA alır.",
        "",
        "- **Geri ödeme**: Düzeltilmiş değer (USD) taban temettüyle %8 iskontoyla kaç yılda geri ödenir.",
        "- **DD/Net kâr**: Kârın tamamı dağıtılsa kaç yıl. Temettü vermeyenlerde tek ölçü bu.",
        "",
    ]
    for g, aciklama in [
        ("DÜZENLİ (5/5)", "Zarar yılına rağmen 2022–2026'nın her yılında temettü ödemiş"),
        ("YENİ DÜZENLİ", "2026'da biten en az 3 yıllık kesintisiz ödeme serisi"),
        ("YENİ BAŞLAYAN", "2025 ve 2026'da ödemiş, öncesinde ödeme yok; nakit ×0,5"),
        ("İLK TEMETTÜ", "Yalnızca 2026'da ödemiş ya da açıklamış; nakit ×0,5"),
        ("DÜZENSİZ", "Ödeme serisi kırılmış; taban = 5 yıllık ortalama, nakit ×0,5"),
        ("HİÇ VERMEMİŞ", "2022–2026 arasında hiç nakit temettü yok; nakit ×0,1"),
    ]:
        alt = df[df["grup"] == g]
        if alt.empty:
            continue
        md += [f"## {g} ({len(alt)})", "", aciklama + ".", "",
               "| Kod | Sektör | Zarar yılları | Ödeme yılı (5'te) | Geri ödeme (yıl) | DD/Net kâr | Karar | Bayraklar |",
               "|---|---|---|---|---|---|---|---|"]
        for k, r in alt.iterrows():
            md.append(f"| {k} | {r['sektor']} | {r['zarar_yillari']} | {r['odeme_yil_sayisi']} | "
                      f"**{f(r['geri_odeme_yili'])}** | {f(r['dd_netkar'])} | {r['karar']} | {r['bayraklar'] or '-'} |")
        md.append("")
    (cikti / "toparlanan.md").write_text("\n".join(md), encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    v = Path(sys.argv[1])
    cikti = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "sonuc"
    df = toparlanan_hesapla(pd.read_csv(v / "toparlanan.csv"), pd.read_csv(v / "toparlanan_temettu.csv"),
                            pd.read_csv(v / "usdtry_aylik.csv"), pd.read_csv(v / "toparlanan_bedelli.csv"))
    rapor(df, cikti)
    print(df[["grup", "karar", "geri_odeme_yili", "dd_netkar", "bayrak_sayisi"]].round(1).to_string())


if __name__ == "__main__":
    main()
