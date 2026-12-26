"""Çağkan yöntemiyle evren taraması (24.12.2026 kapanışı). Dosya üretmez, listeyi ekrana yazar.

Tanım (Çağkan'ın MPARK hesabı): kira borç değil işletme gideri; çarpanın iki tarafından da çıkar.
    FD    = piyasa değeri + net borç - kira yükümlülüğü (azınlık payı eklenmez)
    FAVÖK = FAVÖK - kira ödemesi
    FCF   = işletme nakit akışı - yatırım harcaması - kira ödemesi
    Akımlar son 12 ay. Kira faizi ödeme satırının dışındaysa (Ödenen Faiz) o da kiradır.
2025 yıllık raporda kira ödemesi yoksa ya da ilk 9 aydan küçükse son çeyrek, iki 9 aylık ödemenin küçük olanının üçte biri sayılır.
Kira ödemesi ya da kira borcu açıklanmamış şirkette iki taraftan da düşülmez (tek taraflı düzeltme oranı bozar).
Ortaktan ya da grup şirketinden alınan faizli kredi finansal borçtur: net borca eklenir, işletme nakdine yazılmışsa çıkarılır.
Bankalar, sigorta, aracı kurum, diğer finans ve holdingler dışarıda.

Girdi (mn TL, 2026/9 alım gücü): temel/ham/cagkan/girdi.csv ve favok.csv (Evo; 12 ay = 9A26 + 2025 - 9A25);
kira.csv (ödeme Evo; borç KAP bilançosu; ikisinde de ayrı satır yoksa KAP'taki rapor PDF'inin dipnotları).
kira.csv'de borcun 0 yazması: bilanço gününde kira borcu kalmadığı dipnottan görüldü.
duzeltme.csv: üç dosyadaki rakamı şirketin raporuyla tutmayan ya da dönemden döneme farklı yere yazılanlar (m.duzelt() uygular; nedenler
cagkan_excel.NEDEN). Örnek: şirket 2025/9'u 2026/9 raporunda değiştirmiş, 2025 yıllık raporu ise ilk yayımlanan hâle göre; 2025 son çeyreği
doğru çıksın diye 2025/9 ilk rapordan alınır. Yatırım = duran varlık ve gayrimenkul alımı; verilen avanslar hiçbir şirkette eklenmez.
ortak_kredisi.csv: "İlişkili Taraflara Diğer Borçlar"da duran, dipnotunda faiz işlediği yazan krediler (FD'nin %5'inden büyükler;
gruptan daha büyük alacağı olan ADESE, BESLR, IHEVA hariç). nakit_12ay: kredinin işletme nakdine yazılmış son 12 aylık hareketi.
"""
import csv

import cagkan_fd_fcf as m

KIRA = m.GIRDI.with_name("kira.csv")
FAVOK = m.GIRDI.with_name("favok.csv")
ORTAK = m.GIRDI.with_name("ortak_kredisi.csv")
HOLDING = "23"                  # Evo sektörü; adında "Holding" geçenler de dışarıda
ALAN = ("kira_cur", "kira_fy25", "kira_prev")

# Elle girilen ödemeler (cur, fy25, prev)
KIRA_ELLE = {
    # "Borç ödemeleri" içinde; tutar 2026/9 dipnotundan
    "BYDNR": (-168.968, 0.0, -81.91),
    # 2025 yıllık tablodaki 195'lik satır kira borcuyla (97 -> 105) uyuşmuyor: 4. çeyrek = 2026 9 ayının üçte biri
    "ARTMS": (-7.937, -7.937 / 3, 0.0),
    # 2025 9 aylık ödeme ayrı açıklanmamış: yıllık ödemenin dörtte üçü sayıldı
    "EKGYO": (-112.995, -219.198, -219.198 * 0.75),
    "MEDTR": (-5.633, -9.29, -9.29 * 0.75),
}

