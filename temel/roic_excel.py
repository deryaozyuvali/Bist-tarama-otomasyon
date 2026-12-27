"""roic_model.py'nin Excel'i (formüllü): results/temel/2026-12-27/ROIC_Modeli.xlsx. LibreOffice ile yeniden hesaplanıp kaydedilir."""
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L

import cagkan_fd_fcf as m
import roic_model as r

CIKTI = m.KOK / "results/temel/2026-12-27/ROIC_Modeli.xlsx"
SIRA = ["Sağlam", "Geçti", "Yanıltıcı", "3'ten kaldı", "2'den kaldı", "1'den kaldı"]
RENK = {"Sağlam": "C6E0B4", "Geçti": "E2EFDA", "Yanıltıcı": "F8CBAD"}
AD = {22: "2022", 23: "2023", 24: "2024", 25: "2025", 26: "Son 12 ay"}
F, KAL, MAVI = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True), Font(name="Arial", size=10, color="0000FF")
BASLIK, YUZDE, MN = PatternFill("solid", fgColor="BDD7EE"), "0%", "#,##0"
BAS = 4

ANA = [("Kod", 8), ("Şirket", 58), ("Sonuç", 12), *[(f"ROIC {AD[y]}", 13) for y in r.YIL], ("Sınırın altındaki dönem", 11), ("Sermaye artışı", 10),
       ("Kâr artışı", 10), ("Yeni paranın getirisi", 10), ("Ortağa dağıtılan kâr", 10), ("Paranın kullanımı", 32), ("Yıl sınaması", 9),
       ("ROIC, nakit düşülmeden", 11), ("ROIC, diğer faaliyet dahil", 11), ("Not", 90)]
VERI = ["Kod", *[f"Özkaynak {AD[y]}" for y in r.YIL], *[f"Net borç {AD[y]}" for y in r.YIL], *[f"Esas faaliyet kârı {AD[y]}" for y in r.YIL],
        *[f"Sermaye {AD[y]}" for y in r.YIL], *[f"Vergi sonrası kâr {AD[y]}" for y in r.YIL], *[f"Bilanço kuru {AD[y]}" for y in (22, 23, 25, 26)],
        *[f"Gelir kuru {AD[y]}" for y in (22, 23, 25, 26)], "Artışa katılmayan ortak kredisi", "Kâr 2022-23", "Kâr 2025-son", "Sermaye 2022-23",
        "Sermaye 2025-son", "Temettü + geri alım, 2023'ten beri", "Vergi sonrası kâr, 2023'ten beri", "Finansal borç", "Diğer faaliyet dahil faaliyet kârı"]
V = {a: L(i) for i, a in enumerate(VERI, 1)}


def notu(x):
    n, yz = [], lambda v: f"%{abs(v) * 100:.0f}"
    if x["k"] in r.YANILTAN:
        n.append(r.YANILTAN[x["k"]])
    elif x["sonuc"] == "Yanıltıcı":
        n.append("Vade farkı gibi diğer faaliyet giderleri düşülünce ROIC sınırın altında")
    if x["gecti"][0] and x["gecti"][1]:
        alt = [AD[y] for y, v in x["roic"].items() if v <= r.SINIR]
        if alt:
            n.append(f"{', '.join(alt)} yılında sınırın altında")
        if x["n_artis"] is not None and x["n_artis"] < -0.1:
            n.append(f"Kâr 2022-23'e göre {yz(x['n_artis'])} düşük")
        if any(v > 1 for v in x["roic"].values()) and x["k"] != "MCARD":
            n.append("Sermayesi bazı yıllarda çok küçük ya da eksi, ROIC oynak")
        if x["gecti"][2] and not all(x["sinama"]):
            n.append(f"3. koşul seçilen yıla bağlı ({sum(x['sinama'])}/{len(x['sinama'])})")
        if x["ozk"] < 0 and x["k"] not in r.YANILTAN:
            n.append("Özkaynağı eksi")
        if x["vok"] < 0 and x["k"] not in r.YANILTAN:
            n.append("Son 12 ayda vergi öncesi zararda (faiz, vade farkı, enflasyon kaybı)")
        if x["ihrac"] > 0.1 * x["pd"]:
            n.append(f"2023'ten beri pay satışından {x['ihrac']:,.0f} mn girdi".replace(",", "."))
    if len(x["roic"]) < 5:
        n.append(f"{len(x['roic'])} dönem verisi var")
    if x["doviz"]:
        n.append("Dövizle rapor ediyor, artışlar dolar bazında")
    if x["k"] in r.YENIDEN:
        n.append("2023'ü şirket sonradan yeniden düzenledi, yeni hâli kullanıldı")
    if x["k"] in r.ESKI_YOK and x["gecti"][0]:
        n.append("2022-23 raporla karşılaştırılmadı")
    if x["son"] != 202609:
        n.append(f"Son dönem Evo'da {str(x['son'])[:4]}/{int(str(x['son'])[4:])}")
    return "; ".join(n)


