"""BIST serbest nakit akışı tablosu: GEM v6.2 FCF v2.2 (mekanik) ve Çağkan SNA.

Pencereler: 2024/9, 2025/9, 2026/9 TTM (her biri yıllık = son 4 çeyrek toplamı).
Girdi (EVO'dan çekilmiş ham veri, bin TL):
  temel/ham/fcf/nakit_akis_pencere.csv  (şirket × pencere nakit akış bileşenleri + çeyrek kayıt sayıları)
  temel/ham/fcf/sirket_amortisman.csv   (sektör, unvan-holding işareti, piyasa değeri, amortisman TTM)
  temel/ham/fcf/kapsam_disi.csv         (banka, sigorta/emeklilik, holding, GYO, MKYO, GSYO)
Çıktı: results/temel/fcf/BIST_FCF_2024-2026.xlsx

Kullanım: python temel/fcf_tablo.py
"""
import os

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAM = os.path.join(KOK, "temel", "ham", "fcf")
CIKTI = os.path.join(KOK, "results", "temel", "fcf")
PENCERE = [2024, 2025, 2026]
FIN_SEKTOR = {"Aracı Kurum", "Faktoring", "Finansal Kiralama", "Varlık Yönetimi", "Tasarruf Finansman"}
FONT = "Arial"


def sayi(x):
    return np.nan if x in ("", None) or (isinstance(x, float) and np.isnan(x)) else float(x)


def bilesen(ttm, n, pozitif=0.0, cfo_var=True):
    """GEM C7 + C6: (değer [pozitif TL çıkış], ham_ttm, durum).
    n = son 4 çeyrekteki try_ceyreklik kayıt sayısı."""
    ttm, pozitif = sayi(ttm), sayi(pozitif)
    pozitif = 0.0 if np.isnan(pozitif) else pozitif
    if n == 4:
        if np.isnan(ttm):
            return np.nan, np.nan, "NULL_OKUNAMADI"
        return -(ttm - pozitif), -ttm, "OK"          # pozitif çeyrekler dışlanır (C6)
    if n == 0:
        return (0.0, 0.0, "SATIR_YOK") if cfo_var else (np.nan, np.nan, "NULL_GECMIS_YOK")
    return np.nan, (-ttm if not np.isnan(ttm) else np.nan), "NULL_BELGE_YOK"   # 1-3/4


