"""Adil değer Excel'leri: bütün evren için hisse başına dört rasyo değeri, Nakit akışı ve DCF.

Aynı hesap iki ayrı dosya verir (results/temel/2026-12-24/; sonrasında yeniden hesap gerekir). Farkları rasyolardaki geçmiş çarpan (DONEM):
- Cagkan_Adil_Deger.xlsx: şirketin borsadaki bütün geçmişinin (2017 - 24.12.2026) ortancası; sonradan halka arz olanda elindeki yıllar.
- Cagkan_Adil_Deger_2020_Oncesi.xlsx: 2020 Mart'tan önceki ortalama.
İkisi de FD/FCF Excel'inden ayrıdır: kullanıcı Excel'leri ayrı ayrı istiyor. Sayfaları: "Adil değer" (sonuçlar), "Adil değer hesabı"
(girdiler ve formüller), "Açıklama". Çağkan formül vermiyor, yalnız bu yöntemlerden söz ediyor: varsayımlar bu çalışma için seçildi, bütün
şirketlerde aynı.
- Rasyolar: FD/FAVÖK, F/K, PD/DD, yazılımcılarda FD/Satış; geçmiş çarpan x bugünkü rakam (- net borç). Şirketin türüne uygun olan (esas_rasyo)
  yeşil boyanır; "En düşüğün fiyata farkı"na rasyolardan yalnız o girer. F/K hiçbir şirkette esas değil, bilgi için.
- Kira: Evo'nun çarpanı FAVÖK'ten kirayı düşmüyor, 2019'dan beri kira yükümlülüğünü borçta sayıyor; bütün geçmişte burada da öyle. 2020 öncesinin
  çoğunda kira giderdi: orada FAVÖK'ten kira ödemesi, net borçtan kira yükümlülüğü düşülür.
- Nakit akışı: üç 12 aylık FCF'in (Ekim 2023 - Eylül 2026) ortalaması x 10 - kira hariç net borç + ek kalemler. İşletme nakdinin içindeki
  fon alım satımı ortalamadan çıkarılır: net borç ve ek kalemler fonları zaten sayıyor.
- DCF: (faaliyet kârı - banka ve kart komisyonu) x (1 - vergi) / reel getiri, Aralık 2026 parasıyla - net borç + ek kalemler. Büyüme yok.
- Ek kalemler: iştirakler + uzun vadeli finansal yatırımlar - azınlık payı - diğer finansal borçlar, bilanço değeriyle.
Girdiler: ham/cagkan/rasyo_girdi.csv ve deger_girdi.csv (kaynak sütunları elle değiştirilenleri yazar); fiyat, borç, FAVÖK, kira ve FCF
cagkan_tarama.py'den (FD/FCF Excel'indekiler), burada mavi girdi olarak yazılır: FD/FCF tarafında bir rakam değişirse ikisi de yeniden üretilir.

rasyo_girdi.csv'nin Evo kaynakları (sorgular.sql, "rasyo_girdi"; 2020 öncesi dışındakiler yeni çeyrekte yenilenir):
- fd, fk, pd: hisse_senedi_tarihsel_carpanlar, geçerli günlerin ortancası (0 < FD/FAVÖK, F/K < 100; 0 < PD/DD < 50); *_gun geçerli gün sayısı
- bas: sayılan ilk gün; işi ya da muhasebesi değişenlerde (IS_DEGISTI, AKMGY) yeni hâlini 12 ay boyunca gösteren ilk raporun ertesi günü
- gun: bas'tan beri işlem günü; gun_fd: 14.03.2017'den beri (FD/FAVÖK ve F/K serisi o gün tamamlanıyor)
- fs: Evo'da FD/Satış boş; günlük (PD/DD x özkaynak + finansal borç - nakit - kısa vadeli finansal yatırım) / 12 ayın satışından hesaplandı.
  2021/12 ve 2022/12 raporlarının geçerli olduğu günler hariç: Evo'da o dönemlerin bilançosu ve satışı sonradan enflasyona göre düzeltilmiş
- *20: Şubat 2020 sonuna kadarki ortalamalar (fd20_ortanca: ortanca), aynı geçerlilik sınırlarıyla
- vok, npp: son 12 ayın vergi öncesi kârı ve net parasal kazancı; ozk, top: ana ortaklığın ve toplam özkaynak; satis: yalnız yazılımcılarda
deger_girdi.csv'nin kaynakları:
- efk, efk25, efk24: hisse_finansal_tablolari_gelir_tablosu_kalemleri.try_ttm (brüt kâr ve faaliyet giderleri; amortisman hariç)
- istirak, fin_yatirim, diger_borc: bilanço kalemleri (özkaynak yöntemiyle değerlenenler, iştirakler, uzun vadeli finansal yatırımlar, diğer yükümlülükler)
- fcf25, fcf24: nakit_gecmis.csv'deki pencere kuralıyla (cagkan_dort_kosul.pencere); ort_kur: 12 ayın TL satışı / döviz satışı
- komisyon: KAP raporlarının finansman gideri dipnotu
- fcf_fon: fon alım satımının yıllık ortalaması (+ satış, - alım). 2026 ve 2025 isletme_ici.csv'den, 2024 KAP'ın 2025/12 tablosunun önceki yıl sütunundan;
  kâra yazılıp nakit akışında geri çıkarılmamış fon kazancı da katılır. Satır yalnız değer artışının karşılığıysa (ATATP) çıkarılmaz
"""
import re

import openpyxl
from openpyxl.styles import Alignment, PatternFill

import cagkan_excel as e
import cagkan_fd_fcf as m
import cagkan_tarama as t

