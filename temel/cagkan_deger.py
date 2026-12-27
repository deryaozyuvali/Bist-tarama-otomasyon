"""Adil değer Excel'i: bütün evren için hisse başına üç değer (Rasyo, Nakit akışı, DCF).

Çıktı: results/temel/2026-12-24/Cagkan_Adil_Deger.xlsx (sonrasında yeniden hesap gerekir). FD/FCF Excel'inden ayrı dosyadır: kullanıcı
Excel'leri ayrı ayrı istiyor. Sayfaları: "Adil değer" (sonuçlar), "Adil değer hesabı" (girdiler ve formüller), "Açıklama".
Çağkan formül vermiyor, yalnız bu yöntemlerden söz ediyor: varsayımlar bu çalışma için seçildi, bütün şirketlerde aynı.
- Rasyo: 5 yıllık ortanca FD/FAVÖK (Evo) x son 12 ayın FAVÖK'ü - net borç. Evo'nun çarpanı kirayı düşmediği için burada da düşülmez.
- Nakit akışı: üç 12 aylık FCF'in (Ekim 2023 - Eylül 2026) ortalaması x 10 - kira hariç net borç + ek kalemler. İşletme nakdinin içindeki
  fon alım satımı ortalamadan çıkarılır: net borç ve ek kalemler fonları zaten sayıyor.
- DCF: (faaliyet kârı - banka ve kart komisyonu) x (1 - vergi) / reel getiri, Aralık 2026 parasıyla - net borç + ek kalemler. Büyüme yok.
- Ek kalemler: iştirakler + uzun vadeli finansal yatırımlar - azınlık payı - diğer finansal borçlar, bilanço değeriyle.
Girdi: ham/cagkan/deger_girdi.csv (kaynak sütunu elle değiştirilenleri yazar); fiyat, borç, FAVÖK ve FCF cagkan_tarama.py'den (FD/FCF
Excel'indekiler), burada mavi girdi olarak yazılır: FD/FCF tarafında bir rakam değişirse bu dosya da yeniden üretilir.

deger_girdi.csv'nin Evo kaynakları (yeni çeyrekte yenilenecekler):
- carpan, gun, gun_poz: hisse_senedi_tarihsel_carpanlar.fd_favok, son 5 yıl; ortanca yalnız FAVÖK'ün artı olduğu günlerden
- efk, efk25, efk24: hisse_finansal_tablolari_gelir_tablosu_kalemleri.try_ttm (brüt kâr ve faaliyet giderleri; amortisman hariç)
- istirak, fin_yatirim, diger_borc: bilanço kalemleri (özkaynak yöntemiyle değerlenenler, iştirakler, uzun vadeli finansal yatırımlar, diğer yükümlülükler)
- fcf25, fcf24: nakit_gecmis.csv'deki pencere kuralıyla (cagkan_dort_kosul.pencere); ort_kur: 12 ayın TL satışı / döviz satışı
- komisyon: KAP raporlarının finansman gideri dipnotu
- fcf_fon: fon alım satımının yıllık ortalaması (+ satış, - alım). 2026 ve 2025 isletme_ici.csv'den, 2024 KAP'ın 2025/12 tablosunun önceki yıl sütunundan;
  kâra yazılıp nakit akışında geri çıkarılmamış fon kazancı da katılır. Satır yalnız değer artışının karşılığıysa (ATATP) çıkarılmaz
"""
import re

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment

import cagkan_excel as e
import cagkan_fd_fcf as m
import cagkan_tarama as t

CIKTI = e.CIKTI.with_name("Cagkan_Adil_Deger.xlsx")
GIRDI = m.GIRDI.with_name("deger_girdi.csv")
CARPAN, REEL, VERGI = 10, 0.10, 0.25
ENFLASYON = {2026: 0.30, 2027: 0.25, 2028: 0.20}        # beklenti
TUFE_2025 = 3513.87                                     # Aralık 2025
TUFE = {"30.06.2026": 4137.93, "31.08.2026": 4289.23, "30.09.2026": 4368.35, "31.10.2026": 4481.04}
USD_TL = 51.6138                                        # 24.12.2026; avro m.EUR_TL
KRDMD_FIYAT = 33.46                                     # FD/FCF Excel'inde üç pay grubu tek satırda

