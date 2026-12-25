"""
Çağkan oturumunda şirket raporlarına göre yapılan veri düzeltmelerini Sabri taramasının ham verisine aktarır.

Kaynaklar (main dalı, temel/ham/cagkan/):
  duzeltme.csv      işletme nakdi, yatırım, kira, FAVÖK, net borç düzeltmeleri (her satırda kaynağı yazılı)
  kira.csv          dipnotlardan kira ödemeleri
  ortak_kredisi.csv net borca eklenen faizli ortak kredileri (ve işletme nakdine giren kısmı)
  temel/cagkan_tarama.tara()  yukarıdakileri uygulayıp 2026/9 son 12 ay değerlerini verir

Sabri yöntemine aktarılanlar:
  - İşletme nakdi: bütün düzeltmeler (veri hatası, son 12 ay tutarlılığı, ortak kredisi nakdi)
  - Yatırım: yalnız duzeltme.csv satırları (duran varlık avansı, imtiyaz yatırımı, filo vb.).
    Çağkan'ın geniş tanımı (yatırım amaçlı gayrimenkul, diğer uzun vadeli varlık alımı) ALINMAZ:
    videoda SNA için "maddi ve maddi olmayan duran varlık alımı" satırı gösteriliyor.
  - Kira: dipnottan bulunan kira ödemesi Evo'nunkinden büyükse o alınır.
  - FAVÖK: favok.csv düzeltmeleri. Net borç: faizli ortak kredisi eklenir, TCELL elle.
Birim: Çağkan mn TL; girdi.csv Evo'nun sakladığı değerlerin aynısı. Ölçek, aynı dönemde iki kaynağın işletme nakdi
oranının medyanıyla bulunur (hepsi 1e6 çıkıyor: aynı esas).

Çıktı: tarama/duzeltme_cagkan.csv  (mod, yil, kod, alan, eski, yeni, kaynak) — TL, bizim işaret düzenimizle.
"""
import csv, statistics, sys
from collections import defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "temel"))
import cagkan_tarama as ct   # noqa: E402
import cagkan_fd_fcf as m    # noqa: E402

ILK_HAL = ("2025/9 raporunun ilk hâli (x", "2025/9 raporunun ilk hâli;")  # yalnız 2026/9 penceresinin tutarlılığı için


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def ham(yol):
    d = defaultdict(dict)
    for r in csv.DictReader(open(yol)):
        d[r["k"]][r["yil"]] = r
    return d


Q3, YIL = ham(KOK / "tarama/ham_veri_q3.csv"), ham(KOK / "tarama/ham_veri.csv")
girdi = {r["kod"]: r for r in csv.DictReader(open(m.GIRDI))}           # düzeltilmemiş Evo (mn TL)
kira_csv = {r["kod"]: r for r in csv.DictReader(open(ct.KIRA))}
DUZ = list(csv.DictReader(open(m.DUZELTME)))
out, holding, disarida = ct.tara()
C = {x["k"]: x for x in out}


def oran_medyan(ham_d, yil, alan_fn):
    """bizim TL değeri / Çağkan mn TL değeri — dönemin alım gücü çevrimi"""
    o = []
    for k, g in girdi.items():
        v, c = f(ham_d.get(k, {}).get(yil, {}).get("ina")), alan_fn(g)
        if v and c and abs(c) > 50:
            o.append(v / c)
    return statistics.median(o)


S = {  # pencere -> ölçek (TL / Çağkan mn)
    ("q3", "2026"): oran_medyan(Q3, "2026", lambda g: (f(g["cfo_cur"]) or 0) + (f(g["cfo_fy25"]) or 0) - (f(g["cfo_prev"]) or 0)),
    ("yillik", "2025"): oran_medyan(YIL, "2025", lambda g: f(g["cfo_fy25"])),
    ("yillik", "2024"): oran_medyan(YIL, "2024", lambda g: f(g["cfo_fy24"])),
    ("yillik", "2023"): oran_medyan(YIL, "2023", lambda g: f(g["cfo_fy23"])),
}
S[("yillik", "2026")] = S[("q3", "2026")]
S[("q3", "2025")] = S[("q3", "2026")]   # Evo geçmiş dönemleri Çağkan girdisiyle aynı esasta saklıyor (girdi = Evo değeri)

