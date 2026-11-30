"""FCF dönüş olayları (12 aylık FCF ≤0 → >0) ve kontrol grubu; FCF_MASTER verisiyle.
Olay: F(t−1) ≤ 0 ve F(t) > 0. 'Kalıcı': F(t+1) > 0 (t = 2026/09 ise teyitsiz).
Kontrol: F(t−1) ≤ 0 ve F(t) ≤ 0.
Ayrıştırma: ΔFCF = ΔCFO − ΔCAPEX − ΔKira (+ΔHLD temettü); ΔCFO = ΔFAVÖK + (CFO−FAVÖK farkındaki değişim: işletme sermayesi, vergi, faiz, diğer).
Tutarlar güncel baz (2026/9 satın alma gücü)."""
import os
import numpy as np
import pandas as pd
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = lambda *p: os.path.join(KOK, *p)
M = H("temel/ham/fcf/FCF_MASTER.xlsx")
P = ["2025/03", "2025/06", "2025/09", "2025/12", "2026/03", "2026/06", "2026/09"]

kapsam = set(pd.read_excel(H("results/temel/fcf/BIST_FCF_2024-2026.xlsx"), "FCF Tablosu")["Kod"])
f = pd.read_excel(M, "FCF")
f = f[f["Kod"].isin(kapsam)].copy()
k = f["Güncel baza katsayı"].fillna(1.0)
for c in ["CFO_TTM", "CAPEX_STD", "|Kira anapara|", "Alınan temettü (CFO dışı)"]:
    f[c + "_g"] = pd.to_numeric(f[c], errors="coerce") * k
f["F"] = pd.to_numeric(f["FCF · güncel baz (mn TL)"], errors="coerce")
g = pd.read_excel(M, "FUNNEL_GIRDI")
g = g[g["Kod"].isin(kapsam)].copy()
fn = pd.read_excel(M, "FUNNEL")[["Kod", "Dönem", "Funnel MIN"] + [c for c in pd.read_excel(M, "FUNNEL", nrows=0).columns if c.endswith("Puan")]]

# metrikler (oranlar; satın alma gücü etkisiz)
s = g["satis_cur"]
met = pd.DataFrame({"Kod": g["Kod"], "Dönem": g["Dönem"]})
met["Brüt marj"] = g["brut_cur"] / s
met["FAVÖK marjı"] = g["favok_cur"] / s
met["Faaliyet gideri / satış"] = -g["opex_raw_cur"] / s
met["Faaliyet gideri / brüt kâr"] = -g["opex_raw_cur"] / g["brut_cur"].where(g["brut_cur"] > 0)
met["Satış büyümesi (yıllık)"] = g["satis_cur"] / g["satis_pri"].where(g["satis_pri"] > 0) - 1
met["FAVÖK büyümesi (yıllık)"] = (g["favok_cur"] - g["favok_pri"]) / g["favok_pri"].abs().where(g["favok_pri"].abs() > 0)
met["CFO / FAVÖK"] = g["cfo_ttm"] / g["favok_cur"].where(g["favok_cur"] > 0)
met["Alacak / satış"] = g["alacak_cur"] / s
met["Yatırım / amortisman"] = g["mdv_ttm"].abs() / g["amort_cur"].where(g["amort_cur"] > 0)
met["Net borç / FAVÖK"] = g["net_borc_cur"] / g["favok_cur"].where(g["favok_cur"] > 0)
met["Net kâr marjı"] = g["net_total_cur"] / s
met["FAVÖK_g"] = g["favok_cur"] / 1e6
met = met.replace([np.inf, -np.inf], np.nan)
met = met.merge(fn, on=["Kod", "Dönem"], how="left")
met.to_csv(H("temel/ham/fcf/donus_metrikler.csv"), index=False)

F = f.pivot_table(index="Kod", columns="Dönem", values="F", aggfunc="first")
olay, kontrol = [], []
for kod, r in F.iterrows():
    for i in range(1, len(P)):
        a, b = r.get(P[i - 1]), r.get(P[i])
        if pd.isna(a) or pd.isna(b) or a > 0:
            continue
        nxt = r.get(P[i + 1]) if i + 1 < len(P) else np.nan
        rec = {"Kod": kod, "t": P[i], "t-1": P[i - 1], "F(t-1)": a, "F(t)": b,
               "F(t+1)": nxt}
        if b > 0:
            rec["Kalıcı"] = "teyitsiz" if i + 1 >= len(P) or pd.isna(nxt) else ("evet" if nxt > 0 else "hayır")
            olay.append(rec)
        else:
            kontrol.append(rec)
olay = pd.DataFrame(olay); kontrol = pd.DataFrame(kontrol)

# ayrıştırma (olaylar)
fi = f.set_index(["Kod", "Dönem"])
mi = met.set_index(["Kod", "Dönem"])
def d(kod, t0, t1, col, src=fi):
    try:
        return src.at[(kod, t1), col] - src.at[(kod, t0), col]
    except KeyError:
        return np.nan
for c, ad in [("CFO_TTM_g", "ΔCFO"), ("CAPEX_STD_g", "ΔCAPEX"), ("|Kira anapara|_g", "ΔKira")]:
    olay[ad] = [d(r.Kod, r["t-1"], r.t, c) for _, r in olay.iterrows()]
kat = {p: (1.0557 if p != "2026/09" else 1.0) for p in P}
def fav(kod, p):
    try:
        return mi.at[(kod, p), "FAVÖK_g"] * kat[p]
    except KeyError:
        return np.nan
