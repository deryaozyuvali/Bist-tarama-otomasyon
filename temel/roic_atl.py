"""roic_model.py'den geçen şirketlerin altın bazlı ATL'ye uzaklığı, FD/FAVÖK ve FD/FCF'si: results/temel/2026-12-27/ROIC_ATL.xlsx

ATL: ham/fcf/bist_atl_ath_20261222.xlsx (TradingView, BIST:HİSSE / FX_IDC:XAUTRY, temettü düzeltmeli, 22.12.2026; claude/colab-atl-ath-v4 dalından).
Uzaklık dosyadaki gibi, 22.12.2026 kapanışıyla (kullanıcının kararı); oranlar 24.12.2026 kapanışıyla.
FD/FAVÖK, FD/FCF ve notu: Cagkan_FD_FAVOK_FCF.xlsx.
"""
import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, PatternFill
from openpyxl.utils import get_column_letter as L

import roic_excel as rx
import roic_model as r

CIKTI = rx.m.KOK / "results/temel/2026-12-27/ROIC_ATL.xlsx"
CAGKAN = rx.m.KOK / "results/temel/2026-12-24/Cagkan_FD_FAVOK_FCF.xlsx"
ATL = rx.m.KOK / "temel/ham/fcf/bist_atl_ath_20261222.xlsx"


def tablo():
    a = pd.read_excel(ATL, sheet_name=0).set_index("Hisse")
    c = pd.read_excel(CAGKAN, sheet_name=0, header=3).set_index("Kod")
    oran = lambda v: float(v) if isinstance(v, (int, float)) and v == v else None
    out = []
    for x in r.hesapla():
        if not all(x["gecti"]):
            continue
        k, q, z = x["k"], a.loc[x["k"]], c.loc[x["k"]]
        out.append(dict(k=k, unvan=x["unvan"], sonuc=x["sonuc"], son=q["Son (ons altın)"], dip=q["ATL (ons altın)"], uz=q["ATL'ye Uzaklık"], tarih=q["ATL Tarihi"].date(),
                        bas=q["Veri Başlangıcı"].date(), fd=z["FD"], favok=z["FAVÖK − kira"], fcf=z["FCF"], fd_favok=oran(z["FD/FAVÖK"]), fd_fcf=oran(z["FD/FCF"]),
                        roic=x["roic"][26], cnot=z["Not"] if isinstance(z["Not"], str) else None, not_=rx.notu(x)))
    out.sort(key=lambda x: (rx.SIRA.index(x["sonuc"]), x["uz"]))
    return out


if __name__ == "__main__":
    a = tablo()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "ROIC + ATL"
    rx.koy(ws, 1, 1, f"ROIC modelinden geçen {len(a)} şirket: altın bazlı ATL'ye uzaklık, FD/FAVÖK, FD/FCF", rx.Font(name="Arial", size=13, bold=True))
    rx.koy(ws, 2, 1, "ATL 22.12.2026, FD/FAVÖK ve FD/FCF 24.12.2026 kapanışıyla (Çağkan dosyası). Her grup ATL'ye yakından uzağa sıralı. "
                     "Yeşil: FD/FCF 10'un altında. Tutarlar milyon TL.")
    kol = [("Kod", 8), ("Şirket", 58), ("Sonuç", 12), ("ATL'ye uzaklık (altın)", 13), ("ATL tarihi", 12), ("FD/FAVÖK", 10), ("FD/FCF", 10), ("ROIC son 12 ay", 10),
           ("Hissenin veri başlangıcı", 12), ("Son (ons altın)", 13), ("ATL (ons altın)", 13), ("FD", 11),
           ("FAVÖK − kira", 11), ("FCF", 11), ("Çağkan dosyasındaki not", 70), ("ROIC modeli notu", 90)]
    rx.basliklar(ws, [c[0] for c in kol], [c[1] for c in kol])
    sag = Alignment(horizontal="right", vertical="center")
    for i, x in enumerate(a, rx.BAS + 1):
        deg = [(x["k"], None), (x["unvan"], None), (x["sonuc"], None), (f"=J{i}/K{i}-1", "0%"), (x["tarih"], "dd.mm.yyyy"),
               (f'=IF(M{i}>0,L{i}/M{i},"FAVÖK eksi")', "0.0"), (f'=IF(N{i}>0,L{i}/N{i},"FCF eksi")', "#,##0.0"), (x["roic"], "0%"),
               (x["bas"], "dd.mm.yyyy"), (x["son"], "0.00E+00"), (x["dip"], "0.00E+00"), (x["fd"], rx.MN), (x["favok"], rx.MN), (x["fcf"], rx.MN), (x["cnot"], None), (x["not_"], None)]
        for j, (v, b) in enumerate(deg, 1):
            girdi = j in (5, 9, 10, 11, 12, 13, 14)
            rx.koy(ws, i, j, v, rx.KAL if j == 1 else rx.MAVI if girdi else rx.F, b, sag if 4 <= j <= 14 else Alignment(vertical="center", indent=int(j > 14)))
        ws.cell(i, 3).fill = PatternFill("solid", fgColor=rx.RENK[x["sonuc"]])
        if x["fd_fcf"] is not None and x["fd_fcf"] < 10:
            ws.cell(i, 7).fill = PatternFill("solid", fgColor="C6E0B4")
    ws.freeze_panes = "D5"
    ws.auto_filter.ref = f"A{rx.BAS}:{L(len(kol))}{rx.BAS + len(a)}"
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    rx.kaydet(wb, CIKTI)
    w = openpyxl.load_workbook(CIKTI, data_only=True).active
    for i, x in enumerate(a, rx.BAS + 1):
        for j, b in ((4, x["uz"]), (6, x["fd_favok"]), (7, x["fd_fcf"])):
            v = w.cell(i, j).value
            assert (isinstance(v, str) and "eksi" in v and b is None) or abs(v - b) < 1e-3 * max(1, abs(b)), (x["k"], j, v, b)
    for x in a:
        o = lambda v: "eksi" if v is None else f"{v:.1f}"
        print(f"{x['sonuc']} | {x['k']} | {x['uz']:.1%} | {x['tarih']} | {x['bas']} | {o(x['fd_favok'])} | {o(x['fd_fcf'])}")