# Rasyo, 5 yıllık ortanca çarpan kullanılabiliyorsa hesaplanır
GUN_EN_AZ, CARPAN_EN_COK = 250, 30
AMORTISMANSIZ = {"ERBOS", "KRTEK", "PKENT", "USAK", "YAYLA"}    # Evo'nun geçmiş çarpanı amortismansız FAVÖK'le
DEGER_ARTISI = {"ATATP", "ESCOM"}                               # satışına yatırımlarının değer artışını yazanlar
GAYRIMENKUL = re.compile(r"gayrimenkul", re.I)
GAYRIMENKUL_DEGIL = {"BASGZ", "GSDDE"}                          # doğalgaz dağıtımı, gemi işletmesi

OZEL = {
    "AEFES": "Rusya'daki bira işi (bilançoda 62.391 mn) geçici yönetimde, eklenmedi; eklense hisse başına 10,5 TL artardı",
    "ATATP": "Satışa yazılan 3.691 mn yatırım değer artışı faaliyet kârından çıkarıldı",
    "ESCOM": "Satışının tamamı yatırımlarının değer artışı; bilançodaki yatırımları hisse başına 6,6 TL",
    "MCARD": "Fon alımının 2024 kısmı bilinmiyor, Nakit akışı değeri kaba",
    "MPARK": "Hastane yatırımları sürdüğü için nakit akışı düşük",
    "ULUUN": "Net nakdinin karşılığında 27.958 mn ticari borç var, değerler o yüzden yüksek çıkıyor",
    "YAPRK": "Faaliyet kârının neredeyse tamamı hayvanlarının değer artışı, nakit değil",
}

BAS = e.BAS                     # başlık satırı
SONUC = [("Kod", 8), ("Şirket", 44), ("Kapanış 24.12.2026 (TL)", 12), ("Rasyo", 11), ("Nakit akışı", 11), ("DCF", 11),
         ("En düşüğün fiyata farkı", 12), ("Not", 95)]
HESAP = [("Kod", 8), ("Kapanış (TL)", 11), ("Pay sayısı (mn)", 11), ("Net borç", 11), ("Kira yükümlülüğü", 13),
         ("FAVÖK", 11), ("5 yıllık ortanca FD/FAVÖK", 12), ("Rasyo (TL)", 11),
         ("FCF, son 12 ay", 11), ("FCF, 12 ay 2025/9", 11), ("FCF, 12 ay 2024/9", 11),
         ("FCF'ten düşülen kart komisyonu", 13), ("FCF'ten çıkarılan fon alım satımı", 13), ("Ortalama FCF", 11),
         ("Azınlık payı", 11), ("İştirakler", 11), ("Uzun vadeli finansal yatırımlar", 13), ("Diğer finansal borçlar", 11),
         ("Ek kalemler", 11), ("Nakit akışı (TL)", 11),
         ("Faaliyet kârı", 11), ("Banka ve kart komisyonu", 11), ("Bilanço", 11), ("12 ayın ortalama kuru", 11),
         ("Aralık 2026 katsayısı", 11), ("DCF (TL)", 11)]
SH = {ad: openpyxl.utils.get_column_letter(i) for i, (ad, _) in enumerate(SONUC, 1)}
HH = {ad: openpyxl.utils.get_column_letter(i) for i, (ad, _) in enumerate(HESAP, 1)}
TL = "#,##0.00"
DUSULEN, FON = "FCF'ten düşülen kart komisyonu", "FCF'ten çıkarılan fon alım satımı"


def oku():
    return {k: {a: (v if a in ("kod", "bilanco", "kaynak") else m.sayi(v)) for a, v in r.items()} for k, r in t.csv_oku(GIRDI).items()}


