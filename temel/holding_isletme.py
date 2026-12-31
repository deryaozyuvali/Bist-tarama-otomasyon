"""Adında ya da sektöründe "holding" olduğu hâlde kendi işini yapan şirketlerin nakit rakamları (kullanıcının kararı, 31.12.2026). Yalnız katman_veri.py kullanır;
Çağkan ve adil değer Excel'lerinin evreni değişmez.

    python3 temel/holding_isletme.py KLASOR      # KLASOR: kap_rapor.py ac ile açılan arşiv; ham/katman/holding.csv üretir

Seçim (SIRKET): finans işi olmayan holdinglerden, satışı son 12 ayda varlıklarının en az %5'i, iştirak ve finansal yatırımları varlıklarının %40'ından az,
özkaynağının yarısından çoğu kendi ortaklarının olanlar. Ötekilerin değeri nakitten çok sahip oldukları paylardan gelir: ucuz olup olmadıkları bu yöntemle söylenemez.
Sütunlar (mn TL, 2026/9 alım gücü; TAVHL avro raporlu, kendi TL rakamı): fcf26 = 2026/9 + 2025 - 2025/9, fcf25, fcf24 = işletme nakdi - yatırım - kira.
- 2025/9 ilk yayımlanan rapordan alınır: ALARK, COSMO, DEVA, ECOGR, ISBIR, NTHOL ve OTTO 2026/9 raporunda bu dönemi farklı yazmış, 2025 yıllığı eski hâline göre.
- 2025 yıllığında yatırımı 9 aylıktan küçük olanda (DEVA dışında ECOGR, NTHOL, PETKM) fark işletme nakdindedir: üç kalem birlikte çıkarılır, alt sınır konmaz.
- TKFEN ödediği faizi işletme nakdine yazıyor: geri eklendi. ATSYH'nin 2026'da ilişkili taraflardan aldığı 170 mn işletme nakdinden çıkarıldı.
- fon: işletme nakdinin içindeki finansal yatırım satırının üç yıllık ortalaması (+ satış); satırdaki kâğıt üstü kazanç ayrılmadı.
- kira yalnız kira borcu bilinenlerde düşülür (kira.csv). diger_borc: TAVHL'nin Bodrum ve Ege havalimanları için devlete imtiyaz kirası borcu (2025 raporu, 11.863 + 10.577).
ISBIR'in son raporu 2026/6: dönemleri 2026/6, 2025, 2025/6.
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

import cagkan_fd_fcf as m

HAM = Path(__file__).resolve().parent / "ham"
YOL = HAM / "katman/holding.csv"
SIRKET = "ALARK ATSYH AVHOL BERA BLCYT COSMO DEVA ECOGR ENDAE GRTHO ISBIR IZINV MOGAN NTHOL OSTIM OTTO PETKM POLHO RALYH TAVHL TKFEN".split()
DOVIZLI = {"TAVHL"}
IMTIYAZ = {"TAVHL": 11862.746 + 10577.438}
BIRIM = {"TL": 1e-6, "1000 TL": 1e-3, "1.000 TL": 1e-3, "Bin TL": 1e-3}


def isaretli(v):
    from bakim_yatirimi import sayi   # burada: katman_veri bu dosyayı kullanıyor, döngü olmasın
    v = str(v or "").strip()
    try:
        return sayi(v) * (-1 if v[:1] in "(-" and v else 1)
    except ValueError:
        return 0.0


def rapor(klasor, kod, donem):
    o = json.loads((klasor / f"satir/{kod}_{donem}.json").read_text(encoding="utf-8"))
    return [(s[0], s[2].split("|")[0].split("_")[-1], s[3], *(isaretli(s[4].get(c)) * BIRIM[o["birim"]] for c in "45")) for s in o["satir"]]


def akis(satir):
    rol = next(s[0] for s in satir if s[1] == "CashFlowsFromUsedInOperatingActivities")
    a = {}
    for r, ad, _, x, y in satir:
        if r == rol:
            a.setdefault(ad, (x, y))
    return a


YAT, KIRA = "PurchaseOfPropertyPlantEquipmentAndIntangibleAssetsClassifiedAsInvestingActivities", "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities"
CFO, FAIZ = "CashFlowsFromUsedInOperatingActivities", "InterestPaidClassifiedAsOperatingActivities"
FON, GRUP_BORCU = "DecreaseIncreaseInFinancialInvestments", "IncreaseDecreaseInOtherOperatingPayablesToRelatedParties"


def yaz(klasor):
    from temettu_degeri import tufe
    rows, _ = m.oku()
    kira, favok, gelir = (pd.read_csv(HAM / y, index_col="kod") for y in ("cagkan/kira.csv", "cagkan/favok.csv", "gelir.csv"))
    out = {}
    for k in SIRKET:
        r, ay = rows[k], 6 if k == "ISBIR" else 9
        n, once, yillik = (rapor(klasor, k, d) for d in (f"2026{ay:02d}", f"2025{ay:02d}", "202512"))
        A, C, B = akis(n), akis(once), akis(yillik)
        kur = lambda y, a: 1.0 if k in DOVIZLI else tufe(2026, 9) / tufe(y, a)
        son, ilk9, yil = kur(2026, ay), kur(2025, ay), kur(2025, 12)
        borc = kira.kira_borcu.get(k)

        def donem(T, i, x, alan, E, ei, ex):
            """T'nin i. sütunu; alan: Evo'nun yatırımı (gayrimenkul alımı da içinde), E'nin ei. sütunu: onun geldiği rapor"""
            v = lambda ad, t=T, s=i: t.get(ad, (0.0, 0.0))[s]
            ek = max(0.0, m.z(m.sayi(r[alan])) * son - abs(v(YAT, E, ei)) * ex)
            cfo = v(CFO) + (abs(v(FAIZ)) if k == "TKFEN" else 0.0) - (max(0.0, v(GRUP_BORCU)) if k == "ATSYH" else 0.0)
            yat, kr = abs(v(YAT)) * x + ek, abs(v(KIRA)) * x if pd.notna(borc) else 0.0
            return pd.Series({"fcf": cfo * x - yat - kr, "yat": yat, "kira": kr, "fon": v(FON) * x})
        s26, s259 = donem(A, 0, son, "yat_cur", A, 0, son), donem(C, 0, ilk9, "yat_prev", A, 1, son)
        s25, s24 = donem(B, 0, yil, "yat_fy25", B, 0, yil), donem(B, 1, yil, "yat_fy24", B, 1, yil)
        t = s26 + s25 - s259
        bilanco = {}
        for _, ad, _, x, _ in n:
            bilanco.setdefault(ad, x)
        out[k] = {"unvan": r["unvan"], "fcf26": t.fcf, "fcf25": s25.fcf, "fcf24": s24.fcf, "yat": max(s26.yat, t.yat), "fon": (t.fon + s25.fon + s24.fon) / 3,
                  "istirak": bilanco.get("InvestmentAccountedForUsingEquityMethod", 0.0) + bilanco.get("NoncurrentFinancialInvestments", 0.0),
                  "azinlik": m.z(m.sayi(r["ozkaynak"])) - m.z(m.sayi(r["ana_ozkaynak"])), "diger_borc": IMTIYAZ.get(k, 0.0), "net_borc": m.sayi(r["net_borc"]),
                  "kira_borcu": 0.0 if pd.isna(borc) else borc, "kira": t.kira, "favok": favok.favok_ttm.get(k), "efk": (gelir.brut[k] + gelir.opex[k]) / 1e6}
    d = pd.DataFrame(out).T
    d[d.columns[1:]] = d[d.columns[1:]].astype(float).round(2)
    d.to_csv(YOL, index_label="kod")


def oku():
    return pd.read_csv(YOL, index_col="kod")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        yaz(Path(sys.argv[1]))
    pd.set_option("display.width", 220)
    print(oku().drop(columns="unvan").round(0).to_string())
