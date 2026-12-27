"""Adil değer Excel'i: bütün evren için hisse başına dört rasyo değeri, Nakit akışı ve DCF.

Çıktı: results/temel/2026-12-24/Cagkan_Adil_Deger.xlsx (sonrasında yeniden hesap gerekir). İki ana sütunun farkı rasyolardaki geçmiş çarpan (DONEM):
- Tüm yıllar: şirketin borsadaki bütün geçmişinin (2017 - 24.12.2026) ortancası; sonradan halka arz olanda elindeki yıllar.
- 2020 öncesi: 2020 Mart'tan önceki ortalama.
Nakit akışı ve DCF geçmiş çarpan kullanmaz, iki ana sütunda aynıdır. Sayfalar: "Adil değer" (sonuçlar), "Adil değer hesabı" (girdiler ve
formüller), "Açıklama". FD/FCF Excel'inden ayrı durur. "ATL'ye uzaklık" sütunu --atl ile verilen listeden gelir (kod, uzaklik, tarih sütunlu CSV);
liste kullanıcının özel dosyası, depo herkese açık: o sütunlu Excel --cikti ile depo dışına yazılır, depodakinde sütun yok.
Çağkan formül vermiyor, yalnız bu yöntemlerden söz ediyor: varsayımlar bu çalışma için seçildi, bütün şirketlerde aynı.
- Rasyolar: FD/FAVÖK, F/K, PD/DD, yazılımcılarda FD/Satış; geçmiş çarpan x bugünkü rakam (- net borç). Şirketin türüne uygun olan (esas_rasyo)
  yeşil boyanır; "En düşüğün fiyata farkı"na rasyolardan yalnız o girer. F/K hiçbir şirkette esas değil, bilgi için.
- Kira: Evo'nun çarpanı FAVÖK'ten kirayı düşmüyor, 2019'dan beri kira yükümlülüğünü borçta sayıyor; Tüm yıllar'da burada da öyle. 2020 öncesinin
  çoğunda kira giderdi: orada FAVÖK'ten kira ödemesi, net borçtan kira yükümlülüğü düşülür.
- Nakit akışı: üç 12 aylık FCF'in (Ekim 2023 - Eylül 2026) ortalaması x 10 - kira hariç net borç + ek kalemler. İşletme nakdinin içindeki
  fon alım satımı ortalamadan çıkarılır: net borç ve ek kalemler fonları zaten sayıyor.
- DCF: (faaliyet kârı - banka ve kart komisyonu) x (1 - vergi) / reel getiri, Aralık 2026 parasıyla - net borç + ek kalemler. Büyüme yok.
- Ek kalemler: iştirakler + uzun vadeli finansal yatırımlar - azınlık payı - diğer finansal borçlar, bilanço değeriyle.
Girdiler: ham/cagkan/rasyo_girdi.csv ve deger_girdi.csv (kaynak sütunları elle değiştirilenleri yazar); fiyat, borç, FAVÖK, kira ve FCF
cagkan_tarama.py'den (FD/FCF Excel'indekiler), burada mavi girdi olarak yazılır: FD/FCF tarafında bir rakam değişirse bu Excel de yeniden üretilir.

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
import argparse
import csv
import re
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, PatternFill, Side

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
# ad: ana sütun, renk: başlığı (koyu, açık); ek: rasyo_girdi.csv'deki sütun eki; gun: en az geçerli gün; kira: FAVÖK'ten ve borçtan düşülür mü
DONEM = [
    dict(ad="Tüm yıllar", renk=("9BC2E6", "DDEBF7"), ek="", gun=250, kira=False, carpan="Ortanca"),
    dict(ad="2020 öncesi", renk=("F4B084", "FCE4D6"), ek="20", gun=372, kira=True, carpan="Ortalama"),
]
TUM, ESKI = DONEM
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

BAS = 5                         # sütun başlıkları; ana sütunlar bir üstte
TL = "#,##0.00"
YESIL = PatternFill("solid", fgColor="A9D08E")
GRI = ("D9D9D9", "EDEDED")
FIYAT, NAKIT, DCF, FARK = "Fiyat 24.12.2026 (TL)", "Nakit akışı (TL)", "DCF (TL)", "En düşüğün fiyata farkı"
TLAD = {a: f"{ad} (TL)" for a, ad in GORE.items()}
DUSULEN, FON = "FCF'ten düşülen kart komisyonu", "FCF'ten çıkarılan fon alım satımı"
GECMIS, KIRA = "Çarpan geçmişi (yıl)", "Kira ödemesi"
VOK, NPP, OZK, TOP, SATIS = "Vergi öncesi kâr", "Net parasal kazanç", "Ana ortaklık özkaynağı", "Toplam özkaynak", "Satış, son 12 ay"
UZUN = "Uzun vadeli finansal yatırımlar"


def sutunlar(kolon):
    """sütun -> harfi; iki dönemin sütunları (dönem, ad) ile, ötekiler yalnız adıyla"""
    donem = {d["ad"] for d in DONEM}
    return {(ana, ad) if ana in donem else ad: openpyxl.utils.get_column_letter(i) for i, (ana, ad, _) in enumerate(kolon, 1)}


def carpan_adi(a, d):
    return f"{d['carpan']} {RASYO[a]}"


def hesap_sutunlari():
    """(ana sütun, sütun, genişlik)"""
    ortak = ["Kapanış (TL)", "Pay sayısı (mn)", "Net borç", "Kira yükümlülüğü", "FAVÖK", KIRA, VOK, NPP, OZK, TOP, SATIS,
             "Azınlık payı", "İştirakler", UZUN, "Diğer finansal borçlar", "Ek kalemler"]
    nakit = ["FCF, son 12 ay", "FCF, 12 ay 2025/9", "FCF, 12 ay 2024/9", DUSULEN, FON, "Ortalama FCF", NAKIT]
    dcf = ["Faaliyet kârı", "Banka ve kart komisyonu", "Bilanço", "12 ayın ortalama kuru", "Aralık 2026 katsayısı", DCF]
    kolon = [*[("", ad) for ad in ortak], (TUM["ad"], GECMIS), *[(d["ad"], ad) for d in DONEM for a in RASYO for ad in (carpan_adi(a, d), TLAD[a])],
             *[("Nakit akışı", ad) for ad in nakit], *[("DCF", ad) for ad in dcf]]
    genis = {"Kira yükümlülüğü": 14, DUSULEN: 14, FON: 14, UZUN: 14}
    return [("", "Kod", 8), *[(ana, ad, genis.get(ad, 12)) for ana, ad in kolon]]


def sonuc_sutunlari(atl_adi):
    """(ana sütun, sütun, genişlik)"""
    return [("", "Kod", 8), ("", "Şirket", 34), *([("", atl_adi, 13)] if atl_adi else []), ("", FIYAT, 12),
            *[(d["ad"], ad, 12) for d in DONEM for ad in (*TLAD.values(), NAKIT, DCF, FARK)], ("", "Not", 110)]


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
        "iş": "işi değişti, eski çarpanı bugünkü şirkete ait değil" if eski else
              "işi değişti, yeni işinin bir yıllık çarpan geçmişi yok",
        "yeni": "2020 Mart'tan önce yeterli çarpan geçmişi yok" if eski else "bir yıllık çarpan geçmişi yok",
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


def hesapla(x, g, r):
    k, z = x["k"], m.z
    pay = x["pd"] / x["fiyat"]
    fcf = [v for v in (x["fcf"], g["fcf25"], g["fcf24"]) if v is not None]
    ort = sum(fcf) / len(fcf) - z(g["fcf_komisyon"]) - z(g["fcf_fon"])
    istirak = z(g["istirak"]) + z(g["fin_yatirim"])
    ek = istirak - max(0, z(x["azinlik"])) - z(g["diger_borc"])
    efk = g["efk"] * (m.EUR_TL if k == "DOCO" else 1)
    kar = (efk - z(g["komisyon"])) * (1 - VERGI)
    return dict(pay=pay, fcf=fcf, ort=ort, istirak=istirak, efk=efk, kar=kar,
                rasyo={d["ad"]: {a: rasyo_hesapla(x, a, g, r, d, pay) for a in RASYO} for d in DONEM},
                nakit=None if ort <= 0 else (ort * CARPAN - (x["net_borc"] - z(x["borc"])) + ek) / pay,
                dcf=None if kar <= 0 else (kar / REEL * katsayi(g) - x["net_borc"] + ek) / pay)


def uygun(x, h, d):
    """O dönemin çarpanıyla şirketin türüne uygun rasyo: (değer, None) ya da (None, nedeni)"""
    return h["rasyo"][d["ad"]][x["esas"]]


def fark(x, h, d):
    """Uygun rasyo, Nakit akışı ve DCF'nin en düşüğü / fiyat - 1; üçü birden yoksa None"""
    deger = uygun(x, h, d)[0], h["nakit"], h["dcf"]
    return None if None in deger else max(0, min(deger)) / x["fiyat"] - 1


