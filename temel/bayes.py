"""Katman 8 sınaması: kötü (iyi) çeyrekten sonra fiyat düşmeye (yükselmeye) devam ediyor mu, kötü çeyreği kötü çeyrek izliyor mu. Dosya üretmez.

    python3 temel/bayes.py

Girdi (Evo): temel/ham/bayes/favok_ceyrek.csv (çeyreklik FAVÖK, milyon TL, 2026/9 alım gücü), fiyat.csv (her bilanço döneminin son açıklama gününden sonraki
kapanışlar). Çeyrek geçen yılın aynı çeyreğiyle karşılaştırılır; getiri, son açıklama gününden bir sonrakine kadar, o dönemin hisse ortancasından fark.
Haber günü ile son açıklama günü arasında oynayan fiyat burada görünmez. Dövizle rapor edenler ve gelir tablosu bu kalıpta olmayanlar (banka, sigorta) dışarıda.
"""
import numpy as np
import pandas as pd

from fiyat_varlik import HAM

XU100 = {"2412": 9681.11, "2504": 9407.17, "2506": 9008.87, "2509": 11279.95, "2512": 11116.45, "2604": 13112.31, "2606": 13703.96, "2609": 14229.01, "2612": 11140.63}   # endeks_mumlar_gunluk_gh, fiyat.csv ile aynı günler
DONEM = [("243", "2412", "2504"), ("244", "2504", "2506"), ("251", "2506", "2509"), ("252", "2509", "2512"), ("253", "2512", "2604"), ("254", "2604", "2606"), ("261", "2606", "2609"), ("262", "2609", "2612")]


def tablo():
    q = pd.read_csv(HAM / "bayes/favok_ceyrek.csv", index_col="kod")
    p = pd.read_csv(HAM / "bayes/fiyat.csv", index_col="kod")
    doviz = pd.read_csv(HAM / "fiyat_varlik/girdi.csv", index_col="kod").fd24.dropna().index
    q = q[~q.index.isin(doviz)]
    c = [f"q{y}{a}" for y in (24, 25, 26) for a in (1, 2, 3, 4) if (y, a) != (26, 4)]
    D = pd.DataFrame({k: q[k] / q[f"q{int(k[1:3]) - 1}{k[3]}"].where(lambda v: v > 0) - 1 for k in c})
    s = []
    for i, (k, a, b) in enumerate(DONEM):
        a, b = "p" + a, "p" + b
        r = p[b] / p[a] - 1
        g = pd.DataFrame({"donem": k, "d": D[f"q{k}"], "onceki": D[c[c.index(f"q{k}") - 1]], "sonraki": D[c[c.index(f"q{k}") + 1]], "onceki2": D[c[c.index(f"q{k}") - 2]], "r": r - r[r.index.isin(q.index)].median()})
        r2 = p["p" + DONEM[i + 1][2]] / p[a] - 1 if i + 1 < len(DONEM) else p[a] * np.nan
        g["r2"] = r2 - r2[r2.index.isin(q.index)].median()
        s.append(g.dropna(subset=["d", "r"]))
    return pd.concat(s)


def main():
    t = tablo()
    t["grup"] = pd.cut(t.d, [-np.inf, -.5, -.2, 0, .2, .5, np.inf], labels=["-%50'den kötü", "-%50..-20", "-%20..0", "0..%20", "%20..50", "%50'den iyi"])

    def oz(g):
        return pd.Series({"n": len(g), "sonraki dönem": g.r.median(), "altında kalan": (g.r < 0).mean(), "iki dönem": g.r2.median(), "sonraki çeyrek de düşen": (g.sonraki.dropna() < 0).mean(),
                          "sonraki çeyrek -%20'den kötü": (g.sonraki.dropna() <= -.2).mean()})
    pd.set_option("display.width", 200)
    print(t.groupby("grup", observed=True).apply(oz, include_groups=False).round(3).to_string())
    kk, ii = t[(t.d <= -.2) & (t.onceki <= -.2)], t[(t.d >= .2) & (t.onceki >= .2)]
    print("\n", pd.DataFrame({"üst üste iki kötü": oz(kk), "ilk kötü": oz(t[(t.d <= -.2) & (t.onceki > -.2)]), "üst üste iki iyi": oz(ii), "kötüden iyiye": oz(t[(t.d >= .2) & (t.onceki <= -.2)])}).T.round(3).to_string())
    e = t.assign(kotu=t.d <= -.2, iyi=t.d >= .2)
    print("\ndönem dönem: kötü ve iyi çeyreğin ardından fark (ortanca)\n", pd.DataFrame({"kötü": e[e.kotu].groupby("donem").r.median(), "iyi": e[e.iyi].groupby("donem").r.median()}).round(3).T.to_string())

    uzun(t)


def uzun(t):
    """Kural 8.2 ve 8.3: kötü çeyrekten sonra eklenip yaklaşık bir yıl (dört dönem) tutulsaydı; fark aynı dönemin hisse ortancasından"""
    p = pd.read_csv(HAM / "bayes/fiyat.csv", index_col="kod")
    n24 = pd.read_csv(HAM / "hissedar_nakdi/akim.csv", index_col="kod").n24
    f, D = list(p.columns), [x[0] for x in DONEM]
    t = t.drop(columns="grup").reset_index(names="kod")
    t["yil"] = [p[f[D.index(d) + 4]].get(k) / p[f[D.index(d)]].get(k) - 1 if D.index(d) + 4 < len(f) else np.nan for k, d in zip(t.kod, t.donem)]
    x = list(XU100.values())
    t["endeks"] = (1 + t.yil) / t.donem.map(lambda d: x[D.index(d) + 4] / x[D.index(d)] if D.index(d) + 4 < len(f) else np.nan) - 1
    t["yil"] -= t.groupby("donem").yil.transform("median")
    n, kotu, once, iki = t.kod.map(n24), t.d <= -.2, t.onceki <= -.2, (t.onceki <= -.2) & (t.onceki2 <= -.2)
    g = {"ilk kötü": kotu & (t.onceki > -.2), "ikinci kötü": kotu & once, "ikinci kötü, net borcu yok": kotu & once & (n <= 0), "ikinci kötü, net borçlu": kotu & once & (n > 0), "bir kötüden sonra düzelen": (t.d >= 0) & once, "iki kötüden sonra düzelen": (t.d >= 0) & iki, "hepsi": t.d.notna()}
    print("\nbir yıl tutulsa\n", pd.DataFrame({k: {"n": t[m].yil.notna().sum(), "fark": t[m].yil.median(), "geride kalan": (t[m].yil.dropna() < 0).mean(), "BIST 100'den fark": t[m].endeks.median(), "BIST 100'ü geçen": (t[m].endeks.dropna() > 0).mean()} for k, m in g.items()}).T.round(3).to_string())


if __name__ == "__main__":
    main()