# Kira faizini kira satırında değil "Ödenen Faiz" içinde gösterenler: o da kiradır (cur, fy25, prev).
# Finansman gideri dipnotları (Evo); 2025 raporundaki tutarlar 9/2026 alım gücüne çevrildi (x1,2432).
KIRA_FAIZ = {
    "ARZUM": (-25.144, -18.071 * 1.2432, -20.838),
    "DAGI": (-128.651, -153.218 * 1.2432, -154.317),
    "DESA": (-93.091, -123.489 * 1.2432, -82.324),
    "KIMMR": (-144.803, 0.0, 0.0),   # 2025/9'un ilk hâlinde faiz işletme nakdinin içinde
    "CMBTN": (-102.703, -100.4 * 1.2432, -98.311),
    "PGSUS": (-5637.054, -6623.31, -4827.659),   # euro bazlı: enflasyon düzeltmesi yok
    # Finansal borcun tamamı kira: ödenen faiz kira faizi sayıldı; 2025 yıllığı halka arz izahnamesinin ekinden (x1,1297)
    "CITAS": (-74.201, -52.721 * 1.1297, -41.624),
}
YILLIK_ICINDE = {"KIMMR", "RODRG", "TNZTP"}  # 2025 işletme nakdi (yıllık ve 9 ay) kirayı zaten içeriyor: FCF'ten yalnız 2026 ödemesi düşülür
CFO_ICINDE = {"TMSN", "CITAS"}  # kira ödemesi işletme nakdinin içinde: FCF'ten ayrıca düşülmez

NET_BORC_DISI = {"BTCIM", "EGSER"}  # kira borcu "diğer finansal yükümlülükler"de, Evo net borcu bunu saymaz: FD'den ayrıca düşülmez

# Net borç KAP bilançosundan: Evo yalnız bu şirkette uzun vadeli finansal yatırımları (69.260) da düşüyor
NET_BORC_ELLE = {"TCELL": 109945.73}

# Bilançoda kullanım hakkı varlığı var, kira borcunun tutarı dipnotta açıklanmamış
BORCU_ACIKLANMAMIS = {"ASELS", "ENKAI", "GOKNR", "RUZYE", "SERNT"}

# FAVÖK'ten düşülecek kira FCF'tekinden farklı olanlar (son 12 ay, mn TL)
FAVOK_KIRA = {
    # 9 ay (393,53 + faiz 144,80) + 2025 4. çeyrek = 3. çeyrek (96,16 + faiz 127,90 / 3); yıllık dipnot bulunamadı
    "KIMMR": 393.53 + 144.803 + 96.159 + 127.901 / 3,
    # 9 ay (154,63 + faiz 74,20) + 2025 4. çeyrek: yıllık ödemenin dörtte biri (9 aylık tutar yazılmamış) + faiz
    "CITAS": 154.631 + 74.201 + 150.258 * 1.1297 / 4 + 52.721 * 1.1297 - 41.624,
    # 2025 4. çeyrek = 2026/9 raporundaki 2025/9 ödemesinin üçte biri; 2025 raporlarında ayrı yazılmamış
    "RODRG": 3.22 + 2.693 / 3,
    "TNZTP": 419.878 + 208.833 / 3,
    # "Kira Ödemeleri" satırı işletme nakdinin içinde: 9A26 + 2025 - 9A25
    "TMSN": 9.591 + 10.788 - 7.319,
}
DOCO_FAVOK = 310.83             # mn EUR, 2026/6 son 12 ay (Evo)
# mn EUR; ödeme anapara + faiz (cur, fy25, prev). 2026/27 ilk yarı raporu s. 30-31, 35 (KAP 1697487) ve
# 2025/26 ilk yarı raporu s. 30 (KAP 1515913); TL tutarlar raporların kendi kuruyla (55,511 ve 48,643) çevrildi.
DOCO_KIRA_BORCU, DOCO_KIRA = 229.34, (-24.845, -49.188, -23.928)


def eksi(x):
    return max(0.0, -m.z(x))