GIRDI, RASYO_GIRDI = m.GIRDI.with_name("deger_girdi.csv"), m.GIRDI.with_name("rasyo_girdi.csv")
CARPAN, REEL, VERGI = 10, 0.10, 0.25
ENFLASYON = {2026: 0.30, 2027: 0.25, 2028: 0.20}        # beklenti
TUFE_2025 = 3513.87                                     # Aralık 2025
TUFE = {"30.06.2026": 4137.93, "31.08.2026": 4289.23, "30.09.2026": 4368.35, "31.10.2026": 4481.04}
USD_TL = 51.6138                                        # 24.12.2026; avro m.EUR_TL
KRDMD_FIYAT = 33.46                                     # FD/FCF Excel'inde üç pay grubu tek satırda

RASYO = {"fd": "FD/FAVÖK", "fk": "F/K", "pd": "PD/DD", "fs": "FD/Satış"}
GORE = {"fd": "FD/FAVÖK'e göre", "fk": "F/K'ya göre", "pd": "PD/DD'ye göre", "fs": "FD/Satış'a göre"}
# ek: rasyo_girdi.csv'deki sütun eki; gun: en az geçerli gün; kira: FAVÖK'ten ve borçtan düşülür mü
DONEM = {
    "tum": dict(dosya="Cagkan_Adil_Deger.xlsx", ek="", gun=250, kira=False, carpan="Bütün geçmişin ortanca"),
    "2020": dict(dosya="Cagkan_Adil_Deger_2020_Oncesi.xlsx", ek="20", gun=372, kira=True, carpan="2020 öncesi ortalama"),
}
EN_COK = {"fd": 30, "fk": 30, "pd": 10, "fs": 30}       # geçmiş çarpan bundan yüksekse anlamsız
YIL = 250                                               # bir yılın işlem günü
AMORTISMANSIZ = {"ERBOS", "KRTEK", "PKENT", "USAK", "YAYLA"}    # Evo'nun geçmiş çarpanı amortismansız FAVÖK'le
DEGER_ARTISI = {"ATATP", "ESCOM"}                               # satışına yatırımlarının değer artışını yazanlar
MALIYET = {"AKMGY"}                                             # 2022 sonuna kadar binasını piyasa değeriyle değil maliyetiyle yazan
UCAK = {"PGSUS", "THYAO"}
GAYRIMENKUL = re.compile(r"gayrimenkul", re.I)
GAYRIMENKUL_DEGIL = {"BASGZ", "GSDDE"}                          # doğalgaz dağıtımı, gemi işletmesi
# Raporlarına göre yazılımcılar. EDATA, PATEK ürün satıcısı; PKART, REEDR üretici; ONRYT, PAPIL savunma; INTET yol sistemleri: FD/FAVÖK
YAZILIM = {"ARDYZ", "ATATP", "FONET", "FORTE", "HTTBT", "INTEK", "KFEIN", "KRONT", "LINK", "LOGO", "MIATK", "MTRKS", "NETCD", "OBASE", "ODINE",
           "SKYLP", "SMART", "VBTYZ"}
# İşi değişenler (raporların 1. notu, halka arzdaki unvan ve satıştaki sıçramalarla bulundu): eski işlerinin çarpanları sayılmaz
IS_DEGISTI = {
    "ADESE": "2021'de gayrimenkul şirketine döndü",
    "BLUME": "2025'te birleşip metal ve kimyaya geçti, öncesinde turizm ve inşaat",
    "CASA": "2020 başına kadar balık ürünleri üretiyordu, şimdi petrol ürünü ve emtia ticareti yapıyor",
    "IDGYO": "2021'e kadar hiç gayrimenkulü yoktu",
    "INTEK": "2024'e kadar boya satıyordu, şimdi yazılım",
    "KUVVA": "2022'ye kadar film yapım şirketiydi, şimdi gıda",
    "LYDYE": "2024'e kadar gıda şirketiydi, birleşip enerjiye geçti",
    "RUZYE": "2021'e kadar bitkisel yağ üretiyordu, şimdi madencilik ve enerji",
    "SAYAS": "reklamcılıktan yenilenebilir enerji ekipmanına geçti (2019)",
    "SKYLP": "2021'e kadar danışmanlık şirketiydi, şimdi finansal teknoloji",
    "ULAS": "2026 Haziran'ına kadar otelini kiraya veriyordu, şimdi gıda",
    "ZEDUR": "2021'e kadar otel işletiyordu, şimdi elektrik üretiyor",
}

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
TL = "#,##0.00"
YESIL = PatternFill("solid", fgColor="A9D08E")
KAPANIS, FARK = "Kapanış 24.12.2026 (TL)", "En düşüğün fiyata farkı"
TLAD = {a: f"{ad} (TL)" for a, ad in GORE.items()}
SONUC = [("Kod", 8), ("Şirket", 44), (KAPANIS, 12), *[(ad, 12) for ad in TLAD.values()], ("Nakit akışı (TL)", 11), ("DCF (TL)", 11), (FARK, 12),
         ("Not", 100)]
DUSULEN, FON = "FCF'ten düşülen kart komisyonu", "FCF'ten çıkarılan fon alım satımı"
GECMIS, KIRA = "Çarpan geçmişi (yıl)", "Kira ödemesi"
VOK, NPP, OZK, TOP, SATIS = "Vergi öncesi kâr", "Net parasal kazanç", "Ana ortaklık özkaynağı", "Toplam özkaynak", "Satış, son 12 ay"


def sutunlar(adlar):
    """sütun adı -> harfi"""
    return {ad: openpyxl.utils.get_column_letter(i) for i, (ad, _) in enumerate(adlar, 1)}


SH = sutunlar(SONUC)


def carpan_adi(a, d):
    return f"{d['carpan']} {RASYO[a]}"