def rasyo_notu(x, r, h):
    """Uygun rasyonun notları: (başa yazılacaklar, sona yazılacaklar)"""
    k, a, p = x["k"], x["esas"], []
    (tum, n_tum), (eski, n_eski) = (uygun(x, h, d) for d in DONEM)
    m_tum, m_eski = (n and neden_metni(x, n, d) for n, d in ((n_tum, TUM), (n_eski, ESKI)))
    ayni, donem = m_tum == m_eski, lambda d: f"({d['ad'].lower()})"
    if m_tum:
        p.append(f"{RASYO[a]} yok{'' if ayni else ' ' + donem(TUM)}: {m_tum}")
    if k in IS_DEGISTI:
        p.append(f"{buyuk(IS_DEGISTI[k])}; eski işinin çarpanları sayılmadı")
    if k in MALIYET:
        p.append("2022 sonuna kadar binasını maliyetiyle yazıyordu; o yılların çarpanları sayılmadı")
    if tum is not None and carpan_gunu(r, a) < 3 * YIL:
        p.append(f"Çarpan geçmişi yalnız {virgul(carpan_gunu(r, a) / YIL)} yıl")
    kat = [(virgul(v / x["fiyat"], 0), donem(d)) for d, v in ((TUM, tum), (ESKI, eski)) if v is not None and v > 5 * x["fiyat"]]
    if kat:
        if len({n for n, _ in kat}) < len(kat):
            kat = [(kat[0][0], "(iki dönemde de)")]
        p.append(f"{GORE[a]} değer fiyatın {' ve '.join(f'{n} katı {ad}' for n, ad in kat)}: eski çarpan bugünkü şirkete uymuyor olabilir")
    if eski is not None and k in UCAK:
        p.append("Uçak kirası 2020 öncesinde kısmen borçta sayılıyordu, o dönemin çarpanı bugünküyle tam karşılaştırılamaz")
    if eski is not None and a == "fd" and r["fd20"] > 1.5 * r["fd20_ortanca"]:
        p.append(f"2020 öncesinin ortalama çarpanı ({virgul(r['fd20'])}) birkaç uç dönemden yüksek, ortancası {virgul(r['fd20_ortanca'])}")
    # "iş" ve "maliyet" yukarıda yazıldı
    return p, [f"{RASYO[a]} yok {donem(ESKI)}: {m_eski}"] if m_eski and not ayni and n_eski not in ("iş", "maliyet") else []


