"""Çağkan taramasının Excel'i: FD/FAVÖK, FD/FCF ve bütün bileşenleri (24.12.2026 kapanışı).

Hesap ve tanımlar cagkan_tarama.py'de; bu dosya aynı girdileri formüllü tabloya yazar.
Çıktı: results/temel/2026-12-24/Cagkan_FD_FAVOK_FCF.xlsx (sonrasında yeniden hesap gerekir).
"""
import re

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, PatternFill
from openpyxl.worksheet.properties import PageSetupProperties

import cagkan_deger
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
KIRA_TAHMIN = ["ARTMS", "CITAS", "EKOS", "KIMMR", "MEDTR", "RODRG", "TNZTP", "TSGYO"]   # elle; kuralla tahmin edilenler x["kira_tahmin"]
FAIZ_YOK = ["ALFAS", "BASGZ", "CLEBI", "MARBL", "NTGAZ", "PNSUT", "SKYLP", "TATGD", "TBORG", "YKSLN"]
FAIZ_ICI = ["DOFER", "ETILR", "NETGL", "YEOTK"]    # faizi işletme nakdinin içinde gösterdiği rapordan görülenler (girdi.csv'de işaretsiz)
IMTIYAZ = ["ARASE", "ENJSA", "VEYAS"]
KIRA_CFO_ICINDE = ["CITAS", "KIMMR", "RODRG", "TMSN", "TNZTP"]    # kira, işletme nakdinden önceden düşülmüş: geri eklenip tek sütunda düşülür
# Kasadaki paranın enflasyon kaybını ayrı satırda göstermeyenler: kayıp işletme nakdinin içinde kalıyor
KASA_ICINDE = ("ADESE AKSUE ARFYE AYES BNTAS BRMEN DURDO EFOR EPLAS ERBOS ESCOM GOLDA IMASM KCAER KONKA KPEKS KRTEK LUKSK NIBAS "
               "ONRYT PENGD REEDR SAMAT SANEL SELVA SOKE SUMAS TGSAS ULUUN").split()
# 2025 yıllık amortisman ilk 9 aydakine eşit ya da küçük ve kârdan düşülen amortismanla aynı olduğu dipnotlardan görülemedi: son çeyreğin
# FAVÖK'ü eksik olabilir. ASUZU BEYAZ EDATA EMNIS ETILR GRSEL IHEVA RYGYO'da gider dipnotları nakit akışındaki rakamı doğruluyor, FAVÖK doğru
AMORTISMAN = ("BINBN IHGZT IMASM ISSEN PAPIL REEDR RODRG SANEL SELVA TUCLK").split()

NOT = {
    **{k: "2026/9 bilançosu yok, 2026/6 kullanıldı" for k in HAZIRAN},
    **{k: "2026/9 bilançosu yok, 31.08.2026 kullanıldı" for k in AGUSTOS},
    **{k: "2026/9 bilançosu yok, 31.10.2026 kullanıldı" for k in EKIM},
    **{k: "Özel hesap dönemi, bilanço 30.09.2026" for k in OZEL_EYLUL},
    "DOCO": "Özel hesap dönemi, bilanço 30.09.2026 (euro)",
    "KRDMD": "KRDMA ve KRDMB dahil, her grup kendi fiyatıyla",
    "MARBL": "Kira eksik olabilir",
    **{k: "Kira yükümlülüğü zaten net borcun dışında" for k in t.NET_BORC_DISI},
    "MEGMT": "Kirası net borcun dışında, ödemesi açıklanmamış; 2025 raporundaki kur farkı satırı kasayla uyuşmuyor, FCF daha düşük olabilir",
    "TCELL": "Net borç KAP'tan; Evo 40.686 gösteriyor",
    **{k: "Yatırıma imtiyaz (şebeke) yatırımları dahil" for k in IMTIYAZ},
    # Satışa ya da brüt kâra yazılan, nakit olmayan değer artışı
    "ATATP": "FAVÖK'ün 3.691 mn'si yatırımlarının değer artışı, nakit değil; onsuz FD/FAVÖK 13,8",
    "ESCOM": "FAVÖK yatırımlarının değer artışından, nakit değil; onsuz eksi",
    "YAPRK": "FAVÖK'ün 232 mn'si hayvanlarının değer artışı, nakit değil; onsuz FD/FAVÖK 75",
    # Faizi yazmayan ortak borcu: işletme nakdinde bırakıldı
    "MANAS": "2026'da ortaklardan 616 mn borç girdi; onsuz FCF eksi",
}

