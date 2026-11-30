"""Geniş veri tabanında FCF dönüşü ve öncü göstergeler.

Veri: EVO, 481 şirket (banka, sigorta, GYO, holding, yatırım ortaklığı hariç), çeyreklik 2023/3–2026/9,
tutarlar EVO'nun son satın alma gücüne göre ayarlı rakamları (milyon TL). Kaynak: temel/ham/fcf/genis_ceyreklik.csv

FCF (GEM mekaniği, çeyreklik toplanarak 12 ay): CFO − MDV/MODV alımı − YAGM alımı − kira anaparası.
12 aylık değer yalnız 4 çeyreğin hepsinde CFO varsa hesaplanır (aksi halde boş; yarıyıllık raporlayanlar dışarıda).

İki soru:
 1) Ayrıştırma — 12 aylık FCF bir yıl önce ≤ 0 iken bugün > 0 olan şirketlerde (dönüş) FCF'deki artış
    hangi kalemden geldi: FAVÖK, işletme sermayesi, faiz, vergi, yatırım, kira, diğer.
 2) Öncü gösterge — gözlem anı s'de FCF ≤ 0 olan şirketler arasında, s anında bilinen bir sinyal
    1 yıl sonra (s+4 çeyrek) FCF > 0 olma olasılığını artırıyor mu?
    Lift = P(dönüş | sinyal var) ÷ P(dönüş | sinyal yok). Gözlem anları: 2024/12, 2025/3, 2025/6, 2025/9.
    Aynı test 2 çeyrek ufukla da yapılır (s = 2024/12 … 2026/3; hedef s+2).
    Kalıcılık: dönüş sonrası mevcut son pencereye kadar FCF > 0 kaldı mı.
Sonra seçilen sinyallerden skor kurulur, 2026/9 itibarıyla FCF ≤ 0 şirketlere uygulanır.
Çıktı: results/temel/fcf/FCF_Donus_Genis.xlsx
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

d = pd.read_csv(H("temel/ham/fcf/genis_ceyreklik.csv"))
# finansal şirketler (aracı kurum, finansal kiralama, faktoring, varlık yönetimi, özel şablon) FCF anlamsız: ele
FINANS = {"A1CAP", "GEDIK", "GLBMD", "INFO", "ISMEN", "OSMEN", "OYYAT", "SKYMD", "TERA", "ISFIN", "QNBFK",
          "QNBFL", "SEKFK", "VAKFN", "CRDFA", "DSTKF", "GARFA", "LIDFA", "ULUFA", "VAKFA", "KTLEV", "BRKVY",
          "GLCVY", "SMRVA", "DOCO"}
d = d[(d.p >= 202303) & ~d.kod.isin(FINANS)].copy()
neg = lambda s: s.fillna(0).clip(upper=0)
d["capex"] = -(neg(d.mdv) + neg(d.yagm))           # pozitif sayı
d["kiraq"] = -neg(d.kira)
d["fq"] = d.cfo - d.capex - d.kiraq
d["opex"] = -(d[["gyg", "paz", "arge"]].fillna(0).sum(axis=1))

DON = sorted(d.p.unique())                           # 202303 … 202609 (14 çeyrek)
idx = {p: i for i, p in enumerate(DON)}
d["i"] = d.p.map(idx)

AKIM = ["sat", "smm", "brut", "gyg", "paz", "arge", "opex", "favok", "amort", "fing", "nk",
        "cfo", "isd", "faiz", "vergi", "capex", "kiraq", "fq"]
BIL = ["alacak", "stok", "tborc", "nakit", "finborc", "ozk"]

# ---- 12 aylık (TTM) panel ----
pan = []
for kod, g in d.groupby("kod"):
    g = g.set_index("i").reindex(range(len(DON)))
    for i in range(3, len(DON)):
        w = g.loc[i - 3:i]
        if w.cfo.isna().any() or w.sat.isna().all():
            continue
        r = {"kod": kod, "i": i, "p": DON[i]}
        for c in AKIM:
            r[c] = w[c].sum(min_count=1) if c != "cfo" else w[c].sum()
        for c in BIL:
            r[c] = g.at[i, c]
        r["q_son"] = g.at[i, "fq"]                    # son çeyrek FCF
        r["q_onceki"] = g.at[i - 1, "fq"]
        r["capex_q_son"] = g.at[i, "capex"]
        pan.append(r)
P = pd.DataFrame(pan).set_index(["kod", "i"]).sort_index()

sd = lambda a, b: a / b.where(b.abs() > 1e-9)
P["favok_m"] = sd(P.favok, P.sat)
P["brut_m"] = sd(P.brut, P.sat)
P["gyg_s"] = sd(-P.gyg.fillna(0), P.sat)
P["paz_s"] = sd(-P.paz.fillna(0), P.sat)
P["arge_s"] = sd(-P.arge.fillna(0), P.sat)
P["opex_s"] = sd(P.opex, P.sat)
P["alacak_g"] = sd(P.alacak * 365, P.sat)
P["stok_g"] = sd(P.stok * 365, -P.smm)
P["borc_g"] = sd(P.tborc * 365, -P.smm)
P["ccc"] = P.alacak_g.fillna(0) + P.stok_g.fillna(0) - P.borc_g.fillna(0)
P["capex_amort"] = sd(P.capex, P.amort.where(P.amort > 0))
P["capex_s"] = sd(P.capex, P.sat)
P["cfo_favok"] = sd(P.cfo, P.favok.where(P.favok > 0))
P["faiz_s"] = sd(-P.faiz.fillna(0), P.sat)
P["vergi_s"] = sd(-P.vergi.fillna(0), P.sat)
P["isd_s"] = sd(P.isd, P.sat)
P["fcf_s"] = sd(P.fq, P.sat)
P["netborc"] = P.finborc.fillna(0) - P.nakit.fillna(0)
P["nb_favok"] = sd(P.netborc, P.favok.where(P.favok > 0))
P["capex_q_ort"] = P.capex / 4


def lag(col, k):
    return P.groupby(level=0)[col].shift(k)


# ---- sinyaller (s anında bilinen; 4 çeyrek önceye göre değişim) ----
S = pd.DataFrame(index=P.index)
gt = lambda a, b: (a > b).where(a.notna() & b.notna())
lt = lambda a, b: (a < b).where(a.notna() & b.notna())
S["FAVÖK marjı arttı"] = gt(P.favok_m, lag("favok_m", 4))
S["Brüt marj arttı"] = gt(P.brut_m, lag("brut_m", 4))
S["Genel yönetim/satış düştü"] = lt(P.gyg_s, lag("gyg_s", 4))
S["Pazarlama/satış düştü"] = lt(P.paz_s, lag("paz_s", 4))
S["Ar-Ge/satış düştü"] = lt(P.arge_s, lag("arge_s", 4)).where(P.arge_s > 0)
S["Faaliyet gideri/satış düştü"] = lt(P.opex_s, lag("opex_s", 4))
S["Satış büyüdü (reel)"] = gt(P.sat, lag("sat", 4))
S["FAVÖK büyüdü (reel)"] = gt(P.favok, lag("favok", 4))
S["FAVÖK pozitif"] = (P.favok > 0).where(P.favok.notna())
S["Net kâr pozitif"] = (P.nk > 0).where(P.nk.notna())
S["Yatırım/amortisman düştü"] = lt(P.capex_amort, lag("capex_amort", 4))
S["Yatırım/satış düştü"] = lt(P.capex_s, lag("capex_s", 4))
S["Son çeyrek yatırımı < 12 ay ortalaması"] = lt(P.capex_q_son, P.capex_q_ort)
S["CFO/FAVÖK arttı"] = gt(P.cfo_favok, lag("cfo_favok", 4))
S["CFO pozitif (12 ay)"] = (P.cfo > 0)
S["CFO arttı (reel)"] = gt(P.cfo, lag("cfo", 4))
S["Alacak gün sayısı düştü"] = lt(P.alacak_g, lag("alacak_g", 4))
S["Stok gün sayısı düştü"] = lt(P.stok_g, lag("stok_g", 4)).where(P.stok > 0)
S["Ticari borç gün sayısı arttı"] = gt(P.borc_g, lag("borc_g", 4))
S["Nakit dönüşüm döngüsü kısaldı"] = lt(P.ccc, lag("ccc", 4))
S["Ödenen faiz/satış düştü"] = lt(P.faiz_s, lag("faiz_s", 4))
S["Ödenen vergi/satış düştü"] = lt(P.vergi_s, lag("vergi_s", 4))
S["Net borç/FAVÖK düştü"] = lt(P.nb_favok, lag("nb_favok", 4))
S["Net borç azaldı (reel)"] = lt(P.netborc, lag("netborc", 4))
S["FCF/satış iyileşti"] = gt(P.fcf_s, lag("fcf_s", 4))
S["12 ay FCF iyileşti"] = gt(P.fq, lag("fq", 4))
S["Son çeyrek FCF > 0"] = (P.q_son > 0).where(P.q_son.notna())
S["Son 2 çeyrek FCF > 0"] = ((P.q_son > 0) & (P.q_onceki > 0)).where(P.q_son.notna() & P.q_onceki.notna())
proj = P.fq - lag("q_son", 3) + P.q_son  # 12 ay − (düşecek en eski çeyrek) + son çeyrek tekrarı
S["Pencere projeksiyonu > 0"] = (proj > 0).where(proj.notna())
SIN = list(S.columns)

F = P.fq
F4 = F.groupby(level=0).shift(-4)
F2 = F.groupby(level=0).shift(-2)


def kalici(kod, i):
    seri = F.loc[kod]
    sonra = seri[seri.index >= i]
    return bool((sonra > 0).all())


def lift_tablo(hedef, ufuk_ad, gozlem):
    m = (F <= 0) & hedef.notna() & P.index.get_level_values(1).isin(gozlem)
    m = m & P.index.isin(S.index)
    taban = hedef[m].astype(bool)
    rows = []
    for s in SIN:
        x = S.reindex(P.index).loc[m, s]
        ok = x.notna()
        y = taban[ok]
        x = x[ok].astype(bool)
        n1, n0 = int(x.sum()), int((~x).sum())
        if n1 < 15 or n0 < 15:
            continue
        p1, p0 = y[x].mean(), y[~x].mean()
        # basit z-testi
        pp = y.mean()
        se = np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n0)) if 0 < pp < 1 else np.nan
        rows.append({"Ufuk": ufuk_ad, "Sinyal": s, "Sinyal var (n)": n1, "Dönüş oranı | var": p1,
                     "Sinyal yok (n)": n0, "Dönüş oranı | yok": p0, "Lift": p1 / p0 if p0 > 0 else np.nan,
                     "z": (p1 - p0) / se if se else np.nan})
    t = pd.DataFrame(rows).sort_values("Lift", ascending=False)
    return t, taban.mean(), int(m.sum())


G4 = [idx[p] for p in (202412, 202503, 202506, 202509)]
G2 = [idx[p] for p in (202412, 202503, 202506, 202509, 202512, 202603)]
L4, b4, n4 = lift_tablo((F4 > 0).where(F4.notna()), "1 yıl (s+4)", G4)
L2, b2, n2 = lift_tablo((F2 > 0).where(F2.notna()), "2 çeyrek (s+2)", G2)
# koşullu: son çeyreği zaten pozitif olanlar arasında temel sinyaller ek bilgi veriyor mu
_S0 = S
S = S[S["Son çeyrek FCF > 0"] == True]
LK, bk, nk_ = lift_tablo((F4 > 0).where(F4.notna()), "1 yıl | son çeyrek > 0", G4)
S = _S0

# ---- ayrıştırma: dönüş olayları (F(t−4) ≤ 0, F(t) > 0) ----
ev = []
for (kod, i), f in F.items():
    if i < 7 or pd.isna(f):
        continue
    if (kod, i - 4) not in F.index:
        continue
    f0 = F.loc[(kod, i - 4)]
    if pd.isna(f0) or not (f0 <= 0 < f):
        continue
    a, b = P.loc[(kod, i)], P.loc[(kod, i - 4)]
    dlt = {k: (a[k] if pd.notna(a[k]) else 0) - (b[k] if pd.notna(b[k]) else 0)
           for k in ["favok", "isd", "faiz", "vergi", "capex", "kiraq", "cfo", "fq"]}
    diger = dlt["cfo"] - dlt["favok"] - dlt["isd"] - dlt["faiz"] - dlt["vergi"]
    katki = {"FAVÖK": dlt["favok"], "İşletme sermayesi": dlt["isd"], "Ödenen faiz": dlt["faiz"],
             "Ödenen vergi": dlt["vergi"], "Yatırım (azalış +)": -dlt["capex"],
             "Kira (azalış +)": -dlt["kiraq"], "Diğer (CFO içi)": diger}
    ana = max(katki, key=lambda k: katki[k])
    ev.append({"Kod": kod, "Dönem": DON[i], "FCF 1 yıl önce": f0, "FCF": f, "Artış": f - f0,
               **katki, "Ana kaynak": ana, "Kalıcı (sonraki tüm pencereler > 0)": kalici(kod, i),
               "Sonraki pencere sayısı": int((F.loc[kod].index > i).sum())})
E = pd.DataFrame(ev)
E_ozet = (E.groupby("Ana kaynak").agg(Olay=("Kod", "size"),
                                      Kalıcı=("Kalıcı (sonraki tüm pencereler > 0)", "mean"))
          .sort_values("Olay", ascending=False))
E_test = E[E["Sonraki pencere sayısı"] >= 2]
E_ozet["Kalıcılık (≥2 sonraki pencere olanlar)"] = E_test.groupby("Ana kaynak")[
    "Kalıcı (sonraki tüm pencereler > 0)"].mean()

# ---- skor: 1 yıl ufukta lift ≥ 1,25 ve z ≥ 2 olan sinyaller, birbirini tekrar edenler elenir ----
sec = L4[(L4.Lift >= 1.25) & (L4.z >= 2)].Sinyal.tolist()
tekrar = {"Son 2 çeyrek FCF > 0": "Son çeyrek FCF > 0", "FCF/satış iyileşti": "12 ay FCF iyileşti"}
for a, b in tekrar.items():
    if a in sec and b in sec:
        sec.remove(b)
skor = S[sec].fillna(False).astype(int).sum(axis=1)


def skor_gecerlilik(hedef, gozlem, ad):
    m = (F <= 0) & hedef.notna() & P.index.get_level_values(1).isin(gozlem)
    t = pd.DataFrame({"skor": skor[m], "y": hedef[m].astype(bool)})
    o = t.groupby("skor").y.agg(["size", "mean"]).rename(columns={"size": "n", "mean": "Dönüş oranı"})
    o.insert(0, "Ufuk", ad)
    return o.reset_index().rename(columns={"skor": "Skor"})


SK = pd.concat([skor_gecerlilik((F4 > 0).where(F4.notna()), G4, "1 yıl"),
                skor_gecerlilik((F2 > 0).where(F2.notna()), G2, "2 çeyrek")])
# zaman ayrımı: ilk iki gözlem anında seçilen sinyaller sonraki ikisinde de çalışıyor mu
ilk, son = G4[:2], G4[2:]
Lilk, _, _ = lift_tablo((F4 > 0).where(F4.notna()), "ilk", ilk)
Lson, _, _ = lift_tablo((F4 > 0).where(F4.notna()), "son", son)
ZA = Lilk[["Sinyal", "Lift"]].merge(Lson[["Sinyal", "Lift"]], on="Sinyal", suffixes=(" 2024/12–2025/3", " 2025/6–2025/9"))

# ---- 2026/9 adayları ----
son_i = idx[202609]
A = P.xs(son_i, level=1)
Sa = S.xs(son_i, level=1)
aday = A[A.fq <= 0].copy()
out = pd.DataFrame(index=aday.index)
out["Skor"] = skor.xs(son_i, level=1).reindex(aday.index)
out["Skor üst sınır"] = len(sec)
for s in sec:
    out[s] = Sa.loc[aday.index, s].map({True: "Evet", False: "Hayır", 1.0: "Evet", 0.0: "Hayır"}).fillna("—")
out["FCF 12 ay 2026/9"] = aday.fq
out["FCF 12 ay 2025/9"] = F.xs(idx[202509], level=1).reindex(aday.index)
out["Son çeyrek FCF"] = aday.q_son
out["Önceki çeyrek FCF"] = aday.q_onceki
out["Pencere projeksiyonu"] = proj.xs(son_i, level=1).reindex(aday.index)
out["Satış 12 ay"] = aday.sat
out["FAVÖK marjı"] = aday.favok_m
out["Yatırım/amortisman"] = aday.capex_amort
out["CFO/FAVÖK"] = aday.cfo_favok
out["Net borç/FAVÖK"] = aday.nb_favok
out = out.sort_values(["Skor", "Pencere projeksiyonu"], ascending=[False, False]).reset_index().rename(columns={"kod": "Kod"})

# mevcut taramalarla eşleştir (varsa)
try:
    fun = pd.read_excel(H("temel/ham/fcf/FCF_MASTER.xlsx"), "FUNNEL")
    fun = fun[fun["Dönem"] == "2026/09"].drop_duplicates("Kod").set_index("Kod")
    out["Funnel 2026/9"] = out.Kod.map(fun["Funnel MIN"])
except Exception:
    pass
try:
    atl = pd.read_excel(H("temel/ham/fcf/bist_atl_ath_20261127.xlsx"), "ATL_ATH_27Kasim").set_index("Hisse")
    out["ATL'ye uzaklık"] = out.Kod.map(atl["ATL'ye Uzaklık"])
except Exception:
    pass

# ---- Excel ----
wb = Workbook()
ADI = {"Lift": '0.00', "z": '0.0'}


def yaz(ws, df, ad, yuzde=(), oran=(), para=()):
    for j, kol in enumerate(df.columns, 1):
        c = ws.cell(row=1, column=j, value=kol)
        c.font = Font(name="Arial", bold=True, color="FFFFFF", size=9)
        c.fill = PatternFill("solid", fgColor="1F3864")
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        ws.column_dimensions[get_column_letter(j)].width = 34 if kol in ("Sinyal", "Ana kaynak") else 13
    ws.row_dimensions[1].height = 45
    for i, r in enumerate(df.itertuples(index=False), 2):
        for j, v in enumerate(r, 1):
            if isinstance(v, (float, np.floating)) and np.isnan(v):
                v = None
            if isinstance(v, (np.bool_,)):
                v = "Evet" if v else "Hayır"
            if isinstance(v, (np.integer,)):
                v = int(v)
            if isinstance(v, (np.floating,)):
                v = float(v)
            c = ws.cell(row=i, column=j, value=v)
            c.font = Font(name="Arial", size=9, bold=(j == 1))
            kol = df.columns[j - 1]
            if kol in yuzde:
                c.number_format = "0.0%"
            elif kol in oran:
                c.number_format = "0.00"
            elif kol in para:
                c.number_format = "#,##0;(#,##0);0"
    t = Table(displayName=ad, ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    ws.freeze_panes = "B2"


ws = wb.active; ws.title = "Adaylar 2026-9"
yaz(ws, out, "Adaylar", yuzde={"FAVÖK marjı", "ATL'ye uzaklık"},
    oran={"Yatırım/amortisman", "CFO/FAVÖK", "Net borç/FAVÖK"},
    para={"FCF 12 ay 2026/9", "FCF 12 ay 2025/9", "Son çeyrek FCF", "Önceki çeyrek FCF", "Pencere projeksiyonu", "Satış 12 ay"})
L = pd.concat([L4, L2, LK])
yaz(wb.create_sheet("Öncü göstergeler"), L, "Oncu", yuzde={"Dönüş oranı | var", "Dönüş oranı | yok"}, oran={"Lift", "z"})
yaz(wb.create_sheet("Skor geçerliliği"), SK, "Skor", yuzde={"Dönüş oranı"})
yaz(wb.create_sheet("Zaman tutarlılığı"), ZA, "Zaman", oran={c for c in ZA.columns if "Lift" in c})
yaz(wb.create_sheet("Dönüş ayrıştırma"), E_ozet.reset_index(), "Ozet", yuzde={"Kalıcı", "Kalıcılık (≥2 sonraki pencere olanlar)"})
yaz(wb.create_sheet("Dönüş olayları"), E, "Olaylar",
    para={"FCF 1 yıl önce", "FCF", "Artış", "FAVÖK", "İşletme sermayesi", "Ödenen faiz", "Ödenen vergi",
          "Yatırım (azalış +)", "Kira (azalış +)", "Diğer (CFO içi)"})
rd = wb.create_sheet("README")
satirlar = __doc__.strip().split("\n") + [
    "",
    f"Kapsam: {P.index.get_level_values(0).nunique()} şirket, {len(P)} şirket×12-ay penceresi, {len(E)} dönüş olayı.",
    f"Koşullu test (son çeyrek FCF > 0 olanlar arasında): {nk_} gözlem, taban {bk:.1%}.",
    f"1 yıl ufuk: {n4} gözlem (FCF ≤ 0 iken), taban dönüş oranı {b4:.1%}. 2 çeyrek ufuk: {n2} gözlem, taban {b2:.1%}.",
    "Sinyallerin hepsi gözlem anında (s) yayımlanmış tablolardan hesaplanır; 'düştü/arttı' = s'deki 12 aylık oran, 4 çeyrek önceki 12 aylık orana göre.",
    "Gün sayıları: alacak = ticari alacak ÷ 12 ay satış × 365; stok ve ticari borç = bakiye ÷ 12 ay satış maliyeti × 365; döngü = alacak + stok − borç günü.",
    "Pencere projeksiyonu = 12 ay FCF − en eski çeyrek + son çeyrek (gelecek çeyrek son çeyrek kadar olursa 12 ay ne olur).",
    "Lift ≥ 1,25 ve z ≥ 2 olan sinyaller skora girer (aynı şeyi ölçen ikiliden biri atılır). Skora giren sinyaller: " + "; ".join(sec) + ".",
    "Gözlemler örtüşen pencerelerden geldiği için aynı şirket birden çok kez sayılır; z değerleri bu yüzden iyimserdir, yön ve büyüklük için okuyun.",
    "Bu bir istatistiksel eleme; aday listesi analiz edilecek şirketleri öne çıkarır, alım sinyali değildir.",
]
for i, s in enumerate(satirlar, 1):
    rd.cell(row=i, column=1, value=s).font = Font(name="Arial", size=10)
rd.column_dimensions["A"].width = 170
yol = H("results/temel/fcf/FCF_Donus_Genis.xlsx")
wb.save(yol)

pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 100)
print(yol)
print("şirket", P.index.get_level_values(0).nunique(), "pencere", len(P), "olay", len(E))
print("1y n", n4, "taban", round(b4, 3), "| 2ç n", n2, "taban", round(b2, 3))
print(L4.round(3).to_string(index=False))
print(L2.round(3).to_string(index=False))
print(LK.round(3).to_string(index=False), nk_, bk)
print(E_ozet.round(3))
print(SK.round(3).to_string(index=False))
print(ZA.round(2).to_string(index=False))
print("seçilen", sec)
print(out.head(30)[["Kod", "Skor", "FCF 12 ay 2026/9", "Son çeyrek FCF", "Pencere projeksiyonu"] + (["Funnel 2026/9"] if "Funnel 2026/9" in out else [])].to_string(index=False))
print(out.Skor.value_counts().sort_index(ascending=False).to_dict())
