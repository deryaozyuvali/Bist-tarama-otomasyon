"""FD/FCF sıralaması (2026/9 bilançoları, 24.12.2026 temettü düzeltmesiz kapanış).

Girdi : temel/ham/fdfcf/girdi.csv  (mn TL, DOCO mn EUR)
        FCF, statü: FCF_MASTER (GEM). PD: 24.12.2026 kapanışı x ödenmiş sermaye.
        Net borç, azınlık, iştirak, CFO faiz satırları: Evo 2026/9 (FCF_MASTER sayfa yöntemiyle).
Çıktı : results/temel/2026-12-24/FD_FCF_siralama.xlsx  (formüllü; yeniden hesap gerekir)

FD = PD + net borç (kira dahil) + azınlık payları - özkaynak yöntemiyle değerlenen iştirakler
     (holdinglerde ve CFO'sunda iştirak temettüsü olanlarda iştirak düşülmez)
FCF faiz öncesi = FCF + CFO'da ödenen finansal faiz - CFO'da alınan finansal faiz
                  (+ kira ödeme satırının içindeki faiz)
"""
import csv
import math
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

KOK = Path(__file__).resolve().parents[1]
GIRDI = KOK / "temel/ham/fdfcf/girdi.csv"
CIKTI = KOK / "results/temel/2026-12-24/FD_FCF_siralama.xlsx"

# Kira ödeme satırı faizi de içeriyor: (9A kira faizi, 9A kira ödemesi, kaynak), mn TL.
# Faiz payı x TTM kira ödemesi FCF'e geri eklenir (yalnız anapara düşülmüş olur).
KIRA = {
    "SOKM": (4066.5, 7196.9, "2026/9 raporu, finansman giderleri dipnotu"),
    "VAKKO": (294.4, 1016.6, "2026/9 raporu, kira yükümlülüğü hareket tablosu"),
    "GZNMI": (50.3, 145.2, "2026/9 raporu s.18, kira yükümlülüğü hareket tablosu"),
    "EBEBK": (318.85, 514.0, "2026/9 raporu, finansman giderleri dipnotu"),
    "MAVI": (622.3, 1965.0, "31.10.2026 raporu (özel hesap dönemi), 9 aylık"),
    "KOTON": (467.35, 2415.0, "2026/9 raporu s.47"),
    "BIZIM": (388.6, 793.2, "2026/9 raporu s.32, finansman giderleri"),
    "MGROS": (5197.6, 9641.6, "2026/9 raporu s.32, finansman giderleri"),
    "AEFES": (794.6, 1649.9, "2026/9 raporu s.26, kira yükümlülüğü hareket tablosu"),
    "MOPAS": (304.1, 628.2, "2026/9 raporu s.40"),
}

# CFO'daki faiz satırı aynı yönde CFO dışında da var: ticari sayıldı, dipnotla doğrulanmadı.
# Değer: satır finansal sayılırsa FCF faiz öncesine gelecek fark (mn TL, Evo TTM).
FAIZ_ALT = {
    "AKSA": 121.8 - 401.9,
    "ENERY": 15.7,
    "KRONT": 3.3,
    "ENJSA": -260.5,
    "OYAKC": -234.0,
    "SISE": -3173.3,
}

FINANS_NOTU = {
    "FROTO": "Koç Finansman'ı konsolide ediyor (01.07.2026'dan)",
    "TTKOM": "TT Finansman'ı konsolide ediyor",
}

EK_NOT = {
    "KIMMR": "FCF_MASTER kira 66,7 (türetilmiş), raporda 9A anapara 393,5: düzeltilse FD/FCF en az 8,1",
    "BYDNR": "kira borç ödemesinin içinde, FCF'te düşülmemiş (9A 169,0): düşülse FCF eksi",
    "BORLS": "kira faizi dipnotta ayrılmıyor",
    "DOCO": "mn EUR, FCF GEM karnesinden",
    "RGYAS": "FCF GEM karnesinden",
}

ESIK = 1.25  # FD/FCF ile P/FCF'den biri diğerinin bu katıysa kaynağı yazılır (bizim seçimimiz)


def sayi(x):
    return None if x in ("", None) else float(x)


