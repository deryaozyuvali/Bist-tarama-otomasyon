"""ROIC videosunun sayısal modeli, bütün BIST (hendek ve fiyat bakılmaz). Hesap burada, Excel'i roic_excel.py.

    python3 roic_model.py [--sinir 0.07]

ROIC = esas faaliyet kârı x (1 - %25) / (özkaynak + net borç). Esas faaliyet kârı = brüt kâr - pazarlama, genel yönetim, Ar-Ge.
Vergi her yıl %25: fiili oran enflasyon muhasebesinin ertelenmiş vergisiyle %0-35 arasında oynuyor, yılları karşılaştırılamaz yapıyor.
1. Bugün: son 12 ayın ROIC'i > %7 (sermaye maliyeti; kullanıcının kararı).
2. Kalıcı: 2022, 2023, 2024, 2025 ve son 12 ayın en çok birinde sınırın altında. En az 3 dönem gerekir; 3 dönemi olanda hepsi üstünde.
3. Paranın kullanımı: 2022-23 ortalamasından 2025 ile son 12 ay ortalamasına, reel (dövizle rapor edende dolar):
     büyüyen          sermaye arttı, kâr artışı / sermaye artışı >= %7
     sermayesiz       sermaye artmadı, kâr arttı
     nakit makinesi   sermaye en çok %10 arttı; 2023'ten beri kârın en az yarısı temettü ve geri alımla ortağa gitti
   Kalanlar geçmez: yeni para düşük getirili (sermaye %10'dan çok artmış) ya da kâr düşmüş, para da ortağa gitmemiş.
%7 dışındaki sınırlar bizim.
Üçünü geçenler: "Sağlam" 5 dönemin hepsinde sınırın üstünde, kârı artmış ve 3. koşul tek yıldan tek yıla (2022, 2023 -> 2025, son 12 ay) da tutuyor;
"Yanıltıcı" YANILTAN'dakiler ya da vade farkı gibi diğer faaliyet giderleri düşülünce ROIC'i sınırın altına inenler; kalanlar "Geçti".

Girdi (mn TL, Eylül 2026 alım gücü): ham/roic/evo.csv (Evo; oz özkaynak, nb net borç, ek esas faaliyet kârı, sa satış, te temettü, ga geri alım,
ih pay ihracı, fb finansal borç, fk diğer faaliyet dahil faaliyet kârı, u'lular mn USD; 22-25 yıl sonu, 26 son dönem; ek26 ve sa26 son 12 ay, te26, ga26, ih26, ekc yılbaşından beri) ve ham/roic/duzeltme.csv.
27.12.2026'da KAP tablolarıyla karşılaştırıldı: 2025 ve 2024 esas faaliyet kârı 478, son dönem özkaynağı 554 şirkette (birkaçı dışında)
aynı; 2022-23, 1. koşulu geçen 137 şirketin 2023 yıllık KAP tablosuyla (ham/kap/tablo_2023_12) karşılaştırıldı: farklı 11'i YENIDEN'de. Kalan 30'u
sonradan halka açıldı, 2022-23'ü karşılaştırılmadı (ESKI_YOK).
Bugünkü net borç cagkan_tarama'dan (ortak kredileri dahil); BUCIM'de bilanço gününün net borcu (sonraki bedelli özkaynakta yok).
"""
import argparse
from pathlib import Path

import pandas as pd

import cagkan_tarama as t

