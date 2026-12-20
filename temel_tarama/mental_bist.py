"""
Mental Yatırım metodolojisi: tüm BIST evrenine tek akışta uygulama.

Metodoloji: temel_tarama/METODOLOJI.md (Video 1-4).

Her hisse tam olarak bir segmente düşer:
  ANA EVREN     2021-25 her yıl kâr + 2022-26 her yıl nakit temettü (yayıncının evreni)   [Y]
  İZLEME        2021-25 her yıl kâr, temettü serisi eksik ya da hiç yok                    [Y]+[V]
  TOPARLANAN    TTM kârlı, ama 2021-25'te en az bir zarar yılı                              [V]
  KAYIT KISA    TTM kârlı, 2021-25 yıllık kâr kaydı eksik (yeni halka arz vb.)             [V]
  FİNANSAL      Banka, sigorta, faktoring, leasing, varlık yönetimi: nakit ve borç işin
                kendisi olduğu için DD = PD alınır                                         [V]
  ZARARDA       TTM ana ortaklık kârı <= 0 -> ELENDİ                                        [Y]
  VERİ SORUNLU  Piyasa değeri ya da kâr verisi kullanılamaz

    python temel_tarama/mental_bist.py <veri_klasoru> [cikti_klasoru]
    python temel_tarama/mental_bist.py --yayinci <veri_klasoru> [cikti_klasoru]

--yayinci: yalnızca videolarda anlatılanlar. Benim eklediğim segmentler, gruplar,
sürdürülebilirlik tavanı, çekirdek kâr ve ek bayraklar kapanır; yalnızca yayıncının
evreni raporlanır (sonuc/mental_bist_yayinci.md). Karar geçmiş temettü büyümesiyle
verilir, büyümesiz geri ödeme yanında gösterilir.

Beklenen dosyalar (veri_klasoru içinde):
  bist.csv            k,sab,sektor,pd,fiyat,donem,nakit,fin_yat,fin_borc,net_borc,geri_alinan,
                      diger_alacak,azinlik,np_ttm,t21..t25,u21..u25,minq26,cfo_ttm,kira_ttm,
                      satis_kazanc_ttm
  temettu_tum.csv     k,y,m,n                 (2022-2026 nakit temettü, TRY, ödeme ayı)
  temettu_gecmis.csv  k,n_yil_2012_2021,ilk_yil
  bedelli.csv         k,t,ihrac_orani         (2022 sonrası bedelli artırımlar)
  usdtry_aylik.csv    y,m,kur

Ham veri lisans gereği repoya konmaz; yalnızca türetilmiş sonuçlar yazılır.
[Y] yayıncının kuralı, [V] taramayı mekanikleştirmek için seçilmiş varsayım.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# PARAMETRELER
# --------------------------------------------------------------------------
BUGUN_YIL = 2026
YILLAR_TEM = list(range(BUGUN_YIL - 4, BUGUN_YIL + 1))   # 2022-2026 temettü
YILLAR_KAR = list(range(BUGUN_YIL - 5, BUGUN_YIL))       # 2021-2025 yıllık kâr

ESIK_YIL = 10            # [Y] DD <= 10 yıllık temettü
ESIK_YIL_ESNEK = 15      # [Y] istisnai durumda 15 yıl
ISKONTO_USD = 0.08       # [V] dolar bazında iskonto
BUYUME_TABAN, BUYUME_TAVAN = -0.10, 0.15   # [V] yıllık USD temettü büyümesi sınırları
UFUK = 40                # geri ödeme arama ufku (yıl)

NAKIT_KATSAYI = [(0.40, 0.95), (0.20, 0.90), (0.00, 0.50)]  # [V] dağıtım oranına göre
NAKIT_KATSAYI_DUZENSIZ = 0.50   # [V] düzensiz, yeni başlayan, ilk temettü
NAKIT_KATSAYI_HIC = 0.10        # [Y] "10'u 1 sayarım"
FIN_YAT_KATSAYI = 0.80          # [V] finansal yatırım = nakit katsayısının %80'i
BORC_YUKU = [(5.0, 1.50), (3.0, 1.20)]  # [V] net borç / kâr eşiği -> borç çarpanı

DEGER_KAR_KATI = 10      # [Y] Video 4: 2 kâr eden şirketin değeri en az 20
SATIS_KADEMELERI = [(1.65, "SAT: tamamı"), (1.60, "SAT: %80"), (1.50, "SAT: %50")]  # [Y] 30/32/33
ALARM_KAR = 0.50         # [Y] "2 bekliyordum, 1 geldi"
ALARM_TEMETTU = 0.50     # [V] yayıncının örneği 1 -> 0,1
SUREKLILIK_MIN_MEDYAN = 0.25   # [V] 2021-25 en düşük USD kâr < medyanın 1/4'ü -> kâr dalgalı
SUREKLILIK_TEM_YIL = 10  # [Y] Video 4: kesin kazanç için en az 10 yıl kâr ve temettü

BAYRAK_CFO_KAR = 0.5         # [V] "para nerede?"
BAYRAK_DIGER_ALACAK = 1.0    # [V] diğer alacak / kâr (ilişkili taraf vekili; yayıncı 1,5x kabul edilemez)
BAYRAK_NET_BORC = 3.0        # [V]
BAYRAK_FIN_YAT_PD = 0.30     # [V] finansal yatırım > PD'nin %30'u -> düşülmez
BAYRAK_KIRA_BORC = 0.15      # [V] yıllık kira ödemesi / finansal borç: borcun önemli kısmı kiralama
BAYRAK_SATIS_KAZANC = 0.25   # [V] duran varlık satış kazancı / kâr: tek seferlik kâr
BAYRAK_DAGITIM = 1.2         # [V] dağıtım > kârın 1,2 katı
TEM_SICRAMA = 4.0            # [V] 2026 temettüsü 2022-25 ortalamasının 4 katı -> tek seferlik olabilir [Y mantık]
ZARAR_SINIRI = 3             # [Y] arka arkaya 3-5 yıl zarar -> en fazla SINIRDA
YAYINCI = False              # --yayinci: yalnızca videolarda anlatılanlar (bkz. yayinci_modu)
PD_ANORMAL = 5e13            # piyasa değeri bundan büyükse veri hatası (işlem görmeyen pay grubu)
ELLE_SEKTORLER = {"Holding", "Aracı Kurum"}
FINANSAL_SABLON = {"bank", "insurance", "factoring", "leasing", "asset_management", "doco"}
# DOCO şablonu ayrı ama iş modeli finansal değil; yine de bilanço kalemleri farklı olduğu için PD bazlı.

SEGMENT_SIRA = ["ANA EVREN", "İZLEME", "TOPARLANAN", "KAYIT KISA", "FİNANSAL", "ZARARDA", "VERİ SORUNLU"]
GRUP_SIRA = ["DÜZENLİ (5/5)", "YENİ DÜZENLİ", "YENİ BAŞLAYAN", "İLK TEMETTÜ", "DÜZENSİZ", "HİÇ VERMEMİŞ"]


# --------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------
def nakit_katsayisi(oran: float) -> float:
    for esik, k in NAKIT_KATSAYI:
        if oran >= esik:
            return k
    return NAKIT_KATSAYI[-1][1]


def borc_carpani(oran: float) -> float:
    for esik, c in BORC_YUKU:
        if oran > esik:
            return c
    return 1.0


def kur_ortalamasi(fx, bas, bit) -> float:
    a = fx["y"] * 100 + fx["m"]
    return fx.loc[(a >= bas[0] * 100 + bas[1]) & (a <= bit[0] * 100 + bit[1]), "kur"].mean()


def grup(odemeler: list) -> str:
    """2026'da biten kesintisiz ödeme serisine göre temettü grubu."""
    if all(odemeler):
        return "DÜZENLİ (5/5)"
    if not any(odemeler):
        return "HİÇ VERMEMİŞ"
    seri = 0
    for o in reversed(odemeler):
        if not o:
            break
        seri += 1
    oncesi = any(odemeler[:len(odemeler) - seri])
    if seri >= 3:
        return "YENİ DÜZENLİ"
    if seri == 2 and not oncesi:
        return "YENİ BAŞLAYAN"
    if seri == 1 and not oncesi:
        return "İLK TEMETTÜ"
    return "DÜZENSİZ"


