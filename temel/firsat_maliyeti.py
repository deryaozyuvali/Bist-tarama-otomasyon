"""Katman 12 sınaması: hangi hisseyi satmak pahalıya geliyor (alış fiyatına göre en iyi, en kötü, rastgele), kaç hisse, yılda kaç satış. Dosya üretmez, ekrana yazar.

    python3 temel/firsat_maliyeti.py

N rastgele hisseye eşit parayla başlanır (2016 sonu). Her yıl sonunda k hisse satılır, parası elde olmayan k rastgele hisseye eşit bölünür; ağırlıklar başka türlü düzeltilmez.
"En iyi / en kötü" = alış fiyatına göre reel getiri. Getiriler reel, temettü dahil (temel/ham/bilesik/yil_sonu.csv). Alım satım masrafı --masraf (satılan paranın payı, gidiş dönüş).
Sınır: tek bir on yıl ve yalnız bugün borsada olan şirketler var. Batan şirket görünmediği için "kaybedeni tut" kuralı olduğundan iyi çıkar.
"""
import argparse

import numpy as np
import pandas as pd

import bayes
import bilesik_getiri
from fiyat_varlik import HAM


def oyna(R, n, k=0, kural="rastgele", masraf=0.0, esit=False, tavan=None, deneme=8000, tohum=1):
    """R: hisse x yıl reel getiri. Dönen: her denemenin son değeri (başlangıç 1). esit: her yıl sonu bütün ağırlıklar eşitlenir (seçimin etkisi yalnız kalsın diye).
    tavan: ağırlığı bunu aşan hissenin fazlası satılır, ötekilere ağırlıkları oranında dağıtılır. Satılan hisse geri alınmaz."""
    g = np.random.default_rng(tohum)
    h, y = R.shape
    sira = np.argsort(g.random((deneme, h)), axis=1)
    A, bas = sira[:, :n].copy(), n
    para, kat, i = np.full((deneme, n), 1 / n), np.ones((deneme, n)), np.arange(deneme)[:, None]
    for t in range(y):
        r = 1 + R[A, t]
        para, kat = para * r, kat * r
        if t == y - 1:
            break
        if k:
            sat = np.argsort({"en kötü": kat, "en iyi": -kat, "rastgele": g.random(kat.shape)}[kural], axis=1)[:, :k]
            A[i, sat], bas = sira[:, bas:bas + k], bas + k
            para[i, sat] = para[i, sat].sum(axis=1, keepdims=True) * (1 - masraf) / k
            kat[i, sat] = 1
        if esit:
            para[:] = para.sum(axis=1, keepdims=True) / n
        if tavan:
            for _ in range(20):
                top = para.sum(axis=1, keepdims=True)
                fazla = np.clip(para - tavan * top, 0, None)
                para = para - fazla
                yer = np.where(para < tavan * top * (1 - 1e-9), para, 0)
                para = para + yer / yer.sum(axis=1, keepdims=True) * fazla.sum(axis=1, keepdims=True)
    return para.sum(axis=1)


