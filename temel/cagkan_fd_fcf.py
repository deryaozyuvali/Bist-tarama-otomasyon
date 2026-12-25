"""ESKİ YÖNTEM (kira düzeltmesi yok). Güncel tarama: cagkan_tarama.py, Excel'i: cagkan_excel.py. Ortak girdi okuma burada.

Çağkan yöntemiyle FD/FCF, bütün evren (24.12.2026 kapanışı).

Girdi : temel/ham/cagkan/girdi.csv  (mn TL, 2026/9 alım gücü; Evo/Fintables sorguları)
        temel/ham/cagkan/sektor.csv (Evo sektör adları)
Çıktı : results/temel/2026-12-24/Cagkan_FD_FCF.xlsx  (formüllü; yeniden hesap gerekir)

Yöntem (video 2 transkripti ve kullanıcının aktardığı yorum notları):
    FD / FCF küçükten büyüğe; 10'un altı ilgi bölgesi.
    FCF = işletme nakit akışı - yatırım harcaması; perakendecide ayrıca kira ödemesi.
    Ödenen faiz geri eklenmez.
Çağkan'ın söylemediği, bizim seçtiklerimiz: Yöntem sayfasında "Bizim seçimimiz".
"""
import csv
from pathlib import Path

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.properties import PageSetupProperties

KOK = Path(__file__).resolve().parents[1]
GIRDI = KOK / "temel/ham/cagkan/girdi.csv"
DUZELTME = KOK / "temel/ham/cagkan/duzeltme.csv"  # Evo rakamı yerine rapordan alınanlar: kod, alan, evo, deger, kaynak
DUZELTME_ALAN = {"girdi": ("cfo_", "yat_", "net_borc"), "kira": ("kira_",), "favok": ("favok_",)}  # hangi dosyanın sütunu
SEKTOR = KOK / "temel/ham/cagkan/sektor.csv"
CIKTI = KOK / "results/temel/2026-12-24/Cagkan_FD_FCF.xlsx"

EUR_TL = 55.3223  # 24.12.2026 (yalnız DOCO)
ESIK = 10         # Çağkan: "10'un altında olanlar"

SEKTOR_DISI = {"3", "4", "24", "25", "26", "33", "35", "36", "39", "49"}  # banka, sigorta, aracı kurum, diğer finans
FINANS_HOLDING = ["KCHOL", "SAHOL", "DOHOL", "GLYHO", "GSDHO", "KLRHO", "UNLU", "GLRYH"]
AYNI_SIRKET = {"KRDMA": "KRDMD", "KRDMB": "KRDMD"}
PERAKENDE_SEKTOR = {"45", "48", "20"}
PERAKENDE_EK = {"MAVI", "VAKKO", "DESA", "SUWEN", "TKNSA"}

# Kardemir: grup bazında pay adedi (2026/9 raporu) ve 24.12 kapanışları
KRDM_PD = "=(240303646*26.36+119470352*38.46+780226002*33.46)/1000000"

# Kira ödemesi veri tabanında ayrı satır değil: (cur, fy25, prev, fy24, fy23); formül ya da sayı, mn TL.
KIRA_ELLE = {
    # KAP nakit akışı "Faaliyet kiralama geri ödemeleri" (finansman). Eski raporlar 9/2026 alım gücüne çevrildi.
    "TKNSA": (-1291.493, "=-1048.042*1.2432", -600.701, "=-959.086*1.2432",
              "=-657.894*959.086/732.731*1.2432"),
    # Yıllık tablolarda ayrı kira satırı yok: "Borç Ödemelerine İlişkin Nakit Çıkışları" kira sayıldı.
    "SSAAT": (None, -431.4, None, -407.9, -264.7),
}

# DOCO: veri tabanındaki yatırım satırları hatalı. FCF_MASTER karnesi / yatırımcı sunumu, mn EUR.
DOCO = dict(net_borc=-51.81, azinlik=111.87, cfo_ttm=252.27, yat_ttm=56.28, cfo_fy=244.08, yat_fy=51.94)

# Yatırım alım satırı pozitif gelmiş (veri hatası): o yılın FCF'i boş bırakıldı.
HATALI_YIL = {"PGSUS": ["2024", "2023"], "AKHAN": ["2025"], "CANTE": ["2025"], "ODAS": ["2025"]}