DUZELTME = [d for d in t.csv_satir(m.DUZELTME) if not d["alan"].endswith(("fy24", "fy23"))]    # 2023-24 yalnız dört koşulda kullanılıyor
KASA_FARKI = r"kasadaki değişim"        # nakit akış bölümlerinin işareti karışık raporlar
# duzeltme.csv'deki nedenler: (ad, kaynak metninde aranan, açıklama). Bir şirket birkaç grupta olabilir; hiçbirine uymayan sonuncuya girer
NEDEN = [
    ("Halka arz izahnamesi", r"izahname", "Yeni halka arz olanların 2025 yılı, izahnamenin ekindeki denetlenmiş yıllık rapordan alındı. Evo'da bu yılın "
                                          "vergi, kıdem ya da kira ödemesi eksik."),
    ("Kasadaki değişim", KASA_FARKI, "Raporda nakit akış satırlarının işareti karışık ya da dönem başı kasa yanlış. İşletme nakit akışı, kasanın dönem başı ve "
                                     "sonu arasındaki farktan bulundu; FCF yaklaşık."),
    ("Kasanın enflasyon kaybı", r"kasanın enflasyon kaybı dönem|enflasyondan kazanmış", "Rapordaki \"kasanın enflasyon kaybı\" satırı dönem başındaki kasayla uyuşmuyor; "
                                "fark işletme nakit akışına karışmış. Kayıp bütün dönemlerde dönem başı kasaya göre hesaplandı."),
    ("Enflasyon etkisi satırı", r"enflasyon etkisi satırı nakit değil", "Yatırım ya da finansman bölümündeki \"enflasyon etkisi\" satırı nakit hareketi değil; "
                                                                      "işletme nakit akışına taşındı."),
    ("2025 son çeyreği", r"ilk hâli", "Son çeyrek = 2025 − 2025 ilk 9 ay. Bu şirketler 2025'in ilk 9 ayını 2026/9 raporunda değiştirerek yazmış; 2025 yıllık "
                                     "raporları ise ilk yayımlanan hâle göre. İlk 9 ay, ilk yayımlanan rapordan alındı ve 2026 alım gücüne çevrildi."),
    ("Yeri değişen kalemler", r"bölüme göre alındı|bölümlere göre düzel|yıllık rapora göre taşındı|raporuna göre düzeltildi|hem işletme hem yatırım",
     "Faiz, temettü, fon ya da gayrimenkul alım satımı 2026/9 raporunda ve 2025 raporunda farklı bölümde; bütün dönemlerde aynı bölüme alındı."),
    ("Artı yazılan kira", r"kira satırı artı", "Raporda kira satırı ödeme değil, kira borcundaki artış. Nakit girişi olmadığı için işletme nakit akışına geri yazıldı."),
    ("Ters işaret", r"ters işaretli|çevrildi|eksi yazılmış|artı yazılmış", "Raporda faiz, satış ya da amortisman satırının işareti ters; düzeltildi."),
    ("Başka bölüme yazılan vergi", r"vergi ödemesi", "Ödenen vergi yatırım ya da finansman bölümüne yazılmış; işletme nakit akışından düşüldü."),
    ("Geri eklenmeyen faiz ve kur farkı", r"geri eklenmemiş|geri eklenmiş", "Dönem kârından düşülen faiz ya da kur farkı bir raporda işletme nakit akışına "
                                         "geri eklenmiş, öbüründe eklenmemiş; bütün dönemlerde aynı hâle getirildi."),
    ("Yıl sonunda küçülen kalem", r"ilk 9 aydakinden küçük|kira ödemesi ayrı gösterilmiyor", "2025 yıllık raporda yatırım ya da kira ödemesi ilk 9 aydakinden küçük; "
                                  "aradaki fark yıllık raporda işletme nakit akışının içinde. Dönemler aynı hâle getirildi."),
    ("Borçla uyuşmayan kredi ya da kira", r"kredi bakiyesi|kira borcunun hareketinden", "Nakit akışındaki kredi ya da kira satırı bilançodaki borcun hareketiyle "
                                          "uyuşmuyor; fark işletme nakit akışına karışmış, düzeltildi."),
    ("Nakit olmayan satır", r"nakit hareketi değil", "Birleşme etkisi, yedek, azınlık payı gibi satırlar yatırım ya da finansman bölümüne yazılmış; karşılığı işletme nakit "
                            "akışına karışmış, düzeltildi."),
    ("Eksik amortisman", r"amortisman dipnotlardan", "Nakit akış tablosunda amortisman satırı yok; Evo'nun FAVÖK'ü bu yüzden amortismansız. Amortisman, raporun "
                         "dipnotlarından alınıp FAVÖK'e eklendi."),
    ("Raporun kendi rakamı", r"", "Evo'nun ya da KAP tablosunun rakamı eksik, netleştirilmiş ya da raporla tutmuyor; şirketin raporundaki rakam alındı."),
]


