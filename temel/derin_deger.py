"""Katman 11: derin değer sepeti adayları (çift iskonto). Kalite taramasından ayrı bir liste; alım önerisi değil, incelenecekler. Dosya üretmez.

    python3 temel/derin_deger.py

Temkinli net varlık [oranlar bizim]: nakit %100, ticari alacak %75, stok %50, öteki varlıklar (makine, bina, arsa, iştirak) %40, maddi olmayan ve kullanım hakkı 0; eksi
bütün yükümlülükler ve azınlık payı. 1. iskonto: piyasa değeri bunun yarısından az. 2. iskonto (teyit): FD / normal FAVÖK, sektör ortancasının yarısından az;
normal FAVÖK = 2023/3-2026/9 arası 15 çeyreğin reel ortalaması x 4 (yoksa, eksiyse ya da çeyreklerin yarısından çoğu eksiyse teyit yok: EUHOL'ün ortalaması tek çeyrekten geliyor). Erime: ana ortaklık özkaynağının 2023/12-2026/9 yıllık reel değişimi.
Girdi: katman_veri.bilanco() (bilanço, sektör, temettü), katman/pay.csv (30.12.2026 fiyatı ve pay sayısı), bayes/favok_ceyrek.csv, guvenlik/ozkaynak.csv, sermaye_yapisi/bedelli.csv.
Bakılmayanlar, elle: denetçi görüşü, ilişkili taraf alacağı, imtiyazlı pay, dava. Dövizle rapor edenlerde erime TL'ye çevrim yüzünden yanıltır (işaretli).
"""
import pandas as pd

import katman_veri
from fiyat_varlik import HAM, piyasa_degeri

ORAN = {"nakit": 1.0, "tic_alacak": .75, "stok": .5}
OTEKI = .40


def oku(ad):
    return pd.read_csv(HAM / ad, index_col="kod")


def hesapla():
    d = katman_veri.bilanco().rename(columns={"temettu_yil": "temettu_yil_5y"}).join(piyasa_degeri()).dropna(subset=["aktif", "ozk", "ana_ozk", "piyasa_degeri"])
    d = d[d.sektor.notna()].copy()   # aracı kurumlar yok: kasadaki para müşterinin
    s = d[["nakit", "tic_alacak", "stok", "modv", "kullanim_hakki", "azinlik_ozk", "net_borc"]].fillna(0)
    d["nvd"] = sum(s[k] * v for k, v in ORAN.items()) + OTEKI * (d.aktif - s[["nakit", "tic_alacak", "stok", "modv", "kullanim_hakki"]].sum(axis=1)) - (d.aktif - d.ozk) - s.azinlik_ozk
    d["pd_nvd"], d["pddd"] = d.piyasa_degeri / d.nvd.where(d.nvd > 0), d.piyasa_degeri / d.ana_ozk.where(d.ana_ozk > 0)
    q = oku("bayes/favok_ceyrek.csv").drop(columns="q224")
    d["nf"] = (q.mean(axis=1) * 4e6).where((q.notna().sum(axis=1) >= 12) & ((q > 0).sum(axis=1) >= q.notna().sum(axis=1) / 2)).reindex(d.index)
    d["fd_nf"] = ((d.piyasa_degeri + s.net_borc + s.azinlik_ozk) / d.nf.where(d.nf > 0))
    c = d.fd_nf.where(d.fd_nf > 0)   # ortanca alınıyor, uçlar sonucu bozmaz
    d["sektor_c"] = c.groupby(d.sektor).transform("median").where(c.groupby(d.sektor).transform("count") >= 5, c.median()).clip(upper=c.median())   # beşten az şirketli sektörde bütün şirketler; sektörün kendisi pahalıysa borsanın ortancası
    o = oku("guvenlik/ozkaynak.csv").reindex(d.index)
    d["erime"] = (o.o26 / o.o23.where(o.o23 > 0)).where(o.o26 > 0) ** (1 / 2.75) - 1
    d["son4"] = q[["q254", "q261", "q262", "q263"]].sum(axis=1, min_count=4).reindex(d.index)
    d["bedelli_yil"] = oku("sermaye_yapisi/bedelli.csv")[[f"b{i}" for i in range(22, 27)]].notna().sum(axis=1).reindex(d.index).fillna(0).astype(int)
    d["doviz"] = d.index.isin(oku("fiyat_varlik/girdi.csv").fd24.dropna().index)
    d["borc_f"] = s.net_borc / d.nf.where(d.nf > 0)
    return d


def main():
    pd.set_option("display.width", 220)
    pd.set_option("display.max_rows", 200)
    d = hesapla()
    print("şirket", len(d), "| PD/DD < 1:", int((d.pddd < 1).sum()), "| PD/DD < 0,5:", int((d.pddd < .5).sum()), "| temkinli net varlığı artı", int((d.nvd > 0).sum()),
          "| piyasa değeri temkinli net varlıktan az", int((d.pd_nvd < 1).sum()), "| yarısından az", int((d.pd_nvd < .5).sum()))
    a = d[d.pd_nvd < .5].copy()
    a["teyit"] = a.fd_nf < .5 * a.sektor_c
    print("özkaynağı reel eriyen", int((a.erime < 0).sum()), "/", int(a.erime.notna().sum()), "| çift iskontolu", int(a.teyit.sum()), "| normal FAVÖK'ü eksi ya da yok", int((~(a.nf > 0)).sum()),
          "| gayrimenkul", int((a.sektor == "Gayrimenkul").sum()))
    s = ["sektor", "pddd", "pd_nvd", "fd_nf", "sektor_c", "erime", "borc_f", "bedelli_yil", "temettu_yil_5y", "doviz"]
    print("\nÇift iskontolular\n", a[a.teyit].sort_values("pd_nvd")[s].round(2).to_string())
    print("\nYalnız varlık iskontosu olanlar\n", a[~a.teyit].sort_values("pd_nvd")[s].round(2).to_string())
    y = d[(d.pd_nvd >= .5) & (d.pd_nvd < 1)].sort_values("pd_nvd")
    print("\nPiyasa değeri temkinli net varlığın altında ama yarısının üstünde:", " ".join(y.index))
    print("bunlardan özkaynağı eriyen:", " ".join(y[y.erime < 0].index), "| son 12 ay FAVÖK'ü eksi:", " ".join(y[y.son4 < 0].index))
    print("PD/DD < 0,5 olup temkinli net varlığı eksi", int(((d.pddd < .5) & (d.nvd <= 0)).sum()), "/", int((d.pddd < .5).sum()))


if __name__ == "__main__":
    main()
