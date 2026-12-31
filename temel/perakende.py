"""Katman 6 sınaması: gıda perakendecilerinde işletme sermayesi, büyüme, marj, yatırım. Dosya üretmez, ekrana yazar.

    python3 temel/perakende.py

Girdi: temel/ham/perakende/girdi.csv (Evo, mn TL; 2017-2025 yıllık, 2026/9 son 12 ay; 2022'den itibaren TMS 29, 2026/9 alım gücüyle; öncesi nominal,
bu yüzden 2021 ile 2022 arasında yıllar karşılaştırılmaz). nis = ticari alacak + stok - ticari borç, dönem sonu; isd = nakit akışındaki işletme sermayesi satırı.
marj = (FAVÖK - kira ödemesi) / satış. SOKM 2018'de halka açıldı.
"""
import pandas as pd

import bilesik_getiri
import fiyat_varlik


def main():
    r = pd.read_csv(fiyat_varlik.HAM / "perakende/girdi.csv")
    r["kira"] = r.kira.fillna(0)
    for ad, x in (("nis", r.nis), ("marj", r.f + r.kira), ("yatirim", -r.cx)):
        r[ad + "_o"] = x / r.s * 100
    pd.set_option("display.width", 200)
    for ad in ("nis_o", "marj_o", "yatirim_o"):
        print("\n", ad, "(satışın yüzdesi)\n", r.pivot(index="kod", columns="yil", values=ad).round(1).to_string())
    print("\nreel satış, 2022 = 100\n", (r[r.yil >= 2022].pivot(index="kod", columns="yil", values="s").T / r[r.yil == 2022].set_index("kod").s * 100).T.round(0).to_string())
    for a, b in ((2017, 2021), (2022, 2026)):
        g = r[r.yil.between(a, b)].groupby("kod")[["isd", "cfo"]].sum()
        print(f"\n{a}-{b} işletme nakdinin işletme sermayesinden gelen payı", (g.isd / g.cfo).round(2).to_dict())
    s = r[r.yil == 2026].set_index("kod")
    print("marj 1 puan düşerse kira sonrası FAVÖK değişimi", (-s.s * 0.01 / (s.f + s.kira)).where(s.f + s.kira > 0).round(2).to_dict())
    print("ödenen faiz / FAVÖK", (-s.faiz / s.f).round(2).to_dict())
    x = (1 + bilesik_getiri.getiriler()).prod(axis=1)
    print("2016-2026 reel kat (temettü dahil)", x.reindex(sorted(set(r.kod))).round(2).to_dict())


if __name__ == "__main__":
    main()
