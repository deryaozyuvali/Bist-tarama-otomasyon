"""
ATL katmanı: Mental Yatırım taramalarından geçen şirketlere altın (XAU) bazında
dip/zirve bilgisini ekler.

Bu katman yayıncının yönteminde YOKTUR; kullanıcının eklemesidir [K]. Yayıncı
fiyat grafiğine bakmaz ("varsayımlar doğruysa fiyat hareketi önemsizleşir").
Katman bu yüzden kararı DEĞİŞTİRMEZ; yalnızca yöntemden geçenler arasında
sıralama ve zamanlama için bilgi verir (bkz. METODOLOJI.md, bölüm 9).

    python temel_tarama/atl_katmani.py <atl_excel> [sonuc_klasoru]

Beklenen:
  <atl_excel>    İlk sayfada Hisse, Son Tarih, ATL Tarihi, ATL'ye Uzaklık,
                 ATH'ye Uzaklık, Veri Başlangıcı sütunları (uzaklıklar oran: 0,05 = %5).
                 Diğer sütunlar okunmaz.
  sonuc_klasoru  mental_tarama_sonuc.csv, izleme_listesi.csv, toparlanan.csv
                 (varsayılan: temel_tarama/sonuc)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIPTE = 0.15          # [K] ATL'ye ≤ %15
YAKIN = 0.50          # [K] ATL'ye ≤ %50
KISA_GECMIS_YIL = 2019  # [K] veri bu yıldan sonra başlıyorsa "tüm zamanların dibi" kısa bir dönemin dibidir

ATL_SUTUNLARI = {
    "Hisse": "k", "Son Tarih": "son_tarih", "ATL Tarihi": "atl_tarihi", "ATL'ye Uzaklık": "atl_uzaklik",
    "ATH'ye Uzaklık": "ath_uzaklik", "Veri Başlangıcı": "veri_baslangici",
}
OLUMLU = ("GEÇTİ", "SINIRDA", "TAKİP")


def atl_oku(yol: Path) -> pd.DataFrame:
    df = pd.read_excel(yol, sheet_name=0, usecols=list(ATL_SUTUNLARI)).rename(columns=ATL_SUTUNLARI)
    df["atl_tarihi"] = pd.to_datetime(df["atl_tarihi"])
    df["son_tarih"] = pd.to_datetime(df["son_tarih"])
    df["veri_baslangici"] = pd.to_datetime(df["veri_baslangici"])
    return df.set_index("k")


def katman(u: float) -> str:
    if pd.isna(u):
        return "VERİ YOK"
    return "DİPTE" if u <= DIPTE else ("YAKIN" if u <= YAKIN else "UZAK")


def tarama_oku(sonuc: Path) -> pd.DataFrame:
    a = pd.read_csv(sonuc / "mental_tarama_sonuc.csv", index_col=0)
    a["liste"], a["grup"], a["olcu"], a["olcu_tipi"] = "ANA", "-", a["geri_odeme_yili"], "geri ödeme"
    parcalar = [a]
    for dosya, ad in [("izleme_listesi.csv", "İZLEME"), ("toparlanan.csv", "TOPARLANAN")]:
        x = pd.read_csv(sonuc / dosya, index_col=0)
        x["liste"] = ad
        x["olcu_tipi"] = np.where(x["geri_odeme_yili"].isna(), "DD/kâr", "geri ödeme")
        x["olcu"] = x["geri_odeme_yili"].fillna(x["dd_netkar"])
        parcalar.append(x)
    kol = ["liste", "grup", "sektor", "karar", "olcu", "olcu_tipi", "bayraklar"]
    df = pd.concat([p[kol] for p in parcalar])
    df.index.name = "k"
    return df


def birlestir(tarama: pd.DataFrame, atl: pd.DataFrame) -> pd.DataFrame:
    df = tarama.join(atl.drop(columns="son_tarih"), how="left")
    df["atl_katmani"] = df["atl_uzaklik"].apply(katman)
    df["kisa_gecmis"] = df["veri_baslangici"].dt.year > KISA_GECMIS_YIL
    df["olumlu"] = df["karar"].str.startswith(OLUMLU)
    lsira = {"ANA": 0, "İZLEME": 1, "TOPARLANAN": 2}
    ksira = {"DİPTE": 0, "YAKIN": 1, "UZAK": 2, "VERİ YOK": 3}
    df["_l"], df["_k"] = df["liste"].map(lsira), df["atl_katmani"].map(ksira)
    return df.sort_values(["_l", "_k", "atl_uzaklik"]).drop(columns=["_l", "_k"])


def rapor(df: pd.DataFrame, atl: pd.DataFrame, sonuc: Path, kapanis: str):
    cikti = df.copy()
    cikti["atl_tarihi"] = cikti["atl_tarihi"].dt.strftime("%Y-%m-%d")
    cikti["veri_baslangici"] = cikti["veri_baslangici"].dt.year.astype("Int64")
    cikti.round(3).to_csv(sonuc / "atl_katmani.csv")

    def yuzde(x):
        return "-" if pd.isna(x) else f"{x * 100:+.0f}%"

    def olcu(r):
        if pd.isna(r["olcu"]):
            return "-"
        v = ">40" if not np.isfinite(r["olcu"]) else f"{r['olcu']:.1f}"
        return f"{v} ({'DD/kâr' if r['olcu_tipi'] == 'DD/kâr' else 'yıl'})"

    medyan = atl["atl_uzaklik"].median()
    yil = atl["son_tarih"].max().year
    bu_yil = (atl["atl_tarihi"].dt.year == yil).sum()
    ol = df[df["olumlu"]]
    md = [
        "# ATL katmanı: Mental Yatırım taramalarından geçenlerin altın bazında dibe uzaklığı",
        "",
        "Metodoloji: [METODOLOJI.md](../METODOLOJI.md), bölüm 9. Fiyat verisi: altın (XAU) bazında, temettü düzeltmeli günlük seri, "
        f"kapanış {kapanis}.",
        "",
        "**Bu katman yayıncının yönteminde yok; kullanıcının eklemesidir.** Kararı değiştirmez. "
        "Yalnızca yöntemden geçen (GEÇTİ / SINIRDA / TAKİP) şirketler arasında sıralama ve zamanlama içindir.",
        "",
        f"**Piyasa bağlamı:** {len(atl)} hissenin {bu_yil}'i altın bazındaki dibini {yil}'da yapmış; "
        f"ATL'ye uzaklığın piyasa medyanı %{medyan * 100:.0f}. Dibe yakınlık büyük ölçüde altının yükselişinden geliyor; "
        "tek başına sinyal değildir.",
        "",
        f"- **DİPTE**: ATL'ye ≤ %{DIPTE * 100:.0f}. **YAKIN**: ≤ %{YAKIN * 100:.0f}. **UZAK**: daha fazla.",
        f"- **Kısa geçmiş**: veri {KISA_GECMIS_YIL}'dan sonra başlıyor; \"tüm zamanların dibi\" kısa bir dönemin dibidir.",
        "- **Ölçü**: geri ödeme yılı; temettü vermeyenlerde DD / net kâr.",
        "",
    ]
    for liste, baslik in [("ANA", "Ana tarama (5 yıl kâr ve temettü)"),
                          ("İZLEME", "İzleme listesi (5 yıl kâr, temettü eksik)"),
                          ("TOPARLANAN", "Toparlanan (son yıl kârlı, geçmişte zarar yılı)")]:
        alt = ol[ol["liste"] == liste]
        sayi = alt["atl_katmani"].value_counts()
        md += [f"## {baslik}: {len(alt)} olumlu karar", "",
               "Katmanlara göre: " + ", ".join(f"{k} {sayi.get(k, 0)}" for k in ["DİPTE", "YAKIN", "UZAK", "VERİ YOK"]) + ".", "",
               "| Kod | Grup | Karar | Ölçü | ATL katmanı | ATL'ye | ATH'ye | ATL tarihi | Veri başlangıcı | Bayraklar |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for k, r in alt.iterrows():
            vb = "-" if pd.isna(r["veri_baslangici"]) else str(r["veri_baslangici"].year) + (" (kısa)" if r["kisa_gecmis"] else "")
            at = "-" if pd.isna(r["atl_tarihi"]) else r["atl_tarihi"].strftime("%Y-%m")
            md.append(f"| {k} | {r['grup']} | {r['karar']} | {olcu(r)} | **{r['atl_katmani']}** | {yuzde(r['atl_uzaklik'])} | "
                      f"{yuzde(r['ath_uzaklik'])} | {at} | {vb} | {r['bayraklar'] if isinstance(r['bayraklar'], str) else '-'} |")
        md.append("")
    (sonuc / "atl_katmani.md").write_text("\n".join(md), encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    xlsx = Path(sys.argv[1])
    sonuc = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "sonuc"
    atl = atl_oku(xlsx)
    df = birlestir(tarama_oku(sonuc), atl)
    kapanis = atl["son_tarih"].max().strftime("%d.%m.%Y")
    rapor(df, atl, sonuc, kapanis)
    ol = df[df["olumlu"]]
    print(ol[["liste", "grup", "karar", "olcu", "atl_katmani", "atl_uzaklik", "kisa_gecmis"]].round(3).to_string())


if __name__ == "__main__":
    main()
