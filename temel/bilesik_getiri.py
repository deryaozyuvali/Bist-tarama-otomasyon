"""Katman 5 sınaması: dalgalanmanın bileşik getiriden aldığı pay ve portföyü bölmenin etkisi. Dosya üretmez, ekrana yazar.

    python3 temel/bilesik_getiri.py

Girdi: temel/ham/bilesik/yil_sonu.csv (Evo; 2016-2026 yıl sonu düzeltilmiş kapanış, 2016'da işlem gören ve bugün hâlâ listede olanlar).
Borsadan çıkanlar listede yok: gerçek sonuç bundan kötüdür. Reel: TÜFE (Aralık'a en yakın aylık değer; Aralık 2026 için açıklanan son endeks, Kasım).
Portföy: 2016 sonunda eşit parayla N hisse, on yıl dokunulmaz ("tut") ya da her yıl sonu eşitlenir ("eşitle"). Komisyon ve vergi yok.
"""
import numpy as np
import pandas as pd

import fiyat_varlik

TUFE = [292.54, 327.41, 393.88, 440.5, 504.81, 686.95, 1128.45, 1859.38, 2684.55, 3513.87, 4481.04 * 1.0111]


def getiriler():
    p = pd.read_csv(fiyat_varlik.HAM / "bilesik/yil_sonu.csv", index_col="kod").dropna()
    return (p / np.array(TUFE) * TUFE[0]).pct_change(axis=1).iloc[:, 1:]


def main():
    rng = np.random.default_rng(1)
    # yazarın örneği, kesin olasılık
    from math import comb
    P = [comb(10, i) * .7 ** i * .3 ** (10 - i) for i in range(11)]
    D = [1.4 ** i * .6 ** (10 - i) for i in range(11)]
    print("yazarın örneği: ortalama servet", round(sum(a * b for a, b in zip(P, D)), 2), "| ortanca", round(D[7], 2), f"({D[7] ** .1 - 1:.3%} yıllık)",
          "| %8,6 ve altı", round(sum(P[:8]), 3), "| para kaybı", round(sum(a for a, b in zip(P, D) if b < 1), 3))
    r = getiriler()
    x = (1 + r).prod(axis=1)
    ar, geo = r.mean(axis=1), x ** .1 - 1
    print("hisse", len(r), "| yıllık reel: ortalama getirilerin ortancası", round(ar.median(), 3), "| bileşik getirilerin ortancası", round(geo.median(), 3),
          "| oynaklık ortanca", round(r.std(axis=1).median(), 2), "| fark ortanca", round((ar - geo).median(), 3))
    print("on yılda reel para kaybeden", round((x < 1).mean(), 3), "| ortalama kat", round(x.mean(), 2), "| ortanca kat", round(x.median(), 2),
          "| ortalamayı geçen hisse", round((x > x.mean()).mean(), 3), "| basit ortalaması artı, bileşiği eksi", round(((ar > 0) & (geo < 0)).mean(), 3))
    q = pd.qcut(r.std(axis=1), 5, labels=["en sakin", "2", "3", "4", "en oynak"])
    print(pd.DataFrame({"aritmetik": ar.groupby(q, observed=True).median(), "bileşik": geo.groupby(q, observed=True).median(), "kaybeden": (x < 1).groupby(q, observed=True).mean()}).round(3).to_string())
    R = r.to_numpy()
    print("\nN  | tut: %5, %10, ortanca, reel kayıp ihtimali | eşitle: %5, %10, ortanca, kayıp ihtimali  (on yıl sonu reel kat)")
    for n in (1, 2, 3, 5, 8, 10, 15, 20, 30):
        s = np.array([rng.choice(len(R), n, replace=False) for _ in range(20000)])
        tut = (1 + R).prod(axis=1)[s].mean(axis=1)
        es = (1 + R[s].mean(axis=1)).prod(axis=1)
        print(n, *(f"{np.quantile(a, .05):.2f} {np.quantile(a, .1):.2f} {np.median(a):.2f} {(a < 1).mean():.2f} |" for a in (tut, es)))
    print("yıllara göre ortanca reel getiri", dict(zip(range(2017, 2027), r.median().round(2))))


if __name__ == "__main__":
    main()