# 2026/9 "Diğer Finansal Yükümlülükler" (mn TL, >200): veri tabanı net borcunda yok.
DIGER_YUK = {"EKGYO": 29478.7, "DOKTA": 2293.8, "MEGMT": 1799.8, "PARSN": 932.3, "ENJSA": 862.6,
             "KMPUR": 523.9, "VESTL": 448.0, "BSOKE": 404.5, "VESBE": 317.4, "RALYH": 301.1,
             "ECOGR": 264.7}

FINANS_ISTIRAK = {"AHGAZ", "FROTO", "TCELL", "TOASO"}  # tablolarında finans sektörü faaliyet satırı var

OZEL_DONEM = {
    **{k: "özel hesap dönemi (Haz-May); son 12 ay Ağustos 2026'da bitiyor" for k in ("BJKAS", "FENER", "GSRAY", "TSPOR")},
    **{k: "özel hesap dönemi (Tem-Haz); son 12 ay Eylül 2026'da bitiyor" for k in ("BALSU", "MERKO")},
}

EK_NOT = {
    "DOCO": "EUR raporlar, 24.12 kuruyla TL; özel hesap dönemi, son 12 ay Eylül 2026'da bitiyor; "
            "FCF şirket sunumundan; 2024-2023 boş",
    "KRDMD": "piyasa değeri A, B, D grupları kendi fiyatıyla (KRDMA, KRDMB ayrıca yazılmadı)",
    "TKNSA": "kira: KAP nakit akışındaki 'faaliyet kiralama geri ödemeleri'",
    "SSAAT": "yıllık tablolarda kira satırı yok; borç ödemeleri kira sayıldı",
    "KIMMR": "2025 yıllık tabloda kira ayrı satır değil (işletme nakdinin içinde); 2023-2024'ten ayrıca düşülmedi",
    "SUWEN": "2023'te kira satırı yok",
    "DESA": "2025 yıllık kira satırı 9 aylıkla aynı düzeyde (eksik olabilir)",
    "EBEBK": "videoda: vadeli alımların finansman gideri eklenirse muhtemelen bu sonucu vermez",
}

HESAP_AD = ["Kod", "Şirket", "Sektör", "Perakendeci", "Son finansal tablo", "Sermaye (adet)", "Kapanış 24.12 (TL)",
            "Piyasa değeri", "Net borç", "Özkaynak", "Ana ortaklık özkaynağı", "Azınlık", "FD",
            "CFO güncel (yıl başından)", "CFO 2025", "CFO önceki yıl aynı dönem", "CFO son 12 ay",
            "Yatırım güncel", "Yatırım 2025", "Yatırım önceki", "Yatırım son 12 ay",
            "Kira güncel", "Kira 2025", "Kira önceki", "Kira son 12 ay", "FCF son 12 ay",
            "CFO 2024", "CFO 2023", "Yatırım 2024", "Yatırım 2023", "Kira 2024", "Kira 2023",
            "FCF 2025", "FCF 2024", "FCF 2023", "FD/FCF", "Not"]
S = {ad: openpyxl.utils.get_column_letter(i) for i, ad in enumerate(HESAP_AD, 1)}

NORMAL = Font(name="Arial", size=10)
KALIN = Font(name="Arial", size=10, bold=True)
BASLIK = Font(name="Arial", size=12, bold=True)
GIRDI_F = Font(name="Arial", size=10, color="0000FF")
DOLGU = PatternFill("solid", fgColor="DDEBF7")
ILGI = PatternFill(fill_type="solid", start_color="E2EFDA", end_color="E2EFDA")
SAG = Alignment(horizontal="right")
SARMA = Alignment(wrap_text=True, vertical="top")
MN = "#,##0.0;-#,##0.0;0.0"
TAM = "#,##0;-#,##0;0"


def sayi(x):
    return None if x in ("", None) else float(x)


def z(x):
    return 0.0 if x is None else x


def koy(ws, satir, sutun, deger, font=NORMAL, bicim=None, hizala=None):
    c = ws.cell(satir, sutun, deger)
    c.font = font
    if bicim:
        c.number_format = bicim
    if hizala:
        c.alignment = hizala
    return c


def baslik_satiri(ws, satir, adlar, genislik):
    for i, (ad, g) in enumerate(zip(adlar, genislik), 1):
        c = ws.cell(satir, i, ad)
        c.font, c.fill = KALIN, DOLGU
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[c.column_letter].width = g


