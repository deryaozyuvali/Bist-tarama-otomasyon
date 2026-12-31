"""Katmanlı metodolojinin kendi Excel'i (metodoloji/METODOLOJI.md, katman 1-13). Çağkan ve adil değer Excel'lerinden ayrı durur.

    python3 temel/katman_excel.py        -> results/temel/2026-12-31/Katmanli_Hisse_Secimi.xlsx

Sayfalar: Ana liste (güvenlik payı olan herkes, üç grupta; kullanıcının kararı), Ucuz çıkmayanlar (katman 1'i ya da 2'yi geçen ama payı olmayanlar), Nakdi eksi olanlar (2.2'de yalnız nakit yüzünden takılanlar; kullanıcının kararıyla ayrı), Derin değer (katman 11, ayrı),
Bütün şirketler, Kurallar. Fiyat hücreleri mavi: elle değiştirilince değer/fiyat ve sonuç yeniden hesaplanır.
Değer, iki yöntem (hisse başına):
- Temettü (katman 1): yalnız 1.1 ve 1.2'yi geçenlerde. Normal: Ke %7, kendi büyümesi (en çok %3). Kötü: Ke %10, büyüme 0.
- Nakit: iki yoldan hesaplanır, küçüğü alınır (katman 14, hissedar_nakdi.py). Normal = üç yılın ortalaması / %7, kötü = ortalama ile son 12 ayın küçüğü / %10; büyüme yok.
  Firma yolu: serbest nakit / getiri - net borç (kirasız) - azınlık payı - devlete lisans borcu. Hissedar yolu: faizden sonra hissedara kalan / getiri + varsa net nakit - azınlık payı - lisans borcu.
  İştirak ve yatırımların değeri eklenmez, "Elle bakılacaklar"da yazar. Kötüde şirket en az yıprandığı kadar yatırım yapmış sayılır (6.4).
Bütün veri katman_veri.py'den: Evo ve KAP tabloları. Çağkan ve adil değer çalışmalarının verisi ve varsayımı kullanılmaz (kullanıcının talimatı).
"""
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as harf

import borc_yastigi
import derin_deger
import doviz_pozisyonu
import bakim_yatirimi
import fiyat_varlik
import hissedar_nakdi
import katman_veri
import temettu_degeri

CIKTI = Path(__file__).resolve().parent.parent / "results/temel/2026-12-31/Katmanli_Hisse_Secimi.xlsx"
HAM = fiyat_varlik.HAM
DEVLET_BORCU = {"TCELL": 38600, "TTKOM": 135800, "TAVHL": 22440}                       # mn TL, 2026/9 raporları; net borçta yok
FIYATI_DEVLET = {"TCELL", "TTKOM", "NTGAZ", "BASGZ", "ARASE", "AHGAZ", "ENJSA"}     # telekom ve dağıtım şirketleri; başka sektörler tek tek işaretlenmedi
PERAKENDE = "Gıda Perakendeciliği"
NORMAL, KOTU, SINIR = 1.5, 1.0, 0.9


def nakit_degeri():
    v, b, akis = katman_veri.tablo(), katman_veri.bilanco(), hissedar_nakdi.akim()
    v = v.join(b[["net_borc", "azinlik_ozk", "istirak", "fin_yat"]] / 1e6).join(pd.read_csv(HAM / "katman/pay.csv", index_col="kod"))
    v["borc"] = v.net_borc - v.kira_borcu                                        # kira serbest nakitten düşüldü, borçtan ikinci kez düşülmez
    v["ek"] = -v.azinlik_ozk.clip(lower=0).fillna(0) - pd.Series(DEVLET_BORCU).reindex(v.index).fillna(0)
    v["son"], v["istirak"], v["fin_yat"] = v.fcf, v.istirak.fillna(0), v.fin_yat.fillna(0)
    s = {}
    for k, x in v.iterrows():
        n, nakit = x.pay_mn, max(0, -x.borc)
        # 1. yol, firma: serbest nakit / getiri - net borç. 2. yol, hissedar (katman 14): faizden sonra kalan / getiri; borç düşülmez, net nakit varsa eklenir
        n1, k1 = (x.fcf_ort / .07 - x.borc + x.ek, min(x.fcf_ort, x.son) / .10 - x.borc + x.ek) if x.fcf_ort > 0 else (np.nan, np.nan)
        o, o26 = (akis.ort_h.get(k, np.nan), akis.s26.get(k, np.nan))
        n2, k2 = o / .07 + nakit + x.ek, min(o, o26) / .10 + nakit + x.ek
        k1, k2 = np.fmin(n1, k1), np.fmin(n2, k2)   # eksi nakitte %10'a bölmek kötüyü normalden iyi göstermesin
        odeme = -(akis.loc[k, ["h24", "h25", "h26"]].fillna(0).mean()) if k in akis.index else 0.0
        s[k] = {"odeme": odeme, "fcf_son": x.son, "istirak_pd": (x.istirak + x.fin_yat) / (x.fiyat * n), "fonlu": x.fin_yat > .2 * x.fiyat * n, "hissedar": o, "hissedar_son": o26, "suphe": bool(akis.suphe.get(k, False)),
                "firma_n": n1 / n, "hissedar_n": n2 / n, "nd_n": np.nan if pd.isna(n1) else np.fmin(n1, n2) / n, "nd_k": np.nan if pd.isna(k1) else np.fmin(k1, k2) / n,
                "nd_10": (x.fcf_10 / .07 - x.borc + x.ek) / n}
    y = pd.DataFrame(s).T.infer_objects()
    return y.join(v[["unvan", "fcf_ort", "fcf24", "fcf25", "yil_olculen", "yil_arti", "amortisman_yok", "kaynak", "f24", "diger_borc", "diger_yatirim"]])


def temettu():
    t, k = temettu_degeri.hesapla(.07, .03), temettu_degeri.hesapla(.10, 0.0)
    g = (t.d26 > 0) & (t.yil >= 5) & ~t.sektor.isin(temettu_degeri.AYRI) & t.zarar_yok & (t.dagitim <= 1) & (t.fcf >= t.r26) & ~temettu_degeri.borcla_odeyen(t)[0]
    return pd.DataFrame({"td_n": t.deger_fiyat * t.son_fiyat, "td_k": k.deger_fiyat * t.son_fiyat, "td_oran": t.deger_fiyat, "kasadan": temettu_degeri.borcla_odeyen(t)[1]})[g]


