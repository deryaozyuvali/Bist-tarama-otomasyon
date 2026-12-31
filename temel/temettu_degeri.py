"""Katman 1 sınaması: temettü akışının değeri (Gordon büyüme modeli) ve fiyatın içindeki büyüme. Dosya üretmez, ekrana yazar.

    python3 temel/temettu_degeri.py [--ke 0.07] [--g-tavan 0.03]

Girdi : temel/ham/temettu/girdi.csv (TL; Evo, 31.12.2026 sabahı, yani 30.12.2026 kapanışı). 2024'ten beri temettü ödeyen 235 şirket.
        d21..d27 o takvim yılında ödenen brüt nakit temettü, m24..m26 = toplam(tutar x ay) (ödeme ayını bulmak için);
        k23..k25 yıllık, k26 = 2026/9 son 12 ay ana ortaklık kârı; o23..o26 ana ortaklık özkaynağı.
        Serbest nakit akışı: cagkan_tarama.tara().
Hesap reeldir: Evo kâr ve özkaynağı 2026/9 alım gücüne taşıyor (KAP ile sınandı: TUPRS 2025 özkaynağı x1,2432 = TÜFE), eski temettüler
de TÜFE ile taşınır. Ke ve g bu yüzden enflasyondan arındırılmış orandır; nominal Ke ile karıştırılmaz.
    temettü     = min(2026 ödemesi, 2024-2026 ortalaması): bir defalık yüksek ödeme sayılmaz
    g           = (1 - dağıtım oranı) x özkaynak kârlılığı, en çok g-tavan
    dağıtım     = 2026 temettüsü / son 12 ay kârı;  kârlılık = min(üç dönem ortalaması, son 12 ay)
    değer       = temettü x (1 + g) / (Ke - g)
    Ke: reel %7, kullanıcının kararı. Yanında reel %10 ile de bakılır (deger_fiyat_10): ikisini de geçen "dayanıklı".
    fiyatın içindeki g = (Ke - verim) / (1 + verim)
Dövizle rapor edenlerde (pb USD/EUR) özkaynak kârlılığı döviz bazındadır, sonuç yaklaşıktır.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import cagkan_tarama
import fiyat_varlik

GIRDI = Path(__file__).resolve().parent / "ham/temettu/girdi.csv"
# 2026/12: 2025 sonu x 1,30 (kullanıcının 2026 enflasyon beklentisi); aradaki aylar oransal
TUFE = {(2023, 12): 1859.38, (2024, 12): 2684.55, (2025, 12): 3513.87, (2026, 6): 4137.93, (2026, 9): 4368.35, (2026, 12): 3513.87 * 1.30}
FINANS = {"Bankacılık", "Sigorta", "Emeklilik", "Faktoring", "Finansal Kiralama", "Tasarruf Finansman", "Varlık Yönetimi",
          "Aracı Kurum", "Menkul Kıymet Yat. Ort.", "Girişim Sermayesi Yat. Ort."}
AYRI = {"Gayrimenkul", "Holding"}   # kârın çoğu nakit olmayan değer artışı ya da iştirak kârı


def tufe(yil, ay):
    return np.exp(np.interp(yil * 12 + ay, [y * 12 + m for y, m in TUFE], np.log(list(TUFE.values()))))


def hesapla(ke, tavan):
    d = pd.read_csv(GIRDI, index_col="kod")
    d = d[~d.sektor.isin(FINANS)].copy()
    baz = tufe(2026, 9)
    for y in (24, 25, 26):
        d[f"r{y}"] = (d[f"d{y}"] * baz / tufe(2000 + y, d[f"m{y}"] / d[f"d{y}"])).fillna(0)
    d["yil"] = (d[[f"d{y}" for y in range(21, 27)]].fillna(0) > 0).sum(axis=1)
    roe = pd.DataFrame({y: d[f"k{y}"] / ((d[f"o{y - 1}"] + d[f"o{y}"]) / 2) for y in (24, 25, 26)})
    d["roe_ort"], d["roe_son"] = roe.mean(axis=1, skipna=False), roe[26]
    d["zarar_yok"] = (d[["k24", "k25", "k26"]] > 0).all(axis=1)
    d["dagitim"] = np.where(d.k26 > 0, d.r26 / d.k26, np.nan)
    d["fcf"] = pd.Series({x["k"]: x["fcf"] * 1e6 for x in cagkan_tarama.tara()[0]})
    d["verim"] = d.d26 / d.piyasa_degeri
    d0 = np.minimum(d.r26, (d.r24 + d.r25 + d.r26) / 3) * tufe(2026, 12) / baz
    d["verim_n"] = d0 / d.piyasa_degeri
    d["g"] = ((1 - d.dagitim) * np.minimum(d.roe_ort, d.roe_son)).clip(upper=tavan)
    d["g_fiyat"] = (ke - d.verim_n) / (1 + d.verim_n)
    d["deger_fiyat"] = np.where(d.g < ke, d.verim_n * (1 + d.g) / (ke - d.g), np.nan)
    return d


def borcla_odeyen(d):
    """Kural 1.2 ve 14.3: net borçlu ve üç yılda dağıttığı (temettü + geri alım - ortaktan alınan), faizden sonra hissedara kalandan fazla. Dövizle rapor edende ölçülmez."""
    import hissedar_nakdi
    a = hissedar_nakdi.akim().reindex(d.index)
    fazla = -a[["h24", "h25", "h26"]].fillna(0).mean(axis=1) > a.ort_h
    return fazla & (a.n26 > 0) & d.pb.isna(), fazla & (a.n26 <= 0) & d.pb.isna()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--ke", type=float, default=0.07)
    a.add_argument("--g-tavan", type=float, default=0.03)
    a = a.parse_args()
    d = hesapla(a.ke, a.g_tavan)
    d["deger_fiyat_10"] = hesapla(0.10, a.g_tavan).deger_fiyat   # dayanıklılık: reel %10 istense de fiyatın üstünde mi
    d["borc_uyarisi"] = fiyat_varlik.hesapla().borc_uyarisi   # katman 2, kural 2.3: elemez
    print("finans dışı, 2024'ten beri ödeyen:", len(d))
    q = d[d.d26 > 0]
    adim = [("2026'da ödeyen", q)]
    for ad, kosul in [("son 6 yılın en az 5'inde ödeyen", lambda x: x.yil >= 5), ("GYO ve holding dışı", lambda x: ~x.sektor.isin(AYRI)),
                      ("2024, 2025 ve son 12 ay kârlı", lambda x: x.zarar_yok), ("temettü son 12 ay kârından küçük", lambda x: x.dagitim <= 1),
                      ("temettü serbest nakit akışından küçük", lambda x: x.fcf >= x.r26),
                      ("temettüsünü borçla ödemeyen", lambda x: ~borcla_odeyen(x)[0]),
                      (f"değer fiyatın üstünde (Ke {a.ke:.0%})", lambda x: x.deger_fiyat > 1)]:
        yeni = q[kosul(q)]
        adim.append((ad, yeni))
        q = yeni
    for ad, x in adim:
        print(f"{len(x):4d}  {ad}")
    s = ["sektor", "pb", "verim", "verim_n", "yil", "dagitim", "roe_ort", "roe_son", "g", "g_fiyat", "deger_fiyat", "deger_fiyat_10", "borc_uyarisi"]
    pd.set_option("display.width", 220)
    pd.set_option("display.max_rows", 300)
    print("\nTemettüsü kâr ve nakitle karşılananlar, değer/fiyat sırasıyla")
    print(adim[-2][1].sort_values("deger_fiyat", ascending=False)[s].round(3).to_string())
    print("\n2026 verimi en yüksek 20 (hangi koşulda takılıyor)")
    y = d.sort_values("verim", ascending=False).head(20).assign(nakit_karsiliyor=lambda x: x.fcf >= x.r26)
    print(y[["sektor", "verim", "yil", "zarar_yok", "dagitim", "nakit_karsiliyor", "deger_fiyat"]].round(2).to_string())
    o = d[d.d26 > 0]
    print("\n2026'da ödeyen", len(o), "| ortanca verim", round(o.verim.median(), 3), "| kârlılığı bilinen", o.roe_ort.notna().sum(),
          "| ortalama kârlılığı Ke altında", int((o.roe_ort < a.ke).sum()), "| 2026 temettüsü > son 12 ay kârı ya da zarar",
          int(((o.dagitim > 1) | (o.k26 <= 0)).sum()))


if __name__ == "__main__":
    main()