def hesapla(r, am):
    notlar = []
    cfo = sayi(r["cfo"])
    if np.isnan(cfo) or int(r["cfo_n"]) < 4:
        kod = "NULL_GECMIS_YOK" if int(r["cfo_n"]) < 4 else "NULL_OKUNAMADI"
        return dict(gem=np.nan, gem2=np.nan, hld=np.nan, statu=kod, cag=np.nan, cag_not="CFO TTM yok",
                    notlar=f"CFO son 4 çeyrekte {r['cfo_n']}/4 kayıt", cfo=cfo, capex=np.nan, yagm=np.nan,
                    kira=np.nan, kira_o=sayi(r["kira_o"]), tem=np.nan, cfi=sayi(r["cfi"]), am=am, bakim=np.nan,
                    capex_poz=np.nan)
    capex, capex_ham, s_capex = bilesen(r["capex"], int(r["capex_n"]), r["capex_pos"])
    yagm, yagm_ham, s_yagm = bilesen(r["yagm"], int(r["yagm_n"]))
    kira, kira_ham, s_kira = bilesen(r["kira_f"], int(r["kira_f_n"]), r["kira_pos"])
    tem = sayi(r["tem_i"])
    tem_n = int(r["tem_i_n"])
    capex_poz = sayi(r["capex_pos"]); capex_poz = 0.0 if np.isnan(capex_poz) else capex_poz
    kira_poz = sayi(r["kira_pos"]); kira_poz = 0.0 if np.isnan(kira_poz) else kira_poz

    statu = "KESİN"
    # CAPEX_STD
    if s_capex.startswith("NULL") or s_yagm.startswith("NULL"):
        gem = np.nan
        statu = s_capex if s_capex.startswith("NULL") else s_yagm
        notlar.append(f"capex kaydı {r['capex_n']}/4, YAGM {r['yagm_n']}/4 çeyrek (C7: belge gerekli)")
        capex_std = np.nan
    else:
        capex_std = capex + yagm
        if s_capex == "SATIR_YOK":
            notlar.append("MDV/MODV alım satırı yok → 0")
    # kira anapara
    kira_oncesi = False
    if s_kira.startswith("NULL"):
        kira_oncesi = True
        notlar.append(f"kira anapara satırı {r['kira_f_n']}/4 çeyrek → kira öncesi (KOŞULLU)")
        kira_kul = 0.0
    else:
        kira_kul = kira
    if not np.isnan(capex_std):
        gem = cfo - capex_std - kira_kul
        gem2 = cfo - (-sayi(r["capex"]) if not np.isnan(sayi(r["capex"])) else 0) - (0 if np.isnan(yagm) else yagm) - (
            -sayi(r["kira_f"]) if not np.isnan(sayi(r["kira_f"])) else 0)
        fark = abs(capex_poz) + abs(kira_poz)
        if fark > 0:
            notlar.append(f"pozitif (ters işaretli) çeyrek dışlandı: capex {capex_poz/1e3:,.1f} mn, kira {kira_poz/1e3:,.1f} mn (C6)")
            if abs(gem) > 0 and (fark > 0.10 * abs(gem) or np.sign(gem) != np.sign(gem2)):
                statu = "KOŞULLU"
        if kira_oncesi:
            statu = "KOŞULLU"
    else:
        gem2 = np.nan
    # HLD
    if np.isnan(gem):
        hld = np.nan
    elif tem_n == 0 or np.isnan(tem):
        hld = gem if tem_n == 0 else np.nan
        if tem_n > 0 and np.isnan(tem):
            notlar.append("yatırım bölümünde temettü kaydı var ama TTM yok → HLD yetersiz")
    else:
        hld = gem + tem
        notlar.append(f"yatırım bölümünde alınan temettü {tem/1e3:,.1f} mn → HLD'ye eklendi")
    kira_o = sayi(r["kira_o"])
    if not np.isnan(kira_o) and kira_o != 0:
        notlar.append(f"'Kira Ödemeleri' işletme bölümünde ({kira_o/1e3:,.1f} mn) → CFO'da zaten düşülü")

    # Çağkan SNA = CFO − bakım yatırımı − kira anapara; bakım = min(capex, amortisman)
    cag_not = []
    capex_c = capex_std
    if np.isnan(capex_c):
        bakim = am if (not np.isnan(am) and am > 0) else np.nan
        cag_not.append("capex TTM eksik → bakım yatırımı = amortisman")
    else:
        bakim = min(capex_c, am) if (not np.isnan(am) and am > 0) else capex_c
        if np.isnan(am) or am <= 0:
            cag_not.append("amortisman yok → capex'in tamamı bakım sayıldı")
    if kira_oncesi:
        cag_not.append("kira anapara eksik → kira öncesi")
    cag = cfo - bakim - kira_kul if not np.isnan(bakim) else np.nan
    if np.isnan(bakim):
        cag_not.append("capex ve amortisman yok → hesaplanamadı")
    return dict(mdv=capex, gem=gem, gem2=gem2, hld=hld, statu=statu, cag=cag, cag_not="; ".join(cag_not),
                notlar="; ".join(notlar), cfo=cfo, capex=capex_std, yagm=yagm, kira=(np.nan if kira_oncesi else kira_kul),
                kira_o=kira_o, tem=tem, cfi=sayi(r["cfi"]), am=am, bakim=bakim, capex_poz=capex_poz)


