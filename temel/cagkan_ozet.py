"""Çağkan Excel'inin başına "Özet" sayfası: FD/FAVÖK, FD/FCF + altın bazında ATL uzaklığı + GEM puanları.

Kullanım: python3 cagkan_ozet.py INDEX.md bist_atl_ath_....xlsx CIKTI.xlsx
Puanlar (Dropbox BIST/GEM Analizleri/INDEX.md) ve ATL listesi kullanıcının özel verisidir: depo herkese açık
olduğu için ne bu girdiler ne de çıktı depoya konur.
"""
import re
import sys

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment

import cagkan_excel as e
import cagkan_fd_fcf as m

ANA = "'FD-FAVÖK-FCF'!"
SUTUN = [("Kod", 9), ("Şirket", 44), ("FD/FAVÖK", 12), ("FD/FCF", 11), ("ATL'ye uzaklık (altın)", 15),
         ("Bilanço /10", 11), ("Hikâye /10", 11), ("Funnel /100", 11), ("Not", 50)]
H = {ad: openpyxl.utils.get_column_letter(i) for i, (ad, _) in enumerate(SUTUN, 1)}


def indeks_oku(yol):
    """{kod: (bilanço, hikâye, funnel alt, funnel üst ya da None, funnel metni)}"""
    puan = {}
    with open(yol, encoding="utf-8") as f:
        for l in f:
            h = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(h) != 14 or not re.fullmatch(r"[A-Z0-9]{4,6}", h[0]):
                continue
            q = re.match(r"(\d+)(?:–(\d+))?", h[4])
            assert q or h[4].startswith("NULL"), h[:5]
            assert h[0] not in puan, h[0]
            puan[h[0]] = (*(float(x.replace(",", ".")) for x in h[2:4]),
                          int(q[1]) if q else None, int(q[2]) if q and q[2] else None, h[4])
    return puan


def atl_oku(yol):
    """({kod: ATL'ye uzaklık}, kapanış tarihi)"""
    ws = openpyxl.load_workbook(yol, data_only=True)["Tum_Liste"]
    r = ws.iter_rows(values_only=True)
    no = {ad: i for i, ad in enumerate(next(r))}
    satir = [x for x in r if x[0]]
    tarih = {x[no["Son Tarih"]] for x in satir}
    assert len(tarih) == 1, tarih
    return {x[no["Hisse"]]: x[no["ATL'ye Uzaklık"]] for x in satir}, tarih.pop().strftime("%d.%m.%Y")


def ozet_sayfasi(ws, out, son, puan, atl, atl_tarihi, indeks_tarihi):
    m.koy(ws, 1, 1, "BIST: FD/FAVÖK, FD/FCF, altın bazında ATL uzaklığı ve GEM puanları", m.BASLIK)
    m.koy(ws, 2, 1, f"Oranlar 24.12.2026, ATL uzaklığı {atl_tarihi} kapanışıyla. Puanlar: GEM Analizleri/INDEX.md, {indeks_tarihi}. "
                    "Puanı boş olan şirket indekste yok.")
    m.koy(ws, 3, 1, "Yeşil: FD/FCF 10'un altında. Sarı: 2026/9 bilançosu yok. Funnel aralık verildiyse sıralama alt değere göre.")
    m.baslik_satiri(ws, e.BAS, [ad for ad, _ in SUTUN], [g for _, g in SUTUN])
    for ad in H:
        yatay = "left" if ad in ("Kod", "Şirket", "Not") else "right"
        ws[f"{H[ad]}{e.BAS}"].alignment = Alignment(wrap_text=True, vertical="center", horizontal=yatay, indent=int(ad == "Not"))
    ws.row_dimensions[e.BAS].height = 30
    alan = lambda ad: f"{ANA}${e.H[ad]}${e.BAS + 1}:${e.H[ad]}${son}"
    for i, x in enumerate(out, e.BAS + 1):
        k = x["k"]
        yaz = lambda ad, v, font=m.NORMAL, bicim=None, hizala=None: m.koy(ws, i, list(H).index(ad) + 1, v, font, bicim, hizala)
        getir = lambda ad: f"INDEX({alan(ad)},MATCH($A{i},{alan('Kod')},0))"
        yaz("Kod", k)
        yaz("Şirket", x["unvan"])
        for ad in ("FD/FAVÖK", "FD/FCF"):
            yaz(ad, "=" + getir(ad), bicim="0.00", hizala=m.SAG)
        if k in atl:
            yaz("ATL'ye uzaklık (altın)", atl[k], m.GIRDI_F, "#,##0.0%")
        if k in puan:
            bilanco, hikaye, alt, ust, metin = puan[k]
            yaz("Bilanço /10", bilanco, m.GIRDI_F, "0.0")
            yaz("Hikâye /10", hikaye, m.GIRDI_F, "0.0")
            yaz("Funnel /100", "NULL" if alt is None else alt, m.GIRDI_F, f'0"–{ust}"' if ust else "0", m.SAG)
        yaz("Not", f'={getir("Not")}&""', hizala=Alignment(horizontal="left", indent=1))
        if k in e.HAZIRAN or k in e.AGUSTOS or k in e.EKIM:
            for j in range(1, len(SUTUN) + 1):
                ws.cell(i, j).fill = e.SARI
    f = H["FD/FCF"]
    ws.conditional_formatting.add(f"{f}{e.BAS + 1}:{f}{son}", FormulaRule(
        formula=[f"AND(ISNUMBER({f}{e.BAS + 1}),{f}{e.BAS + 1}<{m.ESIK})"], fill=m.ILGI))
    ws.freeze_panes = f"C{e.BAS + 1}"
    ws.auto_filter.ref = f"A{e.BAS}:{H['Not']}{son}"
    ws.print_title_rows = f"{e.BAS}:{e.BAS}"
    e.sayfa_ayari(ws, "portrait")


def main(indeks, atl_yolu, cikti):
    puan, (atl, atl_tarihi) = indeks_oku(indeks), atl_oku(atl_yolu)
    with open(indeks, encoding="utf-8") as f:
        indeks_tarihi = re.search(r"Derleme tarihi: ([\d.]+)", f.read())[1]
    wb, out, son = e.kitap()
    ozet_sayfasi(wb.create_sheet("Özet", 0), out, son, puan, atl, atl_tarihi, indeks_tarihi)
    icinde = {x["k"] for x in out}
    kod = lambda it: ", ".join(sorted(it)) or "yok"
    acik = wb["Açıklama"]
    e.bolum_yaz(acik, acik.max_row + 1, [("Özet sayfası", [
        ("ATL'ye uzaklık (altın)", f"Hissenin gram altın karşılığı ÷ tarihî dibi − 1, {atl_tarihi} kapanışı (kullanıcının ATL listesi). "
                                   f"Listede olmayan: {kod(icinde - set(atl))}."),
        ("Bilanço, Hikâye, Funnel", f"GEM Analizleri/INDEX.md, {indeks_tarihi} derlemesi; {len(icinde & set(puan))} şirket."),
        ("Ön karne puanı", kod(k for k in icinde & set(puan) if "ön " in puan[k][4] and "tablo" not in puan[k][4])),
        ("İndekste olup listede olmayan", kod(set(puan) - icinde) + ". Holdingler kapsam dışı."),
    ])])
    wb.active = 0
    for ws in wb.worksheets:
        ws.sheet_view.tabSelected = ws.title == "Özet"
    wb.save(cikti)
    print(cikti, len(out), "şirket |", len(icinde & set(puan)), "puanlı |", len(icinde & set(atl)), "ATL uzaklığı")


if __name__ == "__main__":
    main(*sys.argv[1:])
