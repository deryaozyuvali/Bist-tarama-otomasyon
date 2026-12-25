"""3 dönem pozitif ya da 3 dönem iyileşen FCF (GEM ve Çağkan) + FCF_MASTER Funnel MIN trendi.
Girdi: results/temel/fcf/BIST_FCF_2024-2026.xlsx, temel/ham/fcf/FCF_MASTER.xlsx
Çıktı: results/temel/fcf/FCF_Pozitif_Iyilesen_Funnel.xlsx"""
import os
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = pd.read_excel(os.path.join(KOK, "results/temel/fcf/BIST_FCF_2024-2026.xlsx"), "FCF Tablosu").set_index("Kod")
fun = pd.read_excel(os.path.join(KOK, "temel/ham/fcf/FCF_MASTER.xlsx"), "FUNNEL")
fun = fun[fun["Dönem"].isin(["2026/03", "2026/06", "2026/09"])]
fmin = fun.pivot_table(index="Kod", columns="Dönem", values="Funnel MIN", aggfunc="first")
atl = pd.read_excel(os.path.join(KOK, "temel/ham/fcf/bist_atl_ath_20261127.xlsx"), "ATL_ATH_27Kasim").set_index("Hisse")
fkat = fun.pivot_table(index="Kod", columns="Dönem", values="Kategori", aggfunc="first")


def kumeler(p):
    a, b, c = o[f"{p} 2024/9"], o[f"{p} 2025/9"], o[f"{p} 2026/9"]
    tam = a.notna() & b.notna() & c.notna()
    poz = set(o.index[tam & (a > 0) & (b > 0) & (c > 0)])
    iyi = set(o.index[tam & (a < b) & (b < c)])
    return poz, iyi


CP, CI = kumeler("Çağkan SNA")
GP, GI = kumeler("GEM FCF_STD")
ev = lambda k, s: "Evet" if k in s else "Hayır"
rows = []
for k in sorted(CP | CI | GP | GI):
    f3, f6, f9 = (fmin.at[k, d] if k in fmin.index and d in fmin.columns else np.nan for d in ("2026/03", "2026/06", "2026/09"))
    if pd.isna(f6) or pd.isna(f9):
        yon = "puan eksik"
    elif f9 > f6:
        yon = "↑ iyileşti"
    elif f9 == f6:
        yon = "= aynı"
    else:
        yon = "↓ geriledi"
    rows.append({
        "Kod": k, "Sektör": o.at[k, "Sektör"],
        "Çağkan: 3 dönem pozitif": ev(k, CP), "Çağkan: 3 dönem iyileşen": ev(k, CI),
        "GEM: 3 dönem pozitif": ev(k, GP), "GEM: 3 dönem iyileşen": ev(k, GI),
        "Funnel 2026/3": f3, "Funnel 2026/6": f6, "Funnel 2026/9": f9, "Funnel son 2 bilanço (26/6→26/9)": yon,
        "Funnel kategori 2026/9": fkat.at[k, "2026/09"] if k in fkat.index and "2026/09" in fkat.columns else "",
        "ATL'ye uzaklık (altın bazında)": atl.at[k, "ATL'ye Uzaklık"] if k in atl.index else np.nan,
        "ATL tarihi": atl.at[k, "ATL Tarihi"].strftime("%d.%m.%Y") if k in atl.index and pd.notna(atl.at[k, "ATL Tarihi"]) else "",
        "ATH'ye uzaklık (altın bazında)": atl.at[k, "ATH'ye Uzaklık"] if k in atl.index else np.nan,
        "Çağkan SNA 2024/9": o.at[k, "Çağkan SNA 2024/9"], "Çağkan SNA 2025/9": o.at[k, "Çağkan SNA 2025/9"], "Çağkan SNA 2026/9": o.at[k, "Çağkan SNA 2026/9"],
        "GEM FCF 2024/9": o.at[k, "GEM FCF_STD 2024/9"], "GEM FCF 2025/9": o.at[k, "GEM FCF_STD 2025/9"], "GEM FCF 2026/9": o.at[k, "GEM FCF_STD 2026/9"],
        "Not": o.at[k, "Not"] if isinstance(o.at[k, "Not"], str) else "",
    })
df = pd.DataFrame(rows)
df = df.sort_values("Kod")

wb = Workbook(); ws = wb.active; ws.title = "Liste"
for j, k in enumerate(df.columns, 1):
    c = ws.cell(row=1, column=j, value=k)
    c.font = Font(name="Arial", bold=True, color="FFFFFF", size=9); c.fill = PatternFill("solid", fgColor="1F3864")
    c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    ws.column_dimensions[get_column_letter(j)].width = {"Sektör": 22, "Funnel kategori 2026/9": 24, "Funnel son 2 bilanço (26/6→26/9)": 16, "Not": 30}.get(k, 12)
ws.row_dimensions[1].height = 40
for i, r in enumerate(df.itertuples(index=False), 2):
    for j, v in enumerate(r, 1):
        if isinstance(v, float) and np.isnan(v):
            v = None
        c = ws.cell(row=i, column=j, value=v); c.font = Font(name="Arial", size=9, bold=(j == 1))
        if "uzaklık" in df.columns[j - 1]:
            c.number_format = "0%"
        elif "FCF" in df.columns[j - 1] or "SNA" in df.columns[j - 1]:
            c.number_format = "#,##0.0;(#,##0.0);0"
t = Table(displayName="Liste", ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t); ws.freeze_panes = "C2"
r = wb.create_sheet("README")
for i, s in enumerate([
    "Her satır: dört listeden en az birinde olan şirket. Dört liste ayrı sütunlarda Evet/Hayır; filtreyle istediğin listeyi seçebilirsin.",
    "3 dönem pozitif = 2024/9, 2025/9 ve 2026/9 TTM'in üçü de > 0.  3 dönem iyileşen = 2024/9 < 2025/9 < 2026/9 (işaretten bağımsız). Üç dönemden biri boşsa ikisi de Hayır.",
    "Çağkan SNA = CFO − min(CAPEX, amortisman) − kira anapara.  GEM FCF_STD = CFO − (MDV/MODV + YAGM alımı) − kira anapara (mekanik; C6/C7 kuralları).",
    "Tutarlar milyon TL, EVO TTM; EVO eski dönemleri son satın alma gücüne çektiği için karşılaştırılabilir.",
    "ATL/ATH: bist_atl_ath_20261127.xlsx (TradingView, altın (XAU) bazında, temettü düzeltmeli, 27.11.2026 kapanış). Uzaklık = Son ÷ ATL − 1 ve Son ÷ ATH − 1.",
    "Funnel: FCF_MASTER.xlsx FUNNEL sayfası, Funnel MIN; 2026/3, 2026/6, 2026/9. 'Son 2 bilanço' = 2026/6 → 2026/9.",
], 1):
    r.cell(row=i, column=1, value=s).font = Font(name="Arial", size=10)
r.column_dimensions["A"].width = 160
yol = os.path.join(KOK, "results/temel/fcf/FCF_Pozitif_Iyilesen_Funnel.xlsx"); wb.save(yol)
print(yol, len(df))
for c in ["Çağkan: 3 dönem pozitif", "Çağkan: 3 dönem iyileşen", "GEM: 3 dönem pozitif", "GEM: 3 dönem iyileşen"]:
    print(c, (df[c] == "Evet").sum())