def main():
    akis = pd.read_csv(os.path.join(HAM, "nakit_akis_pencere.csv"), dtype=str).fillna("")
    meta = pd.read_csv(os.path.join(HAM, "sirket_amortisman.csv"), dtype=str).fillna("")
    disi = pd.read_csv(os.path.join(HAM, "kapsam_disi.csv"), dtype=str).fillna("")
    meta = meta.set_index("kod")
    karne = pd.read_csv(os.path.join(HAM, "gem_karne_fcf.csv"), dtype=str).fillna("").set_index("kod")
    duz = pd.read_csv(os.path.join(KOK, "temel", "sna_duzeltme.csv"), dtype=str).fillna("").set_index("kod")

    hold = sorted(meta.index[meta["hold"] == "1"])
    detay, ozet, elenen = [], [], []
    for _, r in disi.iterrows():
        elenen.append({"Kod": r["kod"], "Sektör": r["sektor"], "Eleme nedeni": r["neden"]})
    for k in hold:
        elenen.append({"Kod": k, "Sektör": meta.at[k, "sektor"], "Eleme nedeni": "Unvanında 'Holding' geçiyor"})
    akis_kod = set(akis["kod"])
    for k in meta.index:
        if k not in akis_kod and k not in hold:
            elenen.append({"Kod": k, "Sektör": meta.at[k, "sektor"], "Eleme nedeni": "EVO'da 2024–2026 nakit akış verisi yok"})

    for kod, g in akis.groupby("kod"):
        if kod in hold:
            continue
        m = meta.loc[kod] if kod in meta.index else None
        sektor = m["sektor"] if m is not None else ""
        pd_mn = sayi(m["pd_mn"]) if m is not None else np.nan
        sat = {"Kod": kod, "Sektör": sektor, "Piyasa değeri (mn TL)": pd_mn}
        g = g.set_index("w")
        for y in PENCERE:
            am = sayi(m[f"am{str(y)[2:]}"]) if m is not None else np.nan
            if str(y) not in g.index:
                h = dict(gem=np.nan, gem2=np.nan, hld=np.nan, statu="NULL_GECMIS_YOK", cag=np.nan,
                         cag_not="dönem yok", notlar="dönem verisi yok", cfo=np.nan, capex=np.nan, yagm=np.nan,
                         kira=np.nan, kira_o=np.nan, tem=np.nan, cfi=np.nan, am=am, bakim=np.nan, capex_poz=np.nan)
            else:
                h = hesapla(g.loc[str(y)], am)
            mn = lambda v: np.nan if v is None or (isinstance(v, float) and np.isnan(v)) else round(v / 1000, 1)
            sat[f"GEM FCF_STD {y}/9"] = mn(h["gem"])
            sat[f"GEM statü {y}/9"] = h["statu"]
            sat[f"Çağkan SNA {y}/9"] = mn(h["cag"])
            detay.append({
                "Kod": kod, "Sektör": sektor, "Pencere": f"{y}/9 TTM",
                "CFO": mn(h["cfo"]), "MDV+MODV alımı (çıkış)": mn(h.get("mdv", np.nan)),
                "YAGM alımı (çıkış)": mn(h["yagm"]), "CAPEX_STD": mn(h["capex"]),
                "Dışlanan pozitif capex çeyreği": mn(h["capex_poz"]),
                "Kira anapara (finansman böl.)": mn(h["kira"]),
                "Kira Ödemeleri (işletme böl., CFO içinde)": mn(h["kira_o"]),
                "Alınan temettü (yatırım böl.)": mn(h["tem"]),
                "CFI (yatırım faaliyetleri)": mn(h["cfi"]),
                "Finansman öncesi nakit (CFO+CFI, FCF değil)": mn(h["cfo"] + h["cfi"]) if not (np.isnan(h["cfo"]) or np.isnan(h["cfi"])) else np.nan,
                "GEM FCF_STD": mn(h["gem"]), "GEM ikinci değer (ham TTM)": mn(h["gem2"]),
                "GEM FCF_HLD": mn(h["hld"]), "GEM statü": h["statu"], "GEM notları": h["notlar"],
                "Amortisman": mn(h["am"]), "Bakım yatırımı = min(CAPEX_STD, amortisman)": mn(h["bakim"]),
                "Çağkan SNA": mn(h["cag"]), "Çağkan notları": h["cag_not"],
            })
        gem_vals = [sat[f"GEM FCF_STD {y}/9"] for y in PENCERE]
        cag_vals = [sat[f"Çağkan SNA {y}/9"] for y in PENCERE]
        sat["GEM pozitif pencere"] = f"{sum(1 for v in gem_vals if v == v and v > 0)}/{sum(1 for v in gem_vals if v == v)}"
        sat["Çağkan pozitif pencere"] = f"{sum(1 for v in cag_vals if v == v and v > 0)}/{sum(1 for v in cag_vals if v == v)}"
        f26 = sat["GEM FCF_STD 2026/9"]
        sat["P/FCF (GEM, 2026/9)"] = round(pd_mn / f26, 2) if (f26 == f26 and f26 > 0 and pd_mn == pd_mn) else np.nan
        c26 = sat["Çağkan SNA 2026/9"]
        sat["PD/SNA (Çağkan, 2026/9)"] = round(pd_mn / c26, 2) if (c26 == c26 and c26 > 0 and pd_mn == pd_mn) else np.nan
        if kod in karne.index:
            sat["GEM karne FCF 2026/9 (Dropbox)"] = sayi(karne.at[kod, "karne_fcf_mn"])
            sat["Karne statü / notu"] = (karne.at[kod, "karne_statu"] + (" — " + karne.at[kod, "karne_notu"] if karne.at[kod, "karne_notu"] else ""))
        else:
            sat["GEM karne FCF 2026/9 (Dropbox)"] = np.nan
            sat["Karne statü / notu"] = ""
        if kod in duz.index:
            sat["Belgeli SNA düzeltmesi 2026/9 (tarama)"] = round(float(duz.at[kod, "sna_duzeltilmis_tl"]) / 1e6, 1)
            sat["Düzeltme gerekçesi"] = duz.at[kod, "gerekce"]
        else:
            sat["Belgeli SNA düzeltmesi 2026/9 (tarama)"] = np.nan
            sat["Düzeltme gerekçesi"] = ""
        sat["Not"] = "Finansal kuruluş (kullanıcı eleme listesinde yok): FCF anlamı sınırlı" if sektor in FIN_SEKTOR else ""
        ozet.append(sat)

    os.makedirs(CIKTI, exist_ok=True)
    yol = os.path.join(CIKTI, "BIST_FCF_2024-2026.xlsx")
    yaz_excel(yol, pd.DataFrame(ozet), pd.DataFrame(detay), pd.DataFrame(elenen))
    print(yol, "şirket:", len(ozet), "elenen:", len(elenen))
    return pd.DataFrame(ozet)