def carpan_neden(k, g):
    """5 yıllık ortanca çarpan neden kullanılamıyor; kullanılabiliyorsa None"""
    gun, poz = m.z(g["gun"]), m.z(g["gun_poz"])
    if k in AMORTISMANSIZ:
        return "geçmiş çarpanı amortismansız FAVÖK'le hesaplanmış"
    if k in DEGER_ARTISI:
        return "geçmiş çarpanı yatırımlarının değer artışını içeriyor"
    if gun < GUN_EN_AZ:
        return "borsada bir yıllık çarpan geçmişi yok"
    if poz < GUN_EN_AZ or poz < gun / 2 or not g["carpan"]:
        return "son 5 yılın çoğunda FAVÖK'ü eksi"
    if g["carpan"] > CARPAN_EN_COK:
        return "geçmişte FAVÖK'ü sıfıra yakın, çarpanı anlamsız"
    return None


def katsayi(g):
    """Faaliyet kârını Aralık 2026 parasına getirir"""
    if g["ort_kur"]:
        return (USD_TL if g["bilanco"] == "USD" else m.EUR_TL) / g["ort_kur"]
    return TUFE_2025 * (1 + ENFLASYON[2026]) / TUFE[g["bilanco"]]


def hesapla(x, g):
    k, z = x["k"], m.z
    pay = x["pd"] / (KRDMD_FIYAT if k == "KRDMD" else x["fiyat"])
    fcf = [v for v in (x["fcf"], g["fcf25"], g["fcf24"]) if v is not None]
    ort = sum(fcf) / len(fcf) - z(g["fcf_komisyon"]) - z(g["fcf_fon"])
    istirak = z(g["istirak"]) + z(g["fin_yatirim"])
    ek = istirak - max(0, z(x["azinlik"])) - z(g["diger_borc"])
    efk = g["efk"] * (m.EUR_TL if k == "DOCO" else 1)
    kar = (efk - z(g["komisyon"])) * (1 - VERGI)
    neden = carpan_neden(k, g)
    rasyo = None if neden or x["favok"] <= 0 else (g["carpan"] * x["favok"] - x["net_borc"] + (z(g["fin_yatirim"]) if k == "TCELL" else 0)) / pay
    nakit = None if ort <= 0 else (ort * CARPAN - (x["net_borc"] - z(x["borc"])) + ek) / pay
    dcf = None if kar <= 0 else (kar / REEL * katsayi(g) - x["net_borc"] + ek) / pay
    return dict(pay=pay, fcf=fcf, ort=ort, ek=ek, istirak=istirak, efk=efk, kar=kar, neden=neden, deger=[rasyo, nakit, dcf])


def fark(x, h):
    """Üç değerin en düşüğü / fiyat - 1; üçü birden yoksa None"""
    return None if None in h["deger"] else max(0, min(h["deger"])) / x["fiyat"] - 1


def notlar(x, g, h):
    k, p = x["k"], []
    ondalik = lambda v: f"{v:.1f}".replace(".", ",")
    rasyo, nakit, dcf = h["deger"]
    if rasyo is None:
        p.append("Rasyo yok: " + (h["neden"] if h["neden"] and x["favok"] > 0 else "FAVÖK eksi"))
    if nakit is None:
        yil = {1: "son 12 ay", 2: "iki yılın ortalaması", 3: "üç yılın ortalaması"}[len(h["fcf"])]
        fon, kom = m.z(g["fcf_fon"]), m.z(g["fcf_komisyon"])
        ne = "" if h["ort"] + kom + max(0, fon) <= 0 else "fon satışı çıkarılınca " if h["ort"] + kom <= 0 else "kart komisyonu düşülünce "
        p.append(f"Nakit akışı yok: {ne}{yil} eksi")
    if dcf is None:
        p.append("DCF yok: faaliyet kârı eksi" if h["efk"] <= 0 else "DCF yok: kart komisyonu faaliyet kârından büyük")
    if k in OZEL:
        p.append(OZEL[k])
    if x["gyo"]:
        p.append("Gayrimenkul şirketi: binalarının değeri hesapta yok")
    if nakit is not None and len(h["fcf"]) < 3:
        p.append({1: "Nakit akışı yalnız son 12 aydan", 2: "Nakit akışı iki yılın ortalaması"}[len(h["fcf"])])
    if nakit is not None and dcf is not None and h["ort"] > 2 * h["kar"]:
        p.append(f"Nakit akışı ortalaması kârının {ondalik(h['ort'] / h['kar'])} katı, sürmeyebilir")
    if dcf is not None and g["efk25"] is not None and g["efk24"] is not None and k not in DEGER_ARTISI:
        once = (g["efk25"] + g["efk24"]) / 2
        if once <= 0:
            p.append("Önceki iki yılda faaliyet kârı eksi")
        elif h["efk"] > 1.5 * once:
            p.append(f"Faaliyet kârı önceki iki yılın {ondalik(h['efk'] / once)} katı")
        elif h["efk"] < 0.5 * once:
            p.append("Faaliyet kârı önceki iki yılın yarısından az")
    enb = max([v for v in (nakit, dcf) if v is not None], default=0) * h["pay"]
    if enb > 0 and h["istirak"] > 0.5 * enb:
        p.append("Değerin yarısından fazlası iştirak ve yatırımlarının bilançodaki değeri")
    if g["bilanco"][:2] in ("30", "31") and g["bilanco"] != "30.09.2026":
        p.append(f"Bilanço {g['bilanco']}")
    return "; ".join(p) or None


