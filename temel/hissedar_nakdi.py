"""Katman 14 sınaması: hissedara kalan nakit (yazarın hSNA'sı, net borçlanma olmadan). Dosya üretmez, ekrana yazar.

    python3 temel/hissedar_nakdi.py

Yazarın kısa yolu: net borçtaki azalış + ödenen temettü + pay geri alımı - ortaklardan alınan para (bedelli, halka arz).
Rakamlar 2026/9 alım gücüyle olduğu için sonuç reeldir: borçlunun borcu enflasyonla erir (artı), nakdi olanın nakdi erir (eksi). Yani nominal faiz değil reel faiz düşülmüş olur.
Pencereler: 2023, 2024, 2025, son 12 ay (2025/9 -> 2026/9). ort = son üç pencerenin ortalaması (nakit yöntemindeki gibi).
Değer = ort / %7; net borç ayrıca düşülmez, faiz zaten düşülmüştür. Evo'nun net borcu kiraları da sayar: yeni kira borcu da eksi yazılır.
Sınırlar: şirket alımı, uzun vadeli fona geçen para ve kur farkı da net borcu değiştirir. Dövizle rapor edenler kendi parasıyla hesaplanır (ham/katman/doviz.csv), sınamada yok. Bedelli parası Evo'nun nakit akışında yoksa hissedara kalan olduğundan yüksek çıkar (suphe).
Girdi: temel/ham/hissedar_nakdi/akim.csv (n: net borç, h: temettü + geri alım (eksi) + sermaye artışı (artı), o ve a: ödenen, alınan faiz) ve gecmis.csv (n22, h23); mn TL.
"""
import numpy as np
import pandas as pd

import isletme_sermayesi
import katman_veri
from fiyat_varlik import HAM, TUFE_2024, piyasa_degeri

TUFE_BILANCO = 4368.35
KE = .07


def akim():
    a = pd.read_csv(HAM / "hissedar_nakdi/akim.csv", index_col="kod").join(pd.read_csv(HAM / "hissedar_nakdi/gecmis.csv", index_col="kod"))
    x = katman_veri.oku("doviz.csv")
    a = a.reindex(a.index.union(x.index))
    kur = x.pb.map(katman_veri.KUR)
    for c in ("n23", "n24", "n259", "n25", "n26", "h24", "h25", "h26"):   # dövizle rapor eden: kendi parasıyla, bugünkü kurla
        a.loc[x.index, c] = x[c] * kur
    h = a[["h23", "h24", "h25", "h26"]].fillna(0)
    a["s23"], a["s24"] = a.n22 - a.n23 - h.h23, a.n23 - a.n24 - h.h24
    a["s25"], a["s26"] = a.n24 - a.n25 - h.h25, a.n259 - a.n26 - h.h26
    a["ort_h"] = a[["s24", "s25", "s26"]].mean(axis=1, skipna=False)
    b = pd.read_csv(HAM / "sermaye_yapisi/bedelli.csv", index_col="kod").reindex(a.index)
    a["suphe"] = ((b.b24.notna() & ~(h.h24 > 0)) | (b.b25.notna() & ~(h.h25 > 0)) | (b.b26.notna() & ~(h.h26 > 0)))   # bedelli yapmış ama nakit akışında para girişi görünmüyor
    return a


def dortte(d, s, n=4):
    q = pd.qcut(d[s], n, labels=False, duplicates="drop") + 1
    return d.groupby(q).agg(n=("getiri", "size"), olcu=(s, "median"), getiri=("getiri", "median"), cok_kayip=("getiri", lambda x: (x < -.75).mean()), kazanan=("getiri", lambda x: (x > 0).mean()),
                            bedelli=("bedelli_sonra", "mean")).round(3)


