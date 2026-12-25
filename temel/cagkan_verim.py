"""Çağkan FCF'ine göre P/FCF ve FCF verimi sıralaması (2026/09 TTM).

Çağkan FCF (serbest nakit akışı) = CFO − min(CAPEX, amortisman) − |kira ödemeleri|.
    min(CAPEX, amortisman) Çağkan'ın formülü değil, bakım yatırımı için bizim vekilimiz.
    CAPEX boşsa bakım yatırımı = amortisman; amortisman yoksa ya da ≤ 0 ise CAPEX'in tamamı.
    Belgeyle kanıtlı düzeltmeler (temel/sna_duzeltme.csv) formülün yerine geçer.
GEM FCF   : FCF_MASTER, 'FCF · güncel baz (mn TL)' (aynı güncel piyasa değeriyle karşılaştırma için).
P/FCF     : piyasa değeri ÷ FCF (FCF ≤ 0 ise boş).  Verim = FCF ÷ piyasa değeri.
Kapsam    : holding, banka, GYO, sigorta/emeklilik, yatırım ortaklıkları hariç.
            Kardemir'in üç pay grubu tek satır (KRDMD).

Kullanım  : python temel/cagkan_verim.py [hesaplanmış FCF_MASTER.xlsx]
            (dosya verilirse temel/ham/fcf/master_fcf_20261222.csv yeniden üretilir)
"""
import os
import sys

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = lambda *p: os.path.join(KOK, *p)
HAM = lambda f: H("temel", "ham", "fcf", f)

MASTER = HAM("master_fcf_20261222.csv")
FIYAT_TARIHI = "24.12.2026"
PD = HAM("piyasa_degeri_20261224.csv")
CIKTI = H("results", "temel", "2026-12-24", "Cagkan_PFCF_verim.xlsx")


def master_disa_aktar(yol):
    f = pd.read_excel(yol, "FCF")
    ana = pd.read_excel(yol, "ANA", header=3).drop_duplicates("Kod").set_index("Kod")
    m = f[f["Dönem"] == "2026/09"].drop_duplicates("Kod").set_index("Kod")
    onceki = f[f["Dönem"] == "2025/09"].drop_duplicates("Kod").set_index("Kod")
    pd.DataFrame({
        "unvan": ana["Ünvan"].reindex(m.index),
        "tip": m["Tip"],
        "cfo": m["CFO_TTM"],
        "capex": m["CAPEX_STD"],
        "kira": m["|Kira anapara|"],
        "gem_fcf": m["FCF · güncel baz (mn TL)"],
        "gem_fcf_2025_09": onceki["FCF · güncel baz (mn TL)"].reindex(m.index),
        "statu": m["Statü"],
        "surdurulemez": m["Açıklama"].fillna("").str.contains("sürdürülebilir değil|sürdürülebilir sayılmıyor", case=False),
    }).rename_axis("kod").to_csv(MASTER)


def hesapla():
    m = pd.read_csv(MASTER).set_index("kod")
    disi = set(pd.read_csv(HAM("kapsam_disi.csv")).kod)
    m = m[(m["tip"] != "Holding") & ~m.index.isin(disi)]
    m = m.drop(index=[k for k in ("KRDMA", "KRDMB") if k in m.index])

    meta = pd.read_csv(HAM("sirket_amortisman.csv")).set_index("kod")
    amort = (meta["am26"] / 1000).to_dict()  # bin TL -> mn TL
    ek = pd.read_csv(HAM("amortisman_ek.csv")).set_index("kod")
    amort.update(ek["amort_mn"].to_dict())
    duz = pd.read_csv(H("temel", "sna_duzeltme.csv")).set_index("kod")["sna_duzeltilmis_tl"] / 1e6
    pdg = pd.read_csv(PD).set_index("kod")
    karne = set(pd.read_csv(HAM("gem_index_kodlari_20261222.csv")).kod)
    konk = pd.read_csv(HAM("konkordato.csv")).set_index("kod")["durum"]
    liste = {}
    wb = load_workbook(H("results", "temel", "2026-11-25", "Nihai_Tablo.xlsx"), read_only=True)
    for r in wb["Tablo"].iter_rows(min_row=2, values_only=True):
        liste[r[2]] = r[0].replace(" (ağır bayrak)", "")

    satirlar = []
    for k, r in m.iterrows():
        cfo, capex, kira = r["cfo"], r["capex"], r["kira"]
        a = amort.get(k, np.nan)
        notlar = []
        if pd.isna(cfo):
            continue
        if pd.isna(capex):
            bakim = max(a, 0) if pd.notna(a) else a
            notlar.append("CAPEX verisi yok, bakım = amortisman")
        elif pd.isna(a) or a <= 0:
            bakim = capex
            if capex > 0 and cfo > 0:
                notlar.append("amortisman yok, CAPEX'in tamamı düşüldü")
        else:
            bakim = min(capex, a)
        if pd.isna(bakim):
            continue
        cag = cfo - bakim - (0 if pd.isna(kira) else kira)
        if k in duz.index:
            cag = duz[k]
            notlar.append("belgeyle düzeltildi")
        if pd.isna(kira):
            notlar.append("kira ödemesi ayrılamadı (kira öncesi)")
        if k in ek.index and ek.at[k, "tahmini"] == "evet" and bakim == a:
            notlar.append("amortisman tahmini (9 aylıktan)")
        if k == "GSDHO":
            notlar.append("banka/faktoring segmentli holding, CFO karışık")
        if k == "KRDMD":
            notlar.append("KRDMA ve KRDMB aynı şirket")
        if r["surdurulemez"]:
            notlar.append("GEM karnesi: sürdürülebilir değil")
        if r["statu"] == "KOŞULLU":
            notlar.append("master'da KOŞULLU")
        onceki = r["gem_fcf_2025_09"]
        if pd.notna(onceki) and onceki <= 0 and cag > 0:
            notlar.insert(0, "1 yıl önce FCF negatifti")
        p = pdg["pd_mn"].get(k, np.nan)
        if str(pdg["fiyat_zamani_utc"].get(k, ""))[:10] != "2026-12-24":
            notlar.append("fiyat güncel değil")
        gem = r["gem_fcf"]
        if cag > p:
            notlar.insert(0, "FCF piyasa değerinden büyük (tek seferlik olabilir)")
        if k in konk.index:
            notlar.insert(0, f"KONKORDATO ({konk[k]})")
        satirlar.append({
            "Kod": k,
            "Şirket": r["unvan"],
            "Piyasa değeri (mn TL)": p,
            "Çağkan FCF (mn TL)": cag,
            "Çağkan P/FCF": p / cag if cag > 0 else np.nan,
            "Çağkan FCF verimi": cag / p,
            "GEM FCF (mn TL)": gem,
            "GEM P/FCF": p / gem if pd.notna(gem) and gem > 0 else np.nan,
            "GEM karnesi": "var" if k in karne else "yok",
            "Çağkan listesi (25.11)": liste.get(k, ""),
            "Not": "; ".join(notlar),
        })
    df = pd.DataFrame(satirlar).sort_values("Çağkan FCF verimi", ascending=False).reset_index(drop=True)
    df.insert(0, "Sıra", df.index + 1)
    return df