def geri_odeme(hedef: float, taban: float, g: float) -> float:
    """DD (USD), taban temettüden başlayıp g ile büyüyen, %8 ile indirgenen temettülerle kaç yılda ödenir."""
    if hedef <= 0:
        return 0.0
    if not taban > 0:
        return np.inf
    kum = 0.0
    for y in range(1, UFUK + 1):
        d = taban * ((1 + g) / (1 + ISKONTO_USD)) ** y
        if kum + d >= hedef:
            return y - 1 + (hedef - kum) / d
        kum += d
    return np.inf


def deger_bolgesi(oran: float) -> str:
    """Video 4: değer = 10 x kâr. Altında bekle, değerde alternatiflere bak, üstünde kademeli sat."""
    if not np.isfinite(oran):
        return "-"
    for esik, etiket in SATIS_KADEMELERI:
        if oran >= esik:
            return etiket
    if oran >= 1.0:
        return "Değerde: alternatiflere bak"
    if oran <= 0.75:
        return "5-7,5× kâr altı"
    return "Değerin altında"


# --------------------------------------------------------------------------
# Hesap
# --------------------------------------------------------------------------
def yukle(v: Path):
    return (pd.read_csv(v / "bist.csv"), pd.read_csv(v / "temettu_tum.csv"),
            pd.read_csv(v / "temettu_gecmis.csv"), pd.read_csv(v / "bedelli.csv"),
            pd.read_csv(v / "usdtry_aylik.csv"))


