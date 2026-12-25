"""Çağkan taramasının Excel'i: FD/FAVÖK, FD/FCF ve bütün bileşenleri (24.12.2026 kapanışı).

Hesap ve tanımlar cagkan_tarama.py'de; bu dosya aynı girdileri formüllü tabloya yazar.
Çıktı: results/temel/2026-12-24/Cagkan_FD_FAVOK_FCF.xlsx (sonrasında yeniden hesap gerekir).
"""
import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, PatternFill
from openpyxl.worksheet.properties import PageSetupProperties

import cagkan_fd_fcf as m
import cagkan_tarama as t

CIKTI = m.KOK / "results/temel/2026-12-24/Cagkan_FD_FAVOK_FCF.xlsx"
BAS = 4                         # başlık satırı
KUR = "'Açıklama'!$B$1"

SUTUN = [("Kod", 8), ("Şirket", 38), ("FD/FAVÖK", 11), ("FD/FCF", 10), ("Not", 50),
         ("Kapanış 24.12.2026 (TL)", 12), ("Pay sayısı (mn)", 11), ("Piyasa değeri", 12), ("Net borç", 12),
         ("Kira yükümlülüğü", 13), ("FD", 12), ("FAVÖK", 11), ("Kira ödemesi", 11), ("FAVÖK − kira", 11),
         ("İşletme nakit akışı", 12), ("Yatırım harcaması", 11), ("FCF", 12)]
NO = {ad: i for i, (ad, _) in enumerate(SUTUN, 1)}
H = {ad: openpyxl.utils.get_column_letter(i) for ad, i in NO.items()}
SONUC = {"FD/FAVÖK", "FD/FCF", "FD", "FAVÖK − kira", "FCF"}

KOYU = PatternFill("solid", fgColor="BDD7EE")
SARI = PatternFill("solid", fgColor="FFF2CC")

HAZIRAN = "AYES BALAT BASCM EMKEL GUNDG INTEK KONTR KSTUR KUYAS ORMA PAPIL PEKGY SODSN SUMAS YBTAS YONGA".split()
AGUSTOS, EKIM = ["BJKAS", "FENER", "GSRAY", "TSPOR"], ["KAYSE"]
OZEL_EYLUL = ["ARENA", "BALSU", "BORSK", "DOCO", "MARTI", "MERKO", "MRGYO"]
KIRA_TAHMIN = ["ARTMS", "CITAS", "CMBTN", "EKOS", "KIMMR", "MEDTR", "PGSUS", "TSGYO"]
FAIZ_YOK = ["ALFAS", "BASGZ", "CLEBI", "MARBL", "NTGAZ", "PNSUT", "SKYLP", "TATGD", "TBORG", "YKSLN"]
IMTIYAZ, AVANS = ["ARASE", "ENJSA", "VEYAS"], ["EREGL", "ISDMR", "LMKDC"]
VERGISIZ = ["AAGYO", "BKRGY", "GENKM", "MASFN", "SOHOE", "SSAAT"]
KIRA_CFO_ICINDE = ["CITAS", "KIMMR", "TMSN"]    # kira, işletme nakdinden önceden düşülmüş: geri eklenip tek sütunda düşülür