def oz(v):
    return f"{np.quantile(v, .05):5.2f} {np.median(v):5.2f} {v.mean():5.2f} {np.mean(v < 1):5.0%}"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--masraf", type=float, default=0.0)
    a = a.parse_args()
    r = bilesik_getiri.getiriler()
    R = r.to_numpy()
    print("şirket", len(r), "| yıl", R.shape[1], "| masraf", a.masraf)
    for n in (5, 10, 20):
        print(f"\nN={n}: on yıllık reel kat, %5 / ortanca / ortalama / reel kaybetme\n  hiç satma          ", oz(oyna(R, n)))
        for k in [x for x in (1, 2, 3, 5, 7, 10, 15) if x < n]:
            print(f"  yılda {k:2d} satış | " + " | ".join(f"{q}: {oz(oyna(R, n, k, q, a.masraf))}" for q in ("en kötü", "rastgele", "en iyi")))
    print("\nSeçimin etkisi tek başına: her yıl eşitlenen 10 hisse, yılda 3 satış")
    for ad, kw in [("satış yok", {})] + [(q, dict(k=3, kural=q)) for q in ("en kötü", "rastgele", "en iyi")]:
        print(f"  {ad:10s}", oz(oyna(R, 10, esit=True, **kw)), "| 2017-2021", oz(oyna(R[:, :5], 10, esit=True, **kw)), "| 2022-2026", oz(oyna(R[:, 5:], 10, esit=True, **kw)))
    print("\nYalnız ağırlık tavanı, satış yok (on yıl)")
    for n in (5, 10, 15, 20):
        print(f"  N={n:2d} |", " | ".join(f"{'tavansız' if c is None else f'%{c * 100:.0f}'}: {oz(oyna(R, n, tavan=c))}" for c in (None, .4, .3, .2, .15) if c is None or c * n > 1.2))
    print("\nHiç satma ile 3 satış, iki ayrı beş yıl (10 hisse, ağırlık serbest)")
    for ad, q in (("2017-2021", R[:, :5]), ("2022-2026", R[:, 5:])):
        print(" ", ad, "| hiç:", oz(oyna(q, 10)), "|", " | ".join(f"{z}: {oz(oyna(q, 10, 3, z, a.masraf))}" for z in ("en kötü", "rastgele", "en iyi")))
    print("\nEn çok yükselen 5'i tut, gerisini her yıl değiştir (yazının en iyi kurulumu): N=10", oz(oyna(R, 10, 5, "en kötü", a.masraf)), "| N=20", oz(oyna(R, 20, 15, "en kötü", a.masraf)))
    # bağımsız bakış: bir hissenin son 1, 2, 3 yıllık getirisi sonraki yılı söylüyor mu
    L = np.log1p(r)
    s = []
    for y in range(1, R.shape[1]):
        for g in (1, 2, 3):
            if y - g >= 0:
                x = L.iloc[:, y - g:y].sum(axis=1)
                u = pd.DataFrame({"g": g, "yil": 2017 + y, "q": pd.qcut(x, 5, labels=False) + 1, "r": r.iloc[:, y], "f": r.iloc[:, y] - r.iloc[:, y].median()})
                u["k3"] = (1 + r.iloc[:, y:y + 3]).prod(axis=1) if y + 3 <= R.shape[1] else np.nan
                u["f3"] = u.k3 / u.k3.median()
                s.append(u)
    s = pd.concat(s)
    pd.set_option("display.width", 200)
    print("\nGeçmiş g yılın getirisine göre beşte birler (1 en çok düşen, 5 en çok yükselen) ve SONRASI\n",
          s.groupby(["g", "q"]).agg(n=("r", "size"), ortanca=("r", "median"), ortalama=("r", "mean"), fark=("f", "median"), yarisi=("r", lambda v: (v <= -.5).mean()), iki_kat=("r", lambda v: (v >= 1).mean()),
                                    k3=("k3", "median"), k3_ort=("k3", "mean"), f3=("f3", "median")).round(3).to_string())
    p = s[s.g == 1].pivot_table(index="yil", columns="q", values="r", aggfunc="median")
    print("\nYıl yıl ortanca, son 1 yıla göre\n", p.assign(fark=p[5] - p[1]).round(2).T.to_string())
    # fiyatı düşenin içinde işi bozulan ile bozulmayan (katman 8 verisi, 2025-2026): önceki iki dönemin getirisi, son açıklanan iki çeyreğin FAVÖK'ü
    t, f = bayes.tablo(), pd.read_csv(HAM / "bayes/fiyat.csv", index_col="kod")
    e = []
    for i, (d, b, _) in enumerate(bayes.DONEM):
        if i >= 2:
            g = t[t.donem == d].copy()
            o = f["p" + b] / f["p" + bayes.DONEM[i - 2][1]] - 1
            g["fiyat"] = pd.qcut(o.reindex(g.index), 3, labels=["düşen", "orta", "yükselen"])
            e.append(g)
    e = pd.concat(e)
    e["iş"] = np.where((e.d < 0) & (e.onceki < 0), "iki çeyrek kötü", np.where((e.d >= 0) & (e.onceki >= 0), "iki çeyrek iyi", "karışık"))
    print("\nÖnceki iki dönemin fiyatı x son iki çeyreğin FAVÖK'ü: sonraki dönem ve iki dönem, piyasa ortancasından fark\n",
          e.groupby(["fiyat", "iş"], observed=True).agg(n=("r", "size"), sonraki=("r", "median"), iki_donem=("r2", "median")).round(3).to_string())
    # on yılın kazananları yolda ne kadar düştü, kazancın payı
    x = (1 + r).prod(axis=1).sort_values(ascending=False)
    c = (1 + r).cumprod(axis=1)
    dd = (c / np.maximum.accumulate(np.column_stack([np.ones(len(c)), c.to_numpy()]), axis=1)[:, 1:]).min(axis=1) - 1
    u = x.index[:len(x) // 10]
    print("\nen iyi %10 hisse", len(u), "| 362 hisselik eşit paranın son değerindeki payı", f"{x[u].sum() / x.sum():.0%}", "| en iyi 5:", x.head(5).round(1).to_dict(), "| yıl sonları arası en derin reel düşüşü ortanca", f"{dd[u].median():.0%}",
          "| yolda alış fiyatının altına inen", f"{(c.loc[u].min(axis=1) < 1).mean():.0%}")


if __name__ == "__main__":
    main()