def notlar(x, g, r, h):
    k, nakit, dcf = x["k"], h["nakit"], h["dcf"]
    p, sona = rasyo_notu(x, r, h)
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
    return "; ".join(p + sona) or None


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


def aciklama_bolumleri(out, G, R, D, atl):
    """Açıklama sayfasının yöntem ve uyarı bölümleri"""
    kod = lambda it: ", ".join(sorted(it))
    olan = lambda sart: [x["k"] for x in out if sart(x["k"])]
    esas = {a: [x["k"] for x in out if x["esas"] == a] for a in RASYO}
    gyo = [x["k"] for x in out if x["gyo"]]
    kom, kom_fcf, fon, kur = (olan(lambda k: G[k][ad]) for ad in ("komisyon", "fcf_komisyon", "fcf_fon", "ort_kur"))
    duz24 = olan(lambda k: "2024 işletme nakdi" in G[k]["kaynak"])
    tarih = lambda k: ".".join(reversed(R[k]["bas"].split("-")))
    degisen = "; ".join(f"{k}: {IS_DEGISTI[k]} ({tarih(k)} sonrası)" for k in sorted(IS_DEGISTI))
    yok = []
    for d in DONEM:
        neden = {}
        for x in out:
            n = uygun(x, D[x["k"]], d)[1]
            if n:
                neden.setdefault(neden_metni(x, n, d), []).append(x["k"])
        yok.append((f"Uygun rasyosu olmayan, {d['ad']} ({sum(map(len, neden.values()))})", "Yeşil hücresi boş olanlar, nedenine göre:"))
        yok += [(f"  {len(v)} şirket", f"{buyuk(n)}: {kod(v)}.") for n, v in sorted(neden.items(), key=lambda a: -len(a[1]))]
    return [
        ("Yöntemler", [
            ("", "Çağkan formül vermiyor, yalnız rasyo, nakit akışı ve DCF'den söz ediyor. Varsayımlar bu çalışma için seçildi."),
            *([("ATL'ye uzaklık", f"Altın bazında, {atl[0]} kapanışı ÷ o güne kadarki en düşük − 1. Kaynak: kullanıcının {atl[0]} tarihli ATL listesi (TradingView, "
                "temettü düzeltmeli). Fiyat sütunundan iki işlem günü eski. " + "".join(f"{x['k']} listede yok. " for x in out if x["k"] not in atl[1])
                + "Yeni halka arz olanda en düşük, elindeki kısa geçmişin en düşüğü.")] if atl else []),
            ("Fiyat, borç, FAVÖK, FCF", "FD/FCF Excel'indeki rakamlar. Şirket raporuna göre düzeltilenlerin listesi o dosyanın Düzeltmeler sayfasında. "
                                        "FCF = işletme nakit akışı − yatırım − kira ödemesi. Net borçta kira yükümlülüğü de var."),
            ("Hangi şirkette hangi rasyo (yeşil)", "3 Aralık'ta diğer oturumda paylaşılan sektör tablosuna göre. Sanayi, enerji, perakende ve gıda, havacılık ve "
             "lojistik, telekom, inşaat: FD/FAVÖK. Teknoloji ve yazılım: FD/Satış. Banka ve gayrimenkul: PD/DD. Holding: PD/NAD. Bankalar ve holdingler bu listede "
             "yok. Tabloda adı geçmeyen sağlık, turizm ve sporda FD/FAVÖK alındı."),
            (f"  PD/DD uygun olanlar ({len(esas['pd'])})", kod(esas["pd"]) + "."),
            (f"  FD/Satış uygun olanlar ({len(esas['fs'])})", kod(esas["fs"]) + ". Teknoloji ürünü satan ya da üretenler (DESPC, EDATA, INDES, PATEK, PKART, REEDR gibi) "
             "yazılımcı sayılmadı, onlarda FD/FAVÖK."),
            ("Tüm yılların çarpanı", "Evo'nun günlük çarpanlarından, 24.12.2026'ya kadar: FD/FAVÖK ve F/K 2017 başından, PD/DD Ağustos 2016'dan beri; sonradan halka arz "
             "olanda elindeki yıllar kadar. Eksi günler ile FD/FAVÖK, F/K ve FD/Satış'ta 100'ün, PD/DD'de 50'nin üstündeki günler sayılmadı, kalanların ortancası "
             "alındı. En az 250 geçerli gün (bir yıl), günlerin en az yarısı ve ortanca en çok 30 (PD/DD'de 10) olmak şartıyla; bu sınırlar bu çalışma için seçildi."),
            ("2020 öncesinin çarpanı", "Aynı günlük çarpanların Şubat 2020 sonuna kadarki ortalaması. En az 372 geçerli gün (dönemin yarısı) ve ortalama en çok 30 "
             "(PD/DD'de 10) olmak şartıyla; bu sınırlar da bu çalışma için seçildi."),
            (GORE["fd"], "Geçmiş FD/FAVÖK × son 12 ayın FAVÖK'ü − net borç; pay sayısına bölünür. Tüm yıllar'da FAVÖK'ten kira, net borçtan kira yükümlülüğü "
             "düşülmedi, çünkü Evo çarpanı öyle hesaplıyor. 2020 öncesi'nde ikisi de düşüldü: o dönemin çoğunda kira FAVÖK'ten düşülmüş, borca yazılmamıştı "
             "(kural 2019'da değişti)."),
            (GORE["fk"], "Geçmiş F/K × (son 12 ayın vergi öncesi kârı − net parasal kazanç) × (1 − vergi) × ana ortaklığın payı; pay sayısına bölünür. Parasal kazanç "
             "çıkarıldı, çünkü 2023 sonuna kadarki çarpanlarda yoktu; sonrakilerde var, o yüzden Tüm yıllar'da tam karşılaştırılamaz. Hiçbir şirkette uygun rasyo "
             "değil, bilgi için."),
            (GORE["pd"], "Geçmiş PD/DD × ana ortaklığın özkaynağı; pay sayısına bölünür."),
            (GORE["fs"], "Geçmiş FD/Satış × son 12 ayın satışı − net borç (2020 öncesi'nde kira yükümlülüğü hariç); pay sayısına bölünür. Yalnız yazılım şirketlerinde. "
             "Evo'da FD/Satış boş olduğu için günlük piyasa değeri, o günkü borç ve satıştan hesaplandı. 2021 ve 2022 yıllık raporlarının geçerli olduğu günler "
             "sayılmadı: Evo'da o yılların bilançosu sonradan enflasyona göre düzeltilmiş."),
            ("Nakit akışı", "Son üç 12 aylık dönemin (Ekim 2023 − Eylül 2026) FCF ortalaması × 10 − kira hariç net borç + ek kalemler; pay sayısına bölünür. Geçmiş çarpan "
             "kullanmaz, iki ana sütunda aynıdır. 10, FD/FCF taramasındaki sınırla aynı. Fona yatan para harcanmış, fon satışı kazanılmış sayılmadı; FD/FCF "
             "Excel'indeki FCF'te ikisi de duruyor."),
            ("DCF", "(Faaliyet kârı − banka ve kart komisyonu) × (1 − vergi) ÷ istenen reel getiri − net borç + ek kalemler; pay sayısına bölünür. İki ana sütunda "
                    "aynıdır. Kârın bugünkü düzeyde kaldığı, büyümediği, yatırımın amortisman kadar olduğu varsayıldı."),
            ("Enflasyon", "Hesap enflasyondan arındırılmış yapıldı. Faaliyet kârı bilanço tarihinden Aralık 2026'ya 2026 enflasyonuyla taşındı. 2027 ve 2028 enflasyonu "
                          "değeri değiştirmez, istenen getirinin TL karşılığını gösterir."),
            (f"Dövizle rapor edenler ({len(kur)})", "Faaliyet kârı 24.12.2026 kuruna, eski yılların nakit akışı son 12 ayın ortalama kuruna taşındı. " + kod(kur) + "."),
            ("Faaliyet kârı", "Brüt kâr − genel yönetim, pazarlama ve ar-ge giderleri. \"Esas faaliyetlerden diğer gelir ve giderler\" dahil değil."),
            ("Ek kalemler", "İştirakler + uzun vadeli finansal yatırımlar − azınlık payı − bilançodaki \"diğer finansal yükümlülükler\"; hepsi bilanço değeriyle. "
                            "FD/FCF Excel'inde bunlar FD'ye katılmıyor."),
            (FARK, "O ana sütundaki uygun rasyo, Nakit akışı ve DCF'nin en düşüğü ÷ 24.12.2026 fiyatı − 1. Üçünden biri bile yoksa boş. Sayfa Tüm yıllar'daki farka "
                   "göre sıralı."),
        ]),
        ("Dikkat", [
            ("Hedef fiyat değil", "Her şirkete aynı kural uygulandı. Büyüyen şirketin DCF'si düşük, kârı geçici olarak yükselen şirketinki yüksek çıkar."),
            ("Enflasyon muhasebesi", "2023 sonuna kadarki bilançolar enflasyona göre düzeltilmemişti; o yılların çarpanları bugünkü rakamlarla tam karşılaştırılamaz. "
             "2020 öncesi'nin tamamı böyle."),
            ("Sanayi şirketlerinde PD/DD yüksek çıkar", "Bugünkü özkaynak enflasyona göre düzeltilmiş, geçmiş çarpanların çoğu düzeltilmemiş yıllardan. O yüzden bu "
             "şirketlerde PD/DD'ye göre değere tek başına bakılmamalı."),
            ("Gayrimenkulde PD/DD", "Binalar eski yıllarda da bugün de piyasa değeriyle yazılı, karşılaştırma daha sağlam. İki istisna: eski yıllarda borcu yüksek, "
             "özkaynağı küçük olanların (AKFGY, ATAGY, KGYO, KRGYO, NUGYO, PEKGY, TSGYO, TURGG; 2020 öncesi'nde SNGYO da) ve konut projelerini maliyetle yazanların "
             "(DAPGM, EKGYO, IHLGM, KUYAS, PSGYO) eski PD/DD'si yüksek, çıkan değer şişkin."),
            ("Borçlu şirketlerde F/K düşük çıkar", "Kredi faizi kârı düşürüyor, enflasyonun borcu eritmesinden gelen kazanç ise hesaba katılmıyor."),
            ("İşi değişenler", "Raporların 1. notuna, halka arzdaki unvana ve satıştaki sıçramalara bakıldı. Tüm yıllar'da yalnız yeni işin çarpanları sayıldı, "
             f"2020 öncesi boş: {degisen}."),
            ("AKMGY", f"2022 sonuna kadar binasını maliyetiyle yazıyordu. Tüm yıllar'da yalnız {tarih('AKMGY')} sonrasının çarpanları sayıldı, 2020 öncesi PD/DD'si boş."),
            ("AYGAZ", "2020 öncesi ortalamaları Evo'da sonradan biraz değişmiş (FD/FAVÖK 8,42 → 8,29); 20.12.2026'da alınanlar kullanıldı."),
            ("BUCIM", "Aralık 2026 bedellisinden giren 1.484 mn özkaynağa da eklendi (pay sayısı artırım sonrası, net borçtan da düşülmüştü)."),
            ("DOCO", "Evo'da çarpanı yalnız 10.03.2026'dan beri var, rasyoları iki ana sütunda da boş."),
            *yok,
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


def baslik_yaz(ws, kolon, sola, yukseklik):
    """İki başlık satırı: ana sütunlar (BAS - 1) ve altlarında sütunlar (BAS)"""
    renk = {d["ad"]: d["renk"] for d in DONEM}
    m.baslik_satiri(ws, BAS, [ad for _, ad, _ in kolon], [w for *_, w in kolon])
    bas = 1
    for j, (ana, ad, _) in enumerate(kolon, 1):
        koyu, acik = renk.get(ana, GRI)
        alt = ws.cell(BAS, j)
        alt.fill = PatternFill("solid", fgColor=acik)
        alt.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if ad in sola else "right", indent=int(ad == "Not"))
        ws.cell(BAS - 1, j).fill = PatternFill("solid", fgColor=koyu if ana else acik)
        if j == len(kolon) or kolon[j][0] != ana:       # ana sütun bitti
            if ana:
                m.koy(ws, BAS - 1, bas, ana, m.KALIN, hizala=Alignment(horizontal="center", vertical="center"))
                ws.merge_cells(start_row=BAS - 1, end_row=BAS - 1, start_column=bas, end_column=j)
            bas = j + 1
    ws.row_dimensions[BAS - 1].height, ws.row_dimensions[BAS].height = 18, yukseklik


def bitir(ws, kolon, son, dondur):
    """Ana sütunların arasına çizgi, süzgeç, sabit başlık"""
    for j in range(2, len(kolon) + 1):
        if kolon[j - 1][0] != kolon[j - 2][0]:
            for i in range(BAS - 1, son + 1):
                ws.cell(i, j).border = Border(left=Side(style="thin", color="7F7F7F"))
    ws.freeze_panes = f"{dondur}{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:{openpyxl.utils.get_column_letter(len(kolon))}{son}"
    ws.print_title_rows = f"{BAS - 1}:{BAS}"


def hesap_sayfasi(ws, out, G, R, D, V, tufe):
    kolon = hesap_sutunlari()
    HH = sutunlar(kolon)
    m.koy(ws, 1, 1, "Adil değer hesabı: girdiler ve formüller", m.BASLIK)
    m.koy(ws, 2, 1, "Tutarlar milyon TL. Siyah rakamlar formül, maviler girdi. Fiyat, net borç, kira yükümlülüğü, FAVÖK, kira ödemesi ve son 12 ayın FCF'i "
                    "FD/FCF Excel'inden.")
    m.koy(ws, 3, 1, "Boş çarpan: o dönemin çarpanı kullanılamıyor. Yöntemler ve varsayımlar Açıklama sayfasında.")
    baslik_yaz(ws, kolon, {"Kod"}, 54)
    tufe_ad, tufe_v = (f"'Açıklama'!${s}${tufe[0]}:${s}${tufe[1]}" for s in "AB")
    for i, x in enumerate(out, BAS + 1):
        k, g, r, h = x["k"], G[x["k"]], R[x["k"]], D[x["k"]]
        c = lambda ad: f"{HH[ad]}{i}"               # ad: sütun adı ya da (dönem, sütun adı)

        def yaz(ad, v, font=m.NORMAL, bicim=m.MN, hizala=None):
            m.koy(ws, i, list(HH).index(ad) + 1, v, font, bicim, hizala)

        girdi = lambda ad, v, bicim=m.MN: yaz(ad, v, m.GIRDI_F, bicim)
        avro = lambda v, n=4: f"={round(v / m.EUR_TL, n)}*{V['eur']}" if k == "DOCO" else round(v, n)
        yaz("Kod", k, bicim=None)
        girdi("Kapanış (TL)", x["fiyat"], TL)
        girdi("Pay sayısı (mn)", round(h["pay"], 6))
        for ad, alan_ in (("Net borç", "net_borc"), ("Kira yükümlülüğü", "borc"), ("FAVÖK", "favok"), (KIRA, "kira"), ("FCF, son 12 ay", "fcf")):
            girdi(ad, avro(m.z(x[alan_])))
        girdi((TUM["ad"], GECMIS), round(carpan_gunu(r, x["esas"]) / YIL, 1), "0.0")

        # rasyolar: çarpan kullanılabiliyorsa girdileri yazılır; bugünkü rakam eksiyse değer boş kalır
        var = {(d["ad"], a): not carpan_neden(k, a, r, d) for d in DONEM for a in RASYO}
        biri = lambda *rasyo: any(var[d["ad"], a] for d in DONEM for a in rasyo)
        if biri("fk"):
            for ad, alan_ in ((VOK, "vok"), (NPP, "npp"), (TOP, "top")):
                girdi(ad, avro(m.z(r[alan_]), 3))
        if biri("fk", "pd"):
            girdi(OZK, avro(r["ozk"], 3))
        if biri("fs"):
            girdi(SATIS, r["satis"])
        pay, kar = c("Pay sayısı (mn)"), f"({c(VOK)}-{c(NPP)})"
        for d in DONEM:
            for a in RASYO:
                if var[d["ad"], a]:
                    girdi((d["ad"], carpan_adi(a, d)), r[a + d["ek"]], "0.00")
            ort = {a: c((d["ad"], carpan_adi(a, d))) for a in RASYO}
            fav = f"({c('FAVÖK')}-{c(KIRA)})" if d["kira"] else c("FAVÖK")
            borc = [c("Net borç")] + [c("Kira yükümlülüğü")] * d["kira"] + [c(UZUN)] * (k == "TCELL")
            borc = f"({'-'.join(borc)})" if len(borc) > 1 else borc[0]
            formul = {
                "fd": f'=IF(OR({ort["fd"]}="",{fav}<=0),"",({ort["fd"]}*{fav}-{borc})/{pay})',
                "fk": f'=IF(OR({ort["fk"]}="",{kar}<=0,{c(OZK)}*{c(TOP)}<=0),"",{ort["fk"]}*{kar}*(1-{V["vergi"]})*MIN(1,{c(OZK)}/{c(TOP)})/{pay})',
                "pd": f'=IF(OR({ort["pd"]}="",{c(OZK)}<=0),"",{ort["pd"]}*{c(OZK)}/{pay})',
                "fs": f'=IF({ort["fs"]}="","",({ort["fs"]}*{c(SATIS)}-{borc})/{pay})',
            }
            for a in RASYO:
                yaz((d["ad"], TLAD[a]), formul[a], bicim=TL)

        for ad, alan_ in (("FCF, 12 ay 2025/9", "fcf25"), ("FCF, 12 ay 2024/9", "fcf24"), (DUSULEN, "fcf_komisyon"), (FON, "fcf_fon"),
                          ("İştirakler", "istirak"), (UZUN, "fin_yatirim"),
                          ("Diğer finansal borçlar", "diger_borc"), ("Banka ve kart komisyonu", "komisyon")):
            if g[alan_] is not None:
                girdi(ad, g[alan_])
        yaz("Ortalama FCF", f"=AVERAGE({c('FCF, son 12 ay')}:{c('FCF, 12 ay 2024/9')})-{c(DUSULEN)}-{c(FON)}")
        if m.z(x["azinlik"]) > 0:
            girdi("Azınlık payı", round(x["azinlik"], 2))
        yaz("Ek kalemler", f"={c('İştirakler')}+{c(UZUN)}-{c('Azınlık payı')}-{c('Diğer finansal borçlar')}")
        yaz(NAKIT, f'=IF({c("Ortalama FCF")}<=0,"",({c("Ortalama FCF")}*{V["carpan"]}-({c("Net borç")}-{c("Kira yükümlülüğü")})'
                                f'+{c("Ek kalemler")})/{pay})', bicim=TL)
        girdi("Faaliyet kârı", f"={g['efk']}*{V['eur']}" if k == "DOCO" else g["efk"])
        yaz("Bilanço", g["bilanco"], bicim=None, hizala=m.SAG)
        if g["ort_kur"]:
            girdi("12 ayın ortalama kuru", f"={V['eur']}" if k == "DOCO" else g["ort_kur"], "0.00")
        yaz("Aralık 2026 katsayısı", f'=IF({c("12 ayın ortalama kuru")}="",{V["tufe25"]}*(1+{V["enf2026"]})/INDEX({tufe_v},MATCH("TÜFE, "&{c("Bilanço")},{tufe_ad},0)),'
                                     f'IF({c("Bilanço")}="USD",{V["usd"]},{V["eur"]})/{c("12 ayın ortalama kuru")})', bicim="0.0000")
        efk = f"{c('Faaliyet kârı')}-{c('Banka ve kart komisyonu')}"
        yaz(DCF, f'=IF({efk}<=0,"",(({efk})*(1-{V["vergi"]})/{V["reel"]}*{c("Aralık 2026 katsayısı")}-{c("Net borç")}+{c("Ek kalemler")})/{pay})', bicim=TL)
    bitir(ws, kolon, BAS + len(out), "B")
    return HH


def sonuc_sayfasi(ws, out, G, R, D, HH, atl):
    atl_adi, son = f"ATL'ye uzaklık (altın, {atl[0]})" if atl else None, BAS + len(out)
    kolon = sonuc_sutunlari(atl_adi)
    SH = sutunlar(kolon)
    m.koy(ws, 1, 1, "Adil değer (hisse başına TL)", m.BASLIK)
    m.koy(ws, 2, 1, "Tüm yıllar: şirketin 2017'den 24.12.2026'ya kadarki ortanca çarpanı, 2020 öncesi: 2020 Mart'tan önceki ortalama çarpanı bugünkü rakamlarına "
                    "uygulanırsa çıkan değer. Nakit akışı ve DCF geçmiş çarpan kullanmaz, iki tarafta aynıdır.")
    m.koy(ws, 3, 1, "Yeşil: şirketin türüne uygun rasyo; farka yalnız o, Nakit akışı ve DCF girer. Yeşil ama boş: uygun rasyo bu, hesaplanamıyor, nedeni Not'ta. "
                    "0,00: çıkan değer borcu karşılamıyor.")
    baslik_yaz(ws, kolon, {"Kod", "Şirket", "Not"}, 42)
    alan = lambda ad: f"'Adil değer hesabı'!${HH[ad]}${BAS + 1}:${HH[ad]}${son}"
    f_ = {x["k"]: fark(x, D[x["k"]], TUM) for x in out}
    sira = sorted(out, key=lambda x: (f_[x["k"]] is None, -(f_[x["k"]] or 0), uygun(x, D[x["k"]], TUM)[0] is None, x["k"]))
    for i, x in enumerate(sira, BAS + 1):
        k, esas = x["k"], TLAD[x["esas"]]
        getir = lambda ad: f"INDEX({alan(ad)},MATCH($A{i},{alan('Kod')},0))"
        yaz = lambda ad, v, bicim=None, hizala=None, font=m.NORMAL: m.koy(ws, i, list(SH).index(ad) + 1, v, font, bicim, hizala)
        yaz("Kod", k)
        yaz("Şirket", x["unvan"])
        if atl and k in atl[1]:
            yaz(atl_adi, atl[1][k], "#,##0.0%", font=m.GIRDI_F)
        yaz(FIYAT, "=" + getir("Kapanış (TL)"), TL)
        for d in DONEM:
            harf = lambda ad: SH[d["ad"], ad]
            for ad in (*TLAD.values(), NAKIT, DCF):
                v = getir(ad if ad in (NAKIT, DCF) else (d["ad"], ad))
                yaz((d["ad"], ad), f'=IF({v}="","",MAX(0,{v}))', TL, m.SAG, m.KALIN if ad == esas else m.NORMAL)
            ws[f"{harf(esas)}{i}"].fill = YESIL
            uc = f"{harf(esas)}{i},{harf(NAKIT)}{i}:{harf(DCF)}{i}"
            yaz((d["ad"], FARK), f'=IF(COUNT({uc})=3,MIN({uc})/{SH[FIYAT]}{i}-1,"")', "+0%;-0%;0%", m.SAG)
        yaz("Not", notlar(x, G[k], R[k], D[k]), hizala=Alignment(horizontal="left", indent=1))
    bitir(ws, kolon, son, SH[TUM["ad"], TLAD["fd"]])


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


def atl_oku(yol):
    """(liste tarihi, {kod: uzaklık})"""
    with open(yol, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    tarih, = {r["tarih"] for r in satirlar}
    return ".".join(reversed(tarih.split("-"))), {r["kod"]: float(r["uzaklik"]) for r in satirlar}


def kitap(out, G, R, atl=None):
    """Üç sayfalık çalışma kitabı"""
    D = {x["k"]: hesapla(x, G[x["k"]], R[x["k"]]) for x in out}
    wb = openpyxl.Workbook()
    sonuc, hesap, acik = wb.active, wb.create_sheet("Adil değer hesabı"), wb.create_sheet("Açıklama")
    sonuc.title = "Adil değer"
    acik.column_dimensions["A"].width = 42
    acik.column_dimensions["B"].width = 125
    V, tufe, i = varsayim_yaz(acik, 1)
    e.bolum_yaz(acik, i + 1, aciklama_bolumleri(out, G, R, D, atl))
    HH = hesap_sayfasi(hesap, out, G, R, D, V, tufe)
    sonuc_sayfasi(sonuc, out, G, R, D, HH, atl)
    for ws in wb.worksheets:
        e.sayfa_ayari(ws)
    return wb


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--atl", help="kod,uzaklik,tarih sütunlu CSV; özel liste, --cikti ile birlikte verilir")
    p.add_argument("--cikti", type=Path, default=e.CIKTI.with_name("Cagkan_Adil_Deger.xlsx"))
    a = p.parse_args()
    if a.atl and m.KOK in a.cikti.resolve().parents:
        p.error("ATL listesi özel, depo herkese açık: --cikti ile depo dışında bir yol ver")
    out, G, R = hazirla()
    kitap(out, G, R, a.atl and atl_oku(a.atl)).save(a.cikti)
    print(a.cikti, len(out), "şirket")


if __name__ == "__main__":
    main()
