"""Katman 13 sınaması: borcu FAVÖK'le mi, şirketin değeriyle mi ölçmeli (Merton 1974, temerrüde uzaklık). Dosya üretmez, ekrana yazar.

    python3 temel/borc_yastigi.py

deger_borc = (piyasa değeri + net borç) / net borç; yalnız net borcu olanlarda.   uzaklik = [ln(V/D) + (m - s^2/2) T] / (s kök T), T = 1 yıl, m = 0 (reel, temkinli).
s = varlık oynaklığı = hisse oynaklığı (günlük, x kök 250) x piyasa değeri / V: borcun değeri oynamıyor sayılır, Merton'un iki denklemli çözümü değil, yaklaşık hâli.
Geriye dönük: 2024 sonundaki piyasa değeri (düzeltilmiş kapanış x bugünkü pay, TÜFE ile taşınmış), net borç ve 2024 oynaklığı; sonuç 2025-2026.
Girdi: isletme_sermayesi.hesapla(), ham/katman/pay.csv ve oynaklik.csv, ham/sermaye_yapisi/bedelli.csv. Dövizle rapor edenler geçmiş sınamada yok.
"""
import numpy as np
import pandas as pd

import isletme_sermayesi
from fiyat_varlik import HAM, TUFE_2024, piyasa_degeri

TUFE_BILANCO = 4368.35   # Eylül 2026: bilanço rakamlarının alım gücü


def uzaklik(E, D, s, T=1.0, m=0.0):
    V = E + D
    sv = s * np.sqrt(250) * E / V
    return (np.log(V / D) + (m - sv ** 2 / 2) * T) / (sv * np.sqrt(T))


def hesapla(holding=None):
    o, p = pd.read_csv(HAM / "katman/oynaklik.csv", index_col="kod"), pd.read_csv(HAM / "katman/pay.csv", index_col="kod")
    d = isletme_sermayesi.hesapla(holding).join(o[["s24", "s26"]].rename(columns={"s24": "oy24", "s26": "oy26"})).join(piyasa_degeri()).join(p.pay_mn)
    D = d.net_borc.where(d.net_borc > 0)
    d["deger_borc"], d["uzaklik"] = d.piyasa_degeri / D + 1, uzaklik(d.piyasa_degeri, D, d.oy26)
    E24, D24 = d.p24 * d.pay_mn * TUFE_BILANCO / TUFE_2024, d.nb24.where(d.nb24 > 0)
    d["deger_borc24"], d["uzaklik24"] = E24 / D24 + 1, uzaklik(E24, D24, d.oy24)
    b = pd.read_csv(HAM / "sermaye_yapisi/bedelli.csv", index_col="kod")[["b25", "b26"]].notna().any(axis=1)
    d["bedelli_sonra"] = b.reindex(d.index).fillna(False).astype(bool)
    return d


def ozet(g):
    return pd.Series({"n": len(g), "reel getiri": g.getiri.median(), "%75+ kaybeden": (g.getiri <= -.75).mean(), "bedelli": g.bedelli_sonra.mean(),
                      "FAVÖK düşen": (g.favok_deg.fillna(-1) < -.1).mean()})


def main():
    pd.set_option("display.width", 200)
    d = hesapla()
    e = d[d.fd24.isna() & (d.f24 > 0) & (d.nb24 > 0) & d.uzaklik24.notna()].copy()
    e["bf"] = e.nb24 * 1e6 / e.f24
    print("2024 sonunda net borçlu, sınanan", len(e))
    for ad, k in (("net borç / FAVÖK (4 = en yüksek)", "bf"), ("değer / borç (1 = en ince yastık)", "deger_borc24"), ("temerrüde uzaklık (1 = en yakın)", "uzaklik24")):
        print("\\n" if False else "", ad, "\n", e.groupby(pd.qcut(e[k], 4, labels=[1, 2, 3, 4])).apply(ozet, include_groups=False).join(e.groupby(pd.qcut(e[k], 4, labels=[1, 2, 3, 4]))[k].median().rename("ortanca ölçü")).round(3).to_string())
    e["borç"] = np.where(e.bf > 2, "FAVÖK'ün 2 katı üstü", "2 katı ve altı")
    e["yastık"] = np.where(e.deger_borc24 < e.deger_borc24.median(), "ince", "kalın")
    print("\nİkisi birlikte\n", e.groupby(["borç", "yastık"]).apply(ozet, include_groups=False).round(3).to_string())
    print("sıra korelasyonu, iki yıllık getiriyle: borç/FAVÖK", round(e.bf.rank().corr(e.getiri.rank()), 2), "| değer/borç", round(e.deger_borc24.rank().corr(e.getiri.rank()), 2), "| uzaklık", round(e.uzaklik24.rank().corr(e.getiri.rank()), 2))
    # fiyat düşüşünün tek başına yaptığı: katman 2 ile çelişki
    q = d[(d.getiri <= -.4) & d.is_saglam & (d.net_borc > 0)]
    print("\nKatman 2: fiyatı düşmüş, işi sağlam, net borçlu", len(q), "| değer/borç ortanca bugün", round(q.deger_borc.median(), 1), "2024 sonu", round(q.deger_borc24.median(), 1))
    s = ["sektor", "borc_favok", "deger_borc24", "deger_borc", "uzaklik", "kv_karsilik"]
    print("bunlardan değer/borç 2'nin altında\n", q[q.deger_borc < 2][s].assign(kv_karsilik=lambda x: x.kv_karsilik >= 0).sort_values("deger_borc").round(2).to_string())
    print("bütün evrende değer/borç < 2:", int((d.deger_borc < 2).sum()), "/", int(d.deger_borc.notna().sum()), "| borç/FAVÖK <= 2 olduğu hâlde:", " ".join(d[(d.deger_borc < 2) & (d.borc_favok <= 2)].index))


if __name__ == "__main__":
    main()
