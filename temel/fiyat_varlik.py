"""Katman 2 sınaması: fiyatı bozulan ama işi bozulmayan ve kimsenin satmaya zorlayamayacağı şirketler. Dosya üretmez, ekrana yazar.

    python3 temel/fiyat_varlik.py [--dusus 0.40]

1. Fiyat bozuldu : son iki yılın reel getirisi (temettü ve bölünmeye göre düzeltilmiş kapanış, TÜFE'den arındırılmış) eksi `dusus` ya da kötüsü
2. İş sağlam     : son 12 ay FAVÖK'ü reel olarak 2024'ün en az %90'ı ve serbest nakit akışı artı
3. Borç uyarısı (elemez; kullanıcının kararı), şunlardan biri tutmazsa: net borç / FAVÖK en çok 2; kısa vadeli finansal borç, nakit + serbest nakit akışından küçük; FAVÖK / ödenen faiz en az 3
Eşikler bizim. Girdi: temel/ham/fiyat_varlik/girdi.csv (Evo; p24 31.12.2024, p26 30.12.2026 kapanışı; f24, f25 yıllık, f259 ve f26 son 12 ay
FAVÖK, 2026/9 alım gücüyle TL; dövizle rapor edenlerin eski TL rakamı enflasyona göre taşınmadığından onlarda fd24, fd26: kendi parası), temel/ham/bilanco.csv ve nakit.csv (son bilanço), serbest nakit akışı cagkan_tarama.tara() (banka, sigorta,
finans, holding dışarıda; GYO da burada çıkarılır). FAVÖK'ü Evo'da amortismansız olan beş şirket (AMORTISMANSIZ) sayılmaz.
"""
import argparse
from pathlib import Path

import pandas as pd

import cagkan_tarama

HAM = Path(__file__).resolve().parent / "ham"
TUFE_2024, TUFE_2026 = 2684.55, 3513.87 * 1.30   # 2026 sonu: kullanıcının %30 beklentisi
AMORTISMANSIZ = ["ERBOS", "KRTEK", "PKENT", "USAK", "YAYLA"]


def piyasa_degeri():
    """TL, 30.12.2026 kapanışı x güncel pay sayısı (ham/katman/pay.csv; Evo hisse_senetleri.odenmis_sermaye)"""
    d = pd.read_csv(HAM / "katman/pay.csv", index_col="kod")
    return (d.fiyat * d.pay_mn * 1e6).rename("piyasa_degeri")


def hesapla(holding=None):
    """holding: holding_isletme.oku(); verilirse adında holding olan işletmeler de eklenir (yalnız katman_excel verir, sınamaların evreni değişmez)"""
    d = pd.DataFrame({x["k"]: {"fcf": x["fcf"] * 1e6} for x in cagkan_tarama.tara()[0]}).T
    if holding is not None:
        d = pd.concat([d, (holding[["fcf26"]] * 1e6).set_axis(["fcf"], axis=1)])
    d = d.join(pd.read_csv(HAM / "fiyat_varlik/girdi.csv", index_col="kod"))
    d = d.join(pd.read_csv(HAM / "bilanco.csv", index_col="kod")[["nakit", "net_borc", "kv_fin_borc"]])
    d = d.join(pd.read_csv(HAM / "nakit.csv", index_col="kod")["odenen_faiz"])
    d = d.join(pd.read_csv(HAM / "piyasa.csv", index_col="kod")[["sektor", "bedelli_5y"]])
    d = d[(d.sektor != "Gayrimenkul") & ~d.index.isin(AMORTISMANSIZ)]
    d = d.dropna(subset=["p24", "p26", "f24", "f26", "net_borc"]).copy()
    d["getiri"] = d.p26 / d.p24 * TUFE_2024 / TUFE_2026 - 1
    ilk, son = d.fd24.fillna(d.f24), d.fd26.where(d.fd24.notna(), d.f26)   # dövizle rapor eden: kendi parasıyla
    d["favok_deg"] = (son / ilk - 1).where((ilk > 0) & (son > 0))
    d["is_saglam"] = (d.favok_deg >= -0.10) & (d.fcf > 0)
    d["borc_favok"] = (d.net_borc / d.f26).where(d.f26 > 0)
    d["kv_karsilik"] = (d.nakit.fillna(0) + d.fcf.clip(lower=0)) - d.kv_fin_borc.fillna(0)
    d["faiz_kat"] = d.f26 / -d.odenen_faiz.where(d.odenen_faiz < 0)
    d["dayanir"] = (d.borc_favok <= 2) & (d.kv_karsilik >= 0) & ((d.faiz_kat >= 3) | d.faiz_kat.isna())
    d["borc_uyarisi"] = [", ".join(ad for ad, var in (("borç yüksek", not b <= 2), ("kısa vade karşılıksız", k < 0), ("faiz ağır", f < 3)) if var)
                         for b, k, f in zip(d.borc_favok, d.kv_karsilik, d.faiz_kat)]
    return d


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dusus", type=float, default=0.40)
    a = a.parse_args()
    d = hesapla()
    dus = d[d.getiri <= -a.dusus]
    print("sınanan", len(d), "| ortanca iki yıllık reel getiri", round(d.getiri.median(), 3), "| reel kaybettiren", int((d.getiri < 0).sum()))
    print(f"fiyatı reel %{a.dusus * 100:.0f} ve fazla düşen", len(dus), "| FAVÖK'ü de bozulan ya da nakit üretmeyen", int((~dus.is_saglam).sum()),
          "| işi sağlam", int(dus.is_saglam.sum()), "| bunlarda borç uyarısı olan", int((dus.is_saglam & ~dus.dayanir).sum()),
          "| borç uyarısı olmayan", int((dus.is_saglam & dus.dayanir).sum()))
    s = ["sektor", "getiri", "favok_deg", "borc_favok", "faiz_kat", "borc_uyarisi", "bedelli_5y"]
    pd.set_option("display.width", 200)
    pd.set_option("display.max_rows", 200)
    print("\nFiyatı bozulan, işi sağlam (önce uyarısızlar)\n", dus[dus.is_saglam].sort_values(["dayanir", "getiri"], ascending=[False, True])[s].round(2).to_string())


if __name__ == "__main__":
    main()
