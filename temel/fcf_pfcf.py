"""GEM ve Çağkan FCF (2026/09 TTM) + güncel piyasa değeriyle P/FCF.

GEM FCF   : FCF_MASTER, FCF sayfası, dönem 2026/09, 'FCF · güncel baz (mn TL)' (kural seti GEM v6.2).
Çağkan FCF: aynı satırın CFO_TTM − min(CAPEX_STD, amortisman TTM) − |kira anapara|.
            Amortisman: temel/ham/fcf/sirket_amortisman.csv am26 (2026/9 TTM, bin TL).
            CAPEX boşsa bakım yatırımı = amortisman; amortisman yoksa CAPEX'in tamamı.
Funnel    : FCF_MASTER FUNNEL sayfası, Funnel MIN, 2026/06 ve 2026/09.
Karne     : Bilanço /10 ve Hikâye /10, Dropbox /BIST/GEM Analizleri/satirlar/<KOD>2026Q3 karneleri
            (temel/ham/fcf/gem_karne_2026q3.csv). Karnesi olmayan şirkette boş.
P/FCF     : piyasa değeri (EVO, 07.12.2026) ÷ FCF; FCF ≤ 0 ise boş.
Kapsam    : holding, banka, GYO, sigorta/emeklilik, yatırım ortaklıkları hariç (kapsam_disi.csv + master Tip=Holding).
Kullanım  : python temel/fcf_pfcf.py <hesaplanmış FCF_MASTER.xlsx>
"""
import os
import sys

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = lambda *p: os.path.join(KOK, *p)

m = pd.read_excel(sys.argv[1], "FCF")
m = m[m["Dönem"] == "2026/09"].drop_duplicates("Kod").set_index("Kod")
ana = pd.read_excel(sys.argv[1], "ANA", header=3).drop_duplicates("Kod").set_index("Kod")
disi = set(pd.read_csv(H("temel/ham/fcf/kapsam_disi.csv")).kod)
am = pd.read_csv(H("temel/ham/fcf/sirket_amortisman.csv")).set_index("kod")["am26"] / 1000
pdg = pd.read_csv(H("temel/ham/fcf/piyasa_degeri_20261207.csv")).set_index("kod")["pd_mn"]

karne = pd.read_csv(H("temel/ham/fcf/gem_karne_2026q3.csv")).set_index("kod")
fun = pd.read_excel(sys.argv[1], "FUNNEL")
fun = fun[fun["Dönem"].isin(["2026/06", "2026/09"])].pivot_table(index="Kod", columns="Dönem", values="Funnel MIN", aggfunc="first")
m = m[(m["Tip"] != "Holding") & ~m.index.isin(disi)]
rows = []
for k, r in m.iterrows():
    gem = r["FCF · güncel baz (mn TL)"]
    cfo, capex, kira = r["CFO_TTM"], r["CAPEX_STD"], r["|Kira anapara|"]
    a = am.get(k, np.nan)
    if pd.isna(cfo):
        cag = np.nan
    else:
        if pd.isna(capex):
            bakim = a
        elif pd.isna(a) or a <= 0:
            bakim = capex
        else:
            bakim = min(capex, a)
        cag = cfo - bakim - (0 if pd.isna(kira) else kira) if pd.notna(bakim) else np.nan
    p = pdg.get(k, np.nan)
    rows.append({
        "Kod": k,
        "Şirket": ana["Ünvan"].get(k, ""),
        "GEM FCF (mn TL)": gem if pd.notna(gem) else np.nan,
        "Çağkan FCF (mn TL)": cag,
        "GEM P/FCF": p / gem if pd.notna(gem) and gem > 0 and pd.notna(p) else np.nan,
        "Çağkan P/FCF": p / cag if pd.notna(cag) and cag > 0 and pd.notna(p) else np.nan,
        "Funnel 2026/6": fun["2026/06"].get(k, np.nan) if "2026/06" in fun else np.nan,
        "Funnel 2026/9": fun["2026/09"].get(k, np.nan) if "2026/09" in fun else np.nan,
        "Bilanço 2026/9": karne["bilanco"].get(k, np.nan),
        "Hikâye 2026/9": karne["hikaye"].get(k, np.nan),
    })
df = pd.DataFrame(rows).sort_values("Kod")

wb = Workbook(); ws = wb.active; ws.title = "P-FCF"
for j, kol in enumerate(df.columns, 1):
    c = ws.cell(row=1, column=j, value=kol)
    c.font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    c.fill = PatternFill("solid", fgColor="1F3864")
    c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    ws.column_dimensions[get_column_letter(j)].width = {"Kod": 9, "Şirket": 48}.get(kol, 15)
for i, r in enumerate(df.itertuples(index=False), 2):
    for j, v in enumerate(r, 1):
        if isinstance(v, float) and np.isnan(v):
            v = None
        c = ws.cell(row=i, column=j, value=v)
        c.font = Font(name="Arial", size=10, bold=(j == 1))
        if j in (3, 4):
            c.number_format = "#,##0;(#,##0);0"
        elif j in (5, 6):
            c.number_format = "0.0"
        elif j in (7, 8):
            c.number_format = "0"
        elif j in (9, 10):
            c.number_format = "0.0"
t = Table(displayName="PFCF", ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(t); ws.freeze_panes = "C2"
yol = H("results/temel/fcf/PFCF_GEM_Cagkan_2026-09.xlsx")
wb.save(yol)
print(yol, len(df))
print("GEM boş", df["GEM FCF (mn TL)"].isna().sum(), "Çağkan boş", df["Çağkan FCF (mn TL)"].isna().sum(),
      "GEM P/FCF dolu", df["GEM P/FCF"].notna().sum(), "Çağkan P/FCF dolu", df["Çağkan P/FCF"].notna().sum())
print(df[df.Kod.isin(["TUPRS", "CCOLA", "ASELS", "BIMAS", "AEFES", "TBORG"])].round(1).to_string(index=False))