def varsayim_yaz(ws, i):
    """Açıklama sayfasına değiştirilebilir hücreler; {ad: hücre adresi} döner"""
    m.koy(ws, i, 1, "Varsayımlar", m.KALIN).fill = m.DOLGU
    m.koy(ws, i, 2, "Mavi rakamlar değiştirilebilir, değerler kendiliğinden güncellenir. Bütün şirketlerde aynı.", m.NORMAL).fill = m.DOLGU
    adres = {}
    B = lambda ad: f"$B${adres[ad]}"
    satirlar = [
        ("carpan", "Nakit akışı çarpanı", CARPAN, "0.0"),
        ("reel", "İstenen reel getiri, yıllık", REEL, "0.0%"),
        ("vergi", "Kurumlar vergisi", VERGI, "0%"),
        *[(f"enf{y}", f"{y} enflasyonu (beklenti)", v, "0%") for y, v in ENFLASYON.items()],
        ("tufe25", "TÜFE, Aralık 2025", TUFE_2025, TL),
        *[(f"tufe{g}", f"TÜFE, {g}", v, TL) for g, v in TUFE.items()],
        ("usd", "USD/TL, 24.12.2026", USD_TL, "0.0000"),
        ("eur", "EUR/TL, 24.12.2026", m.EUR_TL, "0.0000"),
        *[(f"tl{y}", f"İstenen getirinin TL karşılığı, {y}", lambda y=y: f"=(1+{B('reel')})*(1+{B(f'enf{y}')})-1", "0.0%") for y in (2027, 2028)],
        ("son27", "Bugünkü 100 TL'nin karşılığı, 2027 sonu", lambda: f"=100*(1+{B('enf2027')})", "0"),
        ("son28", "Bugünkü 100 TL'nin karşılığı, 2028 sonu", lambda: f"=100*(1+{B('enf2027')})*(1+{B('enf2028')})", "0"),
    ]
    for ad, etiket, v, bicim in satirlar:
        i += 1
        adres[ad] = i
        formul = callable(v)
        m.koy(ws, i, 1, etiket)
        m.koy(ws, i, 2, v() if formul else v, m.NORMAL if formul else m.GIRDI_F, bicim, Alignment(horizontal="left"))
    return {ad: f"'{ws.title}'!$B${r}" for ad, r in adres.items()}, (adres["tufe30.06.2026"], adres["tufe31.10.2026"]), i


