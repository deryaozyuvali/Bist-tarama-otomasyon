"""Serbest nakit akışı pozitife dönmesi / iyileşmesi beklenebilecek adaylar.

Üç sinyal:
  (a) Pencere etkisi: son 12 ay GEM FCF ≤ 0 (ya da hesaplanamıyor) ama son iki çeyrek ayrı ayrı > 0.
      Projeksiyon: gelecek çeyrek son çeyrek kadar olursa 12 aylık = TTM − (2025/12 çeyreği) + (2026/9 çeyreği).
  (b) Yatırım dönemi bitiyor: yatırım/amortisman oranı 2025/9'da > 1,2 iken 2026/9'da düşmüş,
      GEM FCF < Çağkan SNA (büyüme yatırımı var) ve ROIC (tarama) > WACC %10.
  (c) Kârlılık önden gidiyor: Funnel 2026/9 > 2026/6 ve EVO ROIC 2026/9 > 2026/6.
Girdi: temel/ham/fcf/ceyreklik_fcf_bilesen.csv, evo_roic_2606_2609.csv, FCF_MASTER.xlsx,
       results/temel/fcf/BIST_FCF_2024-2026.xlsx, results/temel/2026-11-25/tum_sirketler.csv,
       temel/ham/fcf/bist_atl_ath_20261127.xlsx
Çıktı: results/temel/fcf/FCF_Donus_Adaylari.xlsx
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

q = pd.read_csv(H("temel/ham/fcf/ceyreklik_fcf_bilesen.csv")).set_index("kod")
roic_evo = pd.read_csv(H("temel/ham/fcf/evo_roic_2606_2609.csv")).set_index("kod")
ozet = pd.read_excel(H("results/temel/fcf/BIST_FCF_2024-2026.xlsx"), "FCF Tablosu").set_index("Kod")
bil = pd.read_excel(H("results/temel/fcf/BIST_FCF_2024-2026.xlsx"), "Bileşenler")
tara = pd.read_csv(H("results/temel/2026-11-25/tum_sirketler.csv")).set_index("kod")
fun = pd.read_excel(H("temel/ham/fcf/FCF_MASTER.xlsx"), "FUNNEL")
fun = fun[fun["Dönem"].isin(["2026/06", "2026/09"])]
fm = fun.pivot_table(index="Kod", columns="Dönem", values="Funnel MIN", aggfunc="first")
fk = fun.pivot_table(index="Kod", columns="Dönem", values="Kategori", aggfunc="first")
atl = pd.read_excel(H("temel/ham/fcf/bist_atl_ath_20261127.xlsx"), "ATL_ATH_27Kasim").set_index("Hisse")

# çeyreklik FCF (GEM mantığı, teşhis amaçlı): CFO − |MDV/MODV| − |YAGM| − |kira anapara|
ceyrek = {}
for s, ad in [("4", "2025/12"), ("1", "2026/3"), ("2", "2026/6"), ("3", "2026/9")]:
    c = q[f"c{s}"]
    ded = q[[f"m{s}", f"y{s}", f"k{s}"]].fillna(0).clip(upper=0).sum(axis=1)  # yalnız çıkışlar
    ceyrek[ad] = c + ded
cq = pd.DataFrame(ceyrek)

# yatırım/amortisman oranı (12 aylık)
b = bil.copy()
b["oran"] = b["CAPEX_STD"] / b["Amortisman"].where(b["Amortisman"] > 0)
oran = b.pivot_table(index="Kod", columns="Pencere", values="oran", aggfunc="first")

rows = []
for k in ozet.index:
    gem26 = ozet.at[k, "GEM FCF_STD 2026/9"]
    cag26 = ozet.at[k, "Çağkan SNA 2026/9"]
    qq = cq.loc[k] if k in cq.index else pd.Series(dtype=float)
    ttm_q = qq.sum() if len(qq) == 4 and qq.notna().all() else np.nan
    proj = ttm_q - qq.get("2025/12", np.nan) + qq.get("2026/9", np.nan) if pd.notna(ttm_q) else np.nan
    q2, q3 = qq.get("2026/6", np.nan), qq.get("2026/9", np.nan)
    baz = gem26 if pd.notna(gem26) else ttm_q
    a = bool(pd.notna(baz) and baz <= 0 and pd.notna(q2) and pd.notna(q3) and q2 > 0 and q3 > 0)

    o25 = oran.at[k, "2025/9 TTM"] if k in oran.index else np.nan
    o26 = oran.at[k, "2026/9 TTM"] if k in oran.index else np.nan
    roic = tara.at[k, "roic"] if k in tara.index else np.nan
    buyume = pd.notna(cag26) and (pd.isna(gem26) or gem26 < cag26 - 1)
    bsig = bool(pd.notna(o25) and pd.notna(o26) and o25 > 1.2 and o26 < o25 and buyume and pd.notna(roic) and roic > 0.10)

    f6 = fm.at[k, "2026/06"] if k in fm.index and "2026/06" in fm.columns else np.nan
    f9 = fm.at[k, "2026/09"] if k in fm.index and "2026/09" in fm.columns else np.nan
    r6 = roic_evo.at[k, "r6"] if k in roic_evo.index else np.nan
    r9 = roic_evo.at[k, "r9"] if k in roic_evo.index else np.nan
    c = bool(pd.notna(f6) and pd.notna(f9) and f9 > f6 and pd.notna(r6) and pd.notna(r9) and r9 > r6)

    puan = int(a) + int(bsig) + int(c)
    if puan == 0:
        continue
    rows.append({
        "Kod": k, "Sektör": ozet.at[k, "Sektör"], "Puan (0–3)": puan,
        "(a) Pencere etkisi": "Evet" if a else "Hayır",
        "(b) Yatırım dönemi bitiyor": "Evet" if bsig else "Hayır",
        "(c) Funnel ve ROIC artıyor": "Evet" if c else "Hayır",
        "GEM FCF 2026/9": gem26, "Çağkan SNA 2026/9": cag26,
        "Çeyrek FCF 2025/12": qq.get("2025/12", np.nan), "Çeyrek FCF 2026/3": qq.get("2026/3", np.nan),
        "Çeyrek FCF 2026/6": q2, "Çeyrek FCF 2026/9": q3,
        "12 ay (çeyrek toplamı)": ttm_q, "Projeksiyon: 2025/12 yerine 2026/9 tekrar": proj,
        "Yatırım/amortisman 2025/9": o25, "Yatırım/amortisman 2026/9": o26,
        "ROIC tarama 2026/9": roic, "EVO ROIC 2026/6": r6, "EVO ROIC 2026/9": r9,
        "Funnel 2026/6": f6, "Funnel 2026/9": f9,
        "Kategori 2026/9": fk.at[k, "2026/09"] if k in fk.index and "2026/09" in fk.columns else "",
        "ATL'ye uzaklık": atl.at[k, "ATL'ye Uzaklık"] if k in atl.index else np.nan,
        "Not": ozet.at[k, "Not"] if isinstance(ozet.at[k, "Not"], str) else "",
    })
df = pd.DataFrame(rows).sort_values(["Puan (0–3)", "Funnel 2026/9"], ascending=[False, False])

wb = Workbook(); ws = wb.active; ws.title = "Adaylar"
yuzde = {"ROIC tarama 2026/9", "ATL'ye uzaklık"}
oran_k = {"Yatırım/amortisman 2025/9", "Yatırım/amortisman 2026/9"}
for j, kol in enumerate(df.columns, 1):
    cc = ws.cell(row=1, column=j, value=kol)
    cc.font = Font(name="Arial", bold=True, color="FFFFFF", size=9); cc.fill = PatternFill("solid", fgColor="1F3864")
    cc.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    ws.column_dimensions[get_column_letter(j)].width = {"Sektör": 22, "Kategori 2026/9": 22, "Not": 30}.get(kol, 12)
ws.row_dimensions[1].height = 48
for i, r in enumerate(df.itertuples(index=False), 2):
    for j, v in enumerate(r, 1):
        if isinstance(v, float) and np.isnan(v):
            v = None
        cc = ws.cell(row=i, column=j, value=v); cc.font = Font(name="Arial", size=9, bold=(j == 1))
        kol = df.columns[j - 1]
        if kol in yuzde:
            cc.number_format = "0.0%"
        elif kol in oran_k:
            cc.number_format = '0.00"x"'
        elif "FCF" in kol or "SNA" in kol or "12 ay" in kol or "Projeksiyon" in kol:
            cc.number_format = "#,##0;(#,##0);0"
t = Table(displayName="Adaylar", ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t); ws.freeze_panes = "C2"
rd = wb.create_sheet("README")
for i, s in enumerate(__doc__.strip().split("\n") + [
    "Çeyreklik FCF (milyon TL) = çeyrek CFO − MDV/MODV alımı − YAGM alımı − finansman bölümündeki kira anaparası; eksik bileşen 0 sayılır (yalnız teşhis, GEM'de karar için kullanılmaz).",
    "EVO ROIC Fintables tanımı (yüzde); 'ROIC tarama' Çağkan taramasındaki tanım (esas faaliyet kârı × (1−vergi) ÷ (özkaynak + net borç)).",
    "Puanı 0 olan şirketler listede yok. Funnel: FCF_MASTER FUNNEL sayfası, Funnel MIN.",
], 1):
    rd.cell(row=i, column=1, value=s).font = Font(name="Arial", size=10)
rd.column_dimensions["A"].width = 160
yol = H("results/temel/fcf/FCF_Donus_Adaylari.xlsx"); wb.save(yol)
print(yol, len(df))
print(df["Puan (0–3)"].value_counts().sort_index(ascending=False).to_dict())
for c_ in ["(a) Pencere etkisi", "(b) Yatırım dönemi bitiyor", "(c) Funnel ve ROIC artıyor"]:
    print(c_, (df[c_] == "Evet").sum())