def veri():
    f = pd.read_csv(HAM / "katman/pay.csv", index_col="kod")
    dd = derin_deger.hesapla()
    a, fv, sk = borc_yastigi.hesapla(), fiyat_varlik.hesapla(), katman_veri.oku("sirket.csv")
    d = f.join(dd[["pddd", "nvd", "pd_nvd", "fd_nf", "sektor_c", "erime", "doviz", "son4"]], how="left")
    d["sektor"] = sk.sektor.reindex(d.index)
    d = d.join(fv[["getiri", "favok_deg", "is_saglam", "fcf", "borc_favok", "borc_uyarisi", "faiz_kat", "odenen_faiz", "f26", "dayanir"]])
    d = d.join(a[["w", "m", "k", "kr", "bf24", "s24", "s26", "yat", "bakim", "nis", "net_borc", "deger_borc", "uzaklik"]]).join(nakit_degeri()).join(temettu())
    b = pd.read_csv(HAM / "sermaye_yapisi/bedelli.csv", index_col="kod")
    d["bedelli"] = b[[f"b{i}" for i in range(22, 27)]].notna().sum(axis=1).reindex(d.index).fillna(0).astype(int)
    q = pd.read_csv(HAM / "bayes/favok_ceyrek.csv", index_col="kod").reindex(d.index)
    o = pd.DataFrame({c: q[f"q26{c}"] / q[f"q25{c}"].where(q[f"q25{c}"] > 0) - 1 for c in (2, 3)})
    d["ceyrek"] = np.where((o <= -.2).all(axis=1) & ~d.doviz.fillna(False).astype(bool), "iki çeyrek kötü", np.where((o >= .2).all(axis=1), "iki çeyrek iyi", np.where(o.notna().all(axis=1), "karışık", None)))
    p = doviz_pozisyonu.hesapla()
    d["doviz_acik"], d["doviz_bilinen"] = p.uyari.reindex(d.index).fillna(False).astype(bool), d.index.isin(p.index) | d.doviz.fillna(False).astype(bool)
    nn = -d.net_borc / (d.fiyat * d.pay_mn * 1e6)
    d["bos_nakit"] = (nn > .3) & (sk.temettu_yil.reindex(d.index) == 0)
    d["dusen"] = d.getiri <= -.4
    d["k1"], d["k2"] = d.td_oran > 1, d.dusen & d.is_saglam.fillna(False).astype(bool)
    d["nakitsiz"] = d.dusen & (d.favok_deg >= -.1) & (d.fcf <= 0) & (d.k > 0)
    # 12.2 ve 8.2: satış kararı elle, grafikten (kullanıcı). Buradaki yalnız işin bozulduğunu haber verir
    kotu = d.ceyrek == "iki çeyrek kötü"
    d["bak"] = np.where(kotu & (d.getiri > 0), "Bak: iş bozuluyor, fiyatı yükselmiş", np.where(kotu, "Bak: iş bozuluyor", np.where(d.ceyrek.isna() | d.doviz.fillna(False).astype(bool), "ölçülmedi", None)))
    d = d.join(bakim_yatirimi.hesapla(d.yat, d.bakim))
    d["nd_k"] -= d.eksik_yat.fillna(0) / .10 / d.pay_mn   # 6.4: karamsar hesapta şirket en az yıprandığı kadar yatırım yapar (kullanıcının kararı)
    dn = pd.read_csv(HAM / "katman/denetci.csv", index_col="kod").reindex(d.index)
    d["denetci"] = np.where(dn.gorus.notna(), dn.gorus, np.where(dn.okundu == 1, "çekince bulunmadı", "okunamadı"))
    d["uyari"], d["soru"] = d.apply(uyarilar, axis=1), d.apply(sorular, axis=1)
    return d


def uyarilar(x):
    per, u = x.sektor == PERAKENDE, []
    b = "" if pd.isna(x.borc_uyarisi) else x.borc_uyarisi
    if "borç yüksek" in b:
        u.append("borç FAVÖK'ün 2 katından çok" if x.borc_favok > 2 else "FAVÖK eksi, borcu ölçülemiyor")
    if "kısa vade" in b:
        u.append("kısa vadeli borcu nakdinden çok")
    if x.deger_borc < 2:
        u.append("borca göre değeri düşük")
    faiz = -x.odenen_faiz / x.f26 if x.f26 > 0 else np.nan
    if not per and (faiz > .5 or "faiz ağır" in b):
        u.append("faiz FAVÖK'ün yarısından çok" if faiz > .5 else "faiz FAVÖK'ün üçte birinden çok")
    if x.bf24 > 0 and x.borc_favok > max(1, x.bf24 + .5):
        u.append("borcu artıyor")
    if x.fcf_ort > 0 and x.hissedar <= 0:
        u.append("faizden sonra hissedara nakit kalmıyor")
    if x.odeme > .1 * x.f26 / 1e6 > 0 and x.hissedar < x.odeme and x.net_borc > 0:
        u.append("temettüsü kalan nakdinden çok, farkı borçla ödüyor")
    if x.denetci not in ("çekince bulunmadı", "okunamadı"):
        u.append("denetçi: " + x.denetci)
    if x.doviz_acik:
        u.append("döviz açığı")
    if x.bedelli >= 2:
        u.append(f"sık bedelli ({x.bedelli} yıl)")
    if x.m < x.w:
        u.append("büyümesi nakit yer")
    if x.ceyrek == "iki çeyrek kötü":
        u.append("üst üste iki kötü çeyrek")
    if per and x.nis < 0 and x.s26 < x.s24:
        u.append("satış küçülüyor, tedarikçi borcu geri ödenecek")
    return "; ".join(u) or None