HAM = Path(__file__).resolve().parent / "ham/roic"
YIL, VERGI, SINIR = (22, 23, 24, 25, 26), 0.25, 0.07
ARTIS, DAGITIM = 0.10, 0.50
DOVIZ_KUR = 47                    # 2025 sonu TL/USD'si bunun altındaysa rakamlar endekslenmemiş: dövizle rapor ediyor (kur 42,86)
IYI = ("sermayesiz büyüyen", "büyüyen", "nakit makinesi")
YANILTAN = {
    "ALVES": "Konkordatoda (geçici mühlet). 9 ayda 3,9 milyar TL diğer gider yazdı, özkaynağı eksiye düştü; sermaye eridiği için ROIC yüksek görünüyor",
    "TRILC": "Konkordatoda (kesin mühlet)",
    "MCARD": "Kart müşterilerine ve üye iş yerlerine borcuyla dönüyor: sermayesi eksi, ROIC hesaplanamıyor",
}
# 2023 yıllık raporuyla farklı: şirket 2023'ü 2024 raporunda yeniden düzenlemiş, Evo yeni hâlini kullanıyor
YENIDEN = "ALVES DESPC DGATE FMIZP GATEG INDES KARSN KCAER LMKDC MAVI SMART".split()
ESKI_YOK = ("AKFIS ALKLC ARMGD BALSU CEMZY CITAS EFOR EGEGY EMPAE FRMPL GENKM GLRMK INTET ISVEA KOTON KPEKS MASFN MCARD MEYSU MOPAS NETCD NUHCM "
            "ORZAX SARAE SOHOE SSAAT TCKRC UCAYM VEYAS YIGIT").split()
OZEL_DONEM = {"BJKAS", "FENER", "GSRAY", "TSPOR", "MERKO"}


def oku():
    e = pd.read_csv(HAM / "evo.csv").set_index("kod")
    e["ek26_evo"] = e.ek26
    for y in (22, 23, 24, 25):
        e[f"kr{y}"] = 0.0
    for d in pd.read_csv(HAM / "duzeltme.csv").itertuples():
        assert abs(e.at[d.kod, d.alan] - d.evo) < 0.02, d
        e.at[d.kod, d.alan] = d.deger
    return e


def ort(a):
    a = [x for x in a if pd.notna(x)]
    return sum(a) / len(a) if a else None


def oran(n, s):
    return n / s if s > 0 else float("inf") if n > 0 else float("-inf")


def tur(n0, n1, s0, s1, pay, sinir):
    """3. koşul: kârın nereye gittiği"""
    dn, ds = n1 - n0, s1 - s0
    if ds <= 0 and dn > 0:
        return "sermayesiz büyüyen"
    if ds > 0 and dn / ds >= sinir:
        return "büyüyen"
    if s0 > 0 and ds / s0 <= ARTIS:
        return "nakit makinesi" if pay is not None and pay >= DAGITIM else "kâr düşmüş, para ortağa gitmemiş"
    return "yeni para düşük getirili"


def sonuc(k, gecti, sinama, alt, donem, kar_artti, digerli, sinir):
    n = gecti.index(False) if False in gecti else 3
    if n < 3:
        return ("1'den kaldı", "2'den kaldı", "3'ten kaldı")[n]
    if k in YANILTAN or (digerli is not None and digerli <= sinir):
        return "Yanıltıcı"
    return "Sağlam" if all(sinama) and not alt and donem == 5 and kar_artti else "Geçti"