def aciklama_bolumleri(out, G, D):
    """Açıklama sayfasının yöntem ve uyarı bölümleri"""
    kod = lambda it: ", ".join(sorted(it))
    gyo = [x["k"] for x in out if x["gyo"]]
    kom = [x["k"] for x in out if G[x["k"]]["komisyon"]]
    kom_fcf = [x["k"] for x in out if G[x["k"]]["fcf_komisyon"]]
    duz24 = [x["k"] for x in out if "2024 işletme nakdi" in G[x["k"]]["kaynak"]]
    kur = [x["k"] for x in out if G[x["k"]]["ort_kur"]]
    fon = [x["k"] for x in out if G[x["k"]]["fcf_fon"]]
    neden = {}
    for x in out:
        if D[x["k"]]["neden"]:
            neden.setdefault(D[x["k"]]["neden"], []).append(x["k"])
    return [
        ("Yöntemler", [
            ("", "Çağkan formül vermiyor, yalnız bu üç yöntemden söz ediyor. Varsayımlar bu çalışma için seçildi."),
            ("Fiyat, borç, FAVÖK, FCF", "FD/FCF Excel'indeki rakamlar. Şirket raporuna göre düzeltilenlerin listesi o dosyanın Düzeltmeler sayfasında. "
                                        "FCF = işletme nakit akışı − yatırım − kira ödemesi. Net borçta kira yükümlülüğü de var."),
            ("Rasyo", "Son 5 yılın (25.12.2021 − 24.12.2026) ortanca FD/FAVÖK'ü × son 12 ayın FAVÖK'ü − net borç; pay sayısına bölünür. Çarpanlar Evo'dan "
                      "ve kira düşülmeden hesaplanmış, o yüzden burada da FAVÖK'ten kira, net borçtan kira yükümlülüğü düşülmedi. Ortanca, FAVÖK'ün artı olduğu "
                      f"günlerden; en az {GUN_EN_AZ} gün, günlerin en az yarısı ve ortanca en çok {CARPAN_EN_COK} olmak şartıyla."),
            ("Nakit akışı", "Son üç 12 aylık dönemin (Ekim 2023 − Eylül 2026) FCF ortalaması × 10 − kira hariç net borç + ek kalemler; pay sayısına bölünür. "
                            "10, FD/FCF taramasındaki sınırla aynı. Fona yatan para harcanmış, fon satışı kazanılmış sayılmadı; FD/FCF Excel'indeki FCF'te ikisi de duruyor."),
            ("DCF", "(Faaliyet kârı − banka ve kart komisyonu) × (1 − vergi) ÷ istenen reel getiri − net borç + ek kalemler; pay sayısına bölünür. Kârın bugünkü "
                    "düzeyde kaldığı, büyümediği, yatırımın amortisman kadar olduğu varsayıldı."),
            ("Enflasyon", "Hesap enflasyondan arındırılmış yapıldı. Faaliyet kârı bilanço tarihinden Aralık 2026'ya 2026 enflasyonuyla taşındı. 2027 ve 2028 enflasyonu "
                          "değeri değiştirmez, istenen getirinin TL karşılığını gösterir."),
            (f"Dövizle rapor edenler ({len(kur)})", "Faaliyet kârı 24.12.2026 kuruna, eski yılların nakit akışı son 12 ayın ortalama kuruna taşındı. " + kod(kur) + "."),
            ("Faaliyet kârı", "Brüt kâr − genel yönetim, pazarlama ve ar-ge giderleri. \"Esas faaliyetlerden diğer gelir ve giderler\" dahil değil."),
            ("Ek kalemler", "İştirakler + uzun vadeli finansal yatırımlar − azınlık payı − bilançodaki \"diğer finansal yükümlülükler\"; hepsi bilanço değeriyle. "
                            "FD/FCF Excel'inde bunlar FD'ye katılmıyor."),
            ("En düşüğün fiyata farkı", "Üç değerin en düşüğü ÷ 24.12.2026 kapanışı − 1. Üç yöntemden biri bile sonuç vermiyorsa boş."),
        ]),
        ("Dikkat", [
            ("Hedef fiyat değil", "Her şirkete aynı kural uygulandı. Büyüyen şirketin DCF'si düşük, kârı geçici olarak yükselen şirketinki yüksek çıkar."),
            ("Rasyo", "5 yılın ilk iki yılındaki bilançolar enflasyon muhasebesinden önce; o yılların çarpanları bugünküyle tam karşılaştırılamaz."),
            (f"Gayrimenkul şirketleri ({len(gyo)})", "Binalarının ve arsalarının değeri hesapta yok; yalnız kâr ve nakit akışı var. " + kod(gyo) + "."),
            (f"Banka ve kart komisyonu ({len(kom)})", "Finansman giderine yazılan banka, kart ve POS komisyonları piyasa değerinin %0,4'ünü geçiyorsa DCF'de faaliyet kârından düşüldü. "
             + kod(kom) + "."),
            (f"  Nakitten de düşülen ({len(kom_fcf)})", "Komisyonu nakit akış tablosunun finansman bölümünde ödeyenler: " + kod(kom_fcf) + "."),
            (f"Fon alım satımı çıkarılanlar ({len(fon)})", "Üç yılın ortalamasından. Tutar \"Adil değer hesabı\" sayfasında: artı satış, eksi alım. " + kod(fon)
             + ". FADE ve MCARD'ın 2024 rakamı bilinmiyor, sıfır alındı."),
            ("Vade farkı", "Satıcılara ödenen vade farkı faaliyet kârından düşülmedi."),
            *[(f"Rasyosu hesaplanmayan ({len(v)})", f"{n[0].upper()}{n[1:]}: {kod(v)}.") for n, v in sorted(neden.items(), key=lambda a: -len(a[1]))],
            ("Eski yılların nakit akışı", f"2024'te enflasyon satırları 2025 ve 2026'daki gibi ayıklandı ({len(duz24)} şirket: {kod(duz24)}). 2023'ün son çeyreği şirket raporlarıyla karşılaştırılmadı."),
            ("KRDMD", "Pay sayısı, üç pay grubunun toplam piyasa değerinin KRDMD fiyatına bölümü."),
            ("TCELL", "Evo'nun çarpanı uzun vadeli finansal yatırımları net borçtan düşüyor; Rasyo'da burada da düşüldü."),
        ]),
    ]