def koy(ws, i, j, v, font=F, bicim=None, hiza=None):
    if isinstance(v, float) and not math.isfinite(v):
        v = None
    c = ws.cell(i, j, v)
    c.font = font
    if bicim:
        c.number_format = bicim
    c.alignment = hiza or Alignment(vertical="center")
    return c


def basliklar(ws, adlar, genislik):
    for j, (a, g) in enumerate(zip(adlar, genislik), 1):
        koy(ws, BAS, j, a, KAL, hiza=Alignment(wrap_text=True, vertical="center", horizontal="left" if j < 3 else "center")).fill = BASLIK
        ws.column_dimensions[L(j)].width = g
    ws.row_dimensions[BAS].height = 42


def kitap():
    e, a = r.oku(), r.hesapla()
    med = lambda x: sorted(x["roic"].values())[len(x["roic"]) // 2] if x["roic"] else -9
    a.sort(key=lambda x: (SIRA.index(x["sonuc"]), -med(x), x["k"]))
    wb = openpyxl.Workbook()
    ws, vs, ds, ac = wb.active, wb.create_sheet("Veri"), wb.create_sheet("Düzeltmeler"), wb.create_sheet("Açıklama")
    ws.title = "ROIC modeli"
    say = {s: sum(x["sonuc"] == s for x in a) for s in SIRA}
    koy(ws, 1, 1, f"ROIC modeli: {len(a)} şirket, üç koşulu geçen {say['Sağlam'] + say['Geçti'] + say['Yanıltıcı']}", Font(name="Arial", size=13, bold=True))
    koy(ws, 2, 1, "Kurallar Açıklama sayfasında. Hendek ve fiyat bu listede yok.")
    koy(vs, 1, 1, "Hesabın girdileri, milyon TL, Eylül 2026 alım gücü", Font(name="Arial", size=13, bold=True))
    koy(vs, 2, 1, "Mavi: Evo ve KAP'tan girdi (düzeltmeler işlenmiş). Siyah: formül. Kur sütunları yalnız dövizle rapor edenlerde 1'den farklı.")
    basliklar(ws, [x[0] for x in ANA], [x[1] for x in ANA])
    basliklar(vs, VERI, [8] + [12] * (len(VERI) - 1))
    B = "'Açıklama'!$B$"
    for i, x in enumerate(a, BAS + 1):
        q = e.loc[x["k"]]
        g = lambda ad, v: koy(vs, i, VERI.index(ad) + 1, None if v is None or v != v else round(float(v), 4), MAVI, MN if "kur" not in ad else "0.00")
        f = lambda ad, v: koy(vs, i, VERI.index(ad) + 1, v, F, MN)
        koy(vs, i, 1, x["k"], KAL)
        for y in r.YIL:
            o, n, k, se, np_ = (V[f"{b} {AD[y]}"] for b in ("Özkaynak", "Net borç", "Esas faaliyet kârı", "Sermaye", "Vergi sonrası kâr"))
            g(f"Özkaynak {AD[y]}", q[f"oz{y}"])
            g(f"Net borç {AD[y]}", x["s"][y] - q[f"oz{y}"])
            g(f"Esas faaliyet kârı {AD[y]}", q[f"ek{y}"])
            f(f"Sermaye {AD[y]}", f'=IF(OR({o}{i}="",{k}{i}=""),"",{o}{i}+{n}{i})')
            f(f"Vergi sonrası kâr {AD[y]}", f'=IF(OR({o}{i}="",{k}{i}=""),"",{k}{i}*(1-{B}5))')
            sut = 4 + r.YIL.index(y)
            koy(ws, i, sut, f"=IF(Veri!{se}{i}=\"\",\"\",IF(Veri!{se}{i}>0,Veri!{np_}{i}/Veri!{se}{i},\"sermaye eksi\"))", F, YUZDE, Alignment(horizontal="right", vertical="center"))
        for y in (22, 23, 25, 26):
            g(f"Bilanço kuru {AD[y]}", x["kur"][y])
            g(f"Gelir kuru {AD[y]}", x["kur_g"][y])
        g("Artışa katılmayan ortak kredisi", x["kredi"] if x["kredi"] and not (q.kr22 or q.kr23) else 0)
        kr = V["Artışa katılmayan ortak kredisi"]
        def ort(tur, kur, ys, ek=""):
            p = [f'{V[f"{tur} {AD[y]}"]}{i}' for y in ys]
            k = [f'{V[f"{kur} {AD[y]}"]}{i}' for y in ys]
            t = [f"({c}{ek if y == 26 else ''})/{d}" for c, d, y in zip(p, k, ys)]
            return f'=IF({p[0]}="",{t[1]},({t[0]}+{t[1]})/2)'
        f("Kâr 2022-23", ort("Vergi sonrası kâr", "Gelir kuru", (22, 23)))
        f("Kâr 2025-son", ort("Vergi sonrası kâr", "Gelir kuru", (25, 26)))
        f("Sermaye 2022-23", ort("Sermaye", "Bilanço kuru", (22, 23)))
        f("Sermaye 2025-son", ort("Sermaye", "Bilanço kuru", (25, 26), f"-{kr}{i}"))
        g("Temettü + geri alım, 2023'ten beri", x["dag"])
        g("Vergi sonrası kâr, 2023'ten beri", x["top_n"])
        g("Finansal borç", (0 if q.fb26 != q.fb26 else q.fb26) + x["kredi"])
        g("Diğer faaliyet dahil faaliyet kârı", q.fk26 + q.ek26 - q.ek26_evo)
        h = lambda ad: f"Veri!{V[ad]}{i}"
        n0, n1, s0, s1 = h("Kâr 2022-23"), h("Kâr 2025-son"), h("Sermaye 2022-23"), h("Sermaye 2025-son")
        ss, sn, so = h("Sermaye Son 12 ay"), h("Vergi sonrası kâr Son 12 ay"), h("Özkaynak Son 12 ay")
        dg, tn, fb, fk = h("Temettü + geri alım, 2023'ten beri"), h("Vergi sonrası kâr, 2023'ten beri"), h("Finansal borç"), h("Diğer faaliyet dahil faaliyet kârı")
        renk = PatternFill("solid", fgColor=RENK[x["sonuc"]]) if x["sonuc"] in RENK else None
        orta = Alignment(horizontal="right", vertical="center")
        koy(ws, i, 1, x["k"], KAL)
        koy(ws, i, 2, x["unvan"])
        c = koy(ws, i, 3, x["sonuc"], KAL if renk else F)
        if renk:
            c.fill = renk
        eksi = [f"AND(Veri!{V[f'Sermaye {AD[y]}']}{i}<=0,Veri!{V[f'Vergi sonrası kâr {AD[y]}']}{i}<=0)" for y in r.YIL]
        koy(ws, i, 9, f'=COUNTIF(D{i}:H{i},"<="&{B}4)+' + "+".join(f"IF(ISNUMBER(Veri!{V[f'Sermaye {AD[y]}']}{i}),IF({q_},1,0),0)" for y, q_ in zip(r.YIL, eksi)), F, "0", orta)
        koy(ws, i, 10, f'=IF({s0}>0,{s1}/{s0}-1,"")', F, YUZDE, orta)
        koy(ws, i, 11, f'=IF({n0}>0,{n1}/{n0}-1,"")', F, YUZDE, orta)
        koy(ws, i, 12, f'=IF({s1}>{s0},({n1}-{n0})/({s1}-{s0}),"")', F, YUZDE, orta)
        koy(ws, i, 13, f'=IF({tn}>0,{dg}/{tn},"")', F, YUZDE, orta)
        koy(ws, i, 14, x["tip"], hiza=Alignment(vertical="center", indent=1))
        koy(ws, i, 15, f"{sum(x['sinama'])}/{len(x['sinama'])}", hiza=orta)
        koy(ws, i, 16, f'=IF({so}+{fb}>0,{sn}/({so}+{fb}),"")', F, YUZDE, orta)
        koy(ws, i, 17, f'=IF(OR({fk}="",{ss}<=0),"",{fk}*(1-{B}5)/{ss})', F, YUZDE, orta)
        koy(ws, i, 18, notu(x), hiza=Alignment(vertical="center", indent=1))
    for w, dondur, son in ((ws, "D5", len(ANA)), (vs, "B5", len(VERI))):
        w.freeze_panes = dondur
        w.auto_filter.ref = f"A{BAS}:{L(son)}{BAS + len(a)}"
    duz = r.pd.read_csv(r.HAM / "duzeltme.csv")
    koy(ds, 1, 1, f"Evo'dan farklı alınan rakamlar: {duz.kod.nunique()} şirket, milyon TL", Font(name="Arial", size=13, bold=True))
    koy(ds, 2, 1, "Son dönemin net borcuna ayrıca Çağkan Excel'indeki faizli ortak kredileri eklendi (18 şirket, o dosyanın Açıklama sayfasında).")
    basliklar(ds, ["Kod", "Rakam", "Evo", "Kullanılan", "Neden ve kaynak"], [8, 30, 13, 13, 130])
    ka = {"ek": "Esas faaliyet kârı", "nb": "Net borç", "oz": "Özkaynak", "kr": "Ortak kredisi"}
    for i, d in enumerate(duz.itertuples(), BAS + 1):
        for j, v in enumerate((d.kod, f"{ka[d.alan[:2]]} {AD[int(d.alan[2:])]}", d.evo, d.deger, d.kaynak), 1):
            koy(ds, i, j, v, F, MN if j in (3, 4) else None)
    koy(ac, 1, 1, "Kurallar ve sınırlar", Font(name="Arial", size=13, bold=True))
    metin = [
        (4, "ROIC sınırı (sermaye maliyeti)", r.SINIR), (5, "Vergi oranı, her yıl", r.VERGI),
        (6, "", "Bu iki sayı değişince oranlar değişir; Sonuç ve Paranın kullanımı sütunları değişmez (yeniden üretmek gerekir)."),
        (8, "ROIC", "Vergi sonrası esas faaliyet kârı / (özkaynak + net borç). Esas faaliyet kârı = brüt kâr − pazarlama, genel yönetim ve Ar-Ge giderleri."),
        (9, "Vergi neden sabit", "Fiili oran, enflasyon muhasebesinin ertelenmiş vergisi yüzünden %0 ile %35 arasında oynuyor ve yılları karşılaştırılamaz yapıyor. "
                                 "Bu yüzden ROIC, Çağkan listesindekinden biraz farklı."),
        (10, "1. koşul", "Son 12 ayın ROIC'i sınırın üstünde."),
        (11, "2. koşul", "2022, 2023, 2024, 2025 ve son 12 ayın en çok birinde sınırın altında. En az 3 dönem gerekir; 3 dönemi olanda hepsi üstünde olmalı."),
        (12, "3. koşul", "2022-23 ortalamasından 2025 ile son 12 ay ortalamasına bakılır. Üç yoldan biri yeter:"),
        (13, "   büyüyen", "Sermaye arttı ve kâr artışı / sermaye artışı en az %7."),
        (14, "   sermayesiz büyüyen", "Sermaye artmadan kâr arttı."),
        (15, "   nakit makinesi", "Sermaye en çok %10 arttı ve 2023'ten beri kârın en az yarısı temettü ya da geri alımla ortağa gitti."),
        (17, f"Sağlam ({say['Sağlam']})", "Beş dönemin hepsinde sınırın üstünde, kârı artmış ve 3. koşul 2022 ya da 2023'ten 2025'e ya da son 12 aya bakılınca da tutuyor (4/4)."),
        (18, f"Geçti ({say['Geçti']})", "Üç koşulu geçiyor ama yukarıdakilerden biri eksik; hangisi olduğu Not sütununda."),
        (19, f"Yanıltıcı ({say['Yanıltıcı']})", "Sayıyla geçiyor ama ROIC'i gerçeği göstermiyor; nedeni Not sütununda."),
        (21, "Sınırları kim koydu", "%7 kullanıcının kararı. Vergi oranı, %10, %50, dönem sayısı ve gruplar bizim; videoda sayı yok."),
        (22, "Kaynak", "Bugünkü net borç Çağkan Excel'inin düzeltilmiş verisi (BUCIM'de bilanço günündeki borç). Geçmiş yıllar Evo, Eylül 2026 alım gücünde."),
        (23, "Karşılaştırma", "2024, 2025 ve son dönem KAP tablolarıyla karşılaştırıldı. 2022-23, 1. koşulu geçen 167 şirketin 137'sinde karşılaştırıldı; "
                              "kalan 30'u sonradan halka açıldığı için karşılaştırılamadı."),
        (24, "Göstermedikleri", "Esas faaliyet kârı faizi, vade farkını ve enflasyon kaybını içermez. Arsa ve binasını değerlemeyle taşıyanın sermayesi büyür, ROIC'i düşer. "
                                "2022-23 birçok sektörde kârın zirvesiydi; o yıllardan bakınca 3. koşul zorlaşır."),
        (25, "Listede olmayanlar", "Banka, sigorta, aracı kurum, diğer finans, holdingler ve DOCO."),
    ]
    for i, x1, x2 in metin:
        koy(ac, i, 1, x1, KAL, hiza=Alignment(vertical="top"))
        koy(ac, i, 2, x2, MAVI if isinstance(x2, float) else F, "0%" if isinstance(x2, float) else None, Alignment(wrap_text=True, vertical="top", horizontal="left"))
        if isinstance(x2, str):
            ac.row_dimensions[i].height = 14 * (1 + len(x2) // 115)
    ac.column_dimensions["A"].width, ac.column_dimensions["B"].width = 32, 120
    return wb, a


def kaydet(wb, cikti):
    """Formülleri LibreOffice'e hesaplatıp kaydeder"""
    with tempfile.TemporaryDirectory() as gec:
        ham = Path(gec) / "ham" / cikti.name
        ham.parent.mkdir()
        wb.save(ham)
        subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", gec, str(ham)], check=True, capture_output=True, timeout=110)
        shutil.copy(Path(gec) / cikti.name, cikti)


if __name__ == "__main__":
    wb, a = kitap()
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    kaydet(wb, CIKTI)
    ws = openpyxl.load_workbook(CIKTI, data_only=True)["ROIC modeli"]
    hata, sut = 0, {9: "alt", 10: "artis", 11: "n_artis", 12: "yeni", 13: "pay", 16: "nakitli", 17: "digerli"}
    for i, x in enumerate(a, BAS + 1):
        bek = {4 + j: x["roic"].get(y) for j, y in enumerate(r.YIL)} | {j: x[ad] for j, ad in sut.items()}
        for j, b in bek.items():
            v = ws.cell(i, j).value
            b = None if b is None or not math.isfinite(b) else b
            v = None if isinstance(v, str) and not v.startswith("#") else v
            if (v is None) != (b is None) or (v is not None and (isinstance(v, str) or abs(v - b) > 1e-3 * max(1, abs(b)))):
                hata += 1
                print("fark", x["k"], ANA[j - 1][0], v, b)
    print(CIKTI, "satır", len(a), "| formül ile Python farkı:", hata)