def sorular(x):
    s = []
    if x.name in FIYATI_DEVLET:
        s.append("fiyatını devlet koyuyor")
    if x.kr <= 0:
        s.append("büyümeye para kalmıyor")
    if x.nd_n > 0 and pd.isna(x.hissedar):
        s.append("dövizle rapor ediyor ya da verisi eksik, hissedara kalan nakit ölçülmedi")
    if x.nd_n > 0 and x.yat_oran < .5:
        s.append("yatırımı yıpranmasının yarısından az, normal nakit değeri yüksek görünüyor olabilir")
    if x.kasadan is True:
        s.append("dağıttığı üç yılda kalan nakdinden çok, farkı kasasından ödüyor")
    if x.suphe:
        s.append("bedelli parası nakit akışında görünmüyor, hissedara kalan nakit yüksek çıkabilir")
    if x.bos_nakit:
        s.append("nakdi çok, temettüsü yok")
    if x.bedelli == 1:
        s.append("bir kez bedelli yaptı")
    if not x.doviz_bilinen:
        s.append("döviz açığı raporundan okunamadı")
    if x.net_borc < 0 and x.nis < 0:
        s.append("nakdi tedarikçiye borcundan geliyor olabilir")
    if x.nd_n > 0 and x.fcf_ort > 1.5 * max(x.fcf_son, 1e-9):
        s.append("son 12 ayın nakdi üç yıl ortalamasının çok altında")
    if x.nd_n > 0 and min(x.fcf_ort, x.fcf_son) > .8 * x.f26 / 1e6 > 0:
        s.append("nakdi FAVÖK'üne yakın ya da ondan büyük: stok ve alacak azalmasından gelmiş olabilir, sürmez")
    if x.nd_n > 0 and x.fcf_son > 1.5 * x.fcf_ort > 0:
        s.append("son 12 ayın nakdi üç yıl ortalamasının çok üstünde, sürmeyebilir")
    if x.nd_n > 0 and pd.isna(x.f26):
        s.append("borç, faiz ve marj uyarıları ölçülemedi: uyarısız görünmesi temiz demek değil")
    if x.fonlu is True:
        s.append("fonu ve kâğıdı çok: nakdinin ne kadarının işten geldiğine raporundan bak")
    if x.fcf_ort > 0 and x.diger_borc > .4 * x.fcf_ort:
        s.append("nakdinin büyük kısmı 'diğer borç' artışından, ortaktan alınan para olabilir")
    if x.fcf_ort > 0 and x.diger_yatirim < -.3 * x.fcf_ort and x.name not in katman_veri.YATIRIM_DIGERDE:
        s.append("yatırım bölümünde büyük bir 'diğer' çıkış var, gerçek yatırımı daha çok olabilir")
    if x.istirak_pd > .3:
        s.append(f"iştirak ve yatırımları büyük (piyasa değerinin %{x.istirak_pd * 100:.0f} kadarı), nakit değerine katılmadı")
    if x.nd_n > 0 and x.yil_olculen >= 7 and x.yil_arti < .6 * x.yil_olculen:
        s.append(f"ölçülen {x.yil_olculen:.0f} yılın yalnız {x.yil_arti:.0f} tanesinde nakdi artı")
    if x.nd_n > x.fiyat and x.nd_10 < x.fiyat:
        s.append("on yıllık ortalama nakdine göre fiyatı ucuz değil, son üç yılı geçmişinden iyi")
    return "; ".join(s) or None


# ---------------------------------------------------------------- yazım
YAZI, KOYU, MAVI = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True), Font(name="Arial", size=10, color="0000FF")
BASLIK, ALT = PatternFill("solid", fgColor="1F4E78"), PatternFill("solid", fgColor="DDEBF7")
YESIL, SARI = PatternFill("solid", bgColor="C6E0B4"), PatternFill("solid", bgColor="FFF2CC")
CIZGI = Border(bottom=Side(style="hair", color="BFBFBF"))
ORAN, YUZDE, PARA, TAM = '0.00"x"', "0%", "#,##0.00", "#,##0"
BAS = 4


def say(u):
    return 0 if pd.isna(u) else u.count(";") + 1


def bos(v):
    return None if v is None or (isinstance(v, (float, np.floating)) and not np.isfinite(v)) else v.item() if isinstance(v, np.generic) else v


def sayfa(wb, ad, baslik, alt, kolon, d):
    """kolon: (başlık, genişlik, biçim, x -> değer ya da "=..." kalıbı; kalıpta {Başlık} o satırın hücresi)"""
    ws = wb.create_sheet(ad)
    ws["A1"], ws["A2"] = baslik, alt
    ws["A1"].font, ws["A2"].font = Font(name="Arial", size=14, bold=True), Font(name="Arial", size=10, italic=True, color="595959")
    yer = {k[0]: harf(i) for i, k in enumerate(kolon, 1)}
    for i, (b, gen, _, _) in enumerate(kolon, 1):
        c = ws.cell(BAS, i, b)
        c.font, c.fill, c.alignment = Font(name="Arial", size=10, bold=True, color="FFFFFF"), BASLIK, Alignment(wrap_text=True, vertical="center", horizontal="center")
        ws.column_dimensions[harf(i)].width = gen
    ws.row_dimensions[BAS].height = 48
    for r, (k, x) in enumerate(d.iterrows(), BAS + 1):
        for i, (b, gen, bicim, deger) in enumerate(kolon, 1):
            v = deger(k, x) if callable(deger) else deger
            if isinstance(v, str) and v.startswith("="):
                v = re.sub(r"\{(.+?)\}", lambda e: f"{yer[e[1]]}{r}", v)
            c = ws.cell(r, i, bos(v))
            c.font = KOYU if b == "Kod" else MAVI if b.startswith("Fiyat") else YAZI
            c.border, c.alignment = CIZGI, Alignment(vertical="center", wrap_text=gen >= 28, horizontal="right" if bicim and b != "Uyarı sayısı" else "center" if b in ("Uyarı sayısı", "Son iki çeyrek", "Güvenlik payı", "Nakdi ne yiyor", "Son 12 ay FAVÖK'ü", "Dövizle rapor ediyor", "2016-2025'te nakdi artı olan yıl") else None)
            if bicim:
                c.number_format = bicim
    ws.freeze_panes = f"C{BAS + 1}"
    ws.auto_filter.ref = f"A{BAS}:{harf(len(kolon))}{BAS + len(d)}"
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight, ws.sheet_properties.pageSetUpPr = "landscape", 1, 0, openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    ws.print_title_rows = f"{BAS}:{BAS}"
    return ws, yer


def al(s):
    return lambda k, x: x[s]


