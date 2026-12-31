"""Katman 3 sınaması: büyüme nakit mi üretir, yakar mı. Dosya üretmez, ekrana yazar.

    python3 temel/isletme_sermayesi.py

Hepsi satışa oranla, son 12 ay (2026/9), 2026/9 alım gücüyle:
  w = (ticari alacak + stok - ticari borç) / satış; stok ve borç son beş çeyreğin ortalaması (mevsim etkisi için)
  m = kira düşülmüş FAVÖK / satış
  k = m - ödenen vergi - ödenen faiz - bakım: büyümeden önce kalan nakit. Bakım yerine amortisman (kira amortismanı hariç) konur
Kendini fonlayan büyüme g* = k / (w - k): şirketin borçlanmadan yapabileceği yıllık reel ciro artışı. w <= k ise sınır yok (büyüme nakit getirir),
k <= 0 ise sıfır (yerinde sayarken bile nakit eksik).
kr = enflasyonu da sayan k: ticari alacak eksi borç TÜFE kadar erir (yerine koymak nakit ister, stok değerini korur), net borç da TÜFE kadar erir
  (faizin o kısmı aslında anapara ödemesidir): kr = k + e x net borç / satış - e x (alacak - borç) / satış; e = enflasyon / (1 + enflasyon).
  gr = kr / (w - kr): net borcu reel olarak artırmadan yapılabilecek reel büyüme. Döviz borcu TÜFE ile erimez; onlarda kr iyimserdir.
Yazarın ölçüsü: m < w. Geriye dönük sınama: 2024 sonundaki m, w ve k'ya göre gruplanan şirketlerin 2026/9'a kadar net borcu ve reel getirisi.
Girdi: temel/ham/isletme_sermayesi/girdi.csv (Evo); FAVÖK, kira ve evren cagkan_tarama ve fiyat_varlik'ten. Vergi iadesi artı sayılmaz.
"""
import numpy as np
import pandas as pd

import cagkan_tarama
import fiyat_varlik

HAM = fiyat_varlik.HAM
ERIME, ERIME24 = 1 - 3367.22 / 4368.35, 1 - 1859.38 / 2684.55   # Eylül 2025 -> Eylül 2026; Aralık 2023 -> Aralık 2024


def kendi(k, w):
    return np.where(k <= 0, 0.0, np.where(w <= k, np.inf, k / (w - k).where(w > k)))


def hesapla(holding=None):
    d = fiyat_varlik.hesapla(holding).join(pd.read_csv(HAM / "isletme_sermayesi/girdi.csv", index_col="kod"))
    g = pd.read_csv(HAM / "cagkan/deger_girdi.csv", index_col="kod")[["efk", "efk24"]]
    x = pd.DataFrame(cagkan_tarama.tara()[0]).set_index("k")[["favok_net", "kira_favok", "yat", "pd", "fd"]]
    if holding is not None:
        g = pd.concat([g, holding[["efk"]]])
        x = pd.concat([x, pd.DataFrame({"favok_net": holding.favok - holding.kira, "kira_favok": holding.kira, "yat": holding.yat})])
    d = d.join(g).join(x)
    d = d[(d.s26 > 0) & d.efk.notna()].copy()
    sifir = lambda c: d[c].fillna(0)
    d["nis"] = sifir("alacak") + sifir("stok") - sifir("borc")
    d["w"], d["m"] = d.nis / d.s26, d.favok_net / d.s26
    d["bakim"] = (d.f26 / 1e6 - d.efk - d.kira_favok).clip(lower=0)
    d["vergi_o"] = -sifir("vergi").clip(upper=0) / d.s26
    d["faiz_o"] = -(d.odenen_faiz.fillna(0) / 1e6).clip(upper=0) / d.s26
    d["k"] = d.m - d.vergi_o - d.faiz_o - d.bakim / d.s26
    d["g_kendi"] = kendi(d.k, d.w)
    d["kr"] = d.k + ERIME * (d.net_borc / 1e6 - sifir("alacak") + sifir("borc")) / d.s26
    d["gr"] = kendi(d.kr, d.w)
    d["g_gercek"] = ((d.s26 / d.s24) ** (1 / 1.75) - 1).where((d.s24 > 0) & d.fd24.isna())   # yıllık reel, 2024 -> 2026/9
    d["w24"] = (sifir("al24") + sifir("st24") - sifir("bo24")) / d.s24.where(d.s24 > 0)
    d["m24"] = d.f24 / 1e6 / d.s24.where(d.s24 > 0)
    d["k24"] = d.m24 + (sifir("v24").clip(upper=0) + sifir("i24").clip(upper=0)) / d.s24.where(d.s24 > 0) - (d.f24 / 1e6 - d.efk24).clip(lower=0) / d.s24.where(d.s24 > 0)
    d["kr24"] = d.k24 + ERIME24 * (d.nb24.fillna(0) - sifir("al24") + sifir("bo24")) / d.s24.where(d.s24 > 0)
    d["gr24"] = kendi(d.kr24, d.w24)
    d["bf24"] = d.nb24 / (d.f24 / 1e6).where(d.f24 > 0)
    d["borc_art"] = (d.net_borc / 1e6 - d.nb24) / d.s24.where(d.s24 > 0)      # net borç artışı / 2024 satışı
    return d