def hesap_sayfasi(ws, out, G, D, V, tufe):
    m.koy(ws, 1, 1, "Adil değer hesabı: girdiler ve formüller", m.BASLIK)
    m.koy(ws, 2, 1, "Tutarlar milyon TL. Siyah rakamlar formül, maviler girdi. Fiyat, net borç, kira yükümlülüğü, FAVÖK ve son 12 ayın FCF'i FD/FCF Excel'inden.")
    m.koy(ws, 3, 1, "Boş çarpan: 5 yıllık ortanca kullanılamıyor. Yöntemler ve varsayımlar Açıklama sayfasında.")
    m.baslik_satiri(ws, BAS, [ad for ad, _ in HESAP], [w for _, w in HESAP])
    for ad, j in zip(HH, range(1, len(HH) + 1)):
        ws.cell(BAS, j).alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if ad == "Kod" else "right")
    ws.row_dimensions[BAS].height = 42
    tufe_ad, tufe_v = (f"'Açıklama'!${s}${tufe[0]}:${s}${tufe[1]}" for s in "AB")
    for i, x in enumerate(out, BAS + 1):
        k, g = x["k"], G[x["k"]]
        c = lambda ad: f"{HH[ad]}{i}"

        def yaz(ad, v, font=m.NORMAL, bicim=m.MN, hizala=None):
            m.koy(ws, i, list(HH).index(ad) + 1, v, font, bicim, hizala)

        girdi = lambda ad, v, bicim=m.MN: yaz(ad, v, m.GIRDI_F, bicim)
        yaz("Kod", k, bicim=None)
        girdi("Kapanış (TL)", x["fiyat"], TL)
        girdi("Pay sayısı (mn)", round(D[k]["pay"], 6))
        for ad, alan_ in (("Net borç", "net_borc"), ("Kira yükümlülüğü", "borc"), ("FAVÖK", "favok"), ("FCF, son 12 ay", "fcf")):
            v = m.z(x[alan_])
            girdi(ad, f"={round(v / m.EUR_TL, 4)}*{V['eur']}" if k == "DOCO" else round(v, 4))
        if not carpan_neden(k, g):
            girdi("5 yıllık ortanca FD/FAVÖK", g["carpan"], "0.00")
        borc = f"({c('Net borç')}-{c('Uzun vadeli finansal yatırımlar')})" if k == "TCELL" else c("Net borç")
        yaz("Rasyo (TL)", f'=IF(OR({c("5 yıllık ortanca FD/FAVÖK")}="",{c("FAVÖK")}<=0),"",'
                          f'({c("5 yıllık ortanca FD/FAVÖK")}*{c("FAVÖK")}-{borc})/{c("Pay sayısı (mn)")})', bicim=TL)
        for ad, alan_ in (("FCF, 12 ay 2025/9", "fcf25"), ("FCF, 12 ay 2024/9", "fcf24"), (DUSULEN, "fcf_komisyon"), (FON, "fcf_fon"),
                          ("İştirakler", "istirak"), ("Uzun vadeli finansal yatırımlar", "fin_yatirim"),
                          ("Diğer finansal borçlar", "diger_borc"), ("Banka ve kart komisyonu", "komisyon")):
            if g[alan_] is not None:
                girdi(ad, g[alan_])
        yaz("Ortalama FCF", f"=AVERAGE({c('FCF, son 12 ay')}:{c('FCF, 12 ay 2024/9')})-{c(DUSULEN)}-{c(FON)}")
        if m.z(x["azinlik"]) > 0:
            girdi("Azınlık payı", round(x["azinlik"], 2))
        yaz("Ek kalemler", f"={c('İştirakler')}+{c('Uzun vadeli finansal yatırımlar')}-{c('Azınlık payı')}-{c('Diğer finansal borçlar')}")
        yaz("Nakit akışı (TL)", f'=IF({c("Ortalama FCF")}<=0,"",({c("Ortalama FCF")}*{V["carpan"]}-({c("Net borç")}-{c("Kira yükümlülüğü")})'
                                f'+{c("Ek kalemler")})/{c("Pay sayısı (mn)")})', bicim=TL)
        girdi("Faaliyet kârı", f"={g['efk']}*{V['eur']}" if k == "DOCO" else g["efk"])
        yaz("Bilanço", g["bilanco"], bicim=None, hizala=m.SAG)
        if g["ort_kur"]:
            girdi("12 ayın ortalama kuru", f"={V['eur']}" if k == "DOCO" else g["ort_kur"], "0.00")
        yaz("Aralık 2026 katsayısı", f'=IF({c("12 ayın ortalama kuru")}="",{V["tufe25"]}*(1+{V["enf2026"]})/INDEX({tufe_v},MATCH("TÜFE, "&{c("Bilanço")},{tufe_ad},0)),'
                                     f'IF({c("Bilanço")}="USD",{V["usd"]},{V["eur"]})/{c("12 ayın ortalama kuru")})', bicim="0.0000")
        kar = f"{c('Faaliyet kârı')}-{c('Banka ve kart komisyonu')}"
        yaz("DCF (TL)", f'=IF({kar}<=0,"",(({kar})*(1-{V["vergi"]})/{V["reel"]}*{c("Aralık 2026 katsayısı")}-{c("Net borç")}+{c("Ek kalemler")})/{c("Pay sayısı (mn)")})', bicim=TL)
    ws.freeze_panes = f"B{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:{HH['DCF (TL)']}{BAS + len(out)}"
    ws.print_title_rows = f"{BAS}:{BAS}"