KIMLIK = [("Kod", 9, None, lambda k, x: k), ("Şirket", 44, None, al("unvan")), ("Sektör", 28, None, al("sektor"))]
FIYAT = ("Fiyat 30.12.2026 (TL)", 11, PARA, al("fiyat"))
BAK = ("Satış için grafiğe bak", 32, None, al("bak"))
UYARI = [("Uyarı sayısı", 8, "0", lambda k, x: None if pd.isna(x.f26) else say(x.uyari)), ("Uyarılar (elemez)", 78, None, al("uyari")), ("Elle bakılacaklar", 70, None, al("soru"))]
SONUC = ('=IF(AND({Temettü değeri, normal}="",{Nakit değeri, normal}=""),"Hesaplanamadı",IF(AND(N({Temettü/fiyat, normal})>=Kurallar!$B$5,N({Temettü/fiyat, kötü})>=Kurallar!$B$6),'
         'IF(AND(N({Nakit/fiyat, normal})>=Kurallar!$B$5,N({Nakit/fiyat, kötü})>=Kurallar!$B$6),"Var, iki yöntemde","Var, temettüyle"),IF(AND(N({Nakit/fiyat, normal})>=Kurallar!$B$5,N({Nakit/fiyat, kötü})>=Kurallar!$B$6),"Var, nakitle",'
         'IF(OR(AND(N({Temettü/fiyat, normal})>=Kurallar!$B$5,N({Temettü/fiyat, kötü})>=Kurallar!$B$7),AND(N({Nakit/fiyat, normal})>=Kurallar!$B$5,N({Nakit/fiyat, kötü})>=Kurallar!$B$7)),"Sınırda","Yok"))))')


def bol(ad):
    return f'=IF({{{ad}}}="","",{{{ad}}}/{{{FIYAT[0]}}})'


def sonuc(x):
    """SONUC formülünün aynısı; yalnız sıralama için"""
    f = lambda a, b, e: x[a] / x.fiyat >= NORMAL and x[b] / x.fiyat >= e
    t, n = f("td_n", "td_k", KOTU), f("nd_n", "nd_k", KOTU)
    if pd.isna(x.td_n) and pd.isna(x.nd_n):
        return 5
    return 0 if t and n else 1 if t else 2 if n else 3 if f("td_n", "td_k", SINIR) or f("nd_n", "nd_k", SINIR) else 4


GRUP = {1: "1. Ucuz ve işi sağlam", 2: "2. Ucuz ama işi geriliyor", 3: "3. Ucuz ama ayrı incelenmeli"}


def grupla(x):
    """Ucuz çıkan şirketin grubu ve nedeni (2.2 ana listede elemez, ayırır)"""
    n = []
    if x.sektor == "Gayrimenkul":
        n.append("gayrimenkul: değeri nakitten çok mülklerinde")
    if pd.isna(x.td_n) and (pd.isna(x.fcf24) or pd.isna(x.fcf25)):
        n.append("nakdi üç yıldan az ölçülebildi")
    if x.amortisman_yok is True:
        n.append("2024 FAVÖK'ü eksik, işinin yönü ölçülemedi")
    if not n and pd.isna(x.favok_deg) and not x.f26 <= 0:
        n.append("2024'te FAVÖK'ü eksiydi, şimdi artı: düzelme yeni" if x.f24 <= 0 < x.f26 else "FAVÖK'ünün 2024'e göre değişimi ölçülemedi")
    if n:
        return 3, "; ".join(n)
    if not x.is_saglam:
        return 2, "; ".join(t for t, v in (("FAVÖK'ü eksi", x.f26 <= 0), (f"FAVÖK'ü 2024'e göre reel %{-x.favok_deg * 100:.0f} azaldı", x.favok_deg < -.1), ("son 12 ay serbest nakdi eksi", x.fcf <= 0)) if v)
    return 1, "düzenli temettü ve düşen fiyat" if x.k1 and x.k2 else "düzenli temettü" if x.k1 else "fiyatı düştü, işi bozulmadı" if x.k2 else "fiyatı düşmedi, yine de ucuz"


def deger_sayfasi(wb, ad, baslik, alt, ek, a):
    kolon = KIMLIK + ek + [("Güvenlik payı", 19, None, SONUC), FIYAT,
                      ("Temettü değeri, normal", 10, PARA, al("td_n")), ("Temettü değeri, kötü", 10, PARA, al("td_k")), ("Nakit değeri, normal", 10, PARA, al("nd_n")), ("Nakit değeri, kötü", 10, PARA, al("nd_k")),
                      ("Serbest nakit, 3 yıl ort. (mn TL)", 11, TAM, al("fcf_ort")), ("Faizden sonra hissedara kalan, 3 yıl ort. (mn TL)", 13, TAM, al("hissedar")),
                      ("Temettü/fiyat, normal", 10, ORAN, bol("Temettü değeri, normal")), ("Temettü/fiyat, kötü", 10, ORAN, bol("Temettü değeri, kötü")),
                      ("Nakit/fiyat, normal", 10, ORAN, bol("Nakit değeri, normal")), ("Nakit/fiyat, kötü", 10, ORAN, bol("Nakit değeri, kötü")),
                      ("İki yıllık reel getiri", 9, YUZDE, al("getiri")), ("FAVÖK, 2024'e göre reel", 10, YUZDE, lambda k, x: x.favok_deg if not x.favok_deg >= 10 else ">%1.000"),
                      ("Net borç / FAVÖK", 9, "0.0", al("borc_favok")), ("Değer / net borç", 9, "0.0", al("deger_borc")), ("Yatırım / yıpranma, 3 yıl", 10, '0.0"x"', al("yat_oran")),
                      ("2016-2025'te nakdi artı olan yıl", 12, None, lambda k, x: f"{x.yil_arti:.0f} / {x.yil_olculen:.0f}" if x.yil_olculen > 0 else None),
                      ("On yılın nakdine göre değer/fiyat", 11, ORAN, lambda k, x: x.nd_10 / x.fiyat), ("Son iki çeyrek", 15, None, al("ceyrek")), BAK] + UYARI
    ws, y = sayfa(wb, ad, baslik, alt, kolon, a)
    son, h = BAS + len(a), y["Güvenlik payı"]
    ws.conditional_formatting.add(f"{h}{BAS + 1}:{h}{son}", FormulaRule(formula=[f'LEFT({h}{BAS + 1},3)="Var"'], fill=YESIL))
    ws.conditional_formatting.add(f"{h}{BAS + 1}:{h}{son}", FormulaRule(formula=[f'{h}{BAS + 1}="Sınırda"'], fill=SARI))
    if "Grup" in y:
        g = y["Grup"]
        for no, renk in (("1", YESIL), ("2", SARI), ("3", PatternFill("solid", bgColor="DDEBF7"))):
            ws.conditional_formatting.add(f"{g}{BAS + 1}:{g}{son}", FormulaRule(formula=[f'LEFT({g}{BAS + 1},1)="{no}"'], fill=renk))