def yaz(df):
    wb = Workbook()
    ws = wb.active
    ws.title = "Verim sıralaması"
    genislik = {"Sıra": 6, "Kod": 9, "Şirket": 46, "GEM karnesi": 9, "Çağkan listesi (25.11)": 13, "Not": 60}
    bicim = {"Piyasa değeri (mn TL)": "#,##0", "Çağkan FCF (mn TL)": "#,##0;-#,##0", "GEM FCF (mn TL)": "#,##0;-#,##0",
             "Çağkan P/FCF": "0.0", "GEM P/FCF": "0.0", "Çağkan FCF verimi": "0.0%;-0.0%"}
    for j, kol in enumerate(df.columns, 1):
        c = ws.cell(row=1, column=j, value=kol)
        c.font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
        c.fill = PatternFill("solid", fgColor="1F3864")
        c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(j)].width = genislik.get(kol, 14)
    for i, r in enumerate(df.itertuples(index=False), 2):
        for j, (kol, v) in enumerate(zip(df.columns, r), 1):
            if isinstance(v, float) and np.isnan(v):
                v = None
            c = ws.cell(row=i, column=j, value=v)
            c.font = Font(name="Arial", size=10, bold=(kol == "Kod"))
            if kol in bicim:
                c.number_format = bicim[kol]
    t = Table(displayName="CagkanVerim", ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    ws.freeze_panes = "D2"

    bilgi = wb.create_sheet("Açıklama")
    for satir in [
        ("Ne", "BIST şirketleri, Çağkan FCF verimine göre büyükten küçüğe (2026/9, son 12 ay)."),
        ("Çağkan FCF", "CFO − min(CAPEX, amortisman) − kira ödemeleri. Belgeyle düzeltilenler: ARASE ve ENJSA (dağıtım şebekesi yatırımı da düşüldü), YEOTK (tedarikçi finansmanı)."),
        ("GEM FCF", "FCF_MASTER (22.12.2026) değeri: CFO − CAPEX − kira anapara."),
        ("Piyasa değeri", f"EVO/Fintables, {FIYAT_TARIHI} kapanışı. P/FCF = piyasa değeri ÷ FCF; FCF sıfır ya da negatifse boş."),
        ("Kapsam", "Holding, banka, GYO, sigorta/emeklilik ve yatırım ortaklıkları hariç."),
        ("GEM karnesi", "GEM Analizleri INDEX (22.12.2026, 183 karne) içinde olup olmadığı."),
        ("Çağkan listesi", "25.11.2026 tarihli Çağkan tablosundaki yeri (Nihai / Alt grup / Elenen)."),
        ("Dikkat", "Bu yalnız P/FCF sıralamasıdır; net borcu görmez. Tek yıllık işletme sermayesi çözülmesi verimi şişirebilir."),
    ]:
        bilgi.append(satir)
    bilgi.column_dimensions["A"].width = 16
    bilgi.column_dimensions["B"].width = 130
    for row in bilgi.iter_rows():
        for c in row:
            c.font = Font(name="Arial", size=10, bold=c.column == 1)
            c.alignment = Alignment(wrap_text=True, vertical="top")
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    wb.save(CIKTI)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        master_disa_aktar(sys.argv[1])
    df = hesapla()
    yaz(df)
    print(CIKTI, len(df), "şirket; verim>0:", (df["Çağkan FCF verimi"] > 0).sum())