NOT = {
    **{k: "2026/9 bilançosu yok, 2026/6 kullanıldı" for k in HAZIRAN},
    **{k: "2026/9 bilançosu yok, 31.08.2026 kullanıldı" for k in AGUSTOS},
    **{k: "2026/9 bilançosu yok, 31.10.2026 kullanıldı" for k in EKIM},
    **{k: "Özel hesap dönemi, bilanço 30.09.2026" for k in OZEL_EYLUL},
    **{k: "2025 son çeyrek kirası tahmini" for k in KIRA_TAHMIN},
    "DOCO": "Özel hesap dönemi, bilanço 30.09.2026 (euro)",
    "KRDMD": "KRDMA ve KRDMB dahil, her grup kendi fiyatıyla",
    "KRPLS": "Kira eksik olabilir; FD/FCF 10'u geçebilir",
    "MARBL": "Kira eksik olabilir; FD/FCF 10'u geçebilir",
    **{k: "Kira yükümlülüğü zaten net borcun dışında" for k in t.NET_BORC_DISI},
    "MEGMT": "Kirası net borcun dışında, ödemesi açıklanmamış",
    "TCELL": "Net borç KAP'tan; Evo 40.686 gösteriyor",
    # duzeltme.csv
    **{k: "Yatırıma imtiyaz (şebeke) yatırımları dahil" for k in IMTIYAZ},
    **{k: "Yatırıma duran varlık avansları dahil" for k in AVANS},
    **{k: "2025 vergi ödemesi düşüldü (Evo'da düşülmemiş)" for k in VERGISIZ},
    "TRILC": "Yatırım brüt alım (Evo'da satışla netleşmiş)",
    "THYAO": "Yatırımdan finansal yatırım alımları çıkarıldı",
    **{k: "Rapordaki ters faiz işareti düzeltildi" for k in ["DMSAS", "KCAER"]},
    "SOKM": "2025'te iki kez yazılan kira faizi düzeltildi",
    **{k: "Şirket raporu esas alındı (Evo'dan farklı)" for k in ["BOBET", "EGEPO", "KLKIM", "KMPUR", "PLTUR", "SNICA", "YKSLN"]},
    # Faizi yazmayan ortak borcu: işletme nakdinde bırakıldı
    "MANAS": "2026'da ortaklardan 616 mn borç girdi; onsuz FCF eksi",
}

# duzeltme.csv'deki 2025 düzeltmeleri: 12 ay = 9A26 + 2025 - 9A25 olduğundan 2025 ve 9A25 aynı esasta olmalı
ILK_HAL = sorted({d["kod"] for d in t.csv_satir(m.DUZELTME) if d["kaynak"].startswith("2025/9 raporunun ilk hâli")})
YERI_FARKLI = {"Temettü": ["GRSEL", "MTRKS", "SEGMN", "SONME"], "Finansal yatırım": ["EDATA", "EUREN", "PAPIL"],
               "Faiz geliri": ["KRTEK"], "Arsa satışı": ["ALCAR"]}
VERGI_BASKA = ["AVPGY", "FRMPL", "KRSTL", "SANEL"]
EK_NOT = [      # NOT'a eklenir; bir şirkette birden çok olabilir
    ("2025 son çeyreği ilk yayımlanan 2025/9 raporuyla hesaplandı", ILK_HAL),
    *[(f"{ad} iki raporda farklı bölümde, aynı yere alındı", it) for ad, it in YERI_FARKLI.items()],
    ("Kur çevrim farkı iki raporda farklı bölümde, FD/FCF yaklaşık", ["A1YEN"]),
    ("Başka bölüme yazılan vergi ödemesi düşüldü", VERGI_BASKA),
    ("Şirket 2025 rakamlarını enflasyona göre güncellememiş", ["PKENT"]),
    ("Aralık 2026 bedellisinden gelen 1.484 mn net borçtan düşüldü", ["BUCIM"]),
    ("Enflasyon etkisi 2025 işletme nakdine karışmış, FD/FCF 7-11 de olabilir", ["AYDEM"]),
    ("2025 maliyeti iki raporda farklı, FD/FAVÖK güvenilir değil", ["REEDR"]),
    ("2025/9 rakamı iki raporda farklı, FD/FCF 2,5 de olabilir", ["GZNMI"]),
]
# İşletme nakdinin içinde bırakılan kalem (12 ay, FCF'e geri eklenince)
ONSUZ = {"FRMPL": (-139.22, "FCF'in 139 mn'si ortağa borç artışı"),
         **{k: (v, f"FCF'ten {v:.0f} mn temettü de düşülmüş") for k, v in
            {"DOFER": 10.7, "KIMMR": 100.0, "KSTUR": 79.9, "MSGYO": 210.7}.items()}}