def ana_liste(wb, d):
    d = d.assign(sira=d.apply(sonuc, axis=1), us=d.uyari.map(say), borclu=d.k2 & ~(d.net_borc <= 0))   # 13.1: düşen hissede net borcu olmayan öne
    a = d[d.sira <= 2].copy()
    a["grup"], a["neden"] = zip(*(grupla(x) for _, x in a.iterrows()))
    a = a.sort_values(["grup", "sira", "borclu", "us", "getiri"])
    deger_sayfasi(wb, "Ana liste", "Ana liste: ucuz çıkan bütün şirketler, üç grupta",
                  "Normal hesapta değeri fiyatının en az 1,5 katı, kötü hesapta en az fiyatı kadar olanlar. Fiyatının düşmüş olması şart değil. Alım önerisi değil, incelenecekler listesi.",
                  [("Grup", 31, None, lambda k, x: f'=IF(LEFT({{Güvenlik payı}},3)="Var","{GRUP[x.grup]}","Bu fiyatla ucuz değil")'), ("Neden bu grupta", 46, None, al("neden"))], a)
    u = d[(d.k1 | d.k2) & (d.sira > 2)].sort_values(["sira", "borclu", "us", "getiri"])
    deger_sayfasi(wb, "Ucuz çıkmayanlar", "İşi sağlam ama güvenlik payı olmayanlar",
                  "Temettüsü fiyatını taşıyan ya da fiyatı iki yılda reel %40'tan çok düştüğü hâlde işi bozulmayan, fakat yeterince ucuz çıkmayan şirketler. Fiyatı düşerse mavi hücreye yaz, sonuç yeniden hesaplanır.",
                  [("Nereden geldi", 24, None, lambda k, x: "Temettü ve düşen fiyat" if x.k1 and x.k2 else "Temettü" if x.k1 else "Düşen fiyat")], u)
    return a, u


def nakitsiz(wb, d):
    a = d[d.nakitsiz].copy()
    a["once"] = a.fcf / 1e6 + a.yat
    a["neden"] = np.where(a.once > 0, "Yatırım", "İşletme sermayesi")
    a = a.sort_values(["neden", "fcf"], ascending=[False, True])
    sayfa(wb, "Nakdi eksi olanlar", "İşi sağlam, fiyatı düşmüş ama serbest nakdi eksi olanlar",
          "Ana listeye girmezler. \"Yatırım\": yatırımdan önce nakdi artı, parayı yatırım yiyor. \"İşletme sermayesi\": yatırım yapmasa da nakdi eksi, para alacak ve stokta. Tutarlar milyon TL, son 12 ay.",
          KIMLIK + [("Nakdi ne yiyor", 17, None, al("neden")), FIYAT, ("Serbest nakit", 11, TAM, lambda k, x: x.fcf / 1e6), ("Yatırım", 11, TAM, al("yat")), ("Yatırımdan önceki nakit", 11, TAM, al("once")),
                    ("Yatırım / yıpranma", 10, '0.0"x"', lambda k, x: x.yat / x.bakim if x.bakim > 0 else None), ("Serbest nakit 2025", 11, TAM, al("fcf25")), ("Serbest nakit 2024", 11, TAM, al("fcf24")),
                    ("İki yıllık reel getiri", 9, YUZDE, al("getiri")), ("FAVÖK, 2024'e göre reel", 10, YUZDE, al("favok_deg")), ("Net borç / FAVÖK", 9, "0.0", al("borc_favok")),
                    ("Değer / net borç", 9, "0.0", al("deger_borc"))] + UYARI, a)
    return a


def derin(wb, d):
    a = d[d.pd_nvd < 1].copy()
    a["durum"] = np.where(a.pd_nvd >= .5, 2, np.where(a.fd_nf < .5 * a.sektor_c, 0, 1))
    a["eleme"] = [("; ".join(t for t, v in (("sık bedelli", x.bedelli >= 2), ("net varlığı eriyor", x.erime < 0 and not x.doviz)) if v)) or None for _, x in a.iterrows()]
    a["elendi"] = a.eleme.notna()
    a = a.sort_values(["durum", "elendi", "pd_nvd"])
    ad = {0: "İki iskonto birden", 1: "Yalnız varlık iskontosu", 2: "İzleme (iskonto yetersiz)"}
    ws, y = sayfa(wb, "Derin değer", "Derin değer: ayrı liste",
                  "Piyasa değeri, borçlar ödendikten sonra kalan temkinli net varlığın yarısından az olanlar. Ana listeyle karıştırılmaz; toplamın en çok %10-15'i, hisse başına en çok %1. İş düzelince satılır.",
                  KIMLIK + [("Durum", 22, None, lambda k, x: ad[x.durum]), ("Eleme nedeni", 20, None, al("eleme")), FIYAT, ("Temkinli net varlık, hisse başına (TL)", 12, PARA, lambda k, x: x.nvd / x.pay_mn / 1e6),
                            ("Fiyat / temkinli net varlık", 11, ORAN, "={Fiyat 30.12.2026 (TL)}/{Temkinli net varlık, hisse başına (TL)}"), ("PD/DD", 8, "0.00", al("pddd")),
                            ("FD / normal yıl FAVÖK'ü", 10, "0.0", al("fd_nf")), ("Sektörün ortancası", 10, "0.0", al("sektor_c")), ("Net varlığın yıllık reel değişimi", 11, YUZDE, al("erime")),
                            ("5 yılda bedelli yapılan yıl", 9, "0", al("bedelli")), ("Son 12 ay FAVÖK'ü", 11, None, lambda k, x: None if pd.isna(x.son4) else "artı" if x.son4 > 0 else "eksi"),
                            ("Denetçi görüşü, son yıllık rapor", 26, None, al("denetci")), ("Dövizle rapor ediyor", 9, None, lambda k, x: "evet" if x.doviz else None)], a)
    return a