def temettu_tablosu(t, fx) -> pd.DataFrame:
    t = t.merge(fx, on=["y", "m"], how="left")
    t["usd"] = t["n"] / t["kur"]
    tr = t.pivot_table(index="k", columns="y", values="n", aggfunc="sum")
    us = t.pivot_table(index="k", columns="y", values="usd", aggfunc="sum")
    out = pd.DataFrame(index=tr.index)
    for y in YILLAR_TEM:
        out[f"tem_try_{y}"] = tr.get(y)
        out[f"tem_usd_{y}"] = us.get(y)
    return out


def hesapla(b, t, gecmis, bedelli, fx) -> pd.DataFrame:
    df = b.set_index("k")
    df = df.join(temettu_tablosu(t, fx)).join(gecmis.set_index("k"))
    sifir = ["nakit", "fin_yat", "fin_borc", "net_borc", "geri_alinan", "diger_alacak", "azinlik",
             "cfo_ttm", "kira_ttm", "satis_kazanc_ttm", "n_yil_2012_2021"] + \
            [f"tem_{p}_{y}" for p in ("try", "usd") for y in YILLAR_TEM]
    df[sifir] = df[sifir].fillna(0)

    kur_simdi = fx.iloc[-1]["kur"]
    k25 = kur_ortalamasi(fx, (BUGUN_YIL - 1, 1), (BUGUN_YIL - 1, 12))
    kttm = kur_ortalamasi(fx, (BUGUN_YIL - 1, 10), (BUGUN_YIL, 9))
    usd_kol = [f"tem_usd_{y}" for y in YILLAR_TEM]
    kar_kol = [f"t{y % 100}" for y in YILLAR_KAR]

    # --- Temettü grubu, süreklilik ---
    df["odeme_yil"] = (df[usd_kol] > 0).sum(axis=1)
    df["tem_yil_15"] = df["n_yil_2012_2021"] + df["odeme_yil"]   # 2012-2026 temettü yılı
    df["grup"] = [grup(list(r)) for r in (df[usd_kol] > 0).values]
    df["zarar_yil_sayisi"] = (df[kar_kol] <= 0).sum(axis=1)
    df["zarar_yillari"] = [", ".join(str(y) for y, c in zip(YILLAR_KAR, kar_kol) if r[c] <= 0)
                           for _, r in df.iterrows()]

    # --- Segment ---
    def segment(r):
        if r["pd"] > PD_ANORMAL or pd.isna(r["pd"]) or pd.isna(r["np_ttm"]):
            return "VERİ SORUNLU"
        if r["sab"] in FINANSAL_SABLON:
            return "FİNANSAL"
        if r["np_ttm"] <= 0:
            return "ZARARDA"
        if r[kar_kol].isna().any():
            return "KAYIT KISA"
        if (r[kar_kol] <= 0).any():
            return "TOPARLANAN"
        return "ANA EVREN" if r["odeme_yil"] == 5 else "İZLEME"

    df["segment"] = df.apply(segment, axis=1)

    # --- Kâr: çekirdek (tek seferlik satış kazancı hariç) [V] ---
    df["satis_kazanc"] = (-df["satis_kazanc_ttm"]).clip(lower=0)          # negatif düzeltme = kazanç
    df["satis_kazanc_pay"] = np.where(df["np_ttm"] > 0, df["satis_kazanc"] / df["np_ttm"], 0)
    df["np_cekirdek"] = np.where((df["satis_kazanc_pay"] > BAYRAK_SATIS_KAZANC) & (not YAYINCI),
                                 df["np_ttm"] - df["satis_kazanc"], df["np_ttm"])
    df["kar_ttm_usd"] = df["np_cekirdek"] / kttm

    # --- Payda: taban temettü ve büyüme ---
    son = (df[f"tem_usd_{BUGUN_YIL - 1}"] + df[f"tem_usd_{BUGUN_YIL}"]) / 2
    bas5 = (df[f"tem_usd_{BUGUN_YIL - 4}"] + df[f"tem_usd_{BUGUN_YIL - 3}"]) / 2
    g5 = np.where(bas5 > 0, (son / bas5.where(bas5 > 0, 1)) ** (1 / 3) - 1, 0)
    yo, y0 = df[f"tem_usd_{BUGUN_YIL - 3}"], df[f"tem_usd_{BUGUN_YIL - 2}"]
    bas3 = np.where(yo > 0, (yo + y0) / 2, y0)
    sure = np.where(yo > 0, 2.0, 1.5)
    g3 = np.where(bas3 > 0, (son / np.where(bas3 > 0, bas3, 1)) ** (1 / sure) - 1, 0)
    df["tem_buyume_usd"] = np.select(
        [df["grup"] == "DÜZENLİ (5/5)", df["grup"] == "YENİ DÜZENLİ"],
        [np.clip(g5, BUYUME_TABAN, BUYUME_TAVAN), np.clip(g3, BUYUME_TABAN, BUYUME_TAVAN)], 0.0)
    taban = np.where(df["grup"] == "DÜZENSİZ", df[usd_kol].mean(axis=1), df[f"tem_usd_{BUGUN_YIL}"])
    # Sürdürülebilirlik tavanı [V]: kârdan fazla dağıtılan kısım tekrarlanmaz varsayılır
    tavan = df["kar_ttm_usd"].clip(lower=0).fillna(0)
    df["taban_kirpildi"] = (taban > tavan) & (taban > 0) & (not YAYINCI)
    df["tem_taban_usd"] = np.where(df["taban_kirpildi"], tavan, taban)
    onceki = df[[f"tem_usd_{y}" for y in YILLAR_TEM[:-1]]].mean(axis=1)
    df["tem_sicrama"] = (df["odeme_yil"] >= 2) & (df[f"tem_usd_{BUGUN_YIL}"] > TEM_SICRAMA * onceki)
    df["dagitim_orani"] = np.where(df["t25"] > 0, df[f"tem_try_{BUGUN_YIL}"] / df["t25"].where(df["t25"] > 0, 1),
                                   np.where(df["np_ttm"] > 0, df[f"tem_try_{BUGUN_YIL}"] / df["np_ttm"], np.nan))

    # --- Pay: PD -> FD -> DD ---
    df["k_nakit"] = np.select(
        [df["grup"] == "HİÇ VERMEMİŞ", df["grup"].isin(["DÜZENSİZ", "YENİ BAŞLAYAN", "İLK TEMETTÜ"])],
        [NAKIT_KATSAYI_HIC, NAKIT_KATSAYI_DUZENSIZ], df["dagitim_orani"].fillna(0).apply(nakit_katsayisi))
    df["pd_duz"] = df["pd"] - df["geri_alinan"].abs()
    df["fd"] = df["pd_duz"] - df["nakit"] + df["fin_borc"]
    df["net_borc_kar"] = np.where(df["np_ttm"] > 0, df["net_borc"] / df["np_ttm"].where(df["np_ttm"] > 0, 1), np.inf)
    df["c_borc"] = df["net_borc_kar"].apply(borc_carpani)
    df["fin_yat_buyuk"] = df["fin_yat"] > BAYRAK_FIN_YAT_PD * df["pd"]
    fin_yat_k = np.where(df["fin_yat_buyuk"], 0, df["k_nakit"] * FIN_YAT_KATSAYI)
    dd = (df["pd_duz"] - df["nakit"] * df["k_nakit"] - df["fin_yat"] * fin_yat_k
          + df["fin_borc"] * df["c_borc"] + df["azinlik"].clip(lower=0))
    finansal = df["segment"] == "FİNANSAL"
    df["dd"] = np.where(finansal, df["pd_duz"], dd)       # finansallarda nakit/borç işin kendisi [V]
    df.loc[finansal, "fd"] = df.loc[finansal, "pd_duz"]
    df["dd_usd"] = df["dd"] / kur_simdi

    # --- Oranlar ---
    df["geri_odeme_yili"] = [geri_odeme(h, tb, g) for h, tb, g in
                             zip(df["dd_usd"], df["tem_taban_usd"], df["tem_buyume_usd"])]
    df["geri_odeme_g0"] = [geri_odeme(h, tb, 0.0) for h, tb in zip(df["dd_usd"], df["tem_taban_usd"])]
    df.loc[df["grup"] == "HİÇ VERMEMİŞ", ["geri_odeme_yili", "geri_odeme_g0"]] = np.nan
    df["dd_netkar"] = np.where(df["np_cekirdek"] > 0, df["dd"] / df["np_cekirdek"].where(df["np_cekirdek"] > 0, 1), np.inf)
    df["fd_temettu_yil"] = np.where(df[f"tem_try_{BUGUN_YIL}"] > 0, df["fd"] / df[f"tem_try_{BUGUN_YIL}"].where(
        df[f"tem_try_{BUGUN_YIL}"] > 0, 1), np.inf)
    df["dd_temettu_verimi"] = np.where(df["dd_usd"] > 0, df["tem_taban_usd"] / df["dd_usd"].where(df["dd_usd"] > 0, 1), np.nan)
    df["fiyat_deger"] = np.where(df["np_cekirdek"] > 0, df["dd"] / (DEGER_KAR_KATI * df["np_cekirdek"]).where(
        df["np_cekirdek"] > 0, 1), np.inf)
    df["deger_bolgesi"] = df["fiyat_deger"].apply(deger_bolgesi)
    ukar = df[[f"u{y % 100}" for y in YILLAR_KAR]]
    df["kar_dalgalilik"] = ukar.min(axis=1) / ukar.median(axis=1)

    # --- Alarm (Video 4) ---
    kar25 = df["t25"] / k25
    df["kar_degisim_usd"] = np.where(kar25 > 0, (df["np_ttm"] / kttm) / kar25.where(kar25 > 0, 1) - 1, np.nan)
    t0, t1 = df[f"tem_usd_{BUGUN_YIL - 1}"], df[f"tem_usd_{BUGUN_YIL}"]
    df["tem_degisim_usd"] = np.where(t0 > 0, t1 / t0.where(t0 > 0, 1) - 1, np.nan)

    def alarm(r):
        a = []
        if r["np_ttm"] <= 0 < r["t25"]:
            a.append("ALARM: kâr zarara döndü")
        elif r["kar_degisim_usd"] <= -ALARM_KAR:
            a.append(f"ALARM: kâr yarıya düştü ({r['kar_degisim_usd'] * 100:+.0f}% USD)")
        if r["tem_degisim_usd"] <= -ALARM_TEMETTU:
            a.append(f"ALARM: temettü yarıya düştü ({r['tem_degisim_usd'] * 100:+.0f}% USD)")
        return "; ".join(a)

    df["alarm"] = df.apply(alarm, axis=1)

    # --- Bayraklar ---
    bed = bedelli.groupby("k")["t"].apply(lambda s: ", ".join(sorted({str(x)[:4] for x in s})))
    df["bedelli_yillar"] = df.index.map(bed).fillna("")
    bay = []
    for k, r in df.iterrows():
        f = []
        if r["segment"] in ("TOPARLANAN",) or (r["segment"] == "ZARARDA" and r["zarar_yillari"]):
            if r["zarar_yillari"]:
                f.append(f"Zarar yılı: {r['zarar_yillari']}")
        if r["minq26"] < 0:
            f.append("2026'da zararlı çeyrek")
        if r["np_ttm"] > 0 and not finansal[k] and r["cfo_ttm"] / r["np_ttm"] < BAYRAK_CFO_KAR:
            f.append("Para nerede? (FNA/kâr düşük)")
        esik_da = 1.5 if YAYINCI else BAYRAK_DIGER_ALACAK   # yayıncı: kârın ~1,5 katı kabul edilemez
        if r["np_ttm"] > 0 and not finansal[k] and r["diger_alacak"] / r["np_ttm"] > esik_da:
            f.append(f"Diğer alacak > {'1,5×' if YAYINCI else ''}kâr (ilişkili taraf?)")
        if not finansal[k] and r["net_borc_kar"] > BAYRAK_NET_BORC and r["np_ttm"] > 0:
            f.append("Borç yükü yüksek")
        if not YAYINCI and r["fin_borc"] > 0 and -r["kira_ttm"] / r["fin_borc"] > BAYRAK_KIRA_BORC:
            f.append(f"Borcun önemli kısmı kiralama olabilir (kira/borç %{-r['kira_ttm'] / r['fin_borc'] * 100:.0f})")
        if not YAYINCI and r["satis_kazanc_pay"] > BAYRAK_SATIS_KAZANC:
            f.append(f"Tek seferlik varlık satış kazancı (kârın %{r['satis_kazanc_pay'] * 100:.0f}); değer çekirdek kârla")
        if r["bedelli_yillar"]:
            f.append(f"Bedelli artırım ({r['bedelli_yillar']})")
        if r["geri_alinan"] != 0:
            f.append("Geri alınmış pay")
        if r["sektor"] in ELLE_SEKTORLER or (r["azinlik"] > 0.5 * r["pd"] and not finansal[k]):
            f.append("Konsolidasyon: elle incele")
        if r["fin_yat_buyuk"] and not finansal[k]:
            f.append("Finansal yatırımlar büyük (düşülmedi)")
        if not YAYINCI and r["dagitim_orani"] > BAYRAK_DAGITIM:
            f.append("Dağıtım > kâr")
        if r["taban_kirpildi"]:
            f.append("Taban temettü kârla sınırlandı")
        if not YAYINCI and r["tem_sicrama"]:
            f.append("Temettü sıçraması (tek seferlik olabilir)")
        if not YAYINCI and r["kar_dalgalilik"] < SUREKLILIK_MIN_MEDYAN and r["np_ttm"] > 0:
            f.append("Kâr dalgalı (süreklilik?)")
        if not YAYINCI and 0 < r["odeme_yil"] and r["tem_yil_15"] < SUREKLILIK_TEM_YIL:
            f.append(f"Temettü geçmişi kısa ({int(r['tem_yil_15'])}/15 yıl)")
        if r["donem"] < BUGUN_YIL * 100 + 9:
            f.append(f"Son bilanço {int(r['donem']) // 100}/{int(r['donem']) % 100}")
        if r["alarm"]:
            f.append(r["alarm"])
        bay.append(f)
    df["bayraklar"] = ["; ".join(x) for x in bay]
    df["bayrak_sayisi"] = [len([y for y in x if not y.startswith("ALARM")]) for x in bay]

    # --- Karar ---
    def karar(r):
        s = r["segment"]
        if s == "VERİ SORUNLU":
            return "VERİ YOK"
        if r["np_ttm"] <= 0:
            return "ELENDİ (zarar)"
        y = r["geri_odeme_yili"]
        if s == "ANA EVREN":
            return "GEÇTİ" if y <= ESIK_YIL else ("SINIRDA" if y <= ESIK_YIL_ESNEK else "GEÇMEDİ")
        if r["grup"] == "HİÇ VERMEMİŞ":
            k = "TAKİP (DD/kâr ≤10)" if r["dd_netkar"] <= ESIK_YIL else "-"
        else:
            k = "TAKİP" if y <= ESIK_YIL else ("SINIRDA" if y <= ESIK_YIL_ESNEK else "-")
        if s == "TOPARLANAN" and r["zarar_yil_sayisi"] >= ZARAR_SINIRI and k.startswith("TAKİP"):
            k = "SINIRDA (çok zarar yılı)"
        return k

    df["karar"] = df.apply(karar, axis=1)
    ksira = {"GEÇTİ": 0, "TAKİP": 0, "TAKİP (DD/kâr ≤10)": 0, "SINIRDA": 1, "SINIRDA (çok zarar yılı)": 1,
             "GEÇMEDİ": 2, "-": 2, "ELENDİ (zarar)": 3, "VERİ YOK": 4}
    df["_s"] = df["segment"].map({s: i for i, s in enumerate(SEGMENT_SIRA)})
    df["_g"] = df["grup"].map({g: i for i, g in enumerate(GRUP_SIRA)})
    df["_k"] = df["karar"].map(ksira)
    df["_y"] = df["geri_odeme_yili"].fillna(df["dd_netkar"])
    return df.sort_values(["_s", "_g", "_k", "bayrak_sayisi", "_y"]).drop(columns=["_s", "_g", "_k", "_y"])