# duzeltme.csv farkları: alan son eki → pencereye katkı işareti
PENCERE = {
    ("q3", "2026"): {"cur": 1, "fy25": 1, "prev": -1},
    ("yillik", "2026"): {"cur": 1, "fy25": 1, "prev": -1},
    ("q3", "2025"): {"prev": 1, "fy24": 1},          # 2024/9 dokuz ayı bilinmiyor: farkı 0 varsayıldı
    ("yillik", "2025"): {"fy25": 1}, ("yillik", "2024"): {"fy24": 1}, ("yillik", "2023"): {"fy23": 1},
}
ALAN = {"cfo": ("ina", 1), "yat": ("capex", -1)}   # bizim sütun, işaret (capex bizde eksi)

sat = []
for (mod, yil), katki in PENCERE.items():
    veri = Q3 if mod == "q3" else YIL
    delta, kaynak = defaultdict(float), defaultdict(list)
    for d in DUZ:
        on, _, son = d["alan"].partition("_")
        if on not in ALAN or son not in katki:
            continue
        if (mod, yil) == ("q3", "2025") and d["kaynak"].startswith(ILK_HAL):
            continue
        fark = (f(d["deger"]) or 0) - (f(d["evo"]) or 0)
        delta[d["kod"], on] += katki[son] * fark
        kaynak[d["kod"], on].append(f"{d['alan']}: {d['kaynak'][:70]}")
    # ortak kredisi nakdi (yalnız 2026/9 son 12 ay)
    if yil == "2026":
        for k, x in C.items():
            if x["kredi_nakit"]:
                delta[k, "cfo"] -= x["kredi_nakit"]
                kaynak[k, "cfo"].append("faizli ortak kredisi işletme nakdinden çıkarıldı")
    for (k, on), dv in delta.items():
        r = veri.get(k, {}).get(yil)
        if not r or abs(dv) < 0.005:
            continue
        sutun, isaret = ALAN[on]
        eski = f(r[sutun]) or 0.0
        sat.append(dict(mod=mod, yil=yil, kod=k, alan=sutun, eski=eski, yeni=eski + isaret * dv * S[mod, yil],
                        kaynak=" | ".join(kaynak[k, on])))
    # kira: dipnottan bulunan ödeme Evo'dakinden büyükse
    for k, rr in veri.items():
        r = rr.get(yil)
        if not r:
            continue
        evo_kira = abs(f(r["kira"]) or 0.0)
        if yil == "2026":
            dip = C[k]["kira"] if k in C else 0.0
        elif mod == "yillik":
            dip = abs(f(kira_csv.get(k, {}).get(f"kira_fy{yil[2:]}")) or 0.0)
        else:
            continue                                   # 2025/9 penceresi: 2024/9 dokuz ayı yok
        dip_tl = dip * S[mod, yil]
        if dip_tl > evo_kira * 1.05 + 1e6:
            sat.append(dict(mod=mod, yil=yil, kod=k, alan="kira", eski=-evo_kira, yeni=-dip_tl,
                            kaynak="kira ödemesi dipnottan (Çağkan kira.csv)"))
    # FAVÖK ve net borç (yalnız 2026/9)
    if yil == "2026":
        favok_duz = {d["kod"]: d for d in DUZ if d["alan"] == "favok_ttm"}
        for k, d in favok_duz.items():
            r = veri.get(k, {}).get(yil)
            if r:
                eski = f(r["favok"]) or 0.0
                sat.append(dict(mod=mod, yil=yil, kod=k, alan="favok", eski=eski,
                                yeni=eski + ((f(d["deger"]) or 0) - (f(d["evo"]) or 0)) * S[mod, yil], kaynak=d["kaynak"][:120]))
        for k, x in C.items():
            r = veri.get(k, {}).get(yil)
            if r and (x["kredi"] or k in ct.NET_BORC_ELLE):
                eski = f(r["netborc"]) or 0.0
                sat.append(dict(mod=mod, yil=yil, kod=k, alan="netborc", eski=eski, yeni=x["net_borc"] * S[mod, yil],
                                kaynak="faizli ortak kredisi net borca eklendi" if x["kredi"] else "net borç KAP'tan (Evo farklı)"))

w = csv.DictWriter(open(KOK / "tarama/duzeltme_cagkan.csv", "w", newline=""), fieldnames=list(sat[0].keys()))
w.writeheader()
w.writerows({**s, "eski": round(s["eski"]), "yeni": round(s["yeni"])} for s in sat)
print("ölçekler:", {f"{a}/{b}": round(v / 1e6, 3) for (a, b), v in S.items()})
from collections import Counter
print(len(sat), "düzeltme:", Counter((s["mod"], s["yil"], s["alan"]) for s in sat))