def sonuc_sayfasi(ws, out, G, D):
    son = BAS + len(out)
    m.koy(ws, 1, 1, "Adil değer: hisse başına TL, üç yöntemle", m.BASLIK)
    m.koy(ws, 2, 1, "Rasyo: 5 yıllık ortanca FD/FAVÖK ile. Nakit akışı: üç yılın ortalama FCF'i ile. DCF: bugünkü faaliyet kârı hiç büyümeden sürerse. "
                    "Varsayımlar bütün şirketlerde aynı (Açıklama sayfası).")
    m.koy(ws, 3, 1, "Yeşil: üç değer de fiyatın üstünde. Boş: o yöntemle hesaplanamıyor, nedeni Not sütununda. 0,00: çıkan değer borcu karşılamıyor.")
    m.baslik_satiri(ws, BAS, [ad for ad, _ in SONUC], [w for _, w in SONUC])
    for j, ad in enumerate(SH, 1):
        yatay = "left" if ad in ("Kod", "Şirket", "Not") else "right"
        ws.cell(BAS, j).alignment = Alignment(wrap_text=True, vertical="center", horizontal=yatay, indent=int(ad == "Not"))
    ws.row_dimensions[BAS].height = 42
    alan = lambda ad: f"'Adil değer hesabı'!${HH[ad]}${BAS + 1}:${HH[ad]}${son}"
    sira = sorted(out, key=lambda x: (fark(x, D[x["k"]]) is None, -(fark(x, D[x["k"]]) or 0), x["k"]))
    for i, x in enumerate(sira, BAS + 1):
        k = x["k"]
        getir = lambda ad: f"INDEX({alan(ad)},MATCH($A{i},{alan('Kod')},0))"
        yaz = lambda ad, v, bicim=None, hizala=None: m.koy(ws, i, list(SH).index(ad) + 1, v, m.NORMAL, bicim, hizala)
        yaz("Kod", k)
        yaz("Şirket", x["unvan"])
        yaz("Kapanış 24.12.2026 (TL)", "=" + getir("Kapanış (TL)"), TL)
        for ad in ("Rasyo", "Nakit akışı", "DCF"):
            v = getir(f"{ad} (TL)")
            yaz(ad, f'=IF({v}="","",MAX(0,{v}))', TL, m.SAG)
        a, b = f"{SH['Rasyo']}{i}", f"{SH['DCF']}{i}"
        yaz("En düşüğün fiyata farkı", f'=IF(COUNT({a}:{b})=3,MIN({a}:{b})/{SH["Kapanış 24.12.2026 (TL)"]}{i}-1,"")', "+0%;-0%;0%", m.SAG)
        yaz("Not", notlar(x, G[k], D[k]), hizala=Alignment(horizontal="left", indent=1))
    f = SH["En düşüğün fiyata farkı"]
    ws.conditional_formatting.add(f"{f}{BAS + 1}:{f}{son}", FormulaRule(
        formula=[f"AND(ISNUMBER({f}{BAS + 1}),{f}{BAS + 1}>0)"], fill=m.ILGI))
    ws.freeze_panes = f"C{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:{SH['Not']}{son}"
    ws.print_title_rows = f"{BAS}:{BAS}"