def neden_gruplari():
    """{neden: şirketler}. "Aynı satır", "aynı rapor" gibi satırlar şirketin bir önceki satırının nedenini alır"""
    grup, son = {ad: set() for ad, _, _ in NEDEN}, {}
    for d in DUZELTME:
        yazi = d["kaynak"].lower().replace("i\u0307", "i")
        bulunan = [ad for ad, ara, _ in NEDEN[:-1] if re.search(ara, yazi)]
        if not bulunan:
            bulunan = son[d["kod"]] if yazi.startswith("aynı") and d["kod"] in son else [NEDEN[-1][0]]
        son[d["kod"]] = bulunan
        for ad in bulunan:
            grup[ad].add(d["kod"])
    return grup


# 2025 son çeyreğinde rapordaki kredi hareketi ile bilançodaki borcun değişimi tutmuyor; nedeni raporlardan bulunamadı
KREDI_FARKI = ("AKFYE ASTOR BALSU BESLR BSOKE BUCIM CEMZY DGNMO DITAS DYOBY EDIP EGEEN EGPRO EGSER EMKEL EUPWR EUREN FZLGY GEDZA GESAN GLRMK HATSN HKTM "
               "ISKPL IZFAS KBORU KENT KOCMT KRDMD KZBGY LKMNH MRSHL OBAMS REEDR RYGYO RYSAS SKTAS SRVGY TKNSA TTKOM ULKER ULUSE VBTYZ YYLGD ZEDUR").split()

EK_NOT = [      # NOT'a eklenir; bir şirkette birden çok olabilir
    ("2025 son çeyrek kirası tahmini", KIRA_TAHMIN),
    ("İşletme nakdi kasadaki değişimden hesaplandı, FCF yaklaşık", sorted({d["kod"] for d in DUZELTME if re.search(KASA_FARKI, d["kaynak"].lower())})),
    ("Kur çevrim farkı iki raporda farklı bölümde, FD/FCF yaklaşık", ["A1YEN"]),
    ("Şirket 2025 rakamlarını enflasyona göre güncellememiş", ["PKENT"]),
    ("Aralık 2026 bedellisinden gelen 1.484 mn net borçtan düşüldü", ["BUCIM"]),
    ("Kasanın enflasyon kaybı işletme nakdinin içinde, FCF o kadar düşük", KASA_ICINDE),
    ("2025 son çeyreğinde amortisman yok gibi, FAVÖK düşük görünebilir", AMORTISMAN),
    ("Şirketin kendi \"Düzeltilmiş FAVÖK\"ü kullanıldı", ["AKFIS"]),
    ("2025 son çeyreğinin kredi hareketi bilançodaki borçla tam uyuşmuyor, FCF yaklaşık", KREDI_FARKI),
    ("Kasa ve kredi bakiyesinden hesaplanırsa FD/FCF 5,8 ile 9 arası", ["KCAER"]),
    ("2025 son çeyrek kirası eksik görünüyor, tam olsa FD/FCF 4 ile 5 arası", ["MOPAS"]),
    ("2025 nakit akışı bilanço farklarından yazılmış, FCF'ye güvenilmez", ["RUBNS"]),
    ("Şirket alımı ilk 9 ayda 503, 2025 yılının tamamında 331 mn yazılmış, FCF yaklaşık", ["OFSYM"]),
]
SON_NOT = ("Rakamı düzeltildi (Düzeltmeler sayfası)", {d["kod"] for d in DUZELTME})

# İşletme nakdinin içinde bırakılan kalem (12 ay). FCF'in en az %10'u kadarsa Not'a, o kalem olmadan çıkan FD/FCF ile yazılır
ICINDE = t.csv_satir(m.GIRDI.with_name("isletme_ici.csv"))
ONSUZ = [("FRMPL", -139.22, "FCF'in 139 mn'si ortağa borç artışı, onsuz"),
         ("GOKNR", 1029.0, "2026/9 raporunda 1.029 mn finansman gideri işletme nakdine geri eklenmemiş, eklenirse")]