olay["ΔFAVÖK"] = [fav(r.Kod, r.t) - fav(r.Kod, r["t-1"]) for _, r in olay.iterrows()]
olay["ΔFCF"] = olay["F(t)"] - olay["F(t-1)"]
olay["Δ(CFO−FAVÖK) [işl. sermayesi, vergi, faiz]"] = olay["ΔCFO"] - olay["ΔFAVÖK"]
olay.to_csv(H("temel/ham/fcf/donus_olaylar.csv"), index=False)
kontrol.to_csv(H("temel/ham/fcf/donus_kontrol.csv"), index=False)
print("olay:", len(olay), olay["Kalıcı"].value_counts().to_dict(), "| kontrol:", len(kontrol))
print(olay.groupby("t").size().to_dict())


# ---- Bugünkü adaylar: F(2026/09) ≤ 0; sinyaller 2026/06 → 2026/09
def adaylar():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo
    m = pd.read_csv(H("temel/ham/fcf/donus_metrikler.csv")).set_index(["Kod", "Dönem"])
    Fp = F
    proj = pd.read_excel(H("results/temel/fcf/FCF_Donus_Adaylari.xlsx"), "Adaylar").set_index("Kod")
    atl = pd.read_excel(H("temel/ham/fcf/bist_atl_ath_20261127.xlsx"), "ATL_ATH_27Kasim").set_index("Hisse")
    R = []
    for kod, r in Fp.iterrows():
        f9 = r.get("2026/09")
        if pd.isna(f9) or f9 > 0:
            continue
        try:
            g = lambda c, t: m.at[(kod, t), c]
            s = {"Yatırım/amortisman düştü": g("Yatırım / amortisman", "2026/09") < g("Yatırım / amortisman", "2026/06"),
                 "Alacak/satış düştü": g("Alacak / satış", "2026/09") < g("Alacak / satış", "2026/06"),
                 "FAVÖK yıllık büyüyor": g("FAVÖK büyümesi (yıllık)", "2026/09") > 0,
                 "CFO/FAVÖK arttı": g("CFO / FAVÖK", "2026/09") > g("CFO / FAVÖK", "2026/06"),
                 "Funnel arttı": g("Funnel MIN", "2026/09") > g("Funnel MIN", "2026/06")}
        except KeyError:
            continue
        s = {k_: (bool(v) if pd.notna(v) else False) for k_, v in s.items()}
        rec = {"Kod": kod, "Öncü puan (0–5)": sum(s.values()), "FCF 2026/9 (mn TL)": f9,
               "FCF 2026/6": r.get("2026/06"), "FCF 2026/3": r.get("2026/03")}
        rec.update({k_: ("Evet" if v else "Hayır") for k_, v in s.items()})
        try:
            rec["Funnel 2026/9"] = m.at[(kod, "2026/09"), "Funnel MIN"]
            rec["FAVÖK marjı 2026/9"] = m.at[(kod, "2026/09"), "FAVÖK marjı"]
            rec["CFO/FAVÖK 2026/9"] = m.at[(kod, "2026/09"), "CFO / FAVÖK"]
        except KeyError:
            pass
        rec["Pencere projeksiyonu (mn TL)"] = proj.at[kod, "Projeksiyon: 2025/12 yerine 2026/9 tekrar"] if kod in proj.index else np.nan
        rec["ATL'ye uzaklık"] = atl.at[kod, "ATL'ye Uzaklık"] if kod in atl.index else np.nan
        R.append(rec)
    df = pd.DataFrame(R).sort_values(["Öncü puan (0–5)", "Funnel 2026/9"], ascending=[False, False])
    wb = Workbook(); ws = wb.active; ws.title = "Adaylar 2026-12"
    for j, c in enumerate(df.columns, 1):
        x = ws.cell(row=1, column=j, value=c); x.font = Font(name="Arial", bold=True, color="FFFFFF", size=9)
        x.fill = PatternFill("solid", fgColor="1F3864"); x.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(j)].width = 13
    ws.row_dimensions[1].height = 45
    for i, rr in enumerate(df.itertuples(index=False), 2):
        for j, v in enumerate(rr, 1):
            if isinstance(v, float) and np.isnan(v):
                v = None
            x = ws.cell(row=i, column=j, value=v); x.font = Font(name="Arial", size=9, bold=(j == 1))
            c = df.columns[j - 1]
            if c in ("FAVÖK marjı 2026/9", "ATL'ye uzaklık"):
                x.number_format = "0.0%"
            elif c == "CFO/FAVÖK 2026/9":
                x.number_format = "0.00"
            elif "FCF" in c or "projeksiyon" in c:
                x.number_format = "#,##0;(#,##0);0"
    t = Table(displayName="Adaylar", ref=f"A1:{get_column_letter(len(df.columns))}{len(df)+1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t); ws.freeze_panes = "B2"
    ws2 = wb.create_sheet("Geçmiş test")
    sonuc = pd.read_csv(H("temel/ham/fcf/donus_oncu_sonuc.csv"))
    for j, c in enumerate(sonuc.columns, 1):
        ws2.cell(row=1, column=j, value=c).font = Font(name="Arial", bold=True, size=9)
    for i, rr in enumerate(sonuc.itertuples(index=False), 2):
        for j, v in enumerate(rr, 1):
            ws2.cell(row=i, column=j, value=None if isinstance(v, float) and np.isnan(v) else v).font = Font(name="Arial", size=9)
    wb.save(H("results/temel/fcf/FCF_Donus_Oncu_Gosterge.xlsx"))
    return df


aday = adaylar()
print(aday[aday["Öncü puan (0–5)"] >= 4].to_string(index=False))