def hesap_sutunlari(d):
    c = lambda a, *girdi: [*[(ad, 11) for ad in girdi], (carpan_adi(a, d), 12), (TLAD[a], 11)]
    return [("Kod", 8), ("Kapanış (TL)", 11), ("Pay sayısı (mn)", 11), ("Net borç", 11), ("Kira yükümlülüğü", 13), ("FAVÖK", 11),
            (KIRA, 11) if d["kira"] else (GECMIS, 9), *c("fd"), *c("fk", VOK, NPP, OZK, TOP), *c("pd"), *c("fs", SATIS),
            ("FCF, son 12 ay", 11), ("FCF, 12 ay 2025/9", 11), ("FCF, 12 ay 2024/9", 11), (DUSULEN, 13), (FON, 13), ("Ortalama FCF", 11),
            ("Azınlık payı", 11), ("İştirakler", 11), ("Uzun vadeli finansal yatırımlar", 13), ("Diğer finansal borçlar", 11),
            ("Ek kalemler", 11), ("Nakit akışı (TL)", 11),
            ("Faaliyet kârı", 11), ("Banka ve kart komisyonu", 11), ("Bilanço", 11), ("12 ayın ortalama kuru", 11),
            ("Aralık 2026 katsayısı", 11), ("DCF (TL)", 11)]


def buyuk(metin):
    """Cümle başı büyük harf (Türkçe: i -> İ)"""
    return {"i": "İ"}.get(metin[0], metin[0].upper()) + metin[1:]


def virgul(v, n=1):
    return f"{v:.{n}f}".replace(".", ",")


def esas_rasyo(x, sektor):
    """Şirketin türüne uygun rasyo: gayrimenkulde PD/DD, yazılımda FD/Satış, ötekilerde FD/FAVÖK"""
    return "pd" if x["gyo"] or sektor == "6" else "fs" if x["k"] in YAZILIM else "fd"


def carpan_gunu(r, a):
    """Bütün geçmişte çarpanın sayıldığı işlem günü"""
    return r["gun" if a == "pd" else "gun_fd"]


def carpan_neden(k, a, r, d):
    """Geçmiş çarpan neden kullanılamıyor; kullanılabiliyorsa None"""
    eski = bool(d["ek"])
    gun, gecerli = m.z(r["gun20"]) if eski else carpan_gunu(r, a), m.z(r[f"{a}{d['ek']}_gun"])
    if k in IS_DEGISTI and (gun > 0 if eski else gun < d["gun"]):
        return "iş"
    if gun < d["gun"]:
        return "yeni"
    if a == "fd" and k in AMORTISMANSIZ:
        return "amortisman"
    if a != "pd" and k in DEGER_ARTISI:
        return "değer artışı"
    if gecerli < d["gun"] or (not eski and gecerli < gun / 2):
        return "eksi"
    if eski and a == "pd" and k in MALIYET:
        return "maliyet"
    return "yüksek" if r[a + d["ek"]] > EN_COK[a] else None


def neden_metni(x, neden, d):
    """Uygun rasyonun hesaplanamama nedeni"""
    eski, a = bool(d["ek"]), x["esas"]
    return {
        "iş": "2020'den sonra işi değişti, eski çarpanı bugünkü şirkete ait değil" if eski else
              "işi değişti, yeni işinin bir yıllık çarpan geçmişi yok",
        "yeni": "2020 Mart'tan önce yeterli borsa geçmişi yok" if eski else "bir yıllık çarpan geçmişi yok",
        "eksi": f"{"2017–2020'nin" if eski else "geçmişinin"} çoğunda FAVÖK'ü eksi ya da çok küçük, çarpanı yok",
        "amortisman": "eski çarpanı amortismansız FAVÖK'le hesaplanmış",
        "değer artışı": "eski çarpanı yatırımlarının değer artışını içeriyor",
        "maliyet": "2022 sonuna kadar binasını maliyetiyle yazıyordu, eski PD/DD'si bugünkü özkaynağa uymuyor",
        "yüksek": f"{'2017–2020 ortalaması' if eski else 'geçmişinin ortanca çarpanı'} {EN_COK[a]}'un üstünde, anlamsız",
        "favök": "FAVÖK eksi" if x["favok"] <= 0 else "kira düşülünce FAVÖK'ü eksi",
        "özkaynak": "özkaynağı eksi",
    }[neden]


def rasyo_hesapla(x, a, g, r, d, pay):
    """(hisse başına değer, None) ya da (None, nedeni)"""
    k, z = x["k"], m.z
    neden = carpan_neden(k, a, r, d)
    if neden:
        return None, neden
    borc = x["net_borc"] - (z(x["borc"]) if d["kira"] else 0) - (z(g["fin_yatirim"]) if k == "TCELL" else 0)
    if a == "fd":
        temel, neden = x["favok"] - (z(x["kira"]) if d["kira"] else 0), "favök"
    elif a == "fk":
        ana_pay = min(1, r["ozk"] / r["top"]) if r["ozk"] * r["top"] > 0 else 0
        temel, neden = (r["vok"] - z(r["npp"])) * (1 - VERGI) * ana_pay, "zarar"
    else:
        temel, neden = (r["ozk"], "özkaynak") if a == "pd" else (r["satis"], "satış")
    if temel <= 0:
        return None, neden
    return (r[a + d["ek"]] * temel - (borc if a in ("fd", "fs") else 0)) / pay, None


def katsayi(g):
    """Faaliyet kârını Aralık 2026 parasına getirir"""
    if g["ort_kur"]:
        return (USD_TL if g["bilanco"] == "USD" else m.EUR_TL) / g["ort_kur"]
    return TUFE_2025 * (1 + ENFLASYON[2026]) / TUFE[g["bilanco"]]