def grup(q):
    return pd.Series(dict(n=len(q), borc_artan=(q.borc_art > 0).mean(), borc_art=q.borc_art.median(), getiri=q.getiri.median(),
                          favok_koruyan=(q.favok_deg >= -0.1).mean()))


def main():
    d = hesapla()
    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
    print("sınanan", len(d), "| w ortanca", round(d.w.median(), 3), "| m ortanca", round(d.m.median(), 3), "| m < w", int((d.m < d.w).sum()),
          "| k <= 0", int((d.k <= 0).sum()), "| m < w ama k > 0", int(((d.m < d.w) & (d.k > 0)).sum()), "| kr <= 0", int((d.kr <= 0).sum()), "| w < 0", int((d.w < 0).sum()),
          "| w<0 ve k<=0", int(((d.w < 0) & (d.k <= 0)).sum()))
    e = d[d.fd24.isna() & d.w24.notna() & d.m24.notna() & d.borc_art.notna()]
    print("\nGeriye dönük (2024 sonu verisiyle grupla, 2026/9'a kadar bak; dövizle rapor edenler hariç)", len(e))
    print(pd.DataFrame({"m < w": grup(e[e.m24 < e.w24]), "m >= w": grup(e[e.m24 >= e.w24]), "k <= 0": grup(e[e.k24 <= 0]), "k > 0": grup(e[e.k24 > 0]),
                        "k<=0, büyüyen": grup(e[(e.k24 <= 0) & (e.s26 > e.s24)]), "k<=0, küçülen": grup(e[(e.k24 <= 0) & (e.s26 <= e.s24)]),
                        "kr <= 0": grup(e[e.kr24 <= 0]), "kr > 0": grup(e[e.kr24 > 0]), "büyüme > gr": grup(e[e.g_gercek > e.gr24]), "büyüme <= gr": grup(e[e.g_gercek <= e.gr24]),
                        "k>0, m<w": grup(e[(e.k24 > 0) & (e.m24 < e.w24)])}).T.round(3).to_string())
    s = ["sektor", "w", "m", "k", "kr", "g_kendi", "gr", "g_gercek", "borc_favok", "getiri"]
    aday = "FROTO NTGAZ CLEBI TBORG AKSA PCILT BASGZ YUNSA MAVI LOGO ARASE SUNTK EGPRO".split()
    print("\nKatman 1 listesi\n", d.reindex(aday)[s].round(3).to_string())
    print("\nKatman 2'de uyarısızlar\n", d[(d.getiri <= -.4) & d.is_saglam & d.dayanir][s].round(3).to_string())
    print("\nFiyatı düşmüş, işi sağlam ama kr <= 0:", " ".join(d[(d.getiri <= -.4) & d.is_saglam & (d.kr <= 0)].index))
    y = d[(d.kr <= 0) & (d.g_gercek > .1)].sort_values("g_gercek", ascending=False)
    print("\nReel %10'dan hızlı büyüyen, kr <= 0:", len(y), " ".join(y.index))


if __name__ == "__main__":
    main()