def hazirla(out, rows):
    """(girdiler, hesap); out'taki kayıtlara fiyat ve gayrimenkul işareti eklenir"""
    G = oku()
    assert set(G) == {x["k"] for x in out}, set(G) ^ {x["k"] for x in out}
    for x in out:
        x["fiyat"] = KRDMD_FIYAT if x["k"] == "KRDMD" else m.sayi(rows[x["k"]]["kapanis_24_12"])
        x["gyo"] = bool(GAYRIMENKUL.search(rows[x["k"]]["unvan"])) and x["k"] not in GAYRIMENKUL_DEGIL
    return G, {x["k"]: hesapla(x, G[x["k"]]) for x in out}


def kitap():
    """Üç sayfalık çalışma kitabı ve şirket listesi"""
    rows, _ = m.oku()
    out = sorted(t.tara()[0], key=lambda x: x["k"])
    G, D = hazirla(out, rows)
    wb = openpyxl.Workbook()
    sonuc, hesap, acik = wb.active, wb.create_sheet("Adil değer hesabı"), wb.create_sheet("Açıklama")
    sonuc.title = "Adil değer"
    acik.column_dimensions["A"].width = 38
    acik.column_dimensions["B"].width = 125
    V, tufe, i = varsayim_yaz(acik, 1)
    e.bolum_yaz(acik, i + 1, aciklama_bolumleri(out, G, D))
    hesap_sayfasi(hesap, out, G, D, V, tufe)
    sonuc_sayfasi(sonuc, out, G, D)
    for ws in wb.worksheets:
        e.sayfa_ayari(ws)
    return wb, out


def main():
    wb, out = kitap()
    wb.save(CIKTI)
    print(CIKTI, len(out), "şirket")


if __name__ == "__main__":
    main()