def hesapla(x, g, r, d):
    k, z = x["k"], m.z
    pay = x["pd"] / x["fiyat"]
    fcf = [v for v in (x["fcf"], g["fcf25"], g["fcf24"]) if v is not None]
    ort = sum(fcf) / len(fcf) - z(g["fcf_komisyon"]) - z(g["fcf_fon"])
    istirak = z(g["istirak"]) + z(g["fin_yatirim"])
    ek = istirak - max(0, z(x["azinlik"])) - z(g["diger_borc"])
    efk = g["efk"] * (m.EUR_TL if k == "DOCO" else 1)
    kar = (efk - z(g["komisyon"])) * (1 - VERGI)
    rasyo = {a: rasyo_hesapla(x, a, g, r, d, pay) for a in RASYO}
    nakit = None if ort <= 0 else (ort * CARPAN - (x["net_borc"] - z(x["borc"])) + ek) / pay
    dcf = None if kar <= 0 else (kar / REEL * katsayi(g) - x["net_borc"] + ek) / pay
    return dict(pay=pay, fcf=fcf, ort=ort, ek=ek, istirak=istirak, efk=efk, kar=kar, rasyo=rasyo, neden=rasyo[x["esas"]][1],
                deger=[rasyo[x["esas"]][0], nakit, dcf])


def fark(x, h):
    """Uygun rasyo, Nakit akışı ve DCF'nin en düşüğü / fiyat - 1; üçü birden yoksa None"""
    return None if None in h["deger"] else max(0, min(h["deger"])) / x["fiyat"] - 1


def rasyo_notu(x, r, h, d):
    k, a, v, p = x["k"], x["esas"], h["deger"][0], []
    eski = bool(d["ek"])
    if v is None:
        p.append(f"{RASYO[a]} yok: " + (IS_DEGISTI[k] if h["neden"] == "iş" and eski else neden_metni(x, h["neden"], d)))
    elif eski:
        if k in UCAK:
            p.append("Uçak kirası eskiden kısmen borçta sayılıyordu, eski çarpan bugünküyle tam karşılaştırılamaz")
        if a == "fd" and r["fd20"] > 1.5 * r["fd20_ortanca"]:
            p.append(f"Eski çarpanı ({virgul(r['fd20'])}) birkaç uç dönemden yüksek, ortancası {virgul(r['fd20_ortanca'])}")
    if not eski and k in IS_DEGISTI:
        p.append(f"{buyuk(IS_DEGISTI[k])}; eski işinin çarpanları sayılmadı")
    if not eski and k in MALIYET:
        p.append("2022 sonuna kadar binasını maliyetiyle yazıyordu; o yılların çarpanları sayılmadı")
    if v is not None:
        if not eski and carpan_gunu(r, a) < 3 * YIL:
            p.append(f"Çarpan geçmişi yalnız {virgul(carpan_gunu(r, a) / YIL)} yıl")
        if v > 5 * x["fiyat"]:
            p.append(f"{GORE[a]} değer fiyatın {virgul(v / x['fiyat'], 0)} katı: eski çarpan bugünkü şirkete uymuyor olabilir")
    return p


def notlar(x, g, r, h, d):
    k, p = x["k"], rasyo_notu(x, r, h, d)
    _, nakit, dcf = h["deger"]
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
        p.append("Gayrimenkul şirketi: Nakit akışı ve DCF binalarının değerini saymıyor")
    if nakit is not None and len(h["fcf"]) < 3:
        p.append({1: "Nakit akışı yalnız son 12 aydan", 2: "Nakit akışı iki yılın ortalaması"}[len(h["fcf"])])
    if nakit is not None and dcf is not None and h["ort"] > 2 * h["kar"]:
        p.append(f"Nakit akışı ortalaması kârının {virgul(h['ort'] / h['kar'])} katı, sürmeyebilir")
    if dcf is not None and g["efk25"] is not None and g["efk24"] is not None and k not in DEGER_ARTISI:
        once = (g["efk25"] + g["efk24"]) / 2
        if once <= 0:
            p.append("Önceki iki yılda faaliyet kârı eksi")
        elif h["efk"] > 1.5 * once:
            p.append(f"Faaliyet kârı önceki iki yılın {virgul(h['efk'] / once)} katı")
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


