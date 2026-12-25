"""Çağkan yöntemiyle evren taraması (24.12.2026 kapanışı). Dosya üretmez, listeyi ekrana yazar.

FCF = işletme nakit akışı - yatırım harcaması - kira ödemesi (son 12 ay), bütün şirketlerde.
FD  = piyasa değeri + net borç - kira borcu + azınlık payı (kira FCF'ten düşüldüğü için borcu FD'ye girmez).
FD/FCF küçükten büyüğe. Bankalar, sigorta, aracı kurum, diğer finans ve holdingler dışarıda.

Girdi: temel/ham/cagkan/girdi.csv (Evo), temel/ham/cagkan/kira.csv (kira ödemesi Evo; kira borcu KAP bilançoları,
       TKNSA, MOPAS, SSAAT, LMKDC'de Evo dipnotu). mn TL, 2026/9 alım gücü.
"""
import csv

import cagkan_fd_fcf as m

KIRA = m.GIRDI.with_name("kira.csv")
HOLDING = "23"                  # Evo sektörü; adında "Holding" geçenler de dışarıda
ALAN = ("kira_cur", "kira_fy25", "kira_prev")

# Ödemesi "borç ödemeleri" içinde; tutar 2026/9 dipnotundan (cur, fy25, prev)
KIRA_ELLE = {"BYDNR": (-168.968, 0.0, -81.91)}

# Kira faizini kira satırında değil "Ödenen Faiz" içinde gösterenler: o da kiradır (cur, fy25, prev).
# Finansman gideri dipnotları (Evo); 2025 raporundaki tutarlar 9/2026 alım gücüne çevrildi (x1,2432).
KIRA_FAIZ = {
    "ARZUM": (-25.144, -18.071 * 1.2432, -20.838),
    "DAGI": (-128.651, -153.218 * 1.2432, -154.317),
    "DESA": (-93.091, -123.489 * 1.2432, -82.324),
    "KIMMR": (-144.803, 0.0, -127.901),
    # 2025 yıllık dipnotu bulunamadı: 4. çeyrek = 2025 3. çeyrek
    "CMBTN": (-102.703, -98.311 - 28.654, -98.311),
    "PGSUS": (-5637.054, -4827.659 - 1645.079, -4827.659),
    # Finansal borcun tamamı kira: ödenen faiz kira faizi sayıldı
    "SKYLP": (-27.703, -35.0, -20.735),
}
YILLIK_ICINDE = {"KIMMR"}       # 2025 yıllık işletme nakdi kirayı zaten içeriyor: yalnız 9 aylık fark düşülür
CFO_ICINDE = {"TMSN"}           # kira ödemesi işletme nakdinin içinde
DOCO_KIRA = 35.45               # mn EUR, son 12 ay (FCF_MASTER karnesi); kira borcu ayrılamadı


def eksi(x):
    return max(0.0, -m.z(x))


def tara():
    rows, sektor = m.oku()
    with open(KIRA, encoding="utf-8") as f:
        kiralar = {r["kod"]: r for r in csv.DictReader(f)}
    icinde, disarida = m.ayir(rows, sektor)
    holding = [k for k in icinde if rows[k]["sektor"] == HOLDING or "holding" in rows[k]["unvan"].lower()]
    out = []
    for k in (k for k in icinde if k not in holding):
        h = m.hesapla(k, rows[k])
        r = kiralar.get(k, {})
        borc = m.z(m.sayi(r.get("kira_borcu")))
        if k in KIRA_ELLE:
            c, f, p = KIRA_ELLE[k]
        elif k in m.KIRA_ELLE:
            c, f, p = h["kira"][:3]
        else:
            c, f, p = (m.sayi(r.get(a)) for a in ALAN)
        c, f, p = (eksi(x) + eksi(y) for x, y in zip((c, f, p), KIRA_FAIZ.get(k, (0, 0, 0))))
        kira = c - p if k in YILLIK_ICINDE else c + max(0.0, f - p)
        if k == "DOCO":
            kira = DOCO_KIRA * m.EUR_TL
        # Kira borcu var ama ödemesi nakit akışında ayrı görünmüyor (çoğu makine leasingi): borç FD'de kalır
        ayrilamadi = borc > 0 and max(kira, c) < 0.05 * borc and k not in CFO_ICINDE
        fd = h["fd"] - (0.0 if ayrilamadi else borc)
        fcf = h["cfo"] - h["yat"] - kira
        out.append(dict(k=k, unvan=rows[k]["unvan"], fd=fd, fcf=fcf, kira=kira, borc=borc, ayrilamadi=ayrilamadi,
                        ceyrek_yok=c > 0 and f <= p and k not in YILLIK_ICINDE, c=c, fcf_kirasiz=h["cfo"] - h["yat"],
                        eski_fd=h["fd"], oran=fd / fcf if fcf > 0 and fd > 0 else None))
    out.sort(key=lambda x: (x["oran"] is None, x["oran"] or 0, x["k"]))
    return out, holding, disarida


if __name__ == "__main__":
    out, holding, disarida = tara()
    oranli = [x for x in out if x["oran"] is not None]
    print("evren", len(out) + len(holding) + len(disarida), "hesaplanan", len(out), "dışarıda", len(holding) + len(disarida))
    print("FCF artı", sum(x["fcf"] > 0 for x in out), "| 10'un altı", sum(x["oran"] < m.ESIK for x in oranli),
          "| FD eksi", [x["k"] for x in out if x["fcf"] > 0 and x["fd"] <= 0])
    for i, x in enumerate(oranli, 1):
        print(i, x["k"], f"{x['oran']:.2f}", f"FD {x['fd']:.0f}", f"FCF {x['fcf']:.0f}", x["unvan"])