def oku():
    with open(GIRDI, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for c in ("PD", "NetBorc", "Azinlik", "Istirak", "FCF", "FCF2", "FaizDuz", "KiraTTM"):
            r[c] = sayi(r.get(c))
        r["Finans"] = r["Finans"] == "1"
    return rows


def tr(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def hazirla(r):
    """Sınıf, 2. değer türü, sayısal FD/FCF ve not."""
    k = r["Kod"]
    r["ki"] = 0.0
    r["tur"] = None
    if k in KIRA:
        faiz, odeme, _ = KIRA[k]
        r["pay"] = faiz / odeme
        r["ki"] = r["pay"] * r["KiraTTM"]
        r["tur"] = "kira"
    if k in FAIZ_ALT:
        assert r["tur"] is None and r["FCF2"] is None, k
        r["tur"] = "faiz"
    if r["FCF2"] is not None:
        assert r["tur"] is None, k
        r["tur"] = "master"

    if r["FCF"] is None:
        r["sinif"] = "yorumlanmaz" if r["Finans"] else "hesaplanmaz"
    else:
        r["FD"] = r["PD"] + r["NetBorc"] + r["Azinlik"] - r["Istirak"]
        r["FCFx"] = r["FCF"] + r["FaizDuz"] + r["ki"]
        if r["Finans"]:
            r["sinif"] = "yorumlanmaz"
        else:
            r["sinif"] = "sıralı" if r["FCFx"] > 0 else "anlamsız"
    r["oran"] = r["FD"] / r["FCFx"] if r["sinif"] == "sıralı" else None
    r["not"] = not_yaz(r)


def ayrisma(r):
    """FD/FCF ile P/FCF belirgin farklıysa başlıca kaynaklar."""
    if r["sinif"] != "sıralı" or r["FD"] <= 0 or r["FCF"] <= 0:
        return ""
    fark = r["oran"] / (r["PD"] / r["FCF"])
    if 1 / ESIK < fark < ESIK:
        return ""
    nb = r["NetBorc"] / r["PD"]
    etki = {
        ("borç" if nb > 0 else "net nakit"): abs(nb),
        "azınlık": abs(r["Azinlik"] / r["PD"]),
        "iştirak": abs(r["Istirak"] / r["PD"]),
        ("kira faizi" if r["tur"] == "kira" else "faiz"): abs(r["FCFx"] / r["FCF"] - 1),
    }
    sirali = sorted(etki.items(), key=lambda kv: -kv[1])
    buyuk = [ad for ad, v in sirali if v >= 0.15] or [sirali[0][0]]
    return "fark: " + ", ".join(buyuk)


def not_yaz(r):
    k = r["Kod"]
    if r["sinif"] == "yorumlanmaz":
        return FINANS_NOTU.get(k, "finans kuruluşu konsolide ediyor")
    if r["sinif"] == "hesaplanmaz":
        return r["NullNedeni"]
    parca = []
    if r["FD"] < 0:
        net_nakit = r["PD"] + r["NetBorc"] + r["Azinlik"] < 0
        parca.append("FD negatif (%s)" % ("net nakit PD'den büyük" if net_nakit else "iştirak düşümünden"))
    if r["tur"] == "kira":
        parca.append(f"KOŞULLU: kira faizi ayrıldı (%{r['pay'] * 100:.0f}); 2. değer tüm kira satırı")
    elif r["tur"] == "faiz":
        if r["sinif"] == "sıralı":
            parca.append("2. değer: CFO faizi finansal sayılırsa (doğrulanmadı)")
    elif r["Statu"] == "KOŞULLU":
        t = "KOŞULLU"
        if r["KosulluNedeni"]:
            t += ": " + r["KosulluNedeni"]
        if r["tur"] == "master":
            t += "; 2. değer FCF_MASTER'ın"
        parca.append(t)
    fark = ayrisma(r)
    if fark:
        parca.append(fark)
    if r["sinif"] == "anlamsız" and r["FCF"] > 0:
        parca.append("alınan faiz çıkınca FCF eksi")
    if r["sinif"] == "sıralı" and r["FCF"] <= 0:
        parca.append("FCF yalnız faiz eklenince artı")
    if r["sinif"] == "sıralı" and r["oran"] > 100:
        parca.append("faiz öncesi FCF sıfıra yakın, oran anlamlı değil")
    if k in EK_NOT:
        parca.append(EK_NOT[k])
    return "; ".join(parca)


def virgul(hucre, carpan="", ek=""):
    """Sayıysa virgüllü metne çeviren formül parçası (yerel ayardan bağımsız)."""
    return (f'IF(ISNUMBER({hucre}),SUBSTITUTE(FIXED({hucre}{carpan},{1 if carpan else 2},TRUE),".",",")'
            + (f'&"{ek}"' if ek else "") + f",{hucre})")


def iki_deger(a, b, carpan="", ek=""):
    """'x / y' formülü; ikisi de aynı metinse (anlamsız) bir kez yazar."""
    return (f"=IF(AND(ISTEXT({a}),EXACT({a},{b})),{a}," + virgul(a, carpan, ek) + '&" / "&'
            + virgul(b, carpan, ek) + ")")


def yaz(rows):
    sira_sinif = {"sıralı": 0, "anlamsız": 1, "hesaplanmaz": 2, "yorumlanmaz": 3}
    rows.sort(key=lambda r: (sira_sinif[r["sinif"]], r["oran"] if r["oran"] is not None else math.inf, r["Kod"]))

    wb = openpyxl.Workbook()
    ana, hesap, kira, yontem = wb.active, wb.create_sheet("Hesap"), wb.create_sheet("Kira"), wb.create_sheet("Yöntem")
    ana.title = "Sıralama"

    normal = Font(name="Arial", size=10)
    kalin = Font(name="Arial", size=10, bold=True)
    baslik = Font(name="Arial", size=12, bold=True)
    girdi = Font(name="Arial", size=10, color="0000FF")
    dolgu = PatternFill("solid", fgColor="DDEBF7")
    sag = Alignment(horizontal="right")

    def baslik_satiri(ws, satir, adlar, genislik):
        for i, (ad, g) in enumerate(zip(adlar, genislik), 1):
            c = ws.cell(satir, i, ad)
            c.font, c.fill = kalin, dolgu
            c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.column_dimensions[c.column_letter].width = g

    def koy(ws, satir, sutun, deger, font=normal, bicim=None, hizala=None):
        c = ws.cell(satir, sutun, deger)
        c.font = font
        if bicim:
            c.number_format = bicim
        if hizala:
            c.alignment = hizala
        return c

    # --- Kira sayfası
    baslik_satiri(kira, 1, ["Kod", "9A kira faizi", "9A kira ödemesi", "Faiz payı", "TTM kira ödemesi",
                            "TTM kira faizi", "Kaynak"], [8, 14, 16, 11, 16, 15, 56])
    kira_satir = {}
    ttm = {r["Kod"]: r["KiraTTM"] for r in rows}
    for i, (k, (faiz, odeme, kaynak)) in enumerate(KIRA.items(), 2):
        kira_satir[k] = i
        koy(kira, i, 1, k)
        koy(kira, i, 2, faiz, girdi, "#,##0.0")
        koy(kira, i, 3, odeme, girdi, "#,##0.0")
        koy(kira, i, 4, f"=B{i}/C{i}", bicim="0.0%")
        koy(kira, i, 5, ttm[k], girdi, "#,##0.0")
        koy(kira, i, 6, f"=D{i}*E{i}", bicim="#,##0.0")
        koy(kira, i, 7, kaynak)
    kira.freeze_panes = "B2"

    # --- Hesap sayfası
    adlar = ["Kod", "Birim", "Piyasa değeri", "Net borç", "Azınlık", "İştirak (düşülen)", "FD", "FCF",
             "FCF 2. değer", "CFO faiz düzeltmesi", "Kira faizi", "Faiz alt. farkı", "FCF faiz öncesi",
             "FCF faiz öncesi (2.)", "FD/FCF", "FD/FCF (2.)", "P/FCF", "P/FCF (2.)", "FCF verimi",
             "FCF verimi (2.)", "FCF statüsü", "Sınıf"]
    baslik_satiri(hesap, 1, adlar, [8, 8, 13, 12, 11, 12, 13, 12, 11, 12, 11, 11, 13, 13, 11, 11, 11, 11, 10, 10, 13, 12])
    para = "#,##0.0;-#,##0.0;0.0"
    for i, r in enumerate(rows, 2):
        r["h"] = i
        k, tur = r["Kod"], r["tur"]
        koy(hesap, i, 1, k)
        koy(hesap, i, 2, r["Birim"])
        for sutun, alan in ((3, "PD"), (4, "NetBorc"), (5, "Azinlik"), (6, "Istirak"), (8, "FCF"), (9, "FCF2")):
            if r[alan] is not None:
                koy(hesap, i, sutun, r[alan], girdi, para)
        koy(hesap, i, 21, r["Statu"] or "")
        koy(hesap, i, 22, r["sinif"])
        if r["FCF"] is None:
            koy(hesap, i, 15, r["sinif"], hizala=sag)
            koy(hesap, i, 17, "hesaplanmaz", hizala=sag)
            continue
        koy(hesap, i, 7, f"=C{i}+D{i}+E{i}-F{i}", bicim=para)
        koy(hesap, i, 10, r["FaizDuz"], girdi, para)
        koy(hesap, i, 11, f"=Kira!F{kira_satir[k]}" if tur == "kira" else 0, normal if tur == "kira" else girdi, para)
        if tur == "faiz":
            koy(hesap, i, 12, round(FAIZ_ALT[k], 1), girdi, para)
        koy(hesap, i, 13, f"=H{i}+J{i}+K{i}", bicim=para)
        ikinci = {"kira": f"=H{i}+J{i}", "faiz": f"=M{i}+L{i}", "master": f"=I{i}+J{i}"}.get(tur)
        if ikinci:
            koy(hesap, i, 14, ikinci, bicim=para)
        if r["sinif"] == "yorumlanmaz":
            koy(hesap, i, 15, "yorumlanmaz", hizala=sag)
        else:
            koy(hesap, i, 15, f'=IF(M{i}>0,G{i}/M{i},"anlamsız")', bicim="0.00", hizala=sag)
            if ikinci:
                koy(hesap, i, 16, f'=IF(N{i}>0,G{i}/N{i},"anlamsız")', bicim="0.00", hizala=sag)
        koy(hesap, i, 17, f'=IF(H{i}>0,C{i}/H{i},"anlamsız")', bicim="0.00", hizala=sag)
        koy(hesap, i, 19, f"=H{i}/C{i}", bicim="0.0%")
        if tur == "master":
            koy(hesap, i, 18, f'=IF(I{i}>0,C{i}/I{i},"anlamsız")', bicim="0.00", hizala=sag)
            koy(hesap, i, 20, f"=I{i}/C{i}", bicim="0.0%")
    hesap.freeze_panes = "B2"
    hesap.auto_filter.ref = f"A1:V{len(rows) + 1}"

    # --- Sıralama sayfası
    koy(ana, 1, 1, "BIST FD/FCF sıralaması, 2026/9 (fiyat: 24.12.2026 kapanışı, temettü düzeltmesiz)", baslik)
    baslik_satiri(ana, 3, ["Sıra", "Kod", "Şirket", "FD/FCF", "P/FCF", "FCF verimi", "Not"],
                  [6, 8, 50, 16, 16, 16, 100])
    no = 0
    for i, r in enumerate(rows, 4):
        h, tur = r["h"], r["tur"]
        if r["sinif"] == "sıralı":
            no += 1
            koy(ana, i, 1, no)
        koy(ana, i, 2, r["Kod"])
        koy(ana, i, 3, r["Sirket"])
        if tur and r["sinif"] in ("sıralı", "anlamsız"):
            fd = iki_deger(f"Hesap!O{h}", f"Hesap!P{h}")
        else:
            fd = f"=Hesap!O{h}"
        koy(ana, i, 4, fd, bicim="0.00", hizala=sag)
        if tur == "master":
            pf = iki_deger(f"Hesap!Q{h}", f"Hesap!R{h}")
            verim = iki_deger(f"Hesap!S{h}", f"Hesap!T{h}", "*100", "%")
        else:
            pf = f"=Hesap!Q{h}"
            verim = f"=Hesap!S{h}" if r["FCF"] is not None else "hesaplanmaz"
        koy(ana, i, 5, pf, bicim="0.00", hizala=sag)
        koy(ana, i, 6, verim, bicim="0.0%", hizala=sag)
        koy(ana, i, 7, r["not"])
    son = len(rows) + 3
    ana.freeze_panes = "D4"
    ana.auto_filter.ref = f"A3:G{son}"

    # --- Yöntem sayfası
    yontem.column_dimensions["A"].width = 34
    yontem.column_dimensions["B"].width = 120
    n = len(rows) + 1
    sayimlar = [
        ("Toplam şirket", f"=COUNTA(Hesap!A2:A{n})"),
        ("Sıralanan", f'=COUNTIF(Hesap!V2:V{n},"sıralı")'),
        ("  bunlardan FD negatif", f'=COUNTIFS(Hesap!V2:V{n},"sıralı",Hesap!G2:G{n},"<0")'),
        ("Anlamsız (faiz öncesi FCF ≤ 0)", f'=COUNTIF(Hesap!V2:V{n},"anlamsız")'),
        ("Hesaplanmaz (FCF yok)", f'=COUNTIF(Hesap!V2:V{n},"hesaplanmaz")'),
        ("Yorumlanmaz (finans kuruluşu)", f'=COUNTIF(Hesap!V2:V{n},"yorumlanmaz")'),
    ]
    koy(yontem, 1, 1, "Sayım", kalin)
    for i, (ad, f) in enumerate(sayimlar, 2):
        koy(yontem, i, 1, ad)
        koy(yontem, i, 2, f, bicim="0", hizala=Alignment(horizontal="left"))
    metin = [
        ("Fiyat", "24.12.2026 temettü düzeltmesiz kapanış, bütün şirketlerde aynı tarih. KRDMD: A, B, D sınıfları kendi fiyatıyla. DOCO mn EUR (EURTRY 55,3223)."),
        ("FD", "Piyasa değeri + net borç (kira yükümlülüğü dahil) + azınlık payları (defter) - özkaynak yöntemiyle değerlenen iştirakler (defter). Net borç, azınlık, iştirak son bilançodan."),
        ("İştirak düşülmeyenler", "Holdingler (FCF_HLD iştirak temettüsünü içerir) ve CFO'sunda iştirak temettüsü olan KCHOL."),
        ("FCF", "FCF_MASTER, TTM (STD; holdingde HLD). Değer, statü ve P/FCF yöntemi değiştirilmedi."),
        ("FCF faiz öncesi", "FCF + CFO'da ödenen finansal faiz - CFO'da alınan finansal faiz. Faiz CFO dışındaysa düzeltme yok. Ticari vade farkı düzeltilmez."),
        ("Ticari faiz testi", "Aynı yöndeki faiz CFO dışında da varsa CFO satırı ticari sayıldı. MGROS, FROTO, BRISA raporla doğrulandı (AGHOL'ün satırları MGROS'unki). AKSA, ENERY, KRONT, ENJSA, OYAKC, SISE doğrulanmadı: iki değer."),
        ("Kira", "Kira ödeme satırı faizi de içeriyorsa yalnız anapara düşülür (ilk değer), 2. değer tüm satır. Dipnot yalnız üst sıraları etkileyebilecek şirketlerde okundu (Kira sayfası; TKNSA zaten iki değerli). DESA, DAGI, CMBTN, ARZUM faizi ayrı satırda gösteriyor. Diğer şirketlerde FCF_MASTER'ın kirası olduğu gibi."),
        ("Kira: taranmayan", "Kira ödemesi ayrı satırda olmayıp borç ödemesine gömülü olan şirketler topluca taranmadı (BYDNR'da öyle)."),
        ("İki değer (x / y)", "Sıralama ilk değere göre."),
        ("Anlamsız / hesaplanmaz", "Faiz öncesi FCF ≤ 0 ise anlamsız; FCF yoksa hesaplanmaz."),
        ("Yorumlanmaz", "Finansal kuruluş konsolide eden şirket (Known Limitation 1). Ölçüt: tablolarında finans sektörü faaliyet satırı olması. P/FCF bu şirketlerde de yazıldı ama aynı sınırlama geçerlidir."),
        ("Sıfıra yakın payda", "FD/FCF 100'ü aşıyorsa 'faiz öncesi FCF sıfıra yakın, oran anlamlı değil' notu. Eşik bizim seçimimiz."),
        ("FD negatif", "Negatif FD/FCF değerleri sıralamanın başında görünür; kendi aralarındaki sıra ucuzluk ölçüsü değildir."),
        ("'fark:' notu", "FD/FCF ile P/FCF'den biri diğerinin en az 1,25 katıysa başlıca kaynağı yazıldı: borç, net nakit, azınlık, iştirak, faiz. Eşik bizim seçimimiz."),
        ("Kapsam", "FCF_MASTER'da 2026/9 satırı olan şirketler (DOCO ve RGYAS karneden) ve satırı olmayan standart şirketler. Kapsam dışı 114 kayıt (FCF_MASTER TIER 0 / 0,5): GYO, GSYO, yatırım ortaklığı, banka, sigorta, aracı kurum, portföy, faktoring, leasing, finansman, varlık yönetimi ve 4 yatırım holdingi (GLRYH, HEDEF, INVEO, RALYH)."),
    ]
    bas = len(sayimlar) + 3
    koy(yontem, bas, 1, "Yöntem", kalin)
    for i, (ad, acik) in enumerate(metin, bas + 1):
        koy(yontem, i, 1, ad, hizala=Alignment(vertical="top"))
        koy(yontem, i, 2, acik, hizala=Alignment(wrap_text=True, vertical="top"))

    for ws in (ana, hesap, kira, yontem):
        ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToHeight = 0

    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    wb.save(CIKTI)


def main():
    rows = oku()
    for r in rows:
        hazirla(r)
    yaz(rows)
    say = {}
    for r in rows:
        say[r["sinif"]] = say.get(r["sinif"], 0) + 1
    print(len(rows), say, "->", CIKTI)


if __name__ == "__main__":
    main()