def donem_metinleri(R, d):
    """Açıklama'nın iki dosyada farklı olan kısmı"""
    eski = bool(d["ek"])
    tarih = lambda k: ".".join(reversed(R[k]["bas"].split("-")))
    degisen = "; ".join(f"{k}: {IS_DEGISTI[k]}" + ("" if eski else f" ({tarih(k)} sonrası)") for k in sorted(IS_DEGISTI) if not eski or R[k]["gun20"])
    if eski:
        return dict(
            carpan="Eski ortalama", borc="kira hariç net borç",
            gecmis=("Eski ortalamalar", "Evo'nun günlük çarpanlarından, Şubat 2020 sonuna kadar: FD/FAVÖK ve F/K 2017 başından, PD/DD Ağustos 2016'dan beri. "
                    "Eksi günler ile FD/FAVÖK ve F/K'da 100'ün, PD/DD'de 50'nin üstündeki günler sayılmadı. En az 372 geçerli gün (dönemin yarısı) ve "
                    "ortalama en çok 30 (PD/DD'de 10) olmak şartıyla; bu iki sınır bu çalışma için seçildi."),
            favok="Eski ortalama FD/FAVÖK × (son 12 ayın FAVÖK'ü − kira ödemesi) − kira hariç net borç; pay sayısına bölünür. O dönemin çoğunda kira "
                  "FAVÖK'ten düşülmüş, borca yazılmamıştı (kural 2019'da değişti), o yüzden burada da öyle.",
            parasal="2020 öncesinde enflasyon muhasebesi olmadığı için parasal kazanç çıkarıldı.",
            satis="Evo'da bu dönemin FD/Satış'ı olmadığı için günlük piyasa değeri, o günkü borç ve satıştan hesaplandı.",
            uyari=[
                ("Sanayi şirketlerinde PD/DD yüksek çıkar", "Bugünkü özkaynak enflasyona göre düzeltilmiş, 2020 öncesininki değildi. O yüzden bu şirketlerde "
                 "PD/DD'ye göre değere tek başına bakılmamalı."),
                ("Gayrimenkulde PD/DD", "Binalar o yıllarda da bugün de piyasa değeriyle yazılı, karşılaştırma daha sağlam. AKMGY 2022 sonuna kadar maliyetle "
                 "yazıyordu, o yüzden boş. O yıllarda borcu yüksek, özkaynağı küçük olanların (SNGYO, AKFGY, ATAGY, TSGYO) eski PD/DD'si yüksek, çıkan değer şişkin."),
                ("Bugünkü FAVÖK ve satış", "Enflasyona göre düzeltilmiş rakamlar; 2020 öncesininkiler düzeltilmemişti."),
                ("2020'den sonra işi değişenler", f"Raporların 1. notuna ve satıştaki değişime bakıldı: {degisen}. Bunların rasyoları boş."),
                ("AYGAZ", "Eski ortalamaları Evo'da sonradan biraz değişmiş (FD/FAVÖK 8,42 → 8,29); 20.12.2026'da alınanlar kullanıldı."),
            ])
    return dict(
        carpan="Ortanca", borc="net borç",
        gecmis=("Geçmiş çarpanlar", "Evo'nun günlük çarpanlarından, 24.12.2026'ya kadar: FD/FAVÖK ve F/K 2017 başından, PD/DD Ağustos 2016'dan beri; sonradan "
                "halka arz olanda elindeki yıllar kadar. Eksi günler ile FD/FAVÖK, F/K ve FD/Satış'ta 100'ün, PD/DD'de 50'nin üstündeki günler sayılmadı, "
                "kalanların ortancası alındı. En az 250 geçerli gün (bir yıl), günlerin en az yarısı ve ortanca en çok 30 (PD/DD'de 10) olmak şartıyla; "
                "bu sınırlar bu çalışma için seçildi."),
        favok="Ortanca FD/FAVÖK × son 12 ayın FAVÖK'ü − net borç; pay sayısına bölünür. Evo çarpanı kirayı düşmeden hesapladığı için burada da FAVÖK'ten kira, "
              "net borçtan kira yükümlülüğü düşülmedi. 2017 ve 2018'in çarpanlarında kira borç sayılmıyordu (kural 2019'da değişti).",
        parasal="Parasal kazanç çıkarıldı, çünkü 2023 sonuna kadarki çarpanlarda yoktu. Sonrakilerde var, o yüzden tam karşılaştırılamaz.",
        satis="Evo'da FD/Satış boş olduğu için günlük piyasa değeri, o günkü borç ve satıştan hesaplandı. 2021 ve 2022 yıllık raporlarının geçerli olduğu "
              "günler sayılmadı: Evo'da o yılların bilançosu sonradan enflasyona göre düzeltilmiş.",
        uyari=[
            ("Enflasyon muhasebesi", "2023 sonuna kadarki bilançolar enflasyona göre düzeltilmemişti; o yılların çarpanları bugünkü rakamlarla tam karşılaştırılamaz."),
            ("Sanayi şirketlerinde PD/DD yüksek çıkar", "Bugünkü özkaynak enflasyona göre düzeltilmiş, çarpanların çoğu düzeltilmemiş yıllardan. O yüzden bu "
             "şirketlerde PD/DD'ye göre değere tek başına bakılmamalı."),
            ("Gayrimenkulde PD/DD", "Binalar eski yıllarda da bugün de piyasa değeriyle yazılı, karşılaştırma daha sağlam. İki istisna: eski yıllarda borcu yüksek, "
             "özkaynağı küçük olanların (AKFGY, ATAGY, KGYO, KRGYO, NUGYO, PEKGY, TSGYO, TURGG) ve konut projelerini maliyetle yazanların (DAPGM, EKGYO, IHLGM, "
             "KUYAS, PSGYO) eski PD/DD'si yüksek, çıkan değer şişkin."),
            ("İşi değişenler", f"Raporların 1. notuna, halka arzdaki unvana ve satıştaki sıçramalara bakıldı. Yalnız yeni işin çarpanları sayıldı: {degisen}."),
            ("AKMGY", f"2022 sonuna kadar binasını maliyetiyle yazıyordu, yalnız {tarih('AKMGY')} sonrasının çarpanları sayıldı."),
            ("BUCIM", "Aralık 2026 bedellisinden giren 1.484 mn özkaynağa da eklendi (pay sayısı artırım sonrası, net borçtan da düşülmüştü)."),
            ("DOCO", "Evo'da çarpanı yalnız 10.03.2026'dan beri var, bir yılı doldurmadığı için rasyoları boş."),
        ])


