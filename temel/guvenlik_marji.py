"""Katman 9 ve 11 sınaması: ucuzluk (PD/DD, FD/FAVÖK, F/K) sonraki yılın reel getirisini söylüyor mu; ucuzların içinde iyisi mi kötüsü mü kazandırıyor. Dosya üretmez.

    python3 temel/guvenlik_marji.py

Girdi (Evo): temel/ham/guvenlik/carpan_yil_sonu.csv (yıl sonu PD/DD d16-d25, FD/FAVÖK e17-e25; e boşsa FAVÖK eksi ya da banka, sigorta), fk_yil_sonu.csv
(F/K f17-f25; boşsa son 12 ay zararda), ozkaynak.csv (ana ortaklık özkaynağı, 2026/9 alım gücüyle milyon TL), beta.csv (2025-2026 günlük getirinin bütün
hisselerin eşit ağırlıklı ortalamasına göre beta ve korelasyonu), temel/ham/bilesik/yil_sonu.csv (fiyatlar), temel/ham/sermaye_yapisi/bedelli.csv.
Sınır: yalnız 2016 sonunda işlem gören ve bugün hâlâ listede olanlar var. Batıp çıkanlar yok: ucuz ve sorunlu hisselerin sonucu gerçekte bundan kötüdür.
2022'ye kadar özkaynaklar enflasyona göre düzeltilmemişti; PD/DD bu yüzden yalnız kendi yılı içinde sıralanıyor.
"""
import numpy as np
import pandas as pd

import bilesik_getiri
from fiyat_varlik import HAM

YILLAR = range(17, 27)


def oku(ad):
    return pd.read_csv(HAM / ad, index_col="kod")


def dilim(x):
    x = pd.to_numeric(x).where(lambda v: v > 0)
    return pd.qcut(x, 5, labels=False) + 1 if x.notna().any() else np.nan


def tablo():
    """hisse-yıl satırları: yıl başındaki çarpanlar, o yılın reel getirisi (r), piyasa ortancasından farkı (fark), 3 yıllık reel kat (k3), piyasa ortancasına oranı (f3)."""
    r = bilesik_getiri.getiriler()
    c, f, b = oku("guvenlik/carpan_yil_sonu.csv"), oku("guvenlik/fk_yil_sonu.csv"), oku("sermaye_yapisi/bedelli.csv")
    s = []
    for y in YILLAR:
        g = pd.DataFrame({"r": r[f"y{y}"], "pddd": c[f"d{y - 1}"], "fdf": c.get(f"e{y - 1}"), "fk": f.get(f"f{y - 1}")}, index=r.index)
        g["zarar"] = g.fk.isna()
        g["bedelli3"] = b[[f"b{i}" for i in range(max(17, y - 3), y)]].notna().sum(axis=1).reindex(g.index).fillna(0) if y > 17 else np.nan
        g["k3"] = (1 + r[[f"y{i}" for i in range(y, y + 3)]]).prod(axis=1) if y <= 24 else np.nan
        g["yil"], g["fark"], g["f3"] = 2000 + y, g.r - g.r.median(), g.k3 / g.k3.median() if y <= 24 else np.nan
        g = g[g.pddd > 0]
        g["q"] = pd.qcut(g.pddd, 5, labels=False) + 1
        g["qf"] = dilim(g.fdf)
        g["qk"] = dilim(g.fk)
        s.append(g.rename_axis("kod").reset_index())
    return pd.concat(s)


def ozet(g):
    return pd.Series({"n": len(g), "ortanca": g.r.median(), "ortalama": g.r.mean(), "fark ort.": g.fark.mean(), "fark ortanca": g.fark.median(), "2x": (g.r >= 1).mean(), "yarısı giden": (g.r <= -.5).mean(),
                      "3y ortanca kat": g.k3.median(), "3y ort. kat": g.k3.mean(), "3y 2x+": (g.k3.dropna() >= 2).mean(), "3y yarıdan az": (g.k3.dropna() <= .5).mean(),
                      "3y piyasaya oran": g.f3.median()})