def duzelt(rows, dosya):
    """duzeltme.csv'nin bu dosyaya (girdi, kira, favok) ait satırlarını uygular"""
    with open(DUZELTME, encoding="utf-8") as f:
        for d in csv.DictReader(f):
            ait = [ad for ad, alan in DUZELTME_ALAN.items() if d["alan"].startswith(alan)]
            assert len(ait) == 1, d
            if ait == [dosya]:
                r = rows[d["kod"]]
                assert sayi(r[d["alan"]]) == sayi(d["evo"]), d   # ham veri yenilendiyse düzeltme de yeniden bakılmalı
                r[d["alan"]] = d["deger"]
    return rows


def oku():
    with open(GIRDI, encoding="utf-8") as f:
        rows = duzelt({r["kod"]: r for r in csv.DictReader(f)}, "girdi")
    with open(SEKTOR, encoding="utf-8") as f:
        sektor = {r["id"]: r["baslik"] for r in csv.DictReader(f)}
    return rows, sektor


def ayir(rows, sektor):
    icinde, disarida = [], []
    for k in sorted(rows):
        r = rows[k]
        if r["sektor"] in SEKTOR_DISI:
            disarida.append((k, r["unvan"], sektor[r["sektor"]]))
        elif not r["sektor"]:
            disarida.append((k, r["unvan"], "Banka"))
        elif k in FINANS_HOLDING:
            disarida.append((k, r["unvan"], "Holding: finans sektörü faaliyetini konsolide ediyor"))
        elif k in AYNI_SIRKET:
            disarida.append((k, r["unvan"], f"Aynı şirket: {AYNI_SIRKET[k]} satırında"))
        elif not r["kapanis_24_12"]:
            disarida.append((k, r["unvan"], "24.12.2026 kapanışı yok"))
        else:
            icinde.append(k)
    return icinde, disarida


def hesapla(k, r):
    """Sıralama için Python tarafında aynı formüller (çapraz kontrol de bunu kullanır)."""
    v = {c: sayi(r[c]) for c in r if c not in ("kod", "unvan", "sektor", "sablon", "son_donem")}
    perakende = r["sektor"] in PERAKENDE_SEKTOR or k in PERAKENDE_EK
    kira = [v["kira_cur"], v["kira_fy25"], v["kira_prev"], v["kira_fy24"], v["kira_fy23"]]
    if k in KIRA_ELLE:
        for i, x in enumerate(KIRA_ELLE[k]):
            if x is not None:
                kira[i] = eval(x[1:]) if isinstance(x, str) else x  # noqa: S307 (sabit metin)
    if k == "DOCO":
        pd = v["sermaye"] * v["kapanis_24_12"] / 1e6
        fd = pd + (DOCO["net_borc"] + DOCO["azinlik"]) * EUR_TL
        cfo, yat, lt = DOCO["cfo_ttm"] * EUR_TL, DOCO["yat_ttm"] * EUR_TL, 0.0
    else:
        pd = eval(KRDM_PD[1:]) if k == "KRDMD" else v["sermaye"] * v["kapanis_24_12"] / 1e6  # noqa: S307
        azinlik = v["ozkaynak"] - v["ana_ozkaynak"] if None not in (v["ozkaynak"], v["ana_ozkaynak"]) else 0.0
        assert v["net_borc"] is not None, k
        fd = pd + v["net_borc"] + azinlik
        assert None not in (v["cfo_cur"], v["cfo_fy25"], v["cfo_prev"]), k
        cfo = v["cfo_cur"] + v["cfo_fy25"] - v["cfo_prev"]
        yat = z(v["yat_cur"]) + max(0.0, z(v["yat_fy25"]) - z(v["yat_prev"]))
        lt = -(min(0.0, z(kira[0])) + min(0.0, z(kira[1])) - min(0.0, z(kira[2])))
    fcf = cfo - yat - lt
    return dict(k=k, perakende=perakende, kira=kira, fd=fd, pd=pd, cfo=cfo, yat=yat, lt=lt, fcf=fcf,
                oran=fd / fcf if fcf > 0 and fd > 0 else None)