def aciklama_bolumleri(out, G, R, D, d):
    """Açıklama sayfasının yöntem ve uyarı bölümleri"""
    s = donem_metinleri(R, d)
    kod = lambda it: ", ".join(sorted(it))
    olan = lambda sart: [x["k"] for x in out if sart(x["k"])]
    esas = {a: [x["k"] for x in out if x["esas"] == a] for a in RASYO}
    gyo = [x["k"] for x in out if x["gyo"]]
    kom, kom_fcf, fon, kur = (olan(lambda k: G[k][ad]) for ad in ("komisyon", "fcf_komisyon", "fcf_fon", "ort_kur"))
    duz24 = olan(lambda k: "2024 işletme nakdi" in G[k]["kaynak"])
    neden = {}
    for x in out:
        if D[x["k"]]["neden"]:
            neden.setdefault(neden_metni(x, D[x["k"]]["neden"], d), []).append(x["k"])
    return [
        ("Yöntemler", [
            ("", "Çağkan formül vermiyor, yalnız rasyo, nakit akışı ve DCF'den söz ediyor. Varsayımlar bu çalışma için seçildi."),
            ("Fiyat, borç, FAVÖK, FCF", "FD/FCF Excel'indeki rakamlar. Şirket raporuna göre düzeltilenlerin listesi o dosyanın Düzeltmeler sayfasında. "
                                        "FCF = işletme nakit akışı − yatırım − kira ödemesi. Net borçta kira yükümlülüğü de var."),
            ("Hangi şirkette hangi rasyo (yeşil)", "3 Aralık'ta diğer oturumda paylaşılan sektör tablosuna göre. Sanayi, enerji, perakende ve gıda, havacılık ve "
             "lojistik, telekom, inşaat: FD/FAVÖK. Teknoloji ve yazılım: FD/Satış. Banka ve gayrimenkul: PD/DD. Holding: PD/NAD. Bankalar ve holdingler bu listede "
             "yok. Tabloda adı geçmeyen sağlık, turizm ve sporda FD/FAVÖK alındı."),
            (f"  PD/DD uygun olanlar ({len(esas['pd'])})", kod(esas["pd"]) + "."),
            (f"  FD/Satış uygun olanlar ({len(esas['fs'])})", kod(esas["fs"]) + ". Teknoloji ürünü satan ya da üretenler (DESPC, EDATA, INDES, PATEK, PKART, REEDR gibi) "
             "yazılımcı sayılmadı, onlarda FD/FAVÖK."),
            s["gecmis"],
            (GORE["fd"], s["favok"]),
            (GORE["fk"], f"{s['carpan']} F/K × (son 12 ayın vergi öncesi kârı − net parasal kazanç) × (1 − vergi) × ana ortaklığın payı; pay sayısına bölünür. "
                         f"{s['parasal']} Hiçbir şirkette uygun rasyo değil, bilgi için."),
            (GORE["pd"], f"{s['carpan']} PD/DD × ana ortaklığın özkaynağı; pay sayısına bölünür."),
            (GORE["fs"], f"{s['carpan']} FD/Satış × son 12 ayın satışı − {s['borc']}; pay sayısına bölünür. Yalnız yazılım şirketlerinde. {s['satis']}"),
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
            (FARK, "Uygun rasyo, Nakit akışı ve DCF'nin en düşüğü ÷ 24.12.2026 kapanışı − 1. Üçünden biri bile yoksa boş."),
        ]),
        ("Dikkat", [
            ("Hedef fiyat değil", "Her şirkete aynı kural uygulandı. Büyüyen şirketin DCF'si düşük, kârı geçici olarak yükselen şirketinki yüksek çıkar."),
            *s["uyari"],
            ("Borçlu şirketlerde F/K düşük çıkar", "Kredi faizi kârı düşürüyor, enflasyonun borcu eritmesinden gelen kazanç ise hesaba katılmıyor."),
            *[(f"Uygun rasyosu olmayan ({len(v)})", f"{buyuk(n)}: {kod(v)}.") for n, v in sorted(neden.items(), key=lambda a: -len(a[1]))],
            (f"Gayrimenkul şirketleri ({len(gyo)})", "Nakit akışı ve DCF binalarının ve arsalarının değerini saymıyor, PD/DD sayıyor. " + kod(gyo) + "."),
            (f"Banka ve kart komisyonu ({len(kom)})", "Finansman giderine yazılan banka, kart ve POS komisyonları piyasa değerinin %0,4'ünü geçiyorsa DCF'de faaliyet "
             "kârından düşüldü. " + kod(kom) + "."),
            (f"  Nakitten de düşülen ({len(kom_fcf)})", "Komisyonu nakit akış tablosunun finansman bölümünde ödeyenler: " + kod(kom_fcf) + "."),
            (f"Fon alım satımı çıkarılanlar ({len(fon)})", "Üç yılın ortalamasından. Tutar \"Adil değer hesabı\" sayfasında: artı satış, eksi alım. " + kod(fon)
             + ". FADE ve MCARD'ın 2024 rakamı bilinmiyor, sıfır alındı."),
            ("Vade farkı", "Satıcılara ödenen vade farkı faaliyet kârından düşülmedi."),
            ("Eski yılların nakit akışı", f"2024'te enflasyon satırları 2025 ve 2026'daki gibi ayıklandı ({len(duz24)} şirket: {kod(duz24)}). 2023'ün son çeyreği "
             "şirket raporlarıyla karşılaştırılmadı."),
            ("AVGYO", "Evo'nun son 12 ay kârı KAP raporuyla tutmuyor; vergi öncesi kâr ve parasal kazanç KAP raporlarından alındı."),
            ("KRDMD", "Pay sayısı, üç pay grubunun toplam piyasa değerinin KRDMD fiyatına bölümü."),
            ("TCELL", "Evo'nun FD/FAVÖK'ü uzun vadeli finansal yatırımları net borçtan düşüyor; burada da düşüldü."),
        ]),
    ]