def butun(wb, d, ana, ucuz_degil, nk, dr):
    a = d[d.unvan.notna() & (d.borc_favok.notna() | d.pddd.notna())].sort_index()
    liste = lambda k, x: ", ".join(t for t, v in (("Ana liste", k in ana.index), ("Ucuz çıkmayan", k in ucuz_degil.index), ("Nakdi eksi", k in nk.index), ("Derin değer", k in dr.index and dr.durum[k] < 2)) if v) or None
    sayfa(wb, "Bütün şirketler", "Bütün şirketler", "Katmanların ölçüleri tek satırda. Banka, sigorta ve aracı kurumlar yok; gayrimenkulde ve sahip olduğu paylarla değerlenen holdinglerde borç ve faiz ölçüleri yok. Süzgeçle kendi listeni çıkarabilirsin.",
          KIMLIK + [("Hangi listede", 18, None, liste), FIYAT, ("İki yıllık reel getiri", 9, YUZDE, al("getiri")), ("FAVÖK, 2024'e göre reel", 10, YUZDE, lambda k, x: x.favok_deg if not x.favok_deg >= 10 else ">%1.000"),
                    ("Serbest nakit, son 12 ay (mn TL)", 12, TAM, lambda k, x: x.fcf / 1e6), ("Serbest nakit, 3 yıl ort. (mn TL)", 11, TAM, al("fcf_ort")), ("Faizden sonra hissedara kalan, 3 yıl ort. (mn TL)", 13, TAM, al("hissedar")), ("FAVÖK'ün nakde dönen payı", 10, YUZDE, lambda k, x: x.fcf / x.f26 if x.f26 > 0 else None), ("PD/DD", 8, "0.00", al("pddd")),
                    ("Temettü/fiyat, normal", 10, ORAN, lambda k, x: x.td_n / x.fiyat), ("Temettü/fiyat, kötü", 10, ORAN, lambda k, x: x.td_k / x.fiyat),
                    ("Nakit/fiyat, normal", 10, ORAN, lambda k, x: x.nd_n / x.fiyat), ("Nakit/fiyat, kötü", 10, ORAN, lambda k, x: x.nd_k / x.fiyat), ("Fiyat / temkinli net varlık", 11, ORAN, al("pd_nvd")),
                    ("Net borç / FAVÖK", 9, "0.0", al("borc_favok")), ("Değer / net borç", 9, "0.0", al("deger_borc")), ("Marj", 8, YUZDE, al("m")), ("İşletme sermayesi / satış", 10, YUZDE, al("w")),
                    ("5 yılda bedelli yapılan yıl", 9, "0", al("bedelli")), ("Son iki çeyrek", 15, None, al("ceyrek")), BAK] + UYARI, a)
    return a