def notlar(r, h):
    k = r["kod"]
    p = []
    son = r["son_donem"]
    if k in OZEL_DONEM:
        p.append(OZEL_DONEM[k])
    elif son != "202609" and k != "DOCO":
        p.append(f"son bilanço {son[:4]}/{int(son[4:])}")
    if h["fcf"] > 0 and h["fd"] <= 0:
        p.append("FD negatif (net nakit piyasa değerinden büyük)")
    if r["faiz_finansmanda_da"]:
        p.append("ödenen faizin bir kısmı işletme nakdinin içinde (geri eklenmedi)")
    elif r["faiz_cfo_icinde"]:
        p.append("ödenen faiz işletme nakdinin içinde (geri eklenmedi)")
    if k in EK_NOT:
        p.append(EK_NOT[k])
    if k in HATALI_YIL:
        p.append("yatırım alım satırı pozitif (veri hatası): " + ", ".join(HATALI_YIL[k]) + " FCF boş")
    s25, sp = sayi(r["yat_fy25"]), sayi(r["yat_prev"])
    if k != "DOCO" and "2025" not in HATALI_YIL.get(k, []) and s25 is not None and sp is not None and sp - s25 > max(0.05 * abs(h["fcf"]), 1):
        p.append("2025 yıllık yatırım harcaması 9 aylıktan küçük: 4. çeyrek 0 alındı")
    if k in FINANS_ISTIRAK:
        p.append("finans iştirakini konsolide ediyor")
    x = DIGER_YUK.get(k)
    if x and h["fd"] > 0 and x > 0.05 * h["fd"]:
        t = f"diğer finansal yükümlülük {x:,.0f} mn TL FD'ye dahil değil".replace(",", ".")
        if h["oran"] is not None and h["oran"] < ESIK <= (h["fd"] + x) / h["fcf"]:
            t += " (eklense 10'un üstü)"
        p.append(t)
    return "; ".join(p)