# --------------------------------------------------------------------------
# Rapor
# --------------------------------------------------------------------------
def _f(x, n=1):
    if pd.isna(x):
        return "-"
    return ">40" if not np.isfinite(x) else f"{x:.{n}f}"


def _p(x):
    return "-" if pd.isna(x) or not np.isfinite(x) else f"%{x * 100:.0f}"


def tablo(alt: pd.DataFrame, grup_kolonu=False) -> list:
    bas = ("| Kod | Sektör | " + ("Temettü grubu | " if grup_kolonu else "") +
           "Geri ödeme (yıl) | Büyüme (USD) | DD/Kâr | DD verimi | Fiyat/Değer | Değer bölgesi | Temettü yılı (15'te) | Karar | Bayraklar |")
    sat = [bas, "|" + "---|" * (bas.count("|") - 1)]
    for k, r in alt.iterrows():
        sat.append(
            f"| {k} | {r['sektor']} | " + (f"{r['grup']} | " if grup_kolonu else "") +
            f"**{_f(r['geri_odeme_yili'])}** | {_p(r['tem_buyume_usd']) if r['tem_buyume_usd'] else '-'} | "
            f"{_f(r['dd_netkar'])} | {_p(r['dd_temettu_verimi'])} | {_f(r['fiyat_deger'], 2)} | {r['deger_bolgesi']} | "
            f"{int(r['tem_yil_15'])} | {r['karar']} | {r['bayraklar'] or '-'} |")
    return sat