KURAL = [
    ("Listeler", None),
    ("Ana liste", "Karar: güvenlik payı olan herkes burada, üç grupta. Fiyatının düşmüş olması artı puandır, şart değildir.", 'Senin kararın; ölçü Güvenlik Marjı yazısından'),
    ("1. Ucuz ve işi sağlam", "Son 12 ay FAVÖK'ü 2024'ün reel olarak en az %90'ı ve serbest nakdi artı.", 'Fikir: Apollo yazısı (fiyat düşmüş, varlık bozulmamış). %90 sınırı bizim. Üç grup senin kararın'),
    ("2. Ucuz ama işi geriliyor", "Bu iki şarttan biri tutmuyor. Ucuzluk, iş daha da kötüleşirse kaybolur; düzelme görülmeden acele edilmez.", 'Derin Değer ("eriyen buz küpü") ve Bayes yazıları; grup senin kararın'),
    ("3. Ucuz ama ayrı incelenmeli", "Gayrimenkul şirketleri ile nakdi üç yıldan az ölçülebilen ya da FAVÖK verisi eksik olanlar. Ucuzluğuna daha az güvenilir.", 'Bizim eklememiz (veri yetersizliği)'),
    ("Ucuz çıkmayanlar", "Katman 1: temettüsü düzenli, kârla ve nakitle karşılanan, borçla ödenmeyen, değeri fiyatının üstünde olan. Katman 2: fiyatı iki yılda reel en az %40 düşmüş, işi sağlam olan. İkisinden birini geçen ama güvenlik payı olmayanlar.", 'Gordon ve Apollo yazıları; %40 sınırı bizim'),
    ("Nakdi eksi olanlar", "Katman 2'yi yalnız serbest nakdi eksi olduğu için geçemeyenler. Karar: ayrı liste.", 'İşletme sermayesi ("Şirket Z") yazısı; ayrı liste senin kararın'),
    ("Derin değer", "Katman 11. Karar: ayrı liste. Sık bedelli yapan ve net varlığı eriyen elenir.", 'Derin Değer yazıları (dört yazı); ayrı liste senin kararın'),
    ("Değer nasıl hesaplandı", None),
    ("Temettü değeri", "Normal: istenen reel getiri %7, büyüme şirketin kendi büyümesi, en çok %3. Kötü: %10 ve sıfır büyüme.", 'Gordon yazısı. %7 senin kararın; %3 ve %10 bizim'),
    ("Nakit değeri", 'Normal: üç yılın ortalama nakdi / %7. Kötü: ortalama ile son 12 ayın küçüğü / %10. İkisinde de büyüme yok. İki yoldan bulunur, küçüğü yazılır: (1) serbest nakit / getiri, eksi net borç; (2) faizden sonra hissedara kalan / getiri. Başka ortakların payı ve TCELL, TTKOM, TAVHL\'de devlete lisans borcu düşülür. İştirak ve yatırımların değeri eklenmez, "Elle bakılacaklar"da oranı yazar. Kötüde şirket eskiyeni yeniliyormuş gibi sayılır: üç yılda yatırımı yıpranmasından azsa fark nakitten düşülür.', 'Hissedara düşen nakit (hSNA), Gıda Perakende ve Terminal Değer yazıları. İki yolun küçüğü ve yıpranma payı senin kararın'),
    ("Faizden sonra hissedara kalan", "Net borçtaki reel azalış + ödenen temettü + geri alım - ortaklardan alınan para. 2024, 2025 ve son 12 ayın ortalaması. Serbest nakit bankaya gidecek faizi içerir, bu içermez.", 'Hissedara düşen nakit (hSNA) yazısı'),
    ("Güvenlik payı", "\"Var\": normal değer fiyatın en az 1,5 katı, kötü değer en az fiyat kadar. \"Sınırda\": kötü değer fiyatın 0,9-1 katı. Sınırlar yukarıda, değiştirebilirsin.", 'Güvenlik Marjı yazısı. 1,5 / 1 / 0,9 sınırları bizim önerimiz, senin onayın'),
    ("Satış için grafiğe bak", "Son iki çeyreğin ikisinde de reel FAVÖK geçen yılın en az %20 altında. Teknik sinyal değildir: işin bozulduğunu haber verir, grafiğe bakıp kararı sen verirsin. Dövizle rapor edende ve çeyreği eksik olanda ölçülmedi.", 'Bayes ve Compounders yazıları; satışı grafikten elle vermek senin kararın; %20 bizim'),
    ("Yatırım / yıpranma, 3 yıl", "Duran varlık alımı / amortisman (kira payı düşülmüş). 0,5'in altındaysa şirket eskiyeni yenilemiyor olabilir; nakdi bugün yüksek görünür, sonra düşer. Baraj gibi uzun ömürlü ve yeniden değerlenmiş varlıkta amortisman abartılıdır. ARASE şebeke yatırımını başka satıra yazar, nakdinden zaten düşülmüştür; oranı bu yüzden boş.", 'Gıda Perakende yazıları (yatırımı kısan, nakdi geçici yüksek gösterir)'),
    ("2016-2025'te nakdi artı olan yıl", "Evo'daki yıllık tablolardan: ölçülen on yılın kaçında serbest nakit artı. Elemez.", "Hissedara düşen nakit ve Terminal Değer yazıları (nakit sürdürülebilir olmalı); on yıla bakmak bizim"),
    ("On yılın nakdine göre değer/fiyat", "Son üç yılın yerine on yılın ortalama nakit payı (nakit / satış) bugünkü satışa uygulanır. 1'in altındaysa bugünkü ucuzluk son yılların iyi geçmesine dayanıyor. Elemez.", "Bizim eklememiz"),
    ("Elindeki hisseye ekleme", "Karar: ilk kötü çeyrekte alma nedenin duruyorsa ekleyebilirsin. Üst üste ikinci kötü çeyrekten sonra (\"Bak\" yazanlar) ekleme yapma, işin düzeldiği ilk çeyreği bekle. Tek hisse portföyün %20'sini geçmesin. Yalnız fiyatın düşmesi bu kurala girmez.", 'Bayes yazısı; "orta yol" senin kararın'),
    ("Sıralama", "Önce grup, sonra güvenlik payının yöntemi. Aynı sonuçtakiler içinde, fiyatı düşenlerde net borcu olmayan önde; sonra uyarısı az olan.", 'Bizim; net borcu olmayanın önde olması senin kararın'),
    ("Uyarılar (elemez)", None),
    ("borç FAVÖK'ün 2 katından çok", "Net borç / FAVÖK 2'nin üstünde.", 'Apollo ve Sermaye Yapısı yazıları; 2 kat bizim'),
    ("kısa vadeli borcu nakdinden çok", "Bir yıl içinde ödenecek banka borcu, kasadaki nakit ile serbest nakdin toplamından büyük.", 'Apollo yazısı; ölçü bizim'),
    ("borca göre değeri düşük", "(Piyasa değeri + net borç) / net borç 2'nin altında: şirketin değerinin yarısından çoğu alacaklıların. Borcunu yenilemesi zorlaşır. Katman 13.", 'Borç / değer (Merton) yazısı; 2 bizim'),
    ("faiz", "Ödenen faiz FAVÖK'ün üçte birinden ya da yarısından çok. Gıda perakendesinde kullanılmaz: orada faizin içinde kira ve vade farkı var.", 'Sermaye Yapısı ve Gıda Perakende yazıları; oranlar bizim'),
    ("borcu artıyor", "Net borç / FAVÖK 2024'ten beri en az 0,5 artmış ve 1'in üstünde.", 'İşletme sermayesi ("Şirket Z") yazısı; ölçü bizim'),
    ("faizden sonra hissedara nakit kalmıyor", "Serbest nakdi artı ama üç yılda faizden sonra kalanı eksi: para alacaklıya gidiyor.", 'Hissedara düşen nakit (hSNA) yazısı'),
    ("temettüsü kalan nakdinden çok", "Üç yılda ödediği temettü ve geri alım, faizden sonra hissedara kalandan fazla ve şirket net borçlu. Aradaki farkı borç kapatıyor.", 'Hissedara düşen nakit (hSNA) yazısı; ölçü bizim'),
    ("denetçi: ...", "Son yıllık raporda denetçi sınırlı olumlu görüş vermiş ya da şirketin ayakta kalmasıyla ilgili önemli belirsizlik yazmış.", 'Derin Değer yazıları'),
    ("döviz açığı", "Döviz borcu dövizli varlığından bir yıllık FAVÖK'ünden fazla büyük; yurt dışı satışı yarıdan az ya da bilinmiyor.", 'Döviz borcu notu; ölçü bizim'),
    ("sık bedelli", "Son 5 yılın en az ikisinde bedelli sermaye artırımı. Tek bedelli uyarı değildir, yalnız \"Elle bakılacaklar\"da yazar.", 'Sermaye Yapısı yazıları; "tek bedelli sık değildir" senin kararın'),
    ("büyümesi nakit yer", "FAVÖK marjı, işletme sermayesinin satışa oranından küçük.", 'İşletme sermayesi ("Şirket Z") yazısı'),
    ("üst üste iki kötü çeyrek", "Son iki çeyreğin ikisinde de FAVÖK geçen yılın aynı çeyreğinin reel olarak en az %20 altında.", 'Bayes yazısı; %20 bizim'),
    ("satış küçülüyor", "Tedarikçinin parasıyla çalışan gıda perakendecisinin reel satışı 2024'ün altında.", 'Gıda Perakende yazıları'),
    ("Portföy", None),
    ("Kaç hisse", "Sabit sayı kuralı yok. BIST'te on yılda belirleyici olan sayı değil, tek hissenin ağırlığı çıktı: 10 hissede hiç dokunulmazsa ortanca 1,91 kat, hiçbir hisse %20'yi geçirilmezse 3,08 kat. Karar: tek hisse portföyün %20'sini geçince yalnız aşan kısmı dağıtılır.", 'Bileşik Getiri ve Compounders yazıları; %20 tavanı senin kararın'),
    ("Ne zaman satılır", "Ana listede fiyat düştü diye değil, işi bozulunca. Derin değerde iş düzelince.", 'Compounders, Bayes ve Derin Değer yazıları'),
    ("Sınırlar", None),
    ("Fiyat ve bilanço", "Fiyatlar 30.12.2026 kapanışı, bilançolar 2026/9. Tutarlar 2026/9 alım gücüyle. Eylül'den sonraki borç, bedelli ve satışlar burada yok.", "Fiyat ve tablolar Evo; 2025/9'un ilk hâli, kira borcu ve denetçi görüşü KAP"),
    ("Geçmiş sınamaları", "Yalnız bugün borsada olan şirketlerle yapıldı; batanlar yok, sonuçlar olduğundan iyi görünür.", 'Bizim'),
    ("Holding adlı işletmeler", "Karar: adında ya da sektöründe holding olup kendi işini yapan 21 şirket nakit ölçüsüne girdi: " + ", ".join(katman_veri.ISLETEN_HOLDING) + ".", 'Senin kararın'),
    ("Öteki holdingler", "KCHOL ve SAHOL gibi değeri sahip olduğu paylardan gelen, finans işi olan ya da özkaynağının çoğu başka ortakların olanlar nakitle ölçülmedi; ucuz olup olmadıkları burada söylenmiyor. Yalnız varlık ölçüleri var.", 'Bizim'),
    ("Uyarısız olmak", "Temiz demek değil, ölçtüklerimizde takılmadı demek. Dava, ilişkili taraf ve ortaklık yapısına bakılmadı.", 'Bizim'),
]