def main():
    pd.set_option("display.width", 220)
    t = tablo()
    print("hisse-yıl", len(t))
    print("\nPD/DD beşte birleri (1 en ucuz)\n", t.groupby("q").apply(ozet, include_groups=False).round(3).to_string())
    print("\nFD/FAVÖK beşte birleri (artı FAVÖK)\n", t.groupby("qf").apply(ozet, include_groups=False).round(3).to_string())
    print("\nF/K beşte birleri (kârlılar)\n", t[t.yil > 2017].groupby("qk").apply(ozet, include_groups=False).round(3).to_string())
    p = t.pivot_table(index="yil", columns="q", values="r", aggfunc="mean")
    p["piyasa ortanca"], p["ucuz - pahalı"] = t.groupby("yil").r.median(), p[1] - p[5]
    print("\nYıllara göre PD/DD dilimi ortalama reel getiri\n", p.round(2).to_string(), "\nucuz - pahalı: düşüş yıllarında ort.", round(p.loc[p["piyasa ortanca"] < 0, "ucuz - pahalı"].mean(), 3),
          "| yükseliş yıllarında", round(p.loc[p["piyasa ortanca"] > 0, "ucuz - pahalı"].mean(), 3))
    u = t[(t.q == 1) & (t.yil > 2017)]
    print("\nEn ucuz dilimin içi (2018-2026)")
    print(pd.DataFrame({"zararda": ozet(u[u.zarar]), "kârlı": ozet(u[~u.zarar]), "zararda+bedelli": ozet(u[u.zarar & (u.bedelli3 > 0)]), "son 3 yılda bedelli": ozet(u[u.bedelli3 > 0]),
                        "bedelli yok": ozet(u[u.bedelli3 == 0]), "F/K < 4": ozet(u[u.fk < 4]), "pahalı dilim, zararda": ozet(t[(t.q == 5) & t.zarar & (t.yil > 2017)])}).T.round(3).to_string())
    z = u.pivot_table(index="yil", columns="zarar", values="r", aggfunc="mean")
    print("yıllara göre ucuz: kârlı (False) ve zararda (True)\n", z.round(2).T.to_string())
    # özkaynak reel büyüyor mu (2025 ve 2026 getirisi)
    o, fy = oku("guvenlik/ozkaynak.csv"), oku("fiyat_varlik/girdi.csv")
    o = o[~o.index.isin(fy.index[fy.fd24.notna()])]
    g = {2025: (o.o249 / o.o23.where(o.o23 > 0)) ** (4 / 3) - 1, 2026: o.o259 / o.o249.where(o.o249 > 0) - 1}
    x = t[t.yil >= 2025].copy()
    x["oz"] = [g[y].get(k) for y, k in zip(x.yil, x.kod)]
    x = x.dropna(subset=["oz"])
    x["ucuz"], x["büyüyen"] = x.q <= 2, x.oz >= 0
    print("\n2025-2026: ucuz (en alt %40) ve özkaynağı reel büyüyen/eriyen\n", x.groupby(["ucuz", "büyüyen"]).agg(n=("r", "size"), ortanca=("r", "median"), fark=("fark", "mean")).round(3).to_string())
    k = u.dropna(subset=["k3"]).copy()
    k["bed"] = k.bedelli3 > 0
    for ad in ("zarar", "bed"):
        w = k.pivot_table(index="yil", columns=ad, values="k3", aggfunc=["size", "median", "mean"])
        print(f"\nen ucuz dilim, 3 yıllık reel kat, {ad}\n", w.round(2).T.to_string(), "\nyılların ortalaması", w[["median", "mean"]].mean().round(2).to_dict())
    # kaç hisse: en ucuz dilimden rastgele N tane, 3 yıl; zararda olanlarda en az 10 hisse yalnız 2018-2021 başlangıçlarında var; ikisi de o yıllardan
    rng = np.random.default_rng(1)
    for ad, d in (("ucuz + zararda", u[u.zarar]), ("ucuz + kârlı", u[~u.zarar])):
        d = [g.k3.to_numpy() for y, g in d.dropna(subset=["k3"]).groupby("yil") if y <= 2021]
        for n in (1, 3, 5, 10):
            v = np.concatenate([[rng.choice(g, n, replace=False).mean() for _ in range(3000)] for g in d])
            print(ad, f"({len(d)} yıl)", "N", n, "| 3 yıl reel kat %5", round(np.quantile(v, .05), 2), "ortanca", round(np.median(v), 2), "| kayıp ihtimali", round((v < 1).mean(), 2))
    # beta
    b = oku("guvenlik/beta.csv").join(oku("guvenlik/carpan_yil_sonu.csv").d24).join(oku("guvenlik/fk_yil_sonu.csv").f24).dropna(subset=["d24"])
    b["q"], b["zarar"] = pd.qcut(b.d24, 5, labels=False) + 1, b.f24.isna()
    print("\n2025-2026 beta, korelasyon (ortanca)\n", b.groupby("q")[["beta", "kor"]].median().round(2).T.to_string(), "\n", b.groupby([b.q == 1, "zarar"])[["beta", "kor"]].median().round(2).to_string())


if __name__ == "__main__":
    main()