def hesap_sayfasi(ws, out, G, R, D, V, tufe, d):
    kolon = hesap_sutunlari(d)
    HH = sutunlar(kolon)
    m.koy(ws, 1, 1, "Adil değer hesabı: girdiler ve formüller" + (" (2020 öncesinin çarpanlarıyla)" if d["ek"] else ""), m.BASLIK)
    m.koy(ws, 2, 1, "Tutarlar milyon TL. Siyah rakamlar formül, maviler girdi. Fiyat, net borç, kira yükümlülüğü, FAVÖK ve son 12 ayın FCF'i FD/FCF Excel'inden.")
    m.koy(ws, 3, 1, f"Boş çarpan: {'2020 öncesinin' if d['ek'] else 'geçmişin'} çarpanı kullanılamıyor. Yöntemler ve varsayımlar Açıklama sayfasında.")
    m.baslik_satiri(ws, BAS, [ad for ad, _ in kolon], [w for _, w in kolon])
    for j, ad in enumerate(HH, 1):
        ws.cell(BAS, j).alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if ad == "Kod" else "right")
    ws.row_dimensions[BAS].height = 54
    tufe_ad, tufe_v = (f"'Açıklama'!${s}${tufe[0]}:${s}${tufe[1]}" for s in "AB")
    for i, x in enumerate(out, BAS + 1):
        k, g, r, h = x["k"], G[x["k"]], R[x["k"]], D[x["k"]]
        c = lambda ad: f"{HH[ad]}{i}"

        def yaz(ad, v, font=m.NORMAL, bicim=m.MN, hizala=None):
            m.koy(ws, i, list(HH).index(ad) + 1, v, font, bicim, hizala)

        girdi = lambda ad, v, bicim=m.MN: yaz(ad, v, m.GIRDI_F, bicim)
        avro = lambda v, n=4: f"={round(v / m.EUR_TL, n)}*{V['eur']}" if k == "DOCO" else round(v, n)
        yaz("Kod", k, bicim=None)
        girdi("Kapanış (TL)", x["fiyat"], TL)
        girdi("Pay sayısı (mn)", round(h["pay"], 6))
        for ad, alan_ in (("Net borç", "net_borc"), ("Kira yükümlülüğü", "borc"), ("FAVÖK", "favok"), ("FCF, son 12 ay", "fcf")):
            girdi(ad, avro(m.z(x[alan_])))
        if d["kira"]:
            girdi(KIRA, avro(m.z(x["kira"])))
        else:
            girdi(GECMIS, round(carpan_gunu(r, x["esas"]) / YIL, 1), "0.0")

        # rasyolar: çarpan kullanılabiliyorsa girdileri yazılır; bugünkü rakam eksiyse değer boş kalır
        var = {a: not carpan_neden(k, a, r, d) for a in RASYO}
        for a in RASYO:
            if var[a]:
                girdi(carpan_adi(a, d), r[a + d["ek"]], "0.00")
        if var["fk"]:
            for ad, alan_ in ((VOK, "vok"), (NPP, "npp"), (TOP, "top")):
                girdi(ad, avro(m.z(r[alan_]), 3))
        if var["fk"] or var["pd"]:
            girdi(OZK, avro(r["ozk"], 3))
        if var["fs"]:
            girdi(SATIS, r["satis"])
        ort, pay = {a: c(carpan_adi(a, d)) for a in RASYO}, c("Pay sayısı (mn)")
        fav = f"({c('FAVÖK')}-{c(KIRA)})" if d["kira"] else c("FAVÖK")
        borc = [c("Net borç")] + [c("Kira yükümlülüğü")] * d["kira"] + [c("Uzun vadeli finansal yatırımlar")] * (k == "TCELL")
        borc = f"({'-'.join(borc)})" if len(borc) > 1 else borc[0]
        kar = f"({c(VOK)}-{c(NPP)})"
        yaz(TLAD["fd"], f'=IF(OR({ort["fd"]}="",{fav}<=0),"",({ort["fd"]}*{fav}-{borc})/{pay})', bicim=TL)
        yaz(TLAD["fk"], f'=IF(OR({ort["fk"]}="",{kar}<=0,{c(OZK)}*{c(TOP)}<=0),"",'
                        f'{ort["fk"]}*{kar}*(1-{V["vergi"]})*MIN(1,{c(OZK)}/{c(TOP)})/{pay})', bicim=TL)
        yaz(TLAD["pd"], f'=IF(OR({ort["pd"]}="",{c(OZK)}<=0),"",{ort["pd"]}*{c(OZK)}/{pay})', bicim=TL)
        yaz(TLAD["fs"], f'=IF({ort["fs"]}="","",({ort["fs"]}*{c(SATIS)}-{borc})/{pay})', bicim=TL)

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
                                f'+{c("Ek kalemler")})/{pay})', bicim=TL)
        girdi("Faaliyet kârı", f"={g['efk']}*{V['eur']}" if k == "DOCO" else g["efk"])
        yaz("Bilanço", g["bilanco"], bicim=None, hizala=m.SAG)
        if g["ort_kur"]:
            girdi("12 ayın ortalama kuru", f"={V['eur']}" if k == "DOCO" else g["ort_kur"], "0.00")
        yaz("Aralık 2026 katsayısı", f'=IF({c("12 ayın ortalama kuru")}="",{V["tufe25"]}*(1+{V["enf2026"]})/INDEX({tufe_v},MATCH("TÜFE, "&{c("Bilanço")},{tufe_ad},0)),'
                                     f'IF({c("Bilanço")}="USD",{V["usd"]},{V["eur"]})/{c("12 ayın ortalama kuru")})', bicim="0.0000")
        efk = f"{c('Faaliyet kârı')}-{c('Banka ve kart komisyonu')}"
        yaz("DCF (TL)", f'=IF({efk}<=0,"",(({efk})*(1-{V["vergi"]})/{V["reel"]}*{c("Aralık 2026 katsayısı")}-{c("Net borç")}+{c("Ek kalemler")})/{pay})', bicim=TL)
    ws.freeze_panes = f"B{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:{HH['DCF (TL)']}{BAS + len(out)}"
    ws.print_title_rows = f"{BAS}:{BAS}"
    return HH