def main():
    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
    d = isletme_sermayesi.hesapla().join(akim().drop(columns=["n24", "n26"]).rename(columns=lambda c: c.replace("s2", "hs2"))).join(pd.read_csv(HAM / "katman/pay.csv", index_col="kod").pay_mn)
    b = pd.read_csv(HAM / "sermaye_yapisi/bedelli.csv", index_col="kod")
    d["bedelli_sonra"] = d.index.isin(b[b.b25.notna() | b.b26.notna()].index)
    d["pd26"] = piyasa_degeri().reindex(d.index) / 1e6
    d["ndy"] = (d.net_borc / 1e6 / d.pd26)
    e = d[d.ort_h.notna()]
    print("şirket", len(e), "| üç yılın FCF'si artı", int((e.fcf_ort > 0).sum()), "| bunların hissedara kalanı eksi", int(((e.fcf_ort > 0) & (e.ort_h <= 0)).sum()),
          "| FCF eksi ama hissedara kalan artı", int(((e.fcf_ort <= 0) & (e.ort_h > 0)).sum()), "| şüpheli bedelli", int(e.suphe.sum()))
    e = e.assign(kayip=e.fcf_ort - e.ort_h)
    q = e[e.fcf_ort > 0]
    s = pd.cut(q.borc_favok, [-99, 0, 1, 2, 4, 999], labels=["net nakit", "0-1", "1-2", "2-4", "4+"])
    print("\nFCF'si artı olanlarda, net borç / FAVÖK'e göre: hissedara kalan / FCF ortancası, eksi olanların payı")
    print(q.assign(o=q.ort_h / q.fcf_ort).groupby(s, observed=True).agg(n=("o", "size"), oran=("o", "median"), eksi=("ort_h", lambda x: (x <= 0).mean())).round(2))
    t = d[d.fd24.isna() & d.hs24.notna() & d.hs23.notna() & d.fcf24.notna() & d.getiri.notna() & (d.nb24.notna())].copy()
    p24 = pd.read_csv(HAM / "fiyat_varlik/girdi.csv", index_col="kod").p24
    t["pd24"] = p24.reindex(t.index) * t.pay_mn * TUFE_BILANCO / TUFE_2024
    t = t[t.pd24 > 0]
    t["v_h"], t["v_fcf"], t["v_h1"] = (t.hs23 + t.hs24) / 2 / t.pd24, t.fcf24 / t.pd24, t.hs24 / t.pd24
    t["v_fd"] = t.fcf24 / (t.pd24 + t.nb24).where(t.pd24 + t.nb24 > 0)
    print("\n2024 sonu -> 2026 sonu, dörtte birler (1: en düşük verim)", len(t), "| hepsi ortanca", round(t.getiri.median(), 3))
    for ad, k in (("hissedara kalan (2023-24 ort.) / piyasa değeri", "v_h"), ("hissedara kalan 2024 / piyasa değeri", "v_h1"), ("FCF 2024 / piyasa değeri", "v_fcf"), ("FCF 2024 / firma değeri", "v_fd")):
        x = t[t[k].notna()]
        print("\n" + ad, "| sıra korelasyonu", round(x[k].rank().corr(x.getiri.rank()), 3)); print(dortte(x, k))
    c = pd.DataFrame({"FCF+, hissedar+": (t.fcf24 > 0) & (t.hs24 > 0), "FCF+, hissedar-": (t.fcf24 > 0) & (t.hs24 <= 0), "FCF-, hissedar+": (t.fcf24 <= 0) & (t.hs24 > 0), "FCF-, hissedar-": (t.fcf24 <= 0) & (t.hs24 <= 0)})
    print("\n2024'te"); print(pd.DataFrame({k: dict(n=int(m.sum()), getiri=t.getiri[m].median(), cok_kayip=(t.getiri[m] < -.75).mean(), bedelli=t.bedelli_sonra[m].mean(), favok=t.favok_deg[m].median()) for k, m in c.items()}).T.round(3))
    o = e[e.fd24.isna() & (-e[["h24", "h25", "h26"]].fillna(0).mean(axis=1) > .1 * e.f26.clip(lower=0) / 1e6) & (e.f26 > 0)]
    o = o.assign(odeme=-o[["h24", "h25", "h26"]].fillna(0).mean(axis=1))
    o["karsilik"] = o.ort_h / o.odeme
    x = o[o.karsilik < 1]
    print("\nTemettüsü ve geri alımı FAVÖK'ünün %10'unu geçenler (3 yıl ort.)", len(o), "| hissedara kalanı ödediğine yetmeyen", len(x), "| bunların net borçlusu", int((x.net_borc > 0).sum()))
    print("yetmeyen, net borçlu:", " ".join(f"{k} {v:.2f}" for k, v in x[x.net_borc > 0].karsilik.sort_values().items()))
    y = pd.read_csv(HAM / "bilesik/yil_sonu.csv", index_col="kod")
    z = d[d.fd24.isna() & d.hs23.notna()].join(y[["y23", "y24"]]).dropna(subset=["y23", "y24"])
    z["r24"], z["v"] = z.y24 / z.y23 / (TUFE_2024 / 1859.38) - 1, z.hs23 / (z.y23 * z.pay_mn * TUFE_BILANCO / 1859.38)
    print("\n2023 hissedara kalan / piyasa değeri -> 2024 reel getirisi", len(z)); print(z.groupby(pd.qcut(z.v, 4, labels=False) + 1).agg(n=("v", "size"), v=("v", "median"), r24=("r24", "median")).round(3))
    e = e.assign(hv=e.ort_h / KE / e.pd26)
    e["ana"] = e.getiri.le(-.4) & e.is_saglam.fillna(False).astype(bool)
    print("\nDüşen ve sağlam (katman 2)"); print(e[e.ana][["pd26", "borc_favok", "fcf_ort", "hs24", "hs25", "hs26", "ort_h", "hv", "suphe"]].sort_values("hv", ascending=False).round(2).to_string())


if __name__ == "__main__":
    main()