def csv_satir(yol):
    with open(yol, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def csv_oku(yol):
    return {r["kod"]: r for r in csv_satir(yol)}


def tara():
    rows, sektor = m.oku()
    kiralar, favok, ortak = m.duzelt(csv_oku(KIRA), "kira"), m.duzelt(csv_oku(FAVOK), "favok"), csv_oku(ORTAK)
    icinde, disarida = m.ayir(rows, sektor)
    holding = [k for k in icinde if rows[k]["sektor"] == HOLDING or "holding" in rows[k]["unvan"].lower()]
    out = []
    for k in (k for k in icinde if k not in holding):
        h = m.hesapla(k, rows[k])
        r = kiralar.get(k, {})
        borc = m.z(m.sayi(r.get("kira_borcu")))
        if k == "DOCO":
            borc = DOCO_KIRA_BORCU * m.EUR_TL
            c, f, p = (x * m.EUR_TL for x in DOCO_KIRA)
        elif k in KIRA_ELLE:
            c, f, p = KIRA_ELLE[k]
        elif k in m.KIRA_ELLE:
            c, f, p = h["kira"][:3]
        else:
            c, f, p = (m.sayi(r.get(a)) for a in ALAN)
        satir_var = any(m.z(x) for x in (c, f, p))   # TOASO: satır var ama ters işaretli
        c, f, p = (eksi(x) + eksi(y) for x, y in zip((c, f, p), KIRA_FAIZ.get(k, (0, 0, 0))))
        yillik = borc > 0 and not c and f > 0   # 2026 ödemesi ayrı açıklanmamış: 2025 yıllık ödeme alınır
        if yillik:
            c, f, p = (f if f >= p else 0.0), 0.0, 0.0
        # 2025 yıllık ödeme yok ya da ilk 9 aydan küçük: son çeyrek, iki dönemin küçük olanının aylık ortalamasından
        tahmin = c > 0 and p > 0 and f <= p and k not in YILLIK_ICINDE
        ay = int(rows[k]["son_donem"][4:])
        kira = c - p if k in YILLIK_ICINDE else c + (min(c, p) * (12 - ay) / ay if tahmin else max(0.0, f - p))
        # Ödeme açıklanmamış (çoğu "borç ödemeleri"nin içinde) ya da borcun yanında önemsiz: iki taraf da ham kalır
        if borc:
            neden = "" if k in CFO_ICINDE or max(kira, c) >= 0.05 * borc else "ödeme yok"
        else:
            bilinmiyor = (kira or satir_var) and r.get("kira_borcu") in (None, "")
            neden = "borç yok" if bilinmiyor or k in BORCU_ACIKLANMAMIS else ""
        ikisi_de = not neden and (borc > 0 or kira > 0)
        kira_f = FAVOK_KIRA.get(k, kira) if ikisi_de else 0.0
        if not ikisi_de:
            kira = borc = 0.0
        if k in NET_BORC_DISI:
            borc = 0.0
        fv = DOCO_FAVOK * m.EUR_TL if k == "DOCO" else float(favok[k]["favok_ttm"])
        evo_net = m.DOCO["net_borc"] * m.EUR_TL if k == "DOCO" else m.sayi(rows[k]["net_borc"])
        kredi, kredi_nakit = (m.z(m.sayi(ortak.get(k, {}).get(a))) for a in ("borc", "nakit_12ay"))
        net_borc = NET_BORC_ELLE.get(k, evo_net) + kredi
        cfo = h["cfo"] - kredi_nakit
        fd = h["pd"] + net_borc - borc
        fcf, fvk = cfo - h["yat"] - kira, fv - kira_f
        out.append(dict(k=k, unvan=rows[k]["unvan"], pd=h["pd"], net_borc=net_borc, borc=borc, fd=fd,
                        favok=fv, kira_favok=kira_f, favok_net=fvk, cfo=cfo, yat=h["yat"], kira=kira, fcf=fcf,
                        kredi=kredi, kredi_nakit=kredi_nakit,
                        neden=neden, azinlik=h["fd"] - h["pd"] - evo_net,
                        ceyrek_yok=ikisi_de and c > 0 and f <= p and not tahmin and k not in YILLIK_ICINDE and not yillik,
                        kira_tahmin=ay if tahmin and ikisi_de else 0,   # son çeyreği tahmin edilen: kaç aylık ödemeden
                        yillik=yillik and ikisi_de, kira_uc=(c, f, p),
                        fd_favok=fd / fvk if fvk > 0 and fd > 0 else None, fd_fcf=fd / fcf if fcf > 0 and fd > 0 else None))
    out.sort(key=lambda x: (x["fd_fcf"] is None, x["fd_fcf"] or 0, x["k"]))
    return out, holding, disarida


if __name__ == "__main__":
    out, holding, disarida = tara()
    a = [x for x in out if x["fd_fcf"] is not None]
    print("evren", len(out) + len(holding) + len(disarida), "hesaplanan", len(out), "dışarıda", len(holding) + len(disarida))
    print("FD/FCF çıkan", len(a), "| 10'un altı", sum(x["fd_fcf"] < m.ESIK for x in a),
          "| FD/FAVÖK çıkan", sum(x["fd_favok"] is not None for x in out),
          "| FD eksi", [x["k"] for x in out if x["fd"] <= 0])
    print("sıra kod FD/FCF FD/FAVÖK | FD FCF FAVÖK-kira | şirket")
    for i, x in enumerate(a, 1):
        ff = "eksi" if x["fd_favok"] is None else f"{x['fd_favok']:.2f}"
        print(i, x["k"], f"{x['fd_fcf']:.2f}", ff, "|", f"{x['fd']:.0f} {x['fcf']:.0f} {x['favok_net']:.0f}", "|", x["unvan"])