def hesapla(sinir=SINIR):
    e, out = oku(), []
    for x in t.tara()[0]:
        k = x["k"]
        if k not in e.index:      # DOCO: ayrı şablon
            continue
        r = e.loc[k]
        kredi = x["kredi"]
        s = {y: r[f"oz{y}"] + r[f"nb{y}"] + (kredi if y == 26 else r[f"kr{y}"]) for y in YIL}
        nopat = {y: r[f"ek{y}"] * (1 - VERGI) for y in YIL}
        roic = {y: oran(nopat[y], s[y]) for y in YIL if pd.notna(s[y]) and pd.notna(nopat[y])}
        doviz = r.oz25 / r.ozu25 < DOVIZ_KUR and k not in OZEL_DONEM
        # TL -> karşılaştırma birimi: dövizle rapor edende dolar, ötekilerde Eylül 2026 TL'si
        kur = {y: r[f"oz{y}"] / r[f"ozu{y}"] if doviz else 1.0 for y in YIL}
        kur_g = {y: (r.ek26_evo if y == 26 else r[f"ek{y}"]) / r[f"eku{y}"] if doviz else 1.0 for y in (22, 23, 25, 26)}
        # Geçmişi bilinmeyen ortak kredisi sermaye artışına katılmaz
        s_k = {y: (s[y] - (kredi if y == 26 and not (r.kr22 or r.kr23) else 0)) / kur[y] for y in YIL}
        n_k = {y: nopat[y] / kur_g[y] for y in kur_g}
        bas = [y for y in (22, 23) if y in roic]
        top_n = sum(nopat[y] for y in (23, 24, 25)) + r.ekc * (1 - VERGI)
        dag = -sum(min(0, r[f"{a}{y}"]) for a in ("te", "ga") for y in (23, 24, 25, 26) if pd.notna(r[f"{a}{y}"]))
        ihrac = sum(max(0, r[f"ih{y}"]) for y in (23, 24, 25, 26) if pd.notna(r[f"ih{y}"]))
        pay = dag / top_n if top_n > 0 else None
        n0, n1, s0, s1 = (ort([d[y] for y in ys]) for d, ys in ((n_k, bas), (n_k, (25, 26)), (s_k, bas), (s_k, (25, 26))))
        tip = tur(n0, n1, s0, s1, pay, sinir)
        # Aynı koşul tek yıldan tek yıla: 2022 ve 2023'ten 2025'e ve son 12 aya
        sinama = [tur(n_k[i], n_k[j], s_k[i], s_k[j], pay, sinir) in IYI for i in bas for j in (25, 26)]
        alt = sum(v <= sinir for v in roic.values())
        borc = r.oz26 + (0 if pd.isna(r.fb26) else r.fb26) + kredi
        digerli = None if pd.isna(r.fk26) else oran((r.fk26 + r.ek26 - r.ek26_evo) * (1 - VERGI), s[26])
        gecti = (bool(roic[26] > sinir), len(roic) >= 3 and alt <= (1 if len(roic) >= 4 else 0), tip in IYI)
        out.append(dict(k=k, unvan=x["unvan"], son=int(r.son), doviz=doviz, s=s, nopat=nopat, roic=roic, alt=alt, n_k=n_k, s_k=s_k, kur=kur, kur_g=kur_g,
                        n0=n0, n1=n1, s0=s0, s1=s1, artis=(s1 - s0) / s0 if s0 > 0 else None, n_artis=(n1 - n0) / n0 if n0 > 0 else None,
                        yeni=(n1 - n0) / (s1 - s0) if s1 > s0 else None, pay=pay, dag=dag, top_n=top_n, ihrac=ihrac, kredi=kredi, tip=tip, sinama=sinama,
                        nakitli=oran(nopat[26], borc), digerli=digerli,
                        ozk=r.oz26, vok=r.vok26, gecti=gecti, pd=x["pd"], fd_fcf=x["fd_fcf"], sonuc=sonuc(k, gecti, sinama, alt, len(roic), n1 > n0, digerli, sinir)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sinir", type=float, default=SINIR)
    a = hesapla(ap.parse_args().sinir)
    print("evren", len(a), "| 1:", sum(x["gecti"][0] for x in a), "| 1+2:", sum(all(x["gecti"][:2]) for x in a), "| 1+2+3:", sum(all(x["gecti"]) for x in a))
    y = lambda v: "-" if v is None else f"{v:.0%}"
    for g in ("Sağlam", "Geçti", "Yanıltıcı"):
        b = [x for x in a if x["sonuc"] == g]
        print(f"\n{g} ({len(b)}) | ROIC 22 23 24 25 son | nakit düşülmeden, diğer faaliyet dahil | sermaye artışı, kâr artışı, yeni paranın getirisi, dağıtım | tip | sınama")
        for x in sorted(b, key=lambda x: -sorted(x["roic"].values())[len(x["roic"]) // 2]):
            print(x["k"], *(y(x["roic"].get(q)) for q in YIL), "|", y(x["nakitli"]), y(x["digerli"]), "|", y(x["artis"]), y(x["n_artis"]), y(x["yeni"]), y(x["pay"]),
                  "|", x["tip"], "|", f"{sum(x['sinama'])}/{len(x['sinama'])}", "döviz" if x["doviz"] else "")