README = [
    ("BAŞLIK", "BIST serbest nakit akışı — GEM v6.2 (FCF v2.2) ve Çağkan formülü, 2024/9 · 2025/9 · 2026/9 TTM"),
    ("", "Kaynak: EVO / Fintables (veri_sorgula), 30.11.2026'da çekildi. Tutarlar milyon TL. EVO eski dönemleri son satın alma gücüne (TMS 29, son bilanço tarihi) göre yeniden düzenliyor (kontrol: TRMET 2025/9 CFO = şirketin 2026/9 raporundaki karşılaştırmalı rakam); bu yüzden pencereler arası tutarlar doğrudan karşılaştırılabilir."),
    ("", "Her pencere yıllıktır: TTM = o dönem sonuna kadar son 4 çeyrek (ör. 2026/9 = 2025/10–2026/9). EVO try_ttm alanı kullanıldı; çeyrek kayıt sayısı (try_ceyreklik) C7 kontrolü için sayıldı."),
    ("BAŞLIK", "Kapsam dışı (hesaplanmadı)"),
    ("", "Bankacılık, Sigorta, Emeklilik, Holding sektörü, Menkul Kıymet ve Girişim Sermayesi Yatırım Ortaklıkları, unvanında 'Gayrimenkul Yatırım Ortaklığı' geçenler (GYO). Ek olarak unvanında 'Holding' geçen şirketler de elendi (EVO sektörü başka olsa bile; ör. DEVA, PETKM, TAVHL — işletme şirketidir, isterseniz geri alınabilir). Liste 'Kapsam dışı' sayfasında."),
    ("", "Aracı kurum, faktoring, finansal kiralama, varlık yönetimi ve tasarruf finansman şirketleri eleme listenizde olmadığı için tabloda kaldı; 'Not' sütununda işaretli (FCF anlamı sınırlı)."),
    ("BAŞLIK", "GEM FCF_STD (mekanik tablo değeri)"),
    ("Formül", "FCF_STD = CFO_TTM − CAPEX_STD − kira anapara.  CAPEX_STD = |MDV+MODV alım nakit çıkışı|_TTM + |YAGM alım nakit çıkışı|_TTM."),
    ("CFO", "'İşletme Faaliyetlerinden Nakit Akışları' TTM. Faiz normalize edilmez. Son 4 çeyrekte 4 kayıt yoksa FCF = NULL (NULL_GECMIS_YOK)."),
    ("C7", "Capex ve YAGM: 4/4 çeyrek kaydı → try_ttm; 0/4 → satır yok, 0; 1–3/4 → FCF = NULL (NULL_BELGE_YOK, belge yolu gerekli — bu tabloda belge okunmadı). 'İkinci değer' sütunu EVO'nun ham TTM'iyle hesaplananı bilgi olarak gösterir."),
    ("C6", "Alım/kira satırında pozitif (ters işaretli) çeyrek varsa o tutar dışlanır. Dışlanan tutar |FCF|'in %10'unu aşıyorsa ya da işareti çeviriyorsa statü KOŞULLU ve 'ikinci değer' (ham TTM) yazılır."),
    ("Kira", "Kira anapara = finansman bölümündeki 'Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları' (ve finansman bölümüne düşen 'Kira Ödemeleri'). Bölüm, satır numarasının 'Yatırım…' ve 'Finansman…' başlıklarına göre konumundan belirlendi. İşletme bölümündeki 'Kira Ödemeleri' CFO'nun içinde olduğu için ikinci kez düşülmedi (bilgi sütununda). Kira satırı 0/4 → 0; 1–3/4 → kira NULL, FCF 'kira öncesi', statü KOŞULLU."),
    ("HLD", "FCF_HLD = FCF_STD + yatırım bölümünde sınıflanmış 'Alınan Temettüler' TTM. Kayıt yoksa HLD = STD. Kayıt var ama TTM yoksa HLD yetersiz (boş). İşletme bölümündeki temettü CFO'da olduğu için eklenmez."),
    ("Diag.", "Finansman öncesi nakit = CFO + CFI (FCF değildir). P/FCF = güncel piyasa değeri ÷ 2026/9 FCF_STD; FCF ≤ 0 ise boş."),
    ("Statü", "KESİN: temiz. KOŞULLU: kira öncesi ya da maddi işaret anomalisi. NULL kodları: NULL_GECMIS_YOK (dönem/CFO eksik), NULL_BELGE_YOK (capex/YAGM 1–3/4), NULL_OKUNAMADI."),
    ("Sınır", "Belgeye dayalı kontroller yapılmadı: C1 kasa mutabakatı, C8–C9 residual, C11 sunum değişikliği, C14 Evo–belge karşılaştırması, TFRYK12 imtiyaz capex'i (otomatik eklenmez), K6-Ç pencere içi/dışı analizi. Bu yüzden KESİN = 'mekanik olarak temiz', belge doğrulaması değil. Karnelerdeki elle düzeltilmiş FCF'ler (ör. ARASE imtiyaz capex'i) bu tabloya girmez."),
    ("BAŞLIK", "Çağkan SNA"),
    ("Formül", "SNA = CFO_TTM − bakım yatırımı − kira anapara.  Bakım yatırımı = min(CAPEX_STD, amortisman). Amortismanı aşan yatırım büyüme sayılır ve düşülmez (videoda: 'Büyüme yatırımı olmasaydı sadece bakım giderleri olsaydı ne kadar nakit üretirdi')."),
    ("", "Amortisman: gelir tablosu 'Amortisman' TTM. Amortisman yoksa/≤0 ise capex'in tamamı bakım sayılır. Capex TTM eksikse (C7 NULL) bakım = amortisman varsayılır (GEM'den farklı olarak hesaplanır, notta yazar). Kira anapara GEM ile aynı tanım."),
    ("Bilgi", "'GEM karne FCF 2026/9 (Dropbox)': /BIST/GEM Analizleri/satirlar karne satırlarındaki elle doğrulanmış FCF (belge düzeltmeli). 'Belgeli SNA düzeltmesi': taramada kullanılan temel/sna_duzeltme.csv (ARASE ve ENJSA imtiyaz capex'i, YEOTK gizli tedarikçi finansmanı). İkisi de mekanik tablo değerini değiştirmez, yanında bilgi olarak durur."),
    ("", "Videoda geçen 'tek seferlik etkileri düzeltin' ve 'TFRS 16 faizi' bu mekanik tabloda uygulanmadı (veride ayrı satır yok)."),
    ("BAŞLIK", "Sayfalar"),
    ("", "FCF Tablosu: şirket başına üç pencere, GEM ve Çağkan yan yana, pozitif pencere sayısı, P/FCF. Bileşenler: şirket × pencere, tüm bileşenler, notlar. Kapsam dışı: elenenler ve nedeni. Kod: temel/fcf_tablo.py; ham veri: temel/ham/fcf/."),
]


