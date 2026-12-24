"""Çağkan'ın FD/SNA sıralaması (2026/9, son 12 ay).

Çağkan'ın söylediği: firma değeri ÷ serbest nakit akışı (FD/SNA) 10'un altında olmalı ve bu sürdürülebilir olmalı;
büyüme yatırımı ve tek seferlik etkiler düzeltilmeli, kira ödemeleri (TFRS 16 faizi dahil) nakit çıkışı sayılmalı.
Kredi faizi nakit akışta nerede gösterildiyse orada bırakılır (temel/ham/fdsna/siniflama.csv, tur=faiz_isletme: notu olanlar).
Bakım yatırımının nasıl ölçüleceğini, FD'nin bileşenlerini söylemiyor; aşağıdakiler bizim vekilimizdir.

SNA  = CFO − bakım yatırımı − kira ödemesi − finansmana yazılmış işletme ödemesi
  finansmana yazılmış işletme ödemesi: kart komisyonu, mal alımı vade farkı gibi giderler nakit akışta finansman
      bölümünde ödeniyorsa (temel/ham/fdsna/siniflama.csv, tur=dus; 9 aylık × 4/3). Çağkan'ın söylediği bir madde değil,
      bizim sınıflama düzeltmemiz.
  bakım yatırımı = min(işletme yatırımı, amortisman); işletme yatırımı = maddi + maddi olmayan varlık alımı
      (yatırım amaçlı gayrimenkul alımı büyüme sayılır). Amortisman yoksa yatırımın tamamı.
  Yatırım ya da kira için 12 aylık değer boşsa veya 9 aylıktan küçükse 9 aylık × 4/3 kullanılır.
  Rapordan okunan düzeltmeler: temel/sna_duzeltme.csv, temel/ham/fdsna/kira_duzeltme.csv
FD   = piyasa değeri (24.12.2026) + net borç (kira yükümlülüğü dahil) + azınlık payları
Sürdürülebilir: son 12 ayın SNA'sı > 0 ve son üç yılın (30 Eylül'de biten 12 ay) en az 2/3'ünde > 0.

Kullanım: python temel/cagkan_fdsna.py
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
HAM = lambda f: H("temel", "ham", "fcf", f)
FDS = lambda f: H("temel", "ham", "fdsna", f)
CIKTI = H("results", "temel", "2026-12-24", "Cagkan_FD_SNA.xlsx")
FIYAT_GUNU = "2026-12-24"

# 9 aylık yatırım kuralının uygulanmadığı şirketler (rapordan bilinen neden)
YATIRIM9_HARIC = {"PLTUR": "kiralama filosu alımı zaten CFO içinde"}
BELGE_DUZELTME = {
    "ARASE": "dağıtım şebekesi yatırımı da düşüldü",
    "ENJSA": "dağıtım şebekesi yatırımı da düşüldü",
    "YEOTK": "tedarikçi finansmanı düzeltildi",
}


def sayi(v):
    return f"{v:,.0f}".replace(",", ".")


def nz(v):
    return 0.0 if pd.isna(v) else float(v)


def bakim(yatirim, amort):
    if pd.isna(yatirim):
        return max(amort, 0) if pd.notna(amort) else np.nan
    if pd.isna(amort) or amort <= 0:
        return yatirim
    return min(yatirim, amort)


def surdurulebilir(w):
    var = [x for x in w if pd.notna(x)]
    if len(var) < 2:
        return "Veri yok"
    return "Evet" if w[0] > 0 and sum(x > 0 for x in var) / len(var) >= 2 / 3 else "Hayır"


def hesapla():
    m = pd.read_csv(HAM("master_fcf_20261222.csv")).set_index("kod")
    disi = set(pd.read_csv(HAM("kapsam_disi.csv")).kod)
    m = m[(m["tip"] != "Holding") & ~m.index.isin(disi) & ~m.index.isin(["KRDMA", "KRDMB"]) & m["cfo"].notna()]

    nakit = pd.read_csv(FDS("nakit_3pencere.csv")).set_index("kod")
    bilanco = pd.read_csv(FDS("bilanco_net.csv")).set_index("kod")
    ayrim = pd.read_csv(FDS("capex_ayrim.csv")).drop_duplicates("kod").set_index("kod")
    anomali = pd.read_csv(FDS("anomali.csv"))
    dokuz = {(r.kalem, r.kod, r.yil): abs(r.donem_mn) * 4 / 3 for r in anomali.itertuples()}
    sermaye = pd.read_csv(FDS("isletme_sermayesi.csv")).set_index("kod")["ttm_mn"]
    kduz = pd.read_csv(FDS("kira_duzeltme.csv")).set_index("kod")
    sinif = pd.read_csv(FDS("siniflama.csv")).set_index("kod")

    amort = (pd.read_csv(HAM("sirket_amortisman.csv")).set_index("kod")["am26"] / 1000).to_dict()  # bin TL -> mn TL
    amort.update(pd.read_csv(HAM("amortisman_ek.csv")).set_index("kod")["amort_mn"].to_dict())
    duz = pd.read_csv(H("temel", "sna_duzeltme.csv")).set_index("kod")["sna_duzeltilmis_tl"] / 1e6
    pdg = pd.read_csv(HAM("piyasa_degeri_20261224.csv")).set_index("kod")
    konk = pd.read_csv(HAM("konkordato.csv")).set_index("kod")["durum"]

    satirlar = []
    for k, r in m.iterrows():
        e = nakit.loc[k]
        notlar = []
        a = amort.get(k, np.nan)
        if pd.isna(a):
            a = e["a0"]

        # --- son 12 ay ---
        yatirim = ayrim["mdv_mn"].get(k, np.nan)
        if pd.isna(yatirim):
            yatirim = r["capex"]
        y9 = dokuz.get(("capex", k, 2026))
        yillik9 = False
        if y9 and k not in YATIRIM9_HARIC and (pd.isna(yatirim) or y9 > yatirim):
            eski = bakim(yatirim, a)
            yatirim = y9
            yillik9 = nz(bakim(yatirim, a)) - nz(eski) > 0.5
        bk = bakim(yatirim, a)

        kira = max(-(nz(e["kf0"]) + nz(e["ko0"])), nz(r["kira"]), 0)
        k9 = dokuz.get(("kira", k, 2026))
        kira9 = False
        if k9 and k9 > kira + 0.5 and k not in kduz.index:
            kira, kira9 = k9, True
        if k in kduz.index:
            d = kduz.loc[k]
            kira = kira + d["tutar_mn"] if d["tur"] == "ek" else d["tutar_mn"]

        sna = r["cfo"] - nz(bk) - kira
        if k in duz.index:
            sna = duz[k]
        tasinan, sna_oncesi = 0.0, sna
        if k in sinif.index and sinif.at[k, "tur"] == "dus":
            tasinan = sinif.at[k, "ttm_mn"]
            sna -= tasinan

        # --- önceki iki yıl (aynı ay, 12 ay) ---
        w = [sna]
        for i, yil in ((1, 2025), (2, 2024)):
            c = e[f"c{i}"]
            if pd.isna(c):
                w.append(np.nan)
                continue
            cx = -e[f"x{i}"] if pd.notna(e[f"x{i}"]) else np.nan
            y9 = dokuz.get(("capex", k, yil))
            if y9 and (pd.isna(cx) or y9 > cx):
                cx = y9
            ki = max(-nz(e[f"k{i}"]), 0)
            ki = max(ki, dokuz.get(("kira", k, yil), 0))
            w.append(c - nz(bakim(cx, e[f"a{i}"])) - ki)

        p = pdg["pd_mn"].get(k, np.nan)
        nb, az = nz(bilanco["nb"].get(k)), nz(bilanco["az"].get(k))
        fd = p + nb + az
        oran = fd / sna if sna > 0 else np.nan
        alti = "Evet" if sna > 0 and oran < 10 else "Hayır"
        if k in kduz.index and isinstance(kduz.at[k, "fd_sna_10_alti"], str):
            alti = kduz.at[k, "fd_sna_10_alti"]

        # --- notlar ---
        if e["ay"] != 9:
            notlar.append(f"son finansal rapor 2026/{e['ay']:.0f}; rakamlar o döneme göre")
        if k in konk.index:
            notlar.append(f"KONKORDATO ({konk[k]})")
        if tasinan:
            onceki = f"düşülmeden FD/SNA {fd / sna_oncesi:.1f}".replace(".", ",") if sna_oncesi > 0 else "düşülmeden de SNA eksi"
            notlar.append(f"{sinif.at[k, 'aciklama']}: {sayi(tasinan)} mn SNA'dan düşüldü ({onceki})")
        elif k in sinif.index and sinif.at[k, "tur"] == "faiz_isletme":
            x = sinif.at[k, "ttm_mn"]
            notlar.append(f"ödenen faiz işletme nakdinde ({sayi(x)} mn); eklenirse " +
                          (f"FD/SNA ≈ {fd / (sna + x):.1f}".replace(".", ",") if sna + x > 0 else "SNA yine eksi"))
        elif k in sinif.index:
            kalan = sna - sinif.at[k, "ttm_mn"]
            notlar.append(sinif.at[k, "aciklama"] + "; düşülürse " +
                          (f"FD/SNA ≈ {fd / kalan:.1f}".replace(".", ",") if kalan > 0 else "SNA eksiye döner"))
        if sna > 0 and fd <= 0:
            notlar.append("net nakdi piyasa değerinden büyük")
        if sna > 0 and sna > p:
            notlar.append("SNA piyasa değerinden büyük")
        wc = sermaye.get(k, np.nan)
        if sna > 0 and pd.notna(wc) and wc > 0.5 * sna:
            notlar.append(f"işletme sermayesi çözülmesi büyük ({wc:,.0f} mn)".replace(",", "."))
        if k in duz.index:
            notlar.append("belgeyle düzeltildi: " + BELGE_DUZELTME.get(k, ""))
        if k in kduz.index:
            notlar.append(kduz.at[k, "gerekce"])
        if kira9:
            notlar.append("kira 9 aylıktan yıllıklandırıldı")
        if yillik9:
            notlar.append("yatırım 9 aylıktan yıllıklandırıldı")
        khv = nz(bilanco["khv"].get(k))
        if kira <= 0 and sna > 0 and khv > 0.2 * sna:
            notlar.append("kira ödemesi ayrı satır değil, düşülemedi")
        yagm = nz(ayrim["yagm_mn"].get(k))
        if yagm > 0.1 * abs(sna) and yagm > 5:
            notlar.append(f"yatırım amaçlı gayrimenkul alımı ({yagm:,.0f} mn) büyüme sayıldı".replace(",", "."))
        if pd.isna(yatirim):
            notlar.append("yatırım verisi yok, bakım = amortisman" if pd.notna(bk) else "yatırım ve amortisman verisi yok")
        elif pd.isna(a) or a <= 0:
            if yatirim > 0:
                notlar.append("amortisman yok, yatırımın tamamı düşüldü")
        if k == "GSDHO":
            notlar.append("banka/faktoring segmentli, CFO karışık")
        if k == "KIMMR":
            notlar.append("CFO içinde 100 mn kâr payı ödemesi var")
        if k == "KRDMD":
            notlar.append("KRDMA ve KRDMB aynı şirket")
        if r["surdurulemez"]:
            notlar.append("GEM karnesi: FCF sürdürülebilir değil")
        if r["statu"] == "KOŞULLU":
            notlar.append("GEM tablosunda veri KOŞULLU")
        if str(pdg["fiyat_zamani_utc"].get(k, ""))[:10] != FIYAT_GUNU:
            notlar.append("fiyat güncel değil")

        satirlar.append({
            "Kod": k, "Şirket": r["unvan"], "FD/SNA": oran, "FD/SNA < 10": alti,
            "Sürdürülebilir": surdurulebilir(w), "FD (mn TL)": fd, "SNA (mn TL)": sna,
            "Piyasa değeri (mn TL)": p, "Net borç + azınlık (mn TL)": nb + az, "Not": "; ".join(notlar),
            "CFO": r["cfo"], "İşletme yatırımı": yatirim, "Amortisman": a, "Bakım yatırımı": bk,
            "Kira ödemesi": kira, "Finansmandan taşınan": tasinan, "SNA 1 yıl önce": w[1], "SNA 2 yıl önce": w[2],
            "İşletme sermayesi etkisi": wc,
        })

    df = pd.DataFrame(satirlar)
    poz = df[df["SNA (mn TL)"] > 0].sort_values(["FD/SNA", "Kod"])
    neg = df[~(df["SNA (mn TL)"] > 0)].sort_values("Kod")
    df = pd.concat([poz, neg], ignore_index=True)
    df.insert(0, "Sıra", df.index + 1)
    return df


ANA = ["Sıra", "Kod", "Şirket", "FD/SNA", "FD/SNA < 10", "Sürdürülebilir", "FD (mn TL)", "SNA (mn TL)",
       "Piyasa değeri (mn TL)", "Net borç + azınlık (mn TL)", "Not"]
HESAP = ["Kod", "CFO", "İşletme yatırımı", "Amortisman", "Bakım yatırımı", "Kira ödemesi", "Finansmandan taşınan",
         "SNA (mn TL)",
         "SNA 1 yıl önce", "SNA 2 yıl önce", "İşletme sermayesi etkisi"]
GENISLIK = {"Sıra": 6, "Kod": 9, "Şirket": 44, "FD/SNA": 9, "FD/SNA < 10": 11, "Sürdürülebilir": 13, "Not": 90}


def sayfa(ws, df, ad):
    for j, kol in enumerate(df.columns, 1):
        c = ws.cell(row=1, column=j, value=kol)
        c.font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
        c.fill = PatternFill("solid", fgColor="1F3864")
        c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(j)].width = GENISLIK.get(kol, 14)
    for i, r in enumerate(df.itertuples(index=False), 2):
        for j, (kol, v) in enumerate(zip(df.columns, r), 1):
            if isinstance(v, float) and np.isnan(v):
                v = None
            c = ws.cell(row=i, column=j, value=v)
            c.font = Font(name="Arial", size=10, bold=(kol == "Kod"))
            if kol == "FD/SNA":
                c.number_format = "0.0;-0.0"
            elif kol not in ("Sıra", "Kod", "Şirket", "FD/SNA < 10", "Sürdürülebilir", "Not"):
                c.number_format = "#,##0;-#,##0"
    t = Table(displayName=ad, ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    ws.freeze_panes = "C2" if df.columns[0] == "Sıra" else "B2"


def yaz(df):
    s = pd.read_csv(FDS("siniflama.csv"))
    TASINAN = list(s.loc[s["tur"] == "dus", "kod"])
    wb = Workbook()
    ws = wb.active
    ws.title = "FD_SNA"
    sayfa(ws, df[ANA], "FDSNA")
    sayfa(wb.create_sheet("Hesap"), df[HESAP], "Hesap")
    bilgi = wb.create_sheet("Açıklama")
    for satir in [
        ("Sıralama", "FD/SNA küçükten büyüğe. FD eksiyse (net nakit piyasa değerinden büyük) oran eksi çıkar ve en "
                     "üstte görünür. SNA'sı sıfır ya da eksi olanlar en altta, FD/SNA boş."),
        ("Çağkan'ın dediği", "FD/SNA 10'un altında ve sürdürülebilir olmalı; büyüme yatırımı ve tek seferlik etkiler "
                             "düzeltilmeli; kira ödemeleri (TFRS 16 faizi dahil) düşülmeli."),
        ("SNA (bizim vekil)", "CFO − bakım yatırımı − kira ödemesi − finansmana yazılmış işletme ödemesi. Bakım yatırımı = "
                              "maddi ve maddi olmayan varlık alımı ile amortismanın küçüğü; yatırım amaçlı gayrimenkul alımı "
                              "büyüme sayıldı."),
        ("Finansmana yazılmış", "Kart komisyonu, mal alımı vade farkı gibi giderler nakit akışta finansman bölümünde ödenmişse "
                                "SNA'dan düşüldü (9 aylık × 4/3). Çağkan bunu söylemedi, bizim düzeltmemiz. Yalnız "
                                "dipnotu kontrol edilen perakende ve tüketici şirketlerinde uygulandı: " +
                                ", ".join(sorted(TASINAN)) + ". Not sütununda düşülmeden önceki FD/SNA da yazıyor."),
        ("9 aylık kuralı", "Yatırım ya da kira için 12 aylık değer boş veya 9 aylıktan küçükse 9 aylık × 4/3."),
        ("Kira faizi", "Yalnız raporda ayrıca görülen ve sonucu etkileyebilecek şirketlerde eklendi; diğerlerinde SNA biraz "
                       "yüksek olabilir."),
        ("FD (bizim vekil)", "Piyasa değeri (24.12.2026) + net borç (kira yükümlülüğü dahil) + azınlık payları."),
        ("Kredi faizi", "Ödenen kredi faizi, şirket nakit akışta nerede gösterdiyse orada bırakıldı: finansmanda "
                        "gösterenlerde SNA faiz öncesi, işletmede gösterenlerde faiz sonrası. Farkın büyük olduğu FROTO, "
                        "TCELL, ERBOS ve SOHOE'de faiz eklenmiş FD/SNA Not'ta."),
        ("Sürdürülebilir", "Son 12 ayda SNA > 0 ve 30 Eylül'de biten son üç yıllık dönemin en az 2/3'ünde > 0. "
                           "Finansmana yazılmış düzeltmesi yalnız son 12 aya uygulandı; aynı tutar önceki yıllardan da "
                           "düşülse sonuç değişmiyor."),
        ("Kapsam", "Holding, banka, GYO, sigorta/emeklilik ve yatırım ortaklıkları hariç (FCF_MASTER sınıflamasına göre; "
                   "adında 'Holding' geçen GSDHO, LYDHO ve GRTHO orada 'Standart' olduğu için listede). Kardemir tek satır "
                   "(KRDMD)."),
        ("Veri", "CFO ve yatırım: GEM FCF_MASTER (22.12.2026), 2026/9 son 12 ay. Kira, önceki yıllar, net borç ve "
                 "işletme sermayesi: EVO/Fintables. Düzeltmeler: 2026/9 finansal raporları."),
        ("Tek seferlik", "İşletme sermayesi çözülmesi SNA'dan çıkarılmadı; SNA'nın yarısından büyükse Not'ta yazıyor. "
                         "Finansmandaki türev ödemeleri ve DAGI'nin banka komisyonu düşülmedi; düşülmüş hâli Not'ta."),
    ]:
        bilgi.append(satir)
    bilgi.column_dimensions["A"].width = 18
    bilgi.column_dimensions["B"].width = 130
    for row in bilgi.iter_rows():
        for c in row:
            c.font = Font(name="Arial", size=10, bold=c.column == 1)
            c.alignment = Alignment(wrap_text=True, vertical="top")
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    wb.save(CIKTI)


if __name__ == "__main__":
    df = hesapla()
    yaz(df)
    poz = df["SNA (mn TL)"] > 0
    print(CIKTI, "|", len(df), "şirket; SNA>0:", poz.sum(), "| FD/SNA<10:", (df["FD/SNA < 10"] == "Evet").sum(),
          "| bunlardan sürdürülebilir:", ((df["FD/SNA < 10"] == "Evet") & (df["Sürdürülebilir"] == "Evet")).sum())
