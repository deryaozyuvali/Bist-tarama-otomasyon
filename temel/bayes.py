"""Katman 8 sınaması: kötü (iyi) çeyrekten sonra fiyat düşmeye (yükselmeye) devam ediyor mu, kötü çeyreği kötü çeyrek izliyor mu. Dosya üretmez.

    python3 temel/bayes.py

Girdi (Evo): temel/ham/bayes/favok_ceyrek.csv (çeyreklik FAVÖK, milyon TL, 2026/9 alım gücü), fiyat.csv (her bilanço döneminin son açıklama gününden sonraki
kapanışlar). Çeyrek geçen yılın aynı çeyreğiyle karşılaştırılır; getiri, son açıklama gününden bir sonrakine kadar, o dönemin hisse ortancasından fark.
Uzun geçmiş: efk_ceyrek.csv ve amortisman_ceyrek.csv (2016-2022, o günün parasıyla; yıllık TÜFE ile reele çevrilir), fiyat_10yil.csv. 2022/12-2023/12 arası karşılaştırılamıyor: enflasyon muhasebesine
geçiş yılı, önceki yılın aynı çeyreği iki ayrı ölçüde. Karşılaştırılabilen: 2017 1. çeyrek - 2022 3. çeyrek (23 çeyrek) ve 2024 1. çeyrek - 2026 3. çeyrek (11 çeyrek).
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


# yıllık TÜFE, çeyrek sonu (TÜİK)
TUFE = dict(zip([(y, c) for y in range(17, 23) for c in (1, 2, 3, 4)], (11.29, 10.90, 11.20, 11.92, 10.23, 15.39, 24.52, 20.30, 19.71, 15.72, 9.26, 11.84, 11.86, 12.62, 11.75, 14.60, 16.19, 17.53, 19.58, 36.08, 61.14, 78.62, 83.45)))
XU100_10 = dict(zip("1703 1705 1708 1711 1803 1805 1808 1811 1903 1905 1908 1911 2003 2006 2008 2011 2103 2105 2108 2111 2203 2205 2208 2211 2303 2305 2308 2311".split(),
                    (894.46, 964, 1086.15, 1077.17, 1172.02, 1022.58, 887.35, 932.97, 1033.04, 867.71, 960.32, 1053.8, 878.88, 1151.9, 1126.8, 1292.99, 1555.47, 1449.82, 1444.63, 1702.49, 2079.38, 2372.35, 3062.49, 4657, 5121.57, 4466.19, 7796.65, 7665.87)))


def _satir(D, p, endeks, gunler, donem):
    """D: çeyreklerin reel yıllık değişimi (sütunlar sırayla), gunler: her çeyreğin rakamı açıklandıktan sonraki fiyat günü"""
    s, c = [], list(D.columns)
    for i, k in enumerate(c):
        if i < 1:
            continue
        a = gunler[i]
        g = pd.DataFrame({"d": D[k], "o1": D[c[i - 1]], "o2": D[c[i - 2]] if i > 1 else np.nan, "s1": D[c[i + 1]] if i + 1 < len(c) else np.nan, "s2": D[c[i + 2]] if i + 2 < len(c) else np.nan,
                          "s4": D[c[i + 4]] if i + 4 < len(c) else np.nan})
        b = gunler[i + 4] if i + 4 < len(gunler) else None
        g["yil"] = p["p" + b] / p["p" + a] - 1 if b else np.nan
        g["endeks"] = (1 + g.yil) / (endeks[b] / endeks[a]) - 1 if b else np.nan
        g["yil"] -= g.yil[D.index.intersection(g.index[g.d.notna()])].median()
        s.append(g.assign(ceyrek=k, donem=donem))
    return pd.concat(s).reset_index(names="kod")


def uzun_tablo():
    doviz = pd.read_csv(HAM / "fiyat_varlik/girdi.csv", index_col="kod").fd24.dropna().index
    oku = lambda f: pd.read_csv(HAM / f"bayes/{f}.csv", index_col="kod")
    e, a, p1, q, p2 = oku("efk_ceyrek"), oku("amortisman_ceyrek"), oku("fiyat_10yil"), oku("favok_ceyrek"), oku("fiyat")
    a = a.reindex(e.index)
    f = pd.DataFrame({k[1:]: e[k] + a["a" + k[1:]] for k in e.columns}).drop(index=doviz, errors="ignore")
    D1 = pd.DataFrame({f"{y}{c}": f[f"{y}{c}"] / (f[f"{y - 1}{c}"].where(lambda v: v > 0) * (1 + TUFE[y, c] / 100)) - 1 for y, c in TUFE})
    q = q.drop(index=doviz, errors="ignore")
    D2 = pd.DataFrame({f"{y}{c}": q[f"q{y}{c}"] / q[f"q{y - 1}{c}"].where(lambda v: v > 0) - 1 for y in (24, 25, 26) for c in (1, 2, 3, 4) if (y, c) != (26, 4)})
    # 2024'ün ilk iki çeyreğinin fiyatı elde yok: getiri 2024 3. çeyrekten başlar
    g1, g2 = [k for k in XU100_10 if k != "1703"], ["2405", "2409"] + list(XU100)
    p2 = p2.assign(p2405=np.nan, p2409=np.nan)
    return pd.concat([_satir(D1, p1.reindex(D1.index), XU100_10, g1, "2017-2022"), _satir(D2, p2.reindex(D2.index), {**XU100, "2405": np.nan, "2409": np.nan}, g2, "2024-2026")], ignore_index=True)


def uzun(_=None):
    """Kural 8.2 ve 8.3: kötü çeyrekten sonra iş ne yaptı, hisse bir yıl tutulsaydı ne oldu"""
    t = uzun_tablo()
    n24 = pd.read_csv(HAM / "hissedar_nakdi/akim.csv", index_col="kod").n24
    k0, k1, k2 = t.d <= -.2, t.o1 <= -.2, t.o2 <= -.2
    t["ilk_iki"] = k0 & k1 & (t.o2 > -.2)
    g = {"hepsi": t.d.notna(), "ilk kötü": k0 & (t.o1 > -.2), "üst üste ikinci kötü": k0 & k1, "yalnız iki (öncesi iyi)": t.ilk_iki, "üç ve daha çok": k0 & k1 & k2,
         "bir kötüden sonra düzelen": (t.d >= 0) & k1, "iki kötüden sonra düzelen": (t.d >= 0) & k1 & k2, "iki iyi (+%20)": (t.d >= .2) & (t.o1 >= .2)}

    def oz(x):
        v, z, s4 = x.yil.dropna(), x.endeks.dropna(), x.s4.dropna()
        return {"n": len(x), "sonraki çeyrek artı": (x.s1.dropna() >= 0).mean(), "bir yıl sonra artı": (s4 >= 0).mean(), "fiyatlı n": len(v), "ortancadan fark": v.median(), "ortancayı geçen": (v > 0).mean(), "BIST100 fark": z.median(), "BIST100 geçen": (z > 0).mean(),
                "2 kat": (z > 1).mean(), "yarıdan az": (z < -.5).mean()}
    for ad, m in (("bütün geçmiş", t.d.notna()), ("2017-2022", t.donem == "2017-2022"), ("2024-2026", t.donem == "2024-2026")):
        print("\n" + ad + "\n", pd.DataFrame({k: oz(t[m & v]) for k, v in g.items()}).T.round(3).to_string())
    x = t[t.donem.eq("2017-2022") & k0 & k1]
    print("\nikinci kötü çeyrek, yıl yıl (hisse ortancasından fark, BIST 100'ü geçen)\n", x.assign(y=x.ceyrek.str[:2]).groupby("y").agg(n=("yil", "count"), fark=("yil", "median"), gecen=("endeks", lambda v: (v.dropna() > 0).mean())).round(3).T.to_string())
    y = t[k0 & k1 & t.donem.eq("2017-2022") & t.yil.notna()]
    y = y.assign(duzeldi=np.where(y.s4.isna(), None, np.where(y.s4 >= 0, "bir yıl sonra işi düzelmiş", "düzelmemiş")))
    print("\nikinci kötüden bir yıl sonra işi düzelen ve düzelmeyen (bu alırken bilinmez)\n", y.groupby("duzeldi").agg(n=("yil", "count"), fark=("yil", "median"), gecen=("endeks", lambda v: (v.dropna() > 0).mean())).round(3).to_string())
    m = t[t.donem.eq("2024-2026") & k0 & k1]
    n = m.kod.map(n24)
    print("\n2024-2026, ikinci kötü: net borcu olmayan / olan\n", pd.DataFrame({"yok": oz(m[n <= 0]), "var": oz(m[n > 0])}).T.round(3).to_string())


if __name__ == "__main__":
    main()