def tablo_sayfa(wb, ad, df, tablo_adi, genislik=None, sayi_bicimi=None):
    ws = wb.create_sheet(ad)
    kol = list(df.columns)
    for j, k in enumerate(kol, 1):
        c = ws.cell(row=1, column=j, value=k)
        c.font = Font(name=FONT, bold=True, color="FFFFFF", size=9)
        c.fill = PatternFill("solid", fgColor="1F3864")
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        ws.column_dimensions[get_column_letter(j)].width = (genislik or {}).get(k, 13)
    ws.row_dimensions[1].height = 45
    for i, rec in enumerate(df.itertuples(index=False), 2):
        for j, v in enumerate(rec, 1):
            if isinstance(v, float) and np.isnan(v):
                v = None
            c = ws.cell(row=i, column=j, value=v)
            c.font = Font(name=FONT, size=9, bold=(kol[j - 1] == "Kod"))
            if isinstance(v, (int, float)):
                c.number_format = (sayi_bicimi or {}).get(kol[j - 1], "#,##0.0;(#,##0.0);0")
            if isinstance(v, str) and len(v) > 40:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    tab = Table(displayName=tablo_adi, ref=f"A1:{get_column_letter(len(kol))}{len(df) + 1}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(tab)
    ws.freeze_panes = "C2"
    return ws


def yaz_excel(yol, ozet, detay, elenen):
    wb = Workbook()
    wb.remove(wb.active)
    gen = {"Sektör": 22, "Not": 40, "Karne statü / notu": 40, "Düzeltme gerekçesi": 50}
    for c in ozet.columns:
        if "statü" in c:
            gen[c] = 17
    bic = {"P/FCF (GEM, 2026/9)": '0.00"x"', "PD/SNA (Çağkan, 2026/9)": '0.00"x"', "Piyasa değeri (mn TL)": "#,##0"}
    tablo_sayfa(wb, "FCF Tablosu", ozet, "FCFTablosu", gen, bic)
    tablo_sayfa(wb, "Bileşenler", detay, "Bilesenler",
                {"Sektör": 22, "GEM notları": 60, "Çağkan notları": 40, "GEM statü": 17, "Pencere": 12})
    tablo_sayfa(wb, "Kapsam dışı", elenen, "KapsamDisi", {"Sektör": 28, "Eleme nedeni": 40})
    ws = wb.create_sheet("README")
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 150
    for i, (e, m) in enumerate(README, 1):
        if e == "BAŞLIK":
            c = ws.cell(row=i, column=1, value=m)
            c.font = Font(name=FONT, bold=True, size=11, color="1F3864")
            continue
        ws.cell(row=i, column=1, value=e).font = Font(name=FONT, bold=True, size=10)
        c = ws.cell(row=i, column=2, value=m)
        c.font = Font(name=FONT, size=10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(yol)


if __name__ == "__main__":
    main()