def hesap_satiri(ws, i, r, h, sektor):
    k = r["kod"]
    c = lambda ad: f"{S[ad]}{i}"

    def yaz(ad, deger, font=NORMAL, bicim=MN):
        if deger is not None and deger != "":
            koy(ws, i, HESAP_AD.index(ad) + 1, deger, font, bicim)

    def girdi(ad, alan):
        yaz(ad, sayi(r[alan]), GIRDI_F)

    yaz("Kod", k, bicim=None)
    yaz("Şirket", r["unvan"], bicim=None)
    yaz("Sektör", sektor[r["sektor"]], bicim=None)
    yaz("Perakendeci", "E" if h["perakende"] else "", bicim=None)
    yaz("Son finansal tablo", f"{r['son_donem'][:4]}/{int(r['son_donem'][4:])}", bicim=None)
    if k == "KRDMD":
        yaz("Piyasa değeri", KRDM_PD, GIRDI_F)
    else:
        yaz("Sermaye (adet)", sayi(r["sermaye"]), GIRDI_F, TAM)
        yaz("Kapanış 24.12 (TL)", sayi(r["kapanis_24_12"]), GIRDI_F, "#,##0.00")
        yaz("Piyasa değeri", f"={c('Sermaye (adet)')}*{c('Kapanış 24.12 (TL)')}/1000000")

    if k == "DOCO":
        kur = "'Yöntem'!$B$2"
        yaz("Net borç", f"={DOCO['net_borc']}*{kur}", GIRDI_F)
        yaz("Azınlık", f"={DOCO['azinlik']}*{kur}", GIRDI_F)
        yaz("CFO son 12 ay", f"={DOCO['cfo_ttm']}*{kur}", GIRDI_F)
        yaz("Yatırım son 12 ay", f"={DOCO['yat_ttm']}*{kur}", GIRDI_F)
        yaz("CFO 2025", f"={DOCO['cfo_fy']}*{kur}", GIRDI_F)
        yaz("Yatırım 2025", f"={DOCO['yat_fy']}*{kur}", GIRDI_F)
    else:
        girdi("Net borç", "net_borc")
        girdi("Özkaynak", "ozkaynak")
        girdi("Ana ortaklık özkaynağı", "ana_ozkaynak")
        yaz("Azınlık", f"=IF(AND(ISNUMBER({c('Özkaynak')}),ISNUMBER({c('Ana ortaklık özkaynağı')})),"
                       f"{c('Özkaynak')}-{c('Ana ortaklık özkaynağı')},0)")
        for ad, alan in (("CFO güncel (yıl başından)", "cfo_cur"), ("CFO 2025", "cfo_fy25"),
                         ("CFO önceki yıl aynı dönem", "cfo_prev"), ("CFO 2024", "cfo_fy24"),
                         ("CFO 2023", "cfo_fy23"), ("Yatırım güncel", "yat_cur"), ("Yatırım 2025", "yat_fy25"),
                         ("Yatırım önceki", "yat_prev"), ("Yatırım 2024", "yat_fy24"), ("Yatırım 2023", "yat_fy23")):
            girdi(ad, alan)
        if h["perakende"]:
            elle = KIRA_ELLE.get(k, (None,) * 5)
            for n, ad in enumerate(("Kira güncel", "Kira 2025", "Kira önceki", "Kira 2024", "Kira 2023")):
                deger = elle[n] if elle[n] is not None else sayi(r[("kira_cur", "kira_fy25", "kira_prev",
                                                                     "kira_fy24", "kira_fy23")[n]])
                yaz(ad, deger, GIRDI_F)
        yaz("CFO son 12 ay", f"={c('CFO güncel (yıl başından)')}+{c('CFO 2025')}-{c('CFO önceki yıl aynı dönem')}")
        yaz("Yatırım son 12 ay", f"={c('Yatırım güncel')}+MAX(0,{c('Yatırım 2025')}-{c('Yatırım önceki')})")

    yaz("FD", f"={c('Piyasa değeri')}+{c('Net borç')}+{c('Azınlık')}")
    yaz("Kira son 12 ay", f"=-(MIN(0,{c('Kira güncel')})+MIN(0,{c('Kira 2025')})-MIN(0,{c('Kira önceki')}))")
    yaz("FCF son 12 ay", f"={c('CFO son 12 ay')}-{c('Yatırım son 12 ay')}-{c('Kira son 12 ay')}")
    for yil, cfo_ad, yat_ad, kira_ad in (("2025", "CFO 2025", "Yatırım 2025", "Kira 2025"),
                                         ("2024", "CFO 2024", "Yatırım 2024", "Kira 2024"),
                                         ("2023", "CFO 2023", "Yatırım 2023", "Kira 2023")):
        if yil in HATALI_YIL.get(k, []):
            f = '=""'
        else:
            f = f'=IF({c(cfo_ad)}="","",{c(cfo_ad)}-{c(yat_ad)}+MIN(0,{c(kira_ad)}))'
        yaz(f"FCF {yil}", f)
    koy(ws, i, HESAP_AD.index("FD/FCF") + 1,
        f'=IF(AND({c("FCF son 12 ay")}>0,{c("FD")}>0),{c("FD")}/{c("FCF son 12 ay")},"")',
        bicim="0.00", hizala=SAG)
    yaz("Not", h["not"], bicim=None)


def sirala_sayfasi(ws, sira, satir_no):
    koy(ws, 1, 1, "Çağkan yöntemi: FD/FCF (fiyat 24.12.2026 kapanışı; tutarlar mn TL)", BASLIK)
    koy(ws, 2, 1, "Yeşil satır: FD/FCF 10'un altında. FCF negatif olanlar listenin altında, oransız.")
    adlar = ["Sıra", "Kod", "Şirket", "FD/FCF", "FCF son 12 ay", "FCF 2025", "FCF 2024", "FCF 2023", "Not"]
    baslik_satiri(ws, 3, adlar, [6, 8, 46, 9, 14, 12, 12, 12, 90])
    kaynak = {4: "FD/FCF", 5: "FCF son 12 ay", 6: "FCF 2025", 7: "FCF 2024", 8: "FCF 2023", 9: "Not"}
    i = 3
    no = 0
    gruplar = [
        (None, [h for h in sira if h["oran"] is not None]),
        ("FCF artı, FD negatif (net nakit piyasa değerinden büyük; oran yazılmadı)",
         [h for h in sira if h["fcf"] > 0 and h["fd"] <= 0]),
        ("Son 12 ay FCF negatif (oran yazılmadı)", [h for h in sira if h["fcf"] <= 0]),
    ]
    aralik = []
    for baslik, grup in gruplar:
        if baslik:
            i += 2
            koy(ws, i, 1, baslik, KALIN)
        bas = i + 1
        for h in grup:
            i += 1
            r = satir_no[h["k"]]
            if h["oran"] is not None:
                no += 1
                koy(ws, i, 1, no, bicim="0")
            koy(ws, i, 2, f"=Hesap!{S['Kod']}{r}")
            koy(ws, i, 3, f"=Hesap!{S['Şirket']}{r}")
            for sutun, ad in kaynak.items():
                ref = f"Hesap!{S[ad]}{r}"
                if ad == "Not":
                    f = f'=IF({ref}="","",{ref})'
                else:
                    f = f"={ref}"
                koy(ws, i, sutun, f, NORMAL, "0.00" if ad == "FD/FCF" else TAM, SAG if ad != "Not" else Alignment(indent=1))
        aralik.append((bas, i))
    bas, son = aralik[0]
    ws.conditional_formatting.add(
        f"A{bas}:I{son}", FormulaRule(formula=[f"AND(ISNUMBER($D{bas}),$D{bas}<{ESIK})"], fill=ILGI))
    ws.freeze_panes = "D4"
    ws.auto_filter.ref = f"A3:I{son}"