def sayi_yaz(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def topla(*p):
    """Sabitlerden formül: topla(5, -3) -> 5-3"""
    s = "".join(("+" if x >= 0 else "") + sayi_yaz(x) for x in p)
    return s.lstrip("+")


def ceyrek(c, f, p):
    """Güncel + max(0, 2025 yıllık - önceki yıl aynı dönem)"""
    return round(c, 3) if not (f or p) else f"={topla(c)}+MAX(0,{topla(f, -p)})"


# "İlişkili Taraflara Diğer Borçlar" satırı (KAP, 2026/9), FD'nin %20'sini geçen ve dipnotunda faiz yazmayanlar
FAIZSIZ = ("KONTR 5.132, DAPGM 1.946 (sermaye avansı), CUSAN 1.822, KUVVA 1.326, HUNER 1.228, TSPOR 1.004, ALVES 971, REEDR 939, "
           "KZGYO 874, MANAS 740, AVGYO 354, EDATA 289, YKSLN 257, GATEG 211, BAYRK 184, SAMAT 79, ULAS 32")


def bin_ayir(x):
    return f"{x:,.0f}".replace(",", ".")


def azinlikla(x):
    """Azınlık payı FD'ye eklenince FD/FCF'si 10'u geçen şirkette o oran"""
    o = (x["fd"] + x["azinlik"]) / x["fcf"] if x["fd_fcf"] is not None else 0
    return f"{o:.1f}".replace(".", ",") if o >= m.ESIK > x["fd_fcf"] else None


def satir(ws, i, x, r):
    k = x["k"]
    c = lambda ad: f"{H[ad]}{i}"

    def yaz(ad, deger, font=m.NORMAL, bicim=m.MN, hizala=None):
        m.koy(ws, i, NO[ad], deger, font, bicim, hizala)

    girdi = lambda ad, deger, bicim=m.MN: yaz(ad, deger, m.GIRDI_F, bicim)

    diger = m.DIGER_YUK.get(k, 0)
    p = [NOT[k]] if k in NOT else []
    p += [n for n, it in EK_NOT if k in it]
    if k in ONSUZ:
        v, ad = ONSUZ[k]
        p.append(f"{ad}, onsuz FD/FCF {x['fd'] / (x['fcf'] + v):.1f}".replace(".", ","))
    if x["fd"] > 0 and diger > 0.05 * x["fd"] and k != "MEGMT":
        p.append(f"Net borca girmeyen {bin_ayir(diger)} mn finansal borç var")
    if x["kredi"]:
        p.append(f"{bin_ayir(x['kredi'])} mn faizli ortak kredisi borç sayıldı")
    if azinlikla(x):
        p.append(f"Azınlık payı eklenirse FD/FCF {azinlikla(x)}")
    yaz("Kod", k, bicim=None)
    yaz("Şirket", r["unvan"], bicim=None)
    yaz("Not", "; ".join(p) or None, bicim=None, hizala=Alignment(horizontal="left", indent=1))

    if k == "KRDMD":
        girdi("Piyasa değeri", m.KRDM_PD)
    else:
        girdi("Kapanış 24.12.2026 (TL)", m.sayi(r["kapanis_24_12"]), "#,##0.00")
        girdi("Pay sayısı (mn)", m.sayi(r["sermaye"]) / 1e6)
        yaz("Piyasa değeri", f"={c('Kapanış 24.12.2026 (TL)')}*{c('Pay sayısı (mn)')}")

    if k == "DOCO":
        q, f, o = (-a for a in t.DOCO_KIRA)
        girdi("Net borç", f"={m.DOCO['net_borc']}*{KUR}")
        girdi("Kira yükümlülüğü", f"={t.DOCO_KIRA_BORCU}*{KUR}")
        girdi("FAVÖK", f"={t.DOCO_FAVOK}*{KUR}")
        girdi("Kira ödemesi", f"=({topla(q, f, -o)})*{KUR}")
        girdi("İşletme nakit akışı", f"={m.DOCO['cfo_ttm']}*{KUR}")
        girdi("Yatırım harcaması", f"={m.DOCO['yat_ttm']}*{KUR}")
    else:
        girdi("Net borç", f"={topla(x['net_borc'] - x['kredi'], x['kredi'])}" if x["kredi"] else x["net_borc"])
        girdi("FAVÖK", x["favok"])
        v = lambda a: m.z(m.sayi(r[a]))
        geri = [x["kira_favok"] - x["kira"]] if k in KIRA_CFO_ICINDE else []
        geri += [-x["kredi_nakit"]] if x["kredi_nakit"] else []
        girdi("İşletme nakit akışı", "=" + topla(v("cfo_cur"), v("cfo_fy25"), -v("cfo_prev"), *geri))
        girdi("Yatırım harcaması", ceyrek(v("yat_cur"), v("yat_fy25"), v("yat_prev")))
        if not x["neden"]:      # kira düzeltmesi yapılamayan şirkette iki hücre boş
            girdi("Kira yükümlülüğü", x["borc"])
            if k in KIRA_CFO_ICINDE:
                girdi("Kira ödemesi", x["kira_favok"])
            else:
                girdi("Kira ödemesi", ceyrek(*x["kira_uc"]))

    yaz("FD", f"={c('Piyasa değeri')}+{c('Net borç')}-{c('Kira yükümlülüğü')}")
    yaz("FAVÖK − kira", f"={c('FAVÖK')}-{c('Kira ödemesi')}")
    yaz("FCF", f"={c('İşletme nakit akışı')}-{c('Yatırım harcaması')}-{c('Kira ödemesi')}")
    for ad, payda, yazi in (("FD/FAVÖK", "FAVÖK − kira", "FAVÖK eksi"), ("FD/FCF", "FCF", "FCF eksi")):
        yaz(ad, f'=IF({c(payda)}<=0,"{yazi}",IF({c("FD")}<=0,"FD eksi",{c("FD")}/{c(payda)}))', bicim="0.00", hizala=m.SAG)

    if k in HAZIRAN or k in AGUSTOS or k in EKIM:
        for j in range(1, NO["Not"] + 1):
            ws.cell(i, j).fill = SARI


def liste_sayfasi(ws, out, rows):
    m.koy(ws, 1, 1, "BIST: FD/FAVÖK ve FD/FCF, 24.12.2026 kapanışı", m.BASLIK)
    m.koy(ws, 2, 1, "Tutarlar milyon TL. FAVÖK, kira ödemesi, nakit akışı ve yatırım son 12 ay: 2026 ilk 9 ay + 2025 − 2025 ilk 9 ay.")
    m.koy(ws, 3, 1, "Yeşil: FD/FCF 10'un altında. Sarı: 2026/9 bilançosu yok. Kira hücreleri boş: kira verisi eksik, "
                    "düzeltme yapılmadı (Açıklama sayfası).")
    m.baslik_satiri(ws, BAS, [ad for ad, _ in SUTUN], [g for _, g in SUTUN])
    for ad, j in NO.items():
        if ad in SONUC:
            ws.cell(BAS, j).fill = KOYU
        if ad not in ("Kod", "Şirket", "Not"):
            ws.cell(BAS, j).alignment = Alignment(wrap_text=True, vertical="center", horizontal="right")
    ws.cell(BAS, NO["Not"]).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[BAS].height = 42
    for i, x in enumerate(out, BAS + 1):
        satir(ws, i, x, rows[x["k"]])
    son = BAS + len(out)
    f = H["FD/FCF"]
    ws.conditional_formatting.add(f"{f}{BAS + 1}:{f}{son}", FormulaRule(
        formula=[f"AND(ISNUMBER({f}{BAS + 1}),{f}{BAS + 1}<{m.ESIK})"], fill=m.ILGI))
    ws.freeze_panes = f"C{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:{H['FCF']}{son}"
    ws.print_title_rows = f"{BAS}:{BAS}"
    return son


def aciklama_sayfasi(ws, out, holding, disarida, rows, son):
    kod = lambda it: ", ".join(sorted(it))
    neden = lambda n: [x["k"] for x in out if x["neden"] == n]
    odeme_yok, borc_yok = neden("ödeme yok"), neden("borç yok")
    kirasiz = [x["k"] for x in out if not x["neden"] and not x["borc"] and not x["kira"]]
    yapilan = len(out) - len(odeme_yok) - len(borc_yok) - len(kirasiz)
    yillik = [x["k"] for x in out if x["yillik"]]
    biten = [x["k"] for x in out if x["kira"] and not x["borc"] and x["k"] not in t.NET_BORC_DISI]
    tum_holding = holding + [k for k, u, _ in disarida if "holding" in u.lower() or k in m.FINANS_HOLDING]
    fiyatsiz = [k for k, _, n in disarida if "kapanışı yok" in n and k not in tum_holding]
    finans = [k for k, _, _ in disarida if k not in tum_holding + fiyatsiz + list(m.AYNI_SIRKET)]
    faiz_ici = [x["k"] for x in out if rows[x["k"]]["faiz_cfo_icinde"] or rows[x["k"]]["faiz_finansmanda_da"]]
    icinde = {x["k"] for x in out}
    ortak, kredili = t.csv_oku(t.ORTAK), sorted((x for x in out if x["kredi"]), key=lambda x: -x["kredi"])
    assert {x["k"] for x in kredili} == set(ortak)
    diger = ", ".join(f"{k} {bin_ayir(v)}" for k, v in m.DIGER_YUK.items() if k in icinde)
    s = lambda ad: f"'{ws.parent.worksheets[0].title}'!${H[ad]}${BAS + 1}:${H[ad]}${son}"
    donem = ("cur", "fy25", "prev")
    uclu = lambda k, a: " / ".join(bin_ayir(m.sayi(rows[k][f"{a}_{d}"])) for d in donem)
    evo = {(d["kod"], d["alan"]): m.sayi(d["evo"]) for d in t.csv_satir(m.DUZELTME)}
    eklenen = lambda it: "; ".join(k + " " + " / ".join(
        bin_ayir(m.sayi(rows[k][f"yat_{d}"]) - evo[k, f"yat_{d}"]) for d in donem) for k in it) + "."

    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 125
    m.koy(ws, 1, 1, "EUR/TL, 24.12.2026 (yalnız DOCO)")
    m.koy(ws, 1, 2, m.EUR_TL, m.GIRDI_F, "0.0000", Alignment(horizontal="left"))
    bolumler = [
        ("Sayım", [
            ("Şirket", f"=COUNTA({s('Kod')})"),
            ("FD/FCF çıkan", f"=COUNT({s('FD/FCF')})"),
            ("  10'un altında", f'=COUNTIF({s("FD/FCF")},"<{m.ESIK}")'),
            ("FD/FAVÖK çıkan", f"=COUNT({s('FD/FAVÖK')})"),
        ]),
        ("Tanımlar", [
            ("FD", "Piyasa değeri + net borç − kira yükümlülüğü. Azınlık payı eklenmedi. Eklense FD/FCF'si 10'u geçecek şirketler: "
                   + "; ".join(f"{x['k']} {azinlikla(x)}" for x in sorted(out, key=lambda x: x["k"]) if azinlikla(x)) + "."),
            ("FAVÖK − kira", "Son 12 ayın FAVÖK'ü − son 12 ayın kira ödemesi."),
            ("FCF", "İşletme nakit akışı − yatırım harcaması − kira ödemesi. Ödenen faiz geri eklenmedi."),
            ("Net borç", "Finansal borçlar (kira yükümlülüğü dahil) + faizli ortak kredileri − nakit − kısa vadeli finansal yatırımlar. Bilançodaki "
                         f"\"diğer finansal yükümlülükler\" dahil değil; büyük olanlar (mn TL): {diger}. "
                         "TCELL'de Evo uzun vadeli finansal yatırımları (69.260) da düşüyor; burada herkesle aynı tanım kullanıldı."),
            ("Kira yükümlülüğü", "Bilanço günündeki kira borcu bakiyesi. Net borcun içinde olduğu için FD'den çıkarılır."),
            ("Kira ödemesi", "Son 12 ayda ödenen kira (anapara + faiz)."),
            ("Yatırım harcaması", "Maddi ve maddi olmayan duran varlık, diğer uzun vadeli varlık ve yatırım amaçlı gayrimenkul "
                                  "alımları; raporda ayrı yazılan imtiyaz yatırımları ve duran varlık avansları dahil. Satış "
                                  "gelirleri düşülmedi."),
            ("Son 12 ay", "2026 ilk 9 ay + 2025 − 2025 ilk 9 ay; üç rakam hücredeki formülde yazılı. Kira ve yatırımda 2025 son "
                          "çeyreği eksi çıkarsa 0 alındı."),
            ("Kaynak", "Fiyat, pay sayısı ve finansal tablolar: Evo (Fintables). Kira: Evo ve KAP'taki raporların dipnotları."),
        ]),
        ("Bilanço tarihi", [
            ("30.09.2026", "Aşağıdakiler dışında bütün şirketler."),
            (f"30.06.2026 ({len(HAZIRAN)} şirket)", kod(HAZIRAN) + ". 2026/9 bilançosunu açıklamadılar."),
            ("31.08.2026", kod(AGUSTOS) + ". Özel hesap dönemi."),
            ("31.10.2026", kod(EKIM) + ". Özel hesap dönemi."),
        ]),
        ("Kira", [
            (f"İki taraftan düşüldü ({yapilan})", "Yükümlülük FD'den, ödeme FAVÖK ve FCF'ten."),
            (f"Kirası yok ({len(kirasiz)})", "Hücrelerde 0,0. Son raporun dipnotlarında kira yükümlülüğü yok."),
            (f"Düzeltme yapılmadı ({len(odeme_yok) + len(borc_yok)})",
             "Hücreler boş. Raporda yükümlülük ya da ödeme açıklanmadığı için ikisi de düşülmedi."),
            (f"  Ödemesi açıklanmamış ({len(odeme_yok)})", kod(odeme_yok) + ". Ödemesi yükümlülüğün %5'inden az görünenler de burada."),
            (f"  Yükümlülüğü açıklanmamış ({len(borc_yok)})", kod(borc_yok)),
            (f"2025 yılının kirası alınan ({len(yillik)})", kod(yillik) + ". 2026 ödemesi ayrı açıklanmamış."),
            ("2025 son çeyreği tahmini", kod(KIRA_TAHMIN)),
            ("Kira faizi bulunamayan", kod(FAIZ_YOK) + ". Kira ödemesi yalnız anapara, yani eksik."),
            ("Son çeyrek kirası 0 alınan", kod(x["k"] for x in out if x["ceyrek_yok"] and x["k"] not in KIRA_TAHMIN)
             + ". 2025 yıllık kira, yıl içindekinden fazla görünmüyor."),
            (kod(biten), "Bilanço gününde kira yükümlülüğü kalmamış; son 12 ayda ödenen kira düşüldü."),
            (kod(t.NET_BORC_DISI), "Kira yükümlülüğü net borcun dışında olduğu için FD'den ayrıca düşülmedi."),
            (", ".join(KIRA_CFO_ICINDE), "Kira, işletme nakit akışından zaten düşülmüş. İki kez düşülmesin diye nakit akışına geri eklendi."),
        ]),
        ("Evo'dan farklı alınan rakamlar", [
            ("", "Şirketin raporuyla tutmayan satırlar rapordaki tutarla değiştirildi. Rakamlar mn TL; sırası: 2026 ilk 9 ay / 2025 / 2025 ilk 9 ay."),
            (f"2025 son çeyreği ({len(ILK_HAL)} şirket)", "Son çeyrek = 2025 − 2025 ilk 9 ay. Bu şirketler 2025'in ilk 9 ayını 2026/9 raporunda "
                            "değiştirerek yazmış; 2025 yıllık raporları ise ilk yayımlanan hâle göre. Son çeyrek doğru çıksın diye ilk 9 ay, ilk "
                            "yayımlanan 2025/9 raporundan alındı ve Eylül 2026 alım gücüne çevrildi (x 1,29732; enflasyon "
                            "muhasebesi uygulamayan A1YEN ve SEKUR hariç): " + kod(ILK_HAL)
                            + ". FAVÖK'ü de değişenler: " + kod(k for k, a in evo if a == "favok_ttm" and k in ILK_HAL) + "."),
            ("Yeri değişen kalemler", "Aynı kalem 2026/9 raporunda ve 2025 yıllık raporda farklı bölümde; 2025 yılı 2026/9 raporundaki bölümlere göre "
                                      "düzeltildi. " + "; ".join(f"{ad}: {kod(it)}" for ad, it in YERI_FARKLI.items())
             + ". A1YEN'de kur çevrim farkı, nakit üzerindeki kur etkisiyle birleştirildi (yaklaşık)."),
            ("Başka bölüme yazılan vergi", "Ödenen vergi yatırım ya da finansman bölümüne yazılmış; işletme nakit akışından düşüldü. Düzeltilen: "
             + "; ".join(f"{k} {uclu(k, 'cfo')}" for k in VERGI_BASKA) + ". SONME'de 2025 ilk 9 ayın 3 mn'lik vergisi de düşüldü."),
            ("KLKIM, SNICA, YKSLN", "KAP'a girilen tablo (Evo da onu kullanıyor) şirketin kendi raporuyla tutmuyor; işletme nakit akışı rapordan alındı: "
             + "; ".join(f"{k} {uclu(k, 'cfo')}" for k in ["KLKIM", "SNICA", "YKSLN"]) + "."),
            ("BUCIM", "2025 ilk 9 ayda faiz geliri düzeltmesi raporda ters işaretli; düzeltilen işletme nakit akışı: " + uclu("BUCIM", "cfo")
             + ". Pay sayısı Aralık 2026'daki bedelli sonrası olduğu için kasaya giren 1.484 mn net borçtan düşüldü."),
            ("PKENT", "Şirket 2026/9 raporunda 2025 rakamlarını enflasyona göre güncellememiş; 2025 yılı da güncellenmeden alındı."),
            (kod(IMTIYAZ), "Yatırım harcamasına imtiyaz (dağıtım şebekesi) yatırımları eklendi. " + eklenen(IMTIYAZ)),
            (kod(AVANS), "Yatırım harcamasına duran varlık avansları eklendi. " + eklenen(AVANS)),
            ("TRILC", "Yatırım harcaması brüt alım: " + uclu("TRILC", "yat") + ". Evo satışla netleşmiş tutarı gösteriyor."),
            ("THYAO", "Evo'nun yatırım satırındaki finansal yatırım alımları çıkarıldı; kalan: " + uclu("THYAO", "yat") + "."),
            ("DMSAS", "2026/9 raporunun 2025/9 sütununda faiz işaretleri ters. Düzeltilen işletme nakit akışı: " + uclu("DMSAS", "cfo") + "."),
            ("SOKM", "2025 yıllık raporunda ödenen faiz, kira ödemesinin içindeki kira faizini de içeriyor; işletme nakit akışı o kadar (5.339) "
                     "yüksek görünüyor. Düzeltilen: " + uclu("SOKM", "cfo") + "."),
            ("KCAER", "Raporda faiz gideri işletme nakit akışına eklenecekken düşülmüş, finansmanda \"alınan faiz\" yazılmış. "
                      "Düzeltilen işletme nakit akışı: " + uclu("KCAER", "cfo") + "."),
            ("PLTUR", "Şirketin raporu esas alındı: filo alım ve satımları işletme nakit akışının içinde. Evo bunları yatırımda gösteriyor. "
                      "İşletme nakit akışı: " + uclu("PLTUR", "cfo") + "; yatırım: " + uclu("PLTUR", "yat") + "."),
            ("BOBET, EGEPO, KMPUR", "İşletme nakit akışı şirketin raporundan alındı. Evo'da finansal yatırım alımı (BOBET), enflasyon etkisi (EGEPO) "
                                    "ve türev değer farkı (KMPUR) da içinde. " + "; ".join(f"{k} {uclu(k, 'cfo')}" for k in ["BOBET", "EGEPO", "KMPUR"]) + "."),
            (f"2025 vergi ödemesi ({len(VERGISIZ)} şirket)", "Evo'nun 2025 yıllık işletme nakit akışına ödenen vergi (bazılarında kıdem ödemesi de) girmemiş; düşüldü. "
                            "Düzeltilen 2025 rakamı: " + "; ".join(f"{k} {bin_ayir(m.sayi(rows[k]['cfo_fy25']))}" for k in VERGISIZ) + "."),
        ]),
        ("Faizli ortak kredileri", [
            ("Kural", "Ana ortaktan ya da grup şirketinden alınan, dipnotunda faiz işlediği yazan ve FD'nin %5'ini geçen borç finansal borç sayıldı: "
                      "net borca eklendi, işletme nakit akışına yazılmış hareketi oradan çıkarıldı."),
            (f"Net borca eklenen ({len(kredili)} şirket)", "; ".join(
                f"{x['k']} {bin_ayir(x['kredi'])} ({ortak[x['k']]['alacakli']}, {ortak[x['k']]['faiz']})" for x in kredili) + "."),
            ("İşletme nakdinden çıkan, 12 ay", "; ".join(f"{x['k']} {bin_ayir(x['kredi_nakit'])}" for x in kredili if x["kredi_nakit"])
             + ". Diğerlerinde kredi zaten finansman bölümünde."),
            ("ADESE, BESLR, IHEVA", "Eklenmedi: gruptan alacakları borçlarından fazla."),
            ("Dipnotta faizi yazmayan", "Eklenmedi, nakit akışındaki yeri de değiştirilmedi. FD'nin %20'sini geçenler (mn TL): " + FAIZSIZ
             + ". GESAN (2.183) ve EUPWR'nin (1.418) raporunda bu borcun dipnotu yok. TRENJ ve TRMET'in 1.673 mn borcu kredi değil, maden "
               "ruhsatının bedeli."),
        ]),
        ("Faiz", [
            (f"Faizi nakit akışının içinde ({len(faiz_ici)})", kod(faiz_ici)
             + ". Bu şirketlerde işletme nakit akışı ödenen faizden sonradır; FCF diğerlerine göre düşük görünür."),
        ]),
        ("Listede olmayanlar", [
            (f"Holdingler ({len(tum_holding)})", kod(tum_holding)),
            (f"Finans şirketleri ({len(finans)})", kod(finans)),
            (f"24.12.2026 kapanışı yok ({len(fiyatsiz)})", kod(fiyatsiz)),
            ("KRDMA, KRDMB", "KRDMD satırında."),
        ]),
    ]
    assert len(out) + len(tum_holding) + len(finans) + len(fiyatsiz) + len(m.AYNI_SIRKET) == len(rows)
    bolum_yaz(ws, 2, bolumler)


def bolum_yaz(ws, i, bolumler):
    for baslik, maddeler in bolumler:
        i += 1
        m.koy(ws, i, 1, baslik, m.KALIN).fill = m.DOLGU
        ws.cell(i, 2).fill = m.DOLGU
        for ad, metin in maddeler:
            i += 1
            m.koy(ws, i, 1, ad, hizala=Alignment(vertical="top"))
            m.koy(ws, i, 2, metin, bicim="0" if metin.startswith("=") else None,
                  hizala=Alignment(wrap_text=True, vertical="top", horizontal="left"))
            ws.row_dimensions[i].height = 13.5 * (1 + len(metin) // 128) if not metin.startswith("=") else 13.5
        i += 1


def kitap():
    """İki sayfalık çalışma kitabı, sıralı şirket listesi ve son satır no"""
    rows, _ = m.oku()
    out, holding, disarida = t.tara()
    out.sort(key=lambda x: (x["fd_fcf"] is None, x["fd_fcf"] or 0, x["fd_favok"] is None, x["fd_favok"] or 0, x["k"]))

    # Sabit listeler veriyle tutmalı
    farkli = {x["k"] for x in out if rows[x["k"]]["son_donem"] != "202609"}
    assert farkli == set(HAZIRAN + AGUSTOS + EKIM + OZEL_EYLUL), farkli ^ set(HAZIRAN + AGUSTOS + EKIM + OZEL_EYLUL)
    assert set(NOT) <= {x["k"] for x in out}

    wb = openpyxl.Workbook()
    ana, acik = wb.active, wb.create_sheet("Açıklama")
    ana.title = "FD-FAVÖK-FCF"
    son = liste_sayfasi(ana, out, rows)
    aciklama_sayfasi(acik, out, holding, disarida, rows, son)
    for ws in (ana, acik):
        sayfa_ayari(ws)
    return wb, out, son


def sayfa_ayari(ws, yon="landscape"):
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_setup.orientation = yon
    ws.page_setup.fitToHeight = 0


def main():
    wb, out, _ = kitap()
    wb.save(CIKTI)
    print(CIKTI, len(out), "şirket")


if __name__ == "__main__":
    main()