def sonuc_sayfasi(ws, out, G, R, D, HH, d):
    son = BAS + len(out)
    if d["ek"]:
        baslik, gecmis = "Adil değer, 2020 öncesinin çarpanlarıyla (hisse başına TL)", "2020 Mart'tan önceki ortalama çarpanı"
    else:
        baslik, gecmis = "Adil değer, bütün geçmişin çarpanlarıyla (hisse başına TL)", "borsadaki bütün geçmişinin (2017 − 24.12.2026) ortanca çarpanı"
    m.koy(ws, 1, 1, baslik, m.BASLIK)
    m.koy(ws, 2, 1, f"Rasyo sütunları: şirketin {gecmis} bugünkü rakamlarına uygulanırsa çıkan değer. Nakit akışı ve DCF geçmiş çarpan kullanmaz.")
    m.koy(ws, 3, 1, "Yeşil: şirketin türüne uygun rasyo; farka yalnız o, Nakit akışı ve DCF girer. Yeşil ama boş: uygun rasyo bu, hesaplanamıyor, nedeni Not'ta. "
                    "0,00: çıkan değer borcu karşılamıyor.")
    m.baslik_satiri(ws, BAS, [ad for ad, _ in SONUC], [w for _, w in SONUC])
    for j, ad in enumerate(SH, 1):
        yatay = "left" if ad in ("Kod", "Şirket", "Not") else "right"
        ws.cell(BAS, j).alignment = Alignment(wrap_text=True, vertical="center", horizontal=yatay, indent=int(ad == "Not"))
    ws.row_dimensions[BAS].height = 42
    alan = lambda ad: f"'Adil değer hesabı'!${HH[ad]}${BAS + 1}:${HH[ad]}${son}"
    f_ = {x["k"]: fark(x, D[x["k"]]) for x in out}
    sira = sorted(out, key=lambda x: (f_[x["k"]] is None, -(f_[x["k"]] or 0), D[x["k"]]["deger"][0] is None, x["k"]))
    for i, x in enumerate(sira, BAS + 1):
        k, uygun = x["k"], TLAD[x["esas"]]
        getir = lambda ad: f"INDEX({alan(ad)},MATCH($A{i},{alan('Kod')},0))"
        yaz = lambda ad, v, bicim=None, hizala=None, font=m.NORMAL: m.koy(ws, i, list(SH).index(ad) + 1, v, font, bicim, hizala)
        yaz("Kod", k)
        yaz("Şirket", x["unvan"])
        yaz(KAPANIS, "=" + getir("Kapanış (TL)"), TL)
        for ad in (*TLAD.values(), "Nakit akışı (TL)", "DCF (TL)"):
            v = getir(ad)
            yaz(ad, f'=IF({v}="","",MAX(0,{v}))', TL, m.SAG, m.KALIN if ad == uygun else m.NORMAL)
        ws[f"{SH[uygun]}{i}"].fill = YESIL
        uc = f"{SH[uygun]}{i},{SH['Nakit akışı (TL)']}{i}:{SH['DCF (TL)']}{i}"
        yaz(FARK, f'=IF(COUNT({uc})=3,MIN({uc})/{SH[KAPANIS]}{i}-1,"")', "+0%;-0%;0%", m.SAG)
        yaz("Not", notlar(x, G[k], R[k], D[k], d), hizala=Alignment(horizontal="left", indent=1))
    ws.freeze_panes = f"C{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:{SH['Not']}{son}"
    ws.print_title_rows = f"{BAS}:{BAS}"


def hazirla():
    """(şirketler, deger_girdi, rasyo_girdi)"""
    rows, _ = m.oku()
    out = sorted(t.tara()[0], key=lambda x: x["k"])
    G, R = ({k: {a: (v if a in ("kod", "bas", "bilanco", "kaynak") else m.sayi(v)) for a, v in r.items()} for k, r in t.csv_oku(yol).items()}
            for yol in (GIRDI, RASYO_GIRDI))
    for g in (G, R):
        assert set(g) == {x["k"] for x in out}, set(g) ^ {x["k"] for x in out}
    for x in out:
        r = rows[x["k"]]
        x["fiyat"] = KRDMD_FIYAT if x["k"] == "KRDMD" else m.sayi(r["kapanis_24_12"])
        x["gyo"] = bool(GAYRIMENKUL.search(r["unvan"])) and x["k"] not in GAYRIMENKUL_DEGIL
        x["esas"] = esas_rasyo(x, r["sektor"])
    return out, G, R


def kitap(out, G, R, d):
    """Üç sayfalık çalışma kitabı"""
    D = {x["k"]: hesapla(x, G[x["k"]], R[x["k"]], d) for x in out}
    wb = openpyxl.Workbook()
    sonuc, hesap, acik = wb.active, wb.create_sheet("Adil değer hesabı"), wb.create_sheet("Açıklama")
    sonuc.title = "Adil değer"
    acik.column_dimensions["A"].width = 42
    acik.column_dimensions["B"].width = 125
    V, tufe, i = varsayim_yaz(acik, 1)
    e.bolum_yaz(acik, i + 1, aciklama_bolumleri(out, G, R, D, d))
    HH = hesap_sayfasi(hesap, out, G, R, D, V, tufe, d)
    sonuc_sayfasi(sonuc, out, G, R, D, HH, d)
    for ws in wb.worksheets:
        e.sayfa_ayari(ws)
    return wb


def main():
    veri = hazirla()
    for d in DONEM.values():
        yol = e.CIKTI.with_name(d["dosya"])
        kitap(*veri, d).save(yol)
        print(yol, len(veri[0]), "şirket")


if __name__ == "__main__":
    main()