def onsuz(x):
    """[(FCF'e eklenecek tutar, not metni)]: fon alım satımı, temettü ve elle yazılanlar"""
    a = [(v, ad) for k, v, ad in ONSUZ if k == x["k"]]
    for d in ICINDE:
        if d["kod"] != x["k"]:
            continue
        e = m.sayi(d["cur"]) + m.sayi(d["fy25"]) - m.sayi(d["prev"])
        if x["fd"] <= 0 or abs(e) < max(1.0, 0.1 * abs(x["fcf"])) or max(x["fcf"], x["fcf"] - e) <= 0:
            continue
        if d["kalem"] == "temettü":
            ad = f"FCF'ten {bin_ayir(-e)} mn temettü de düşülmüş, onsuz"
        elif e < 0:
            ad = f"FCF'ten {bin_ayir(-e)} mn fon alımı düşülmüş, onsuz"
        elif e < x["fcf"]:
            ad = f"FCF'in {bin_ayir(e)} mn'si fon satışı, onsuz"
        else:
            ad = f"FCF fon satışından geliyor ({bin_ayir(e)} mn), onsuz"
        a.append((-e, ad))
    return a


def sayi_yaz(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def topla(*p):
    """Sabitlerden formül: topla(5, -3) -> 5-3"""
    s = "".join(("+" if x >= 0 else "") + sayi_yaz(x) for x in p)
    return s.lstrip("+")


def ceyrek(c, f, p, ay=0):
    """Güncel + max(0, 2025 yıllık - önceki yıl aynı dönem). ay: son çeyrek tahmin ediliyorsa iki dönemin küçüğü kaç aylık"""
    if ay:
        return f"={topla(c)}+MIN({sayi_yaz(c)},{sayi_yaz(p)})*{12 - ay}/{ay}"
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
    p += [n for n, it in EK_NOT if k in it or n == EK_NOT[0][0] and x["kira_tahmin"]]
    for v, ad in onsuz(x):
        o = x["fcf"] + v
        p.append(f"{ad} " + (f"FD/FCF {x['fd'] / o:.1f}".replace(".", ",") if o > 0 else "FCF eksi"))
    if x["fd"] > 0 and diger > 0.05 * x["fd"] and k != "MEGMT":
        p.append(f"Net borca girmeyen {bin_ayir(diger)} mn finansal borç var")
    if x["kredi"]:
        p.append(f"{bin_ayir(x['kredi'])} mn faizli ortak kredisi borç sayıldı")
    if azinlikla(x):
        p.append(f"Azınlık payı eklenirse FD/FCF {azinlikla(x)}")
    if k in SON_NOT[1]:
        p.append(SON_NOT[0])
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
                girdi("Kira ödemesi", ceyrek(*x["kira_uc"], ay=x["kira_tahmin"]))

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
    faiz_ici = [x["k"] for x in out if rows[x["k"]]["faiz_cfo_icinde"] or rows[x["k"]]["faiz_finansmanda_da"] or x["k"] in FAIZ_ICI]
    icinde = {x["k"] for x in out}
    ortak, kredili = t.csv_oku(t.ORTAK), sorted((x for x in out if x["kredi"]), key=lambda x: -x["kredi"])
    assert {x["k"] for x in kredili} == set(ortak)
    diger = ", ".join(f"{k} {bin_ayir(v)}" for k, v in m.DIGER_YUK.items() if k in icinde)
    s = lambda ad: f"'{ws.parent.worksheets[0].title}'!${H[ad]}${BAS + 1}:${H[ad]}${son}"
    grup = neden_gruplari()
    icerde = lambda kalem: [d["kod"] for d in ICINDE if d["kalem"] == kalem and d["kod"] in icinde]
    tahmin = [x["k"] for x in out if x["kira_tahmin"]]
    assert not set(tahmin) & set(KIRA_TAHMIN)

    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 125
    m.koy(ws, 1, 1, "EUR/TL, 24.12.2026")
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
                                  "alımları; raporda ayrı yazılan imtiyaz yatırımları dahil. Satış gelirleri düşülmedi. Duran varlık için "
                                  "verilen avanslar raporda ayrı satırda olduğu için dahil değil (büyük olanlar: ASTOR, EREGL, FROTO, ISDMR, LMKDC, MPARK)."),
            ("Son 12 ay", "2026 ilk 9 ay + 2025 − 2025 ilk 9 ay; üç rakam hücredeki formülde yazılı. Kira ve yatırımda 2025 son "
                          "çeyreği eksi çıkarsa 0 alındı (tahmin edilen kiralar aşağıda)."),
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
            (f"2025 son çeyreği tahmini ({len(tahmin) + len(KIRA_TAHMIN)})", "Yıllık raporda kira ödemesi yazılmamış ya da ilk 9 aydakinden az. Son çeyrek, 2026 ve 2025'in ilk 9 "
             "ayındaki ödemelerden küçük olanın üçte biri sayıldı: " + kod(tahmin) + ". Dipnotlardan tek tek hesaplanan: " + kod(KIRA_TAHMIN) + "."),
            ("Kira faizi bulunamayan", kod(FAIZ_YOK) + ". Kira ödemesi yalnız anapara, yani eksik."),
            ("Son çeyrek kirası 0 alınan", kod(x["k"] for x in out if x["ceyrek_yok"] and x["k"] not in KIRA_TAHMIN)
             + ". 2025 raporlarında kira ödemesi yazılmamış."),
            (kod(biten), "Bilanço gününde kira yükümlülüğü kalmamış; son 12 ayda ödenen kira düşüldü."),
            (kod(t.NET_BORC_DISI), "Kira yükümlülüğü net borcun dışında olduğu için FD'den ayrıca düşülmedi."),
            (", ".join(KIRA_CFO_ICINDE), "Kiranın tamamı ya da bir kısmı işletme nakit akışından zaten düşülmüş. İki kez düşülmesin diye nakit akışına geri eklendi."),
        ]),
        (f"Düzeltilen rakamlar ({len(SON_NOT[1])} şirket)", [
            ("", "Şirketin raporuyla tutmayan ya da dönemden döneme farklı yere yazılan rakamlar düzeltildi. Hepsi eski hâli, yenisi ve kaynağıyla "
                 "Düzeltmeler sayfasında. Nedenleri (bir şirkette birkaçı birden olabilir):"),
            *[(f"{ad} ({len(grup[ad])})", f"{metin} " + kod(grup[ad]) + ".") for ad, _, metin in NEDEN],
            (kod(IMTIYAZ), "Yatırım harcamasına imtiyaz (dağıtım şebekesi) yatırımları eklendi."),
            ("THYAO", "Evo'nun yatırım satırındaki finansal yatırım alımları çıkarıldı."),
            ("PLTUR", "Filo alım ve satımları, şirketin raporundaki gibi işletme nakit akışının içinde. Evo bunları yatırımda gösteriyor."),
            ("PKENT", "Şirket 2026/9 raporunda 2025 rakamlarını enflasyona göre güncellememiş; 2025 yılı da güncellenmeden alındı."),
            ("BUCIM", "Pay sayısı Aralık 2026'daki bedelli sonrası olduğu için kasaya giren 1.484 mn net borçtan düşüldü."),
        ]),
        ("İşletme nakit akışının içinde bırakılanlar", [
            ("", "Şirketler bu kalemleri farklı bölümlerde gösteriyor; raporlardaki yeri değiştirilmedi."),
            (f"Fon alım satımı ({len(icerde('fon'))})", "Fon ve benzeri finansal yatırımların alımı FCF'i düşürür, satışı artırır. Fonun kâğıt üstündeki değer artışı alım sayılmadı. FCF'in en az %10'u kadar olanlarda onsuz oran "
             "Not sütununda. " + kod(icerde("fon")) + "."),
            (f"Temettü ({len(icerde('temettü'))})", "Ödenen temettü de düşülmüş. " + kod(icerde("temettü")) + "."),
            (f"Kasanın enflasyon kaybı ({len(KASA_ICINDE)})", "Kasadaki paranın enflasyon kaybını ayrı satırda göstermiyorlar; FCF o kadar düşük görünür. " + kod(KASA_ICINDE) + "."),
        ]),
        ("FAVÖK", [
            (f"Amortismanı eksik görünen ({len(AMORTISMAN)})", "2025 yıllık amortisman, ilk 9 aydakine eşit ya da küçük ve gider dipnotlarından doğrulanamadı; son çeyreğin FAVÖK'ü düşük olabilir. " + kod(AMORTISMAN) + "."),
            ("AKFIS", "Şirketin raporda açıkladığı \"Düzeltilmiş FAVÖK\" kullanıldı."),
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


KALEM = {"cfo": "İşletme nakit akışı", "yat": "Yatırım harcaması", "kira": "Kira ödemesi", "favok": "FAVÖK", "net": "Net borç"}
DONEM = {"cur": "Son bilanço dönemi", "prev": "Geçen yıl aynı dönem", "fy25": "2025 yıllık", "ttm": "Son 12 ay", "borc": "Bilanço günü"}


def duzeltme_sayfasi(ws):
    """duzeltme.csv, şirket şirket: eski rakam, kullanılan rakam, fark, neden"""
    m.koy(ws, 1, 1, f"Düzeltilen rakamlar: {len(SON_NOT[1])} şirket, {len(DUZELTME)} rakam", m.BASLIK)
    m.koy(ws, 2, 1, "Tutarlar milyon TL, son bilanço tarihinin alım gücüyle. Nedenlerin özeti Açıklama sayfasında.")
    m.baslik_satiri(ws, BAS, ["Kod", "Rakam", "Dönem", "Evo / KAP tablosu", "Kullanılan", "Fark", "Neden ve kaynak"], [8, 20, 21, 13, 13, 12, 120])
    for j in (4, 5, 6):
        ws.cell(BAS, j).alignment = Alignment(wrap_text=True, vertical="center", horizontal="right")
    ws.cell(BAS, 7).alignment = Alignment(vertical="center", horizontal="left", indent=1)
    for i, d in enumerate(sorted(DUZELTME, key=lambda d: d["kod"]), BAS + 1):
        ad, donem = d["alan"].split("_")
        isaret = -1 if ad == "kira" else 1      # kira.csv'de ödeme eksi
        ust = Alignment(vertical="top")
        m.koy(ws, i, 1, d["kod"], hizala=ust)
        m.koy(ws, i, 2, KALEM[ad], hizala=ust)
        m.koy(ws, i, 3, DONEM[donem], hizala=ust)
        eski = m.sayi(d["evo"])
        m.koy(ws, i, 4, None if eski is None else isaret * eski, m.GIRDI_F, m.MN, ust)
        m.koy(ws, i, 5, isaret * m.sayi(d["deger"]), m.GIRDI_F, m.MN, ust)
        m.koy(ws, i, 6, f"=E{i}-D{i}", m.NORMAL, m.MN, ust)
        m.koy(ws, i, 7, d["kaynak"], hizala=Alignment(wrap_text=True, vertical="top", horizontal="left", indent=1))
        ws.row_dimensions[i].height = 13.5 * (1 + len(d["kaynak"]) // 122)
    ws.freeze_panes = f"B{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:G{BAS + len(DUZELTME)}"
    ws.print_title_rows = f"{BAS}:{BAS}"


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
    """Çalışma kitabı (ana tablo, iki adil değer sayfası, düzeltmeler, açıklama), sıralı şirket listesi ve son satır no"""
    rows, _ = m.oku()
    out, holding, disarida = t.tara()
    out.sort(key=lambda x: (x["fd_fcf"] is None, x["fd_fcf"] or 0, x["fd_favok"] is None, x["fd_favok"] or 0, x["k"]))

    # Sabit listeler veriyle tutmalı
    farkli = {x["k"] for x in out if rows[x["k"]]["son_donem"] != "202609"}
    assert farkli == set(HAZIRAN + AGUSTOS + EKIM + OZEL_EYLUL), farkli ^ set(HAZIRAN + AGUSTOS + EKIM + OZEL_EYLUL)
    icinde = {x["k"] for x in out}
    for ad, it in [("NOT", NOT), *EK_NOT, SON_NOT, ("ONSUZ", [k for k, _, _ in ONSUZ])]:
        assert set(it) <= icinde, (ad, set(it) - icinde)

    wb = openpyxl.Workbook()
    ana, duz, acik = wb.active, wb.create_sheet("Düzeltmeler"), wb.create_sheet("Açıklama")
    ana.title = "FD-FAVÖK-FCF"
    son = liste_sayfasi(ana, out, rows)
    duzeltme_sayfasi(duz)
    aciklama_sayfasi(acik, out, holding, disarida, rows, son)
    deger, hesap = cagkan_deger.sayfalar(wb, out, rows, H, BAS, son, KUR, bolum_yaz)
    for ws in (ana, deger, hesap, duz, acik):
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
