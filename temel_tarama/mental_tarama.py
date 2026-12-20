"""
Mental Yatırım metodolojisi - temel (temettü) taraması.

Metodoloji: temel_tarama/METODOLOJI.md

Bu script ham veriyi KENDİSİ ÇEKMEZ. Veri, Fintables (EVO MCP) üzerinden
çekilip bir klasöre CSV olarak konur; script o klasörü okur:

    python temel_tarama/mental_tarama.py <veri_klasoru> [cikti_klasoru]

Beklenen dosyalar (veri_klasoru içinde):
  bilanco.csv         k,yil,ay,nakit,fin_yat,fin_borc,net_borc,geri_alinan,sermaye,stok,diger_alacak,azinlik
  gelir_piyasa.csv    k,np_ttm,cfo_ttm,u21..u25,t25,fiyat,pay,pd,sektor,minq26
  temettu.csv         k,y,m,n            (n = toplam nakit temettü, TRY)
  usdtry_aylik.csv    y,m,kur            (aylık ortalama USDTRY)
  sermaye_artirimi.csv k,tarih,ihrac_orani (bedelli artırımlar)

Ham veri lisans gereği repoya konmaz; yalnızca türetilmiş sonuçlar yazılır.

"[Y]" ile işaretli kurallar doğrudan yayıncının söyledikleridir.
"[V]" ile işaretli parametreler yayıncının vermediği, taramayı mekanik
hale getirmek için seçilmiş varsayımlardır; PARAMETRELER bölümünden değiştirilebilir.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# PARAMETRELER
# --------------------------------------------------------------------------
ESIK_YIL = 10            # [Y] Düzeltilmiş değer <= 10 yıllık temettü
ESIK_YIL_ESNEK = 15      # [Y] istisnai durumda 15 yıla kadar
PROJEKSIYON_YIL = 10     # [Y] 5-10 yıl ileriye bak
ISKONTO_USD = 0.08       # [V] dolar bazında iskonto oranı (DCF mantığı, oran verilmedi)
BUYUME_TABAN = -0.10     # [V] temettü büyümesi alt sınır (yıllık, USD)
BUYUME_TAVAN = 0.15      # [V] temettü büyümesi üst sınır (yıllık, USD)

# Nakit iskontosu: yönetime güven -> temettü geçmişi ve dağıtım oranı ile vekillenir [V]
# (Yayıncı: kötü yönetim 3'ü 0.05-0.1 say; dürüst ~%10 iskonto; dürüst+temettü daha az)
NAKIT_KATSAYI = [        # (min ortalama dağıtım oranı, katsayı)
    (0.40, 0.95),
    (0.20, 0.90),
    (0.00, 0.50),
]
FIN_YAT_KATSAYI = 0.80   # [V] finansal yatırımların niteliği bilinmiyor -> nakit katsayısının %80'i

# Borç yükü: net finansal borç / TTM ana ortaklık kârı [V] (yayıncı: 10'a 40 borç -> ek yük)
BORC_YUKU = [            # (net borç / kâr eşiği, borç çarpanı)
    (5.0, 1.50),
    (3.0, 1.20),
    (0.0, 1.00),
]

BAYRAK_CFO_KAR = 0.5         # [V] faaliyet nakit akışı / net kâr < 0.5 -> "Para nerede?"
BAYRAK_DIGER_ALACAK = 1.0    # [V] diğer alacaklar / net kâr > 1 -> ilişkili taraf şüphesi (vekil)
BAYRAK_NET_BORC = 3.0        # [V] net borç / net kâr > 3
ELLE_SEKTORLER = {"Holding", "Aracı Kurum"}  # konsolidasyon / finansal iş modeli: elle inceleme şart
BAYRAK_FIN_YAT_PD = 0.30     # [V] finansal yatırımlar > PD'nin %30'u -> niteliği elle kontrol (iştirak payı mı, likit mi?)
BUGUN_YIL = 2026

# Video 4: değer, kademeli satış, alarmlar, süreklilik
DEGER_KAR_KATI = 10          # [Y] "2 kâr eden şirketin değeri en az 20"; piyasa ortalaması F/K 10
SATIS_KADEMELERI = [         # [Y] değer 20 iken: 30'da %50, 32'de %30 daha, 33'te tamamı
    (1.65, "SAT: tamamı"),
    (1.60, "SAT: %80"),
    (1.50, "SAT: %50"),
]
ALARM_KAR = 0.50             # [Y] "2 bekliyordum, net kâr 1 geldi" -> kâr beklentinin yarısına düştü
ALARM_TEMETTU = 0.50         # [V] yayıncının örneği 1 -> 0,1; eşik yarıya düşüş seçildi
SUREKLILIK_MIN_MEDYAN = 0.25  # [V] 2021-25 en düşük USD kâr < medyanın dörtte biri -> kâr dalgalı


def nakit_katsayisi(odeme_orani: float) -> float:
    for esik, k in NAKIT_KATSAYI:
        if odeme_orani >= esik:
            return k
    return NAKIT_KATSAYI[-1][1]


def borc_carpani(oran: float) -> float:
    for esik, c in BORC_YUKU:
        if oran > esik:
            return c
    return 1.0


def kur_ortalamasi(fx: pd.DataFrame, bas: tuple, bit: tuple) -> float:
    """(yıl, ay) aralığında aylık USDTRY ortalaması (uçlar dahil)."""
    a = fx["y"] * 100 + fx["m"]
    return fx.loc[(a >= bas[0] * 100 + bas[1]) & (a <= bit[0] * 100 + bit[1]), "kur"].mean()


def alarm_hesapla(df: pd.DataFrame, fx: pd.DataFrame) -> pd.DataFrame:
    """Video 4 "eyvah" alarmları. Beklenti vekili: son tam yılın kârı ve temettüsü [V].

    kar_degisim_usd: TTM kâr (son 12 ayın ort. kuruyla USD) / 2025 kârı (2025 ort. kuruyla) - 1
    tem_degisim_usd: 2026 temettüsü / 2025 temettüsü (USD) - 1
    """
    k25 = kur_ortalamasi(fx, (BUGUN_YIL - 1, 1), (BUGUN_YIL - 1, 12))
    kttm = kur_ortalamasi(fx, (BUGUN_YIL - 1, 10), (BUGUN_YIL, 9))
    kar25_usd = df["t25"] / k25
    df["kar_degisim_usd"] = np.where(kar25_usd > 0, (df["np_ttm"] / kttm) / kar25_usd - 1, np.nan)
    t0, t1 = df[f"tem_usd_{BUGUN_YIL - 1}"], df[f"tem_usd_{BUGUN_YIL}"]
    df["tem_degisim_usd"] = np.where(t0 > 0, t1 / t0.where(t0 > 0, 1) - 1, np.nan)
    alarm = []
    for _, r in df.iterrows():
        a = []
        if r["np_ttm"] <= 0 < r["t25"]:
            a.append("ALARM: kâr zarara döndü")
        elif r["kar_degisim_usd"] <= -ALARM_KAR:
            a.append(f"ALARM: kâr yarıya düştü ({r['kar_degisim_usd'] * 100:+.0f}% USD)")
        if r["tem_degisim_usd"] <= -ALARM_TEMETTU:
            a.append(f"ALARM: temettü yarıya düştü ({r['tem_degisim_usd'] * 100:+.0f}% USD)")
        alarm.append("; ".join(a))
    df["alarm"] = alarm
    return df


def satis_bolgesi(oran: float) -> str:
    if not np.isfinite(oran):
        return "-"
    for esik, etiket in SATIS_KADEMELERI:
        if oran >= esik:
            return etiket
    return "-"


def yukle(klasor: Path):
    b = pd.read_csv(klasor / "bilanco.csv").fillna(0)
    g = pd.read_csv(klasor / "gelir_piyasa.csv")
    t = pd.read_csv(klasor / "temettu.csv")
    fx = pd.read_csv(klasor / "usdtry_aylik.csv")
    sa = pd.read_csv(klasor / "sermaye_artirimi.csv")
    return b, g, t, fx, sa


def temettu_ozet(t: pd.DataFrame, fx: pd.DataFrame) -> pd.DataFrame:
    t = t.merge(fx, on=["y", "m"], how="left")
    t["usd"] = t["n"] / t["kur"]
    try_y = t.pivot_table(index="k", columns="y", values="n", aggfunc="sum").fillna(0)
    usd_y = t.pivot_table(index="k", columns="y", values="usd", aggfunc="sum").fillna(0)
    out = pd.DataFrame(index=try_y.index)
    for y in range(BUGUN_YIL - 4, BUGUN_YIL + 1):
        out[f"tem_try_{y}"] = try_y.get(y, 0)
        out[f"tem_usd_{y}"] = usd_y.get(y, 0)
    return out


def hesapla(b, g, t, fx, sa) -> pd.DataFrame:
    df = g.merge(b, on="k", how="left").set_index("k")
    df = df.join(temettu_ozet(t, fx))
    kur_simdi = fx.iloc[-1]["kur"]

    # --- Payda: temettü ---
    df["tem_ttm_try"] = df[f"tem_try_{BUGUN_YIL}"]  # takvim yılı 2026 (Aralık itibarıyla ~TTM)
    df["tem_ttm_usd"] = df[f"tem_usd_{BUGUN_YIL}"]
    bas = (df[f"tem_usd_{BUGUN_YIL-4}"] + df[f"tem_usd_{BUGUN_YIL-3}"]) / 2
    son = (df[f"tem_usd_{BUGUN_YIL-1}"] + df[f"tem_usd_{BUGUN_YIL}"]) / 2
    df["tem_buyume_usd"] = np.where(bas > 0, (son / bas) ** (1 / 3) - 1, np.nan)
    g_proj = df["tem_buyume_usd"].clip(BUYUME_TABAN, BUYUME_TAVAN).fillna(0)

    t_ = np.arange(1, PROJEKSIYON_YIL + 1)
    carpan = ((1 + g_proj.values[:, None]) / (1 + ISKONTO_USD)) ** t_[None, :]
    df["tem_10y_bd_usd"] = df["tem_ttm_usd"] * carpan.sum(axis=1)  # bugünkü değer

    # Dağıtım oranı: 2026 nakit temettü / 2025 ana ortaklık kârı
    df["dagitim_orani"] = df[f"tem_try_{BUGUN_YIL}"] / df["t25"]

    # --- Pay: piyasa değeri -> firma değeri -> düzeltilmiş değer ---
    df["pd_duz"] = df["pd"] - df["geri_alinan"].abs()  # [Y] geri alınan paylar yok sayılır (maliyet ile, alt sınır)
    df["fd"] = df["pd_duz"] - df["nakit"] + df["fin_borc"]  # [Y] Video 1 formülü

    df["k_nakit"] = df["dagitim_orani"].apply(nakit_katsayisi)
    df["net_borc_kar"] = np.where(df["np_ttm"] > 0, df["net_borc"] / df["np_ttm"], np.inf)
    df["c_borc"] = df["net_borc_kar"].apply(borc_carpani)
    df["dd"] = (
        df["pd_duz"]
        - df["nakit"] * df["k_nakit"]
        - df["fin_yat"] * df["k_nakit"] * FIN_YAT_KATSAYI
        + df["fin_borc"] * df["c_borc"]
        + df["azinlik"].clip(lower=0)  # [V] konsolide nakit/borcun azınlığa ait kısmı
    )
    df["dd_usd"] = df["dd"] / kur_simdi
    # İhtiyatlı versiyon: finansal yatırımlar hiç düşülmez
    df["dd_ihtiyatli_usd"] = (df["dd"] + df["fin_yat"] * df["k_nakit"] * FIN_YAT_KATSAYI) / kur_simdi
    df["fin_yat_buyuk"] = df["fin_yat"] > BAYRAK_FIN_YAT_PD * df["pd"]

    # --- Oranlar ---
    df["fd_temettu_yil"] = df["fd"] / df["tem_ttm_try"]          # Video 1 (basit)
    df["dd_temettu_yil"] = df["dd"] / df["tem_ttm_try"]          # düzeltilmiş, basit
    df["fd_netkar"] = np.where(df["np_ttm"] > 0, df["fd"] / df["np_ttm"], np.nan)
    dd_karar_usd = np.where(df["fin_yat_buyuk"], df["dd_ihtiyatli_usd"], df["dd_usd"])
    df["dd_10y_kapsama"] = df["tem_10y_bd_usd"] / dd_karar_usd   # >=1 => 10 yılda geri ödüyor
    df["geri_odeme_yili"] = df.apply(_geri_odeme_yili, axis=1)
    df["geri_odeme_ihtiyatli"] = df.apply(lambda r: _geri_odeme_yili(r, deger="dd_ihtiyatli_usd"), axis=1)
    # Finansal yatırımı büyük olanlarda karar ihtiyatlı versiyona göre verilir
    df["geri_odeme_karar"] = np.where(df["fin_yat_buyuk"], df["geri_odeme_ihtiyatli"], df["geri_odeme_yili"])
    df["kar_buyume_usd"] = np.where(df["u21"] > 0, (df["u25"] / df["u21"]) ** (1 / 4) - 1, np.nan)

    # --- Video 4: değer, satış bölgesi, süreklilik, alarmlar ---
    # Değer ≈ 10 × TTM kâr [Y]; fiyat yerine düzeltilmiş değerle kıyaslanır (örnekte nakit ≈ borç)
    df["deger"] = DEGER_KAR_KATI * df["np_ttm"]
    df["fiyat_deger"] = np.where(df["np_ttm"] > 0, df["dd"] / df["deger"].where(df["deger"] > 0, 1), np.inf)
    df["satis_bolgesi"] = df["fiyat_deger"].apply(satis_bolgesi)
    ukar = df[[f"u{y}" for y in range(21, 26)]]
    df["kar_dalgalilik"] = ukar.min(axis=1) / ukar.median(axis=1)
    df = alarm_hesapla(df, fx)

    # --- Bayraklar ---
    bedelli = set(sa["k"])
    bay = []
    for k, r in df.iterrows():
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
        if k in bedelli:
            f.append("Bedelli sermaye artırımı")
        if r["geri_alinan"] != 0:
            f.append("Geri alınmış pay var (pay sayısını elle düzelt)")
        if r["sektor"] in ELLE_SEKTORLER or r["azinlik"] > 0.5 * r["pd"]:
            f.append("Konsolidasyon: elle incele")
        if r["fin_yat_buyuk"]:
            f.append("Finansal yatırımlar büyük: karar ihtiyatlı hesaba göre")
        if r["dagitim_orani"] > 1.2:
            f.append("Dağıtım > kâr (sürdürülebilir mi?)")
        if r["kar_dalgalilik"] < SUREKLILIK_MIN_MEDYAN:
            f.append("Kâr dalgalı (süreklilik?)")
        bay.append(f)
    df["bayraklar"] = ["; ".join(x) for x in bay]
    df["bayrak_sayisi"] = [len(x) for x in bay]

    def karar(r):
        if r["np_ttm"] <= 0:
            return "ELENDİ (zarar)"
        if r["geri_odeme_karar"] <= ESIK_YIL:
            return "GEÇTİ (≤10 yıl)"
        if r["geri_odeme_karar"] <= ESIK_YIL_ESNEK:
            return "SINIRDA (10-15 yıl)"
        return "GEÇMEDİ"

    df["karar"] = df.apply(karar, axis=1)
    sira = {"GEÇTİ (≤10 yıl)": 0, "SINIRDA (10-15 yıl)": 1, "GEÇMEDİ": 2, "ELENDİ (zarar)": 3}
    df["_s"] = df["karar"].map(sira)
    return df.sort_values(["_s", "bayrak_sayisi", "geri_odeme_karar"]).drop(columns="_s")


def _geri_odeme_yili(r, deger="dd_usd", ufuk=40):
    """Düzeltilmiş değer (USD) kaç yılda indirgenmiş temettülerle geri ödenir."""
    hedef = r[deger]
    if r["tem_ttm_usd"] <= 0 or hedef <= 0:
        return 0.0 if hedef <= 0 else np.inf
    g = min(max(np.nan_to_num(r["tem_buyume_usd"]), BUYUME_TABAN), BUYUME_TAVAN)
    kum = 0.0
    for y in range(1, ufuk + 1):
        d = r["tem_ttm_usd"] * ((1 + g) / (1 + ISKONTO_USD)) ** y
        if kum + d >= hedef:
            return y - 1 + (hedef - kum) / d
        kum += d
    return np.inf


def rapor(df: pd.DataFrame, cikti: Path):
    cikti.mkdir(parents=True, exist_ok=True)
    kolonlar = [
        "sektor", "karar", "geri_odeme_karar", "geri_odeme_yili", "geri_odeme_ihtiyatli", "dd_10y_kapsama", "fd_temettu_yil",
        "dd_temettu_yil", "fd_netkar", "dagitim_orani", "tem_buyume_usd",
        "kar_buyume_usd", "k_nakit", "c_borc", "pd", "fd", "dd", "tem_ttm_try",
        "np_ttm", "fiyat_deger", "satis_bolgesi", "kar_degisim_usd", "tem_degisim_usd", "kar_dalgalilik",
        "alarm", "bayrak_sayisi", "bayraklar",
    ]
    df[kolonlar].round(3).to_csv(cikti / "mental_tarama_sonuc.csv")

    def f(x, n=1):
        return ">40" if not np.isfinite(x) else f"{x:.{n}f}"

    def pct(x):
        return "-" if pd.isna(x) else f"%{x*100:.0f}"

    satirlar = []
    for k, r in df.iterrows():
        satirlar.append(
            f"| {k} | {r['sektor']} | **{f(r['geri_odeme_karar'])}** | {pct(r['dd_10y_kapsama'])} | {f(r['fd_temettu_yil'])} | "
            f"{f(r['fd_netkar'])} | {pct(r['dagitim_orani'])} | {pct(r['tem_buyume_usd'])} | "
            f"{f(r['fiyat_deger'], 2)} | {r['satis_bolgesi']} | "
            f"{r['karar']} | {r['alarm'] or '-'} | {r['bayraklar'] or '-'} |"
        )
    ozet = df["karar"].value_counts().to_dict()
    md = [
        "# Mental Yatırım temel tarama sonucu",
        "",
        "Metodoloji: [METODOLOJI.md](../METODOLOJI.md). Veri: Fintables (son bilanço 2026/9, fiyatlar 12.12.2026).",
        "",
        "Temettüler: 12.12.2026'ya kadar ödenenler + Aralık 2026 içinde ödenmek üzere açıklanmış olanlar. "
        "2027 tarihli açıklanmış temettüler (örn. ENKAI 6 milyar TL, Ocak 2027) sonraki döneme ait sayılır, dahil değildir.",
        "",
        "Evren: 2022-2026 her yıl nakit temettü + 2021-2025 her yıl ana ortaklık kârı (standart şablon).",
        "",
        "Karar dağılımı: " + ", ".join(f"{k}: {v}" for k, v in ozet.items()),
        "",
        "- **Geri ödeme yılı**: Düzeltilmiş değer (USD) kaç yılda, bugünkü temettüden başlayıp geçmiş USD büyümesiyle "
        f"(%{BUYUME_TABAN*100:.0f}…%{BUYUME_TAVAN*100:.0f} arası sınırlanmış) büyüyen ve %{ISKONTO_USD*100:.0f} ile "
        "bugüne indirgenmiş temettülerle geri ödenir.",
        "- Finansal yatırımları piyasa değerinin %30'unu aşanlarda geri ödeme yılı, finansal yatırımlar hiç düşülmeden (ihtiyatlı) hesaplanır.",
        "- **10 yılda geri dönen**: 10 yıllık indirgenmiş temettülerin düzeltilmiş değere oranı (%100 = tam geri ödeme).",
        "- **FD/Temettü**: Video 1'deki basit hesap (firma değeri / son 12 ay temettü, TRY).",
        "- **FD/Net kâr**: firma değeri / TTM ana ortaklık kârı.",
        f"- **Fiyat/Değer** (Video 4): düzeltilmiş değer / ({DEGER_KAR_KATI} × TTM kâr). 1,00 = yayıncının \"değer\" dediği nokta. "
        "Satış bölgesi: ≥1,50 → %50 sat, ≥1,60 → %80, ≥1,65 → tamamı.",
        "- **Alarm** (Video 4, \"eyvah\"): TTM kâr ya da 2026 temettüsü, bir önceki yıla göre USD bazında yarıya düştüyse. "
        "Fiyat düşüşü alarm değildir.",
        "",
        "| Kod | Sektör | Geri ödeme (yıl) | 10 yılda geri dönen | FD/Temettü | FD/Net kâr | Dağıtım | Temettü büyümesi (USD, yıllık) | Fiyat/Değer | Satış bölgesi | Karar | Alarm | Bayraklar |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
        *satirlar,
    ]
    (cikti / "mental_tarama_sonuc.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    veri = Path(sys.argv[1])
    cikti = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "sonuc"
    df = hesapla(*yukle(veri))
    rapor(df, cikti)
    print(df[["karar", "geri_odeme_karar", "geri_odeme_yili", "fd_temettu_yil", "dagitim_orani", "bayrak_sayisi"]].round(2).to_string())


if __name__ == "__main__":
    main()