def yontem_sayfasi(ws, n_hesap, n_dis):
    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 120
    koy(ws, 1, 1, "Girdi", KALIN)
    koy(ws, 2, 1, "EUR/TL 24.12.2026 (yalnız DOCO)")
    koy(ws, 2, 2, EUR_TL, GIRDI_F, "0.0000", Alignment(horizontal="left"))

    s = lambda ad: f"Hesap!{S[ad]}2:{S[ad]}{n_hesap + 1}"
    sayimlar = [
        ("Evren (hisse kodu)", f"=COUNTA({s('Kod')})+COUNTA('Dışarıda'!A2:A{n_dis + 1})"),
        ("Dışarıda (Dışarıda sayfası)", f"=COUNTA('Dışarıda'!A2:A{n_dis + 1})"),
        ("Hesaplanan şirket", f"=COUNTA({s('Kod')})"),
        ("Son 12 ay FCF artı", f'=COUNTIF({s("FCF son 12 ay")},">0")'),
        ("  FD/FCF 10'un altında", f'=COUNTIF({s("FD/FCF")},"<{ESIK}")'),
        ("  FD negatif (oran yok)", f'=COUNTIFS({s("FCF son 12 ay")},">0",{s("FD")},"<=0")'),
        ("Son 12 ay FCF negatif ya da sıfır", f'=COUNTIF({s("FCF son 12 ay")},"<=0")'),
    ]
    koy(ws, 4, 1, "Sayım", KALIN)
    for i, (ad, f) in enumerate(sayimlar, 5):
        koy(ws, i, 1, ad)
        koy(ws, i, 2, f, bicim="0", hizala=Alignment(horizontal="left"))

    bas = 5 + len(sayimlar) + 1
    bolumler = [
        ("Çağkan'ın söylediği (video ve yorum notları)", [
            ("Oran", "FD / FCF, küçükten büyüğe. 10'un altında olanlar (FCF getirisi %10'un üstü) bakmaya değer."),
            ("FCF", "İşletme nakit akışı - yatırım harcaması. Sadece operasyonel giderler; finansal giderler düşülmez."),
            ("Kira", "Perakendecilerde kira ödemesi de düşülür."),
            ("Trend", "Videodaki sıralama 2025 yıllık bilançoya göre; 2024 ve 2023'e de bakıyor, 2026'nın nasıl gittiğine "
                      "bakılmasını istiyor."),
            ("Dışarıda", "Sigortalar, bazı holdingler, aracı kurumlar."),
            ("Uyarı", "En ucuzu alıp portföye katmak değil; her şirkete özel bakmak lazım."),
        ]),
        ("Bizim seçimimiz (Çağkan söylemedi; istenirse değiştirilir)", [
            ("FD", "Piyasa değeri + net borç (kira yükümlülüğü dahil) + azınlık payı (özkaynak - ana ortaklık özkaynağı)."),
            ("Dönem", "Sıralama son 12 aya göre: güncel dönem + 2025 yıllık - önceki yılın aynı dönemi. "
                      "2025, 2024, 2023 yan sütunlarda."),
            ("Faiz", "Ödenen faizi işletme nakdinin içinde gösteren şirketlerde geri ekleme yapılmadı; Not'ta yazılı."),
            ("Yatırım harcaması", "Maddi ve maddi olmayan duran varlık, diğer uzun vadeli varlık ve yatırım amaçlı "
                                  "gayrimenkul alımları. Satış girişleri eklenmez; satış satırında eksi görünen tutar "
                                  "alım sayıldı. 4. çeyrek (2025 yıllık - 9 aylık) eksi çıkarsa 0."),
            ("Perakendeci", "Gıda perakende, giyim-tekstil perakende, toptan ve perakende ticaret sektörleri + "
                            "MAVI, VAKKO, DESA, SUWEN, TKNSA. Perakendeci olmayanlarda (ör. havayolu) kira düşülmez."),
            ("Holding", "'Bazı holdingler' = tablolarında finans sektörü faaliyeti olan holdingler."),
            ("Diğer finans", "Banka, finansal kiralama, faktoring, yatırım ortaklıkları, varlık yönetimi, tasarruf "
                             "finansmanı ve emeklilik de dışarıda (FCF bu işlerde anlamlı değil). GYO'lar içeride."),
        ]),
        ("Veri", [
            ("Kaynak", "Evo (Fintables) finansal tabloları; tutarlar 30.09.2026 alım gücüyle (TMS 29 şirketleri), mn TL."),
            ("Fiyat", "24.12.2026 kapanışı x ödenmiş sermaye (1 TL nominal pay)."),
            ("Net borç", "Veri tabanı tanımı: finansal borçlar (kira dahil) - nakit - kısa vadeli finansal yatırımlar; "
                         "'diğer finansal yükümlülükler' dahil değil (büyük olanlar Not'ta)."),
            ("Not sütunu", "Ödenen faizi işletme nakdinin içinde gösteren şirketler ve veri özellikleri."),
        ]),
    ]
    i = bas
    for baslik, maddeler in bolumler:
        koy(ws, i, 1, baslik, KALIN)
        i += 1
        for ad, acik in maddeler:
            koy(ws, i, 1, ad, hizala=Alignment(vertical="top"))
            koy(ws, i, 2, acik, hizala=SARMA)
            i += 1
        i += 1


