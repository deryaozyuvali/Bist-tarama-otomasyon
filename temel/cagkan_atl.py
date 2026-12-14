"""Çağkan yöntemi nihai tablosuna ATL katmanı (altın/XAU bazında).

Girdi : results/temel/2026-11-25/Nihai_Tablo.xlsx (Tablo sayfası; Nihai, Alt grup, Elenen)
        temel/ham/fcf/bist_atl_ath_20261214_funnel.xlsx (TradingView BIST:HİSSE / FX_IDC:XAUTRY,
        temettü düzeltmeli, 14.12.2026 kapanış; uzaklık = Son ÷ ATL − 1 ve Son ÷ ATH − 1)
Kural : ATL için eşik yok; yalnız uzaklık bilgisi eklenir. Sıralama nihai tablodaki gibi (FD/SNA).
Çıktı : results/temel/2026-12-14/Cagkan_Nihai_ATL.xlsx
"""
import os

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = lambda *p: os.path.join(KOK, *p)

n = pd.read_excel(H("results/temel/2026-11-25/Nihai_Tablo.xlsx"), "Tablo")
a = pd.read_excel(H("temel/ham/fcf/bist_atl_ath_20261214_funnel.xlsx"), "ATL_ATH_14Aralik").set_index("Hisse")
sira = {"Nihai": 0, "Alt grup": 1, "Elenen (ağır bayrak)": 2}
n = n.assign(_s=n.Liste.map(sira)).sort_values(["_s", "Sıra"])

rows = []
for r in n.itertuples(index=False):
    k = r.Kod
    var = k in a.index
    g = lambda c: a.at[k, c] if var else np.nan
    bas = g("Veri Başlangıcı")
    rows.append({
        "Liste": r.Liste, "Sıra": r.Sıra, "Kod": k, "FD/SNA (x)": getattr(r, "_5"),
        "GEM Funnel /100": getattr(r, "_18"), "GEM Bilanço /10": getattr(r, "_16"), "GEM Hikâye /10": getattr(r, "_17"),
        "ATL'ye uzaklık (XAU)": g("ATL'ye Uzaklık"),
        "ATL tarihi": g("ATL Tarihi").strftime("%d.%m.%Y") if var and pd.notna(g("ATL Tarihi")) else "",
        "ATH'ye uzaklık (XAU)": g("ATH'ye Uzaklık"),
        "ATH tarihi": g("ATH Tarihi").strftime("%d.%m.%Y") if var and pd.notna(g("ATH Tarihi")) else "",
        "Veri başlangıcı": bas.strftime("%d.%m.%Y") if var and pd.notna(bas) else "",
    })
df = pd.DataFrame(rows)

wb = Workbook(); ws = wb.active; ws.title = "Cagkan_ATL"
gen = {"Liste": 20, "Kod": 9, "Sıra": 6}
for j, kol in enumerate(df.columns, 1):
    c = ws.cell(row=1, column=j, value=kol)
    c.font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    c.fill = PatternFill("solid", fgColor="1F3864")
    c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    ws.column_dimensions[get_column_letter(j)].width = gen.get(kol, 14)
for i, r in enumerate(df.itertuples(index=False), 2):
    for j, v in enumerate(r, 1):
        if isinstance(v, float) and np.isnan(v):
            v = None
        c = ws.cell(row=i, column=j, value=v)
        c.font = Font(name="Arial", size=10, bold=(j == 3))
        kol = df.columns[j - 1]
        if "uzaklık" in kol:
            c.number_format = "0.0%"
        elif kol in ("FD/SNA (x)", "GEM Bilanço /10", "GEM Hikâye /10"):
            c.number_format = "0.0"
t = Table(displayName="CagkanATL", ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(t); ws.freeze_panes = "D2"

rd = wb.create_sheet("README")
for i, (k, v) in enumerate([
    ("Kaynak", "Çağkan yöntemi nihai tablosu (25.11.2026 fiyatları, 2026/9 finansallar): Nihai 20, Alt grup 5, Elenen 10."),
    ("ATL katmanı", "TradingView BIST:HİSSE / FX_IDC:XAUTRY günlük, temettü düzeltmeli, 14.12.2026 kapanış. ATL = en düşük fitil, ATH = en yüksek fitil."),
    ("Formül", "ATL'ye uzaklık = Son (XAU) ÷ ATL (XAU) − 1; ATH'ye uzaklık = Son (XAU) ÷ ATH (XAU) − 1."),
    ("Kural", "ATL için eşik uygulanmadı; liste ve sıra değişmedi. Veri başlangıcı kısa olan hissede ATL kısa geçmişin dibidir."),
], 1):
    rd.cell(row=i, column=1, value=k).font = Font(name="Arial", bold=True)
    rd.cell(row=i, column=2, value=v).font = Font(name="Arial")
rd.column_dimensions["A"].width = 16; rd.column_dimensions["B"].width = 120

os.makedirs(H("results/temel/2026-12-14"), exist_ok=True)
yol = H("results/temel/2026-12-14/Cagkan_Nihai_ATL.xlsx")
wb.save(yol)
print(yol)
print(df.drop(columns=["ATH tarihi"]).to_string(index=False))