def kurallar(wb):
    ws = wb.create_sheet("Kurallar")
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width, ws.column_dimensions["C"].width = 36, 110, 52
    ws["A1"], ws["A2"] = "Kurallar ve kararlar", "Mavi hücreler değiştirilebilir; Ana liste'deki \"Güvenlik payı\" sütunu buna göre yeniden hesaplanır. Ayrıntısı: metodoloji/METODOLOJI.md"
    ws["A1"].font, ws["A2"].font = Font(name="Arial", size=14, bold=True), Font(name="Arial", size=10, italic=True, color="595959")
    ws["A4"], ws["A4"].font, ws["A4"].fill, ws["B4"].fill = "Güvenlik payı sınırları", KOYU, ALT, ALT
    for r, (a, v) in enumerate((("Normal değer / fiyat, en az", NORMAL), ("Kötü değer / fiyat, en az", KOTU), ("\"Sınırda\" için kötü değer / fiyat, en az", SINIR)), 5):
        ws.cell(r, 1, a).font = YAZI
        c = ws.cell(r, 2, v)
        c.font, c.number_format, c.alignment = MAVI, "0.00", Alignment(horizontal="left")
    r = 9
    for j, b in enumerate(("Kural", "Ne demek", "Nereden geldi (hangi yazı, senin kararın, bizim)"), 1):
        c = ws.cell(r, j, b)
        c.font, c.fill = Font(name="Arial", size=10, bold=True, color="FFFFFF"), BASLIK
    for a, b, *kaynak in ((*x, None) if len(x) == 2 else x for x in KURAL):
        if b is None:
            r += 1
            ws.cell(r, 1, a).font = KOYU
            ws.cell(r, 1).fill = ws.cell(r, 2).fill = ws.cell(r, 3).fill = ALT
        else:
            ws.cell(r, 1, a).font, ws.cell(r, 2, b).font, ws.cell(r, 3, kaynak[0]).font = YAZI, YAZI, YAZI
            for j in (1, 2, 3):
                ws.cell(r, j).alignment = Alignment(wrap_text=True, vertical="top")
            ws.row_dimensions[r].height = 14 * max(1 + len(b) // 108, 1 + len(kaynak[0] or "") // 50)
        r += 1
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight, ws.sheet_properties.pageSetUpPr = "landscape", 1, 0, openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)


def main():
    d = veri()
    d["unvan"] = katman_veri.oku("sirket.csv").unvan.reindex(d.index)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    (ana, ucuz_degil), nk, dr = ana_liste(wb, d), nakitsiz(wb, d), derin(wb, d)
    hepsi = butun(wb, d, ana, ucuz_degil, nk, dr)
    kurallar(wb)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    # formül sonuçları dosyada dursun (telefonda ve önizlemede boş görünmesin): LibreOffice ile hesaplatılır
    with tempfile.TemporaryDirectory() as t:
        wb.save(Path(t) / CIKTI.name)
        subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(CIKTI.parent), str(Path(t) / CIKTI.name)], check=True, capture_output=True)
    print(CIKTI, "| ana", len(ana), {g: " ".join(ana.index[ana.grup == g]) for g in GRUP}, "| ucuz çıkmayan", len(ucuz_degil), ucuz_degil.sira.value_counts().sort_index().to_dict(), "| nakdi eksi", len(nk), nk.neden.value_counts().to_dict(), "| derin", len(dr), dr.durum.value_counts().sort_index().to_dict(), "| bütün", len(hepsi))
    print("adı olmayan:", " ".join(d[d.unvan.isna() & d.pddd.notna()].index))
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300); pd.set_option("display.max_colwidth", 110)
    g = ana.assign(tn=ana.td_n / ana.fiyat, tk=ana.td_k / ana.fiyat, nn=ana.nd_n / ana.fiyat, nk=ana.nd_k / ana.fiyat)
    print(g[["grup", "neden", "tn", "tk", "nn", "nk", "uyari"]].round(2).to_string())
    print(g.soru.to_string())
    print(nk[["neden", "uyari"]].to_string())
    print(dr[dr.durum < 2][["durum", "eleme", "pd_nvd", "pddd", "fd_nf", "erime"]].round(2).to_string())


if __name__ == "__main__":
    main()