def rapor(df: pd.DataFrame, cikti: Path):
    cikti.mkdir(parents=True, exist_ok=True)
    kol = ["segment", "grup", "sektor", "sab", "karar", "geri_odeme_yili", "tem_buyume_usd", "tem_taban_usd",
           "dd_netkar", "dd_temettu_verimi", "fd_temettu_yil", "fiyat_deger", "deger_bolgesi", "dagitim_orani",
           "k_nakit", "c_borc", "odeme_yil", "tem_yil_15", "zarar_yillari", "bedelli_yillar",
           "kar_degisim_usd", "tem_degisim_usd", "kar_dalgalilik", "satis_kazanc_pay",
           "pd", "fd", "dd", "np_ttm", "np_cekirdek", "alarm", "bayrak_sayisi", "bayraklar"]
    df[kol].round(3).to_csv(cikti / "mental_bist.csv")

    ozet = pd.crosstab(df["segment"], df["karar"]).reindex(SEGMENT_SIRA).fillna(0).astype(int)
    ozet = ozet.loc[:, ozet.sum() > 0]
    md = [
        "# Mental Yatırım yöntemi: tüm BIST",
        "",
        f"Metodoloji: [METODOLOJI.md](../METODOLOJI.md) (Video 1–4). Veri: Fintables, {len(df)} hisse; "
        "son bilanço çoğunlukla 2026/9, fiyatlar 18.12.2026. Temettüler: 2022–2026 takvim yılları; "
        "2026 için Aralık içinde ödenmek üzere açıklananlar dahil, 2027 tarihliler hariç.",
        "",
        "Her hisse tek bir segmentte. **Yayıncının evreni yalnızca ANA EVREN'dir**; diğer segmentler en fazla TAKİP üretir.",
        "",
        "## Özet",
        "",
        "| Segment | " + " | ".join(ozet.columns) + " | Toplam |",
        "|---|" + "---|" * (len(ozet.columns) + 1),
        *[f"| {s} | " + " | ".join(str(v) for v in ozet.loc[s]) + f" | {ozet.loc[s].sum()} |" for s in ozet.index],
        "",
        "**Okuma:**",
        "- **Geri ödeme**: Düzeltilmiş değer (USD) kaç yılda %8 ile indirgenmiş temettülerle geri ödenir. "
        "≤10 GEÇTİ/TAKİP, 10–15 SINIRDA. Taban temettü kârdan büyükse kârla sınırlanır.",
        "- **DD verimi**: taban temettü / DD (USD). Büyüme yokken %8'in altı hiç geri ödemez (12,5 yıl sınırı).",
        "- **Fiyat/Değer** (Video 4): DD / (10 × çekirdek TTM kâr). <0,75 yeniden yatırım bölgesi (5–7,5× kâr); "
        "1,00–1,50 \"değerde, alternatiflere bak\"; ≥1,50 kademeli satış.",
        "- **Temettü yılı (15'te)**: 2012–2026 arasında nakit temettü verilen yıl sayısı. Video 4: kesin kazanç için en az 10 yıl süreklilik.",
        "- **ALARM** (Video 4 \"eyvah\"): TTM kâr ya da 2026 temettüsü bir önceki yıla göre USD bazında yarıya düştü. Fiyat düşüşü alarm değildir.",
        "",
    ]

    # Temiz adaylar
    temiz = df[df["karar"].isin(["GEÇTİ", "TAKİP"]) & (df["alarm"] == "")
               & (df["fiyat_deger"] < 1.0) & (df["bayrak_sayisi"] <= 1)]
    md += ["## Temiz adaylar", "",
           "GEÇTİ ya da TAKİP (temettü ödeyenler; hiç vermemişler yayıncıya göre aday değil); alarm yok; "
           "değerin altında (Fiyat/Değer < 1); en fazla bir bayrak. "
           "Elle inceleme listesinin başlangıcı, alım listesi değil.", "",
           *tablo(temiz.assign(sektor=temiz["segment"] + " · " + temiz["sektor"]), grup_kolonu=True), ""]

    aciklama = {
        "ANA EVREN": "2021–2025 her yıl ana ortaklık kârı > 0 ve 2022–2026 her yıl nakit temettü. Yayıncının evreni.",
        "İZLEME": "2021–2025 her yıl kârlı ama temettü serisi eksik. Gruplar 2026'da biten kesintisiz ödeme serisine göre.",
        "TOPARLANAN": "TTM kârlı, 2021–2025'te en az bir zarar yılı. Yayıncının yönteminde yok [V]; 3+ zarar yılı en fazla SINIRDA.",
        "KAYIT KISA": "TTM kârlı ama 2021–2025 yıllık kâr kaydı eksik (yeni halka arz). 5 yıl kuralı doğrulanamıyor [V].",
        "FİNANSAL": "Banka, sigorta, faktoring, leasing, varlık yönetimi. Nakit ve borç işin kendisi olduğu için DD = PD [V]. "
                    "Kaba ölçü; elle inceleme şart.",
    }
    for s in SEGMENT_SIRA[:5]:
        alt = df[df["segment"] == s]
        md += [f"## {s} ({len(alt)})", "", aciklama[s], ""]
        if s == "ANA EVREN":
            md += tablo(alt) + [""]
            continue
        for g in GRUP_SIRA:
            ag = alt[alt["grup"] == g]
            if ag.empty:
                continue
            gosterilen = ag[ag["karar"] != "ELENDİ (zarar)"]
            md += [f"### {g} ({len(ag)})", ""]
            if g == "HİÇ VERMEMİŞ":
                takip = gosterilen[gosterilen["karar"] != "-"]
                md += [f"Yalnızca DD/kâr ≤ 10 olanlar gösteriliyor ({len(takip)}); tamamı CSV'de.", ""]
                gosterilen = takip
            if not gosterilen.empty:
                md += tablo(gosterilen) + [""]
    for s in ("ZARARDA", "VERİ SORUNLU"):
        alt = df[df["segment"] == s]
        md += [f"## {s} ({len(alt)})", "",
               "TTM ana ortaklık kârı ≤ 0: ELENDİ. Ayrıntı CSV'de." if s == "ZARARDA"
               else "Piyasa değeri ya da kâr verisi kullanılamaz (işlem görmeyen pay grupları vb.).", "",
               ", ".join(alt.index), ""]
    (cikti / "mental_bist.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def rapor_yayinci(df: pd.DataFrame, cikti: Path):
    """Yalnızca videolarda anlatılanlar: yayıncının evreni, onun bayrakları, Video 1 ve Video 4 ölçüleri."""
    cikti.mkdir(parents=True, exist_ok=True)
    kar_kol = [f"t{y % 100}" for y in YILLAR_KAR]
    besyil = (df[kar_kol] > 0).all(axis=1) & (df["odeme_yil"] == 5)
    a = df[df["segment"] == "ANA EVREN"].copy()
    a["saglam"] = (a["geri_odeme_yili"] <= ESIK_YIL) & (a["geri_odeme_g0"] <= ESIK_YIL)
    a["_s"] = a["karar"].map({"GEÇTİ": 0, "SINIRDA": 1, "GEÇMEDİ": 2})
    a = a.sort_values(["_s", "geri_odeme_yili"]).drop(columns="_s")
    kol = ["sektor", "karar", "geri_odeme_yili", "geri_odeme_g0", "saglam", "tem_buyume_usd", "fd_temettu_yil",
           "fiyat_deger", "deger_bolgesi", "tem_yil_15", "dagitim_orani", "k_nakit", "c_borc", "pd", "fd", "dd",
           "np_ttm", "alarm", "bayraklar"]
    a[kol].round(3).to_csv(cikti / "mental_bist_yayinci.csv")
    zarar = df[besyil & (df["segment"] == "ZARARDA")]
    fin = df[besyil & (df["segment"] == "FİNANSAL")]
    say = a["karar"].value_counts()
    md = [
        "# Yayıncı modu: yalnızca videolarda anlatılanlar",
        "",
        "Metodoloji: [METODOLOJI.md](../METODOLOJI.md), bölüm 1–5. Veri: Fintables, bilanço çoğunlukla 2026/9, fiyatlar 18.12.2026.",
        "",
        "**Bu modda kapalı olan eklemelerim:** toparlanan, kayıt kısa ve finansal segmentleri; temettü grupları; "
        "sürdürülebilirlik tavanı; çekirdek kâr; kiralama, varlık satışı, temettü sıçraması, dağıtım > kâr, kâr dalgalılığı "
        "ve temettü geçmişi bayrakları; \"temiz adaylar\" süzgeci; ATL katmanı.",
        "",
        "**Kaçınılmaz varsayımlar (yayıncı yöntemi verip sayı vermiyor):** %8 dolar iskontosu; nakit katsayıları 0,95 / 0,90 / 0,50 "
        "(yayıncının 9,7/10, ~%10 iskonto ve 0,05–0,1 örneklerinden); finansal yatırımlar nakit katsayısının %80'i, PD'nin %30'unu "
        "aşıyorsa düşülmez; borç kârın 3 katını aşarsa ×1,2, 5 katını aşarsa ×1,5; \"para nerede?\" eşiği faaliyet nakit akışı / kâr < 0,5.",
        "",
        "**Temettü tahmini:** Yayıncı iş modelinden 10 yıllık tahmin istiyor; bu elle yapılır. Taramada iki sınır gösteriliyor:",
        "- **Geçmiş büyümeyle**: 2022–23'ten 2025–26'ya USD temettü büyümesi, yıllık −%10…+%15 ile sınırlı (karar bu sütuna göre).",
        "- **Büyümesiz**: Video 1'deki \"bu yılki temettü her yıl tekrarlanır\" varsayımı.",
        "- **Sağlam**: iki varsayımda da ≤ 10 yıl.",
        "",
        f"**Evren** [Y]: 2021–2025 her yıl ana ortaklık kârı ve 2022–2026 her yıl nakit temettü, standart bilanço: {len(a)} şirket. "
        f"Ek olarak {len(zarar)} şirket bu evrene girdiği hâlde son 12 ayda zararda olduğu için elendi: {', '.join(zarar.index) or '-'}. "
        f"Banka/sigorta/faktoring şablonundaki {len(fin)} şirket ({', '.join(fin.index) or '-'}) evrene uyuyor ama yayıncının "
        "düzeltilmiş değer kalemleri bu bilançolara uygulanamadığı için dışarıda.",
        "",
        f"**Sonuç:** GEÇTİ {say.get('GEÇTİ', 0)}, SINIRDA {say.get('SINIRDA', 0)}, GEÇMEDİ {say.get('GEÇMEDİ', 0)}. "
        f"Sağlam (büyümesiz de ≤ 10 yıl): {int(a['saglam'].sum())}.",
        "",
        "Temettü hiç vermeyen ya da düzensiz verenler yayıncıya göre aday değildir (\"dağıtmazlarsa kurduğun bütün sistem gider\"); listelenmez.",
        "",
        "| Kod | Sektör | Geri ödeme, geçmiş büyümeyle (yıl) | Geri ödeme, büyümesiz (yıl) | Sağlam | Büyüme (USD) | FD/Temettü (Video 1) | "
        "Fiyat/Değer (Video 4) | Değer bölgesi | Temettü yılı (15'te) | Karar | Alarm ve bayraklar |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for k, r in a.iterrows():
        md.append(f"| {k} | {r['sektor']} | **{_f(r['geri_odeme_yili'])}** | {_f(r['geri_odeme_g0'])} | "
                  f"{'✔' if r['saglam'] else '-'} | {_p(r['tem_buyume_usd'])} | {_f(r['fd_temettu_yil'])} | "
                  f"{_f(r['fiyat_deger'], 2)} | {r['deger_bolgesi']} | {int(r['tem_yil_15'])} | {r['karar']} | {r['bayraklar'] or '-'} |")
    (cikti / "mental_bist_yayinci.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main():
    global YAYINCI
    args = [a for a in sys.argv[1:] if a != "--yayinci"]
    YAYINCI = "--yayinci" in sys.argv
    if not args:
        print(__doc__)
        sys.exit(1)
    v = Path(args[0])
    cikti = Path(args[1]) if len(args) > 1 else Path(__file__).parent / "sonuc"
    df = hesapla(*yukle(v))
    if YAYINCI:
        rapor_yayinci(df, cikti)
        df = df[df["segment"] == "ANA EVREN"]
    else:
        rapor(df, cikti)
    print(pd.crosstab(df["segment"], df["karar"]).to_string())


if __name__ == "__main__":
    main()