def main():
    rows, sektor = oku()
    icinde, disarida = ayir(rows, sektor)
    hes = {}
    for k in icinde:
        h = hesapla(k, rows[k])
        h["not"] = notlar(rows[k], h)
        hes[k] = h

    wb = openpyxl.Workbook()
    ana = wb.active
    ana.title = "Sıralama"
    hesap = wb.create_sheet("Hesap")
    dis = wb.create_sheet("Dışarıda")
    yontem = wb.create_sheet("Yöntem")

    genis = [8, 40, 24, 11, 10, 15, 11] + [12] * (len(HESAP_AD) - 8) + [90]
    baslik_satiri(hesap, 1, HESAP_AD, genis)
    satir_no = {}
    for i, k in enumerate(icinde, 2):
        satir_no[k] = i
        hesap_satiri(hesap, i, rows[k], hes[k], sektor)
    hesap.freeze_panes = "C2"
    hesap.auto_filter.ref = f"A1:{S['Not']}{len(icinde) + 1}"

    sira = sorted(hes.values(), key=lambda h: (h["oran"] is None, h["oran"] or 0, h["k"]))
    sirala_sayfasi(ana, sira, satir_no)

    baslik_satiri(dis, 1, ["Kod", "Şirket", "Neden"], [8, 70, 55])
    for i, (k, unvan, neden) in enumerate(disarida, 2):
        koy(dis, i, 1, k)
        koy(dis, i, 2, unvan)
        koy(dis, i, 3, neden)
    dis.freeze_panes = "B2"
    dis.auto_filter.ref = f"A1:C{len(disarida) + 1}"

    yontem_sayfasi(yontem, len(icinde), len(disarida))

    for ws in (ana, hesap, dis, yontem):
        ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToHeight = 0
    ana.print_title_rows = "3:3"

    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    wb.save(CIKTI)

    pos = [h for h in hes.values() if h["fcf"] > 0]
    print("evren", len(icinde) + len(disarida), "hesaplanan", len(icinde), "dışarıda", len(disarida))
    print("FCF artı", len(pos), "FD negatif", sum(1 for h in pos if h["fd"] <= 0),
          "<10", sum(1 for h in pos if h["oran"] is not None and h["oran"] < ESIK),
          "FCF eksi", len(hes) - len(pos))
    print(CIKTI)


if __name__ == "__main__":
    main()
