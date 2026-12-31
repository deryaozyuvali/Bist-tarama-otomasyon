"""Katman 10 sınaması: uzak yılların değerdeki payı ve tarihsel çarpanın terminal çarpan olarak tutarlılığı. Dosya üretmez, ekrana yazar.

    python3 temel/terminal_deger.py

Tutarlı FD/FAVÖK = (serbest nakit akışı / FAVÖK) x (1 + g) / (K - g). K ve g reel; K = %10, g = 0 Adil Değer Excel'inin DCF varsayımı, %7 ve %3 katman 1'inki.
Girdi: temel/ham/guvenlik/carpan_yil_sonu.csv (yıl sonlarındaki FD/FAVÖK'ün ortancası; beş yıldan az olan sayılmaz), fiyat_varlik.hesapla().
"""
import pandas as pd

import fiyat_varlik


def carpan(k, g):
    return (1 + g) / (k - g)


def main():
    pd.set_option("display.width", 200)
    n1 = sum(100 * 1.035 ** i / 1.107 ** i for i in range(1, 11))
    tv = 100 * 1.035 ** 10 * 1.02 / (.094 - .02)
    print("yazarın örneği: %3,5 büyüme varsayılırsa ilk on yıl", round(n1), "| terminal bugüne", round(tv / 1.107 ** 10), "| AOSM %10,7 kalırsa terminal", round(100 * 1.035 ** 10 * 1.02 / (.107 - .02) / 1.107 ** 10))
    print("\nsonsuza kadar g büyüyen nakit akışında ilk 10 / 20 / 30 yılın değerdeki payı")
    for k, g in ((.07, .03), (.07, 0), (.10, .03), (.10, 0)):
        print(f"  K %{k * 100:.0f} g %{g * 100:.0f}: çarpan {carpan(k, g):.1f} |", *(f"{1 - ((1 + g) / (1 + k)) ** n:.0%}" for n in (10, 20, 30)))
    d = fiyat_varlik.hesapla()
    h = pd.read_csv(fiyat_varlik.HAM / "guvenlik/carpan_yil_sonu.csv", index_col="kod").filter(regex="^e")
    h = h.where(h > 0)
    d["fd"] = h.median(axis=1).where(h.notna().sum(axis=1) >= 5).reindex(d.index)
    d = d[(d.f26 > 0) & (d.fd > 0)].copy()
    d["cev"] = d.fcf / d.f26
    d["cev"] = d.cev.clip(-1, 1)
    print("\nşirket", len(d), "| FAVÖK'ün nakde dönen payı: ortanca", round(d.cev.median(), 2), "| artı olanlar", int((d.cev > 0).sum()), "ortanca", round(d.cev[d.cev > 0].median(), 2),
          "| tarihsel ortanca FD/FAVÖK", round(d.fd.median(), 1))
    for k, g in ((.10, 0), (.07, .03)):
        d["gerek"] = d.fd / carpan(k, g)
        a = d[d.cev > 0]
        print(f"K %{k * 100:.0f} g %{g * 100:.0f}: tarihsel çarpanın istediği nakde dönüş, ortanca {d.gerek.median():.2f} | FAVÖK'ün tamamından fazlasını isteyen {(d.gerek > 1).sum()} | bugünkü dönüşü yeten {(d.cev >= d.gerek).sum()}",
              f"| tutarlı çarpan / tarihsel (nakdi artı olanlar) ortanca {(a.cev * carpan(k, g) / a.fd).median():.2f}")
    d["tutarli"] = d.cev * carpan(.10, 0)
    print("\nTarihsel çarpanı bugünkü nakde dönüşle tutarlı (K %10, g 0):", " ".join(d[d.cev >= d.fd * .1].sort_values("fd").index))
    print(d.reindex(["FROTO", "NTGAZ", "CLEBI", "TBORG", "TCELL", "BIMAS", "MGROS", "AKSA", "MAVI", "LOGO"])[["fd", "cev", "tutarli"]].round(2).to_string())


if __name__ == "__main__":
    main()
