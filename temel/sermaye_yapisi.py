"""Katman 7 sınaması: bedelli yapanlar, borçlular ve nakdi duran şirketler ne kazandırdı. Dosya üretmez, ekrana yazar.

    python3 temel/sermaye_yapisi.py

Girdi: temel/ham/sermaye_yapisi/bedelli.csv (Evo hisse_senedi_sermaye_artirimlari; yıl içindeki bedelli oranlarının toplamı, %; listede olmayan yapmamış),
temel/ham/bilesik/yil_sonu.csv (bedelliye göre düzeltilmiş kapanış: getiri, hakkını kullanan ya da satan ortağın getirisidir), isletme_sermayesi.hesapla().
"""
import numpy as np
import pandas as pd

import bilesik_getiri
import isletme_sermayesi
from fiyat_varlik import HAM, piyasa_degeri


def altta(v):
    return (v < 0).mean()


def main():
    pd.set_option("display.width", 200)
    r = bilesik_getiri.getiriler()
    b = pd.read_csv(HAM / "sermaye_yapisi/bedelli.csv", index_col="kod").reindex(r.index)
    x, n = (1 + r).prod(axis=1), b.notna().sum(axis=1)
    g = pd.cut(n, [-1, 0, 1, 2, 9], labels=["0", "1", "2", "3+"])
    print("2017-2026 bedelli sayısı ve on yıllık reel kat\n", pd.DataFrame({"n": x.groupby(g, observed=True).size(), "ortanca": x.groupby(g, observed=True).median(),
          "ortalama": x.groupby(g, observed=True).mean(), "reel kaybeden": (x < 1).groupby(g, observed=True).mean()}).round(2).to_string())
    s = []
    for y in range(17, 27):
        for d in (0, 1, 2):
            if y + d <= 26:
                v = r[f"y{y + d}"] - r[f"y{y + d}"].median()
                s.append(pd.DataFrame({"d": d, "var": b[f"b{y}"].notna(), "buyuk": b[f"b{y}"] >= 100, "v": v}))
    s = pd.concat(s)
    print("\nbedelli yılı (d=0) ve sonraki yıllarda piyasa ortancasından fark, ortanca | altında kalan\n",
          s.groupby(["d", "var"]).v.agg(["size", "median", altta]).round(3).to_string(),
          "\n%100 ve büyük bedelliler\n", s[s.buyuk].groupby("d").v.agg(["size", "median", altta]).round(3).to_string())
    d = isletme_sermayesi.hesapla()
    d = d[d.fd24.isna() & (d.f24 > 0)].copy()
    d["b24"] = d.nb24 * 1e6 / d.f24
    k = pd.cut(d.b24, [-np.inf, -1, 0, 1, 3, np.inf], labels=["net nakit > 1 FAVÖK", "net nakit", "0-1", "1-3", "3+"])
    d["dustu"] = (d.favok_deg.fillna(-1) < -.1)
    print("\n2024 sonu net borç / FAVÖK ve 2025-2026\n", d.groupby(k, observed=True).agg(n=("getiri", "size"), getiri=("getiri", "median"), favok_dusen=("dustu", "mean"), marj24=("m24", "median")).round(3).to_string())
    d["faiz_pay"] = -d.odenen_faiz / d.f26.where(d.f26 > 0)
    print("bugün ödenen faiz FAVÖK'ün yarısını geçen", int((d.faiz_pay > .5).sum()), "| FAVÖK'ten çok faiz ödeyen", int((d.faiz_pay > 1).sum()), "| ikisi de sayılabilen", int(d.faiz_pay.notna().sum()))
    p = pd.read_csv(HAM / "piyasa.csv", index_col="kod")
    a = isletme_sermayesi.hesapla().join(p[["temettu_yil_5y", "son_bedelli"]]).join(piyasa_degeri())
    a["nn"] = -a.net_borc / a.piyasa_degeri
    print("\nNet nakdi piyasa değerinin %30'unu geçen", int((a.nn > .3).sum()), "| bunlardan beş yılda hiç temettü ödemeyen:")
    z = a[(a.nn > .3) & (a.temettu_yil_5y == 0)].sort_values("nn", ascending=False)
    print(z[["sektor", "nn", "bedelli_5y", "fcf", "getiri"]].assign(fcf=z.fcf / 1e6).round(2).to_string())
    b5 = pd.read_csv(HAM / "sermaye_yapisi/bedelli.csv", index_col="kod")
    son = b5[[f"b{i}" for i in range(22, 27)]].notna().sum(axis=1)
    print("\n2022-2026'da iki ya da daha çok yılda bedelli yapan:", " ".join(son[son >= 2].index))


if __name__ == "__main__":
    main()
