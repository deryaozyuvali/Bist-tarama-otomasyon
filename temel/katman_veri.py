"""Katmanlı metodolojinin tek veri kaynağı: nakit, borç, bilanço, kâr ve şirket listesi.

    python3 temel/katman_veri.py            # kaç şirket ölçülebiliyor, ekrana yazar

Nakit rakamları şirket raporlarına göre düzeltilmiş çalışmadan gelir (ham/cagkan/, kullanıcının kararı): o çalışmadan yalnız rakamlar ve düzeltmeler alınır; seçim kuralı, çarpan sınırı,
enflasyon beklentisi, iştirak ve "diğer borç" eklemesi alınmaz.
  fcf (son 12 ay), yatırım, kira, kira borcu, net borç (faizli ortak kredileri dahil), kira sonrası FAVÖK: cagkan_tarama.tara() (duzeltme.csv, ortak_kredisi.csv, elle girilenler)
  fcf25, fcf24: 2025/9'da ve 2024/9'da biten 12 aylar (deger_girdi.csv); fcf_dusulen: işletme nakdine karışan fon alım satımı ve finansmana yazılmış kart komisyonu, yıllık ortalama
  holding adlı 21 işletme: ham/katman/holding.csv (holding_isletme.py); fcf25 ve fcf24 takvim yılı
Düzeltilmiş rakamı olmayan şirkette (MEGAP; KRDMA ve KRDMB'de KRDMD'ninki alınır) Evo'nun tablosu kullanılır.
ham/katman/ (Evo; mn TL, 2026/9 alım gücüyle; dövizle rapor edende o günün kuruyla):
  bilanco.csv      son bilanço            gelir.csv        son 12 ay ve 2024, 2025 (FAVÖK, amortisman, brüt kâr, faaliyet gideri, satış)
  nakit.csv        c: işletme nakdi, y: duran varlık ve yatırım amaçlı gayrimenkul alımı, k: kira ödemesi; 24, 25: yıllık, 259 ve 26: dokuz aylık
  nakit_10yil.csv  2016-2023, c: işletme nakdi, y: yatırım + kira          gelir_10yil.csv  s: satış 2016-2025, k: ana ortaklık kârı 2016-2023 (2016-2021 o yılın parasıyla)
  sirket.csv       ad, sektör, para birimi, ödenen faiz (son 12 ay), 2022'den beri temettü ödenen yıl sayısı
  doviz.csv        dövizle rapor edenler, mn dolar ya da euro: n: net borç, h: temettü + geri alım + sermaye girişi (hissedar_nakdi.py), n26tl: 2026/9 net borcu TL
Serbest nakit = işletme nakdi - yatırım - kira.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

import cagkan_tarama
import holding_isletme

HAM = Path(__file__).resolve().parent / "ham/katman"
FINANS = {"Bankacılık", "Sigorta", "Emeklilik", "Faktoring", "Finansal Kiralama", "Tasarruf Finansman", "Varlık Yönetimi", "Aracı Kurum", "Menkul Kıymet Yat. Ort.", "Girişim Sermayesi Yat. Ort."}
ISLETEN_HOLDING = holding_isletme.SIRKET   # adında ya da sektöründe holding olup kendi işini yapanlar (kullanıcının kararıyla içeride)


def _kur():
    x = pd.read_csv(HAM / "doviz.csv", index_col="kod")
    return (x.n26tl / x.n26)[x.n26.abs() > 5].groupby(x.pb).median().to_dict()


KUR = _kur()   # 2026/9 bilanço kuru


def oku(ad):
    return pd.read_csv(HAM / ad, index_col="kod")


def evren():
    """İşletme şirketleri: finans ve sahip olduğu paylarla değerlenen holdingler dışarıda. Gayrimenkul içeride, sektöründen tanınır."""
    s = oku("sirket.csv")
    h = (s.sektor == "Holding") | s.unvan.str.contains("Holding", case=False)
    return s[~s.sektor.isin(FINANS) & s.sektor.notna() & (~h | s.index.isin(ISLETEN_HOLDING))]


def bilanco():
    """Son bilanço, TL. Holding ve gayrimenkul dahil, finans hariç."""
    b, s = oku("bilanco.csv"), oku("sirket.csv")
    b = b.join(s[["sektor", "temettu_yil"]])
    b = b[~b.sektor.isin(FINANS)]
    para = [c for c in b.columns if c not in ("ay", "sektor", "temettu_yil")]
    b[para] *= 1e6
    x = duzeltilmis().net_borc.dropna() * 1e6
    k = b.index.intersection(x.index)
    b.loc[k, "net_borc"] = x[k]
    return b


@lru_cache
def duzeltilmis():
    """Raporlara göre düzeltilmiş nakit ve borç, mn TL"""
    o = pd.DataFrame(cagkan_tarama.tara()[0]).set_index("k")
    g = pd.read_csv(HAM.parent / "cagkan/deger_girdi.csv", index_col="kod").reindex(o.index)
    d = o[["fcf", "cfo", "yat", "kira", "net_borc", "favok_net", "kira_favok"]].astype(float).assign(kira_borcu=o.borc, fcf25=g.fcf25, fcf24=g.fcf24, efk=g.efk, efk24=g.efk24,
                                                                                    fcf_dusulen=g.fcf_fon.fillna(0) + g.fcf_komisyon.fillna(0))
    d.loc["DOCO", ["efk", "efk24"]] *= cagkan_tarama.m.EUR_TL
    for k in ("KRDMA", "KRDMB"):
        d.loc[k] = d.loc["KRDMD"]
    h = holding_isletme.oku()
    h = pd.DataFrame({"fcf": h.fcf26, "cfo": h.fcf26 + h.yat + h.kira, "yat": h.yat, "kira": h.kira, "net_borc": h.net_borc, "kira_borcu": h.kira_borcu, "favok_net": h.favok - h.kira, "kira_favok": h.kira,
                      "fcf25": h.fcf25, "fcf24": h.fcf24, "efk": h.efk, "fcf_dusulen": h.fon})
    return pd.concat([d, h])


def takvim():
    """2023, 2024, 2025 takvim yılının düzeltilmiş serbest nakdi (on yıllık bakış için)"""
    z, r = cagkan_tarama.m.z, cagkan_tarama.m.oku()[0]
    s = cagkan_tarama.m.sayi
    kira = cagkan_tarama.m.duzelt(cagkan_tarama.csv_oku(cagkan_tarama.KIRA), "kira")
    h = holding_isletme.oku()
    d = pd.DataFrame({k: {y: np.nan if s(x[f"cfo_fy{y}"]) is None else z(s(x[f"cfo_fy{y}"])) - abs(z(s(x[f"yat_fy{y}"]))) - abs(z(s(kira.get(k, {}).get(f"kira_fy{y}")))) for y in (23, 24, 25)} for k, x in r.items()}).T
    d.loc[h.index, 24], d.loc[h.index, 25] = h.fcf24, h.fcf25
    return d


def tablo():
    """Evrendeki her şirket için nakit ve kâr ölçüleri, mn TL"""
    e = evren()
    n, g, x = oku("nakit.csv").reindex(e.index), oku("gelir.csv").reindex(e.index), duzeltilmis().reindex(e.index)
    d = e[["unvan", "sektor", "pb", "odenen_faiz", "temettu_yil"]].join(x)
    y = n.filter(regex="^[yk]").abs().fillna(0)
    evo = pd.DataFrame({"cfo": n.cttm, "yat": y.y26 + y.y25 - y.y259, "kira": y.k26 + y.k25 - y.k259, "fcf25": n.c25 - y.y25 - y.k25, "fcf24": n.c24 - y.y24 - y.k24, "fcf_dusulen": 0.0, "kira_borcu": 0.0,
                        "efk": g.f26 - g.am26.fillna(0), "efk24": g.f24 - g.am24.fillna(0)})
    evo["fcf"], evo["favok_net"], evo["kira_favok"] = evo.cfo - evo.yat - evo.kira, g.f26 - evo.kira, evo.kira
    d["kaynak"] = np.where(d.fcf.notna(), "düzeltilmiş", "Evo")
    yok = d.index[d.fcf.isna()]
    d.loc[yok, evo.columns] = evo.loc[yok]
    d["fcf_ort"] = d[["fcf", "fcf25", "fcf24"]].mean(axis=1) - d.fcf_dusulen   # geçmişi kısa olanda elde olan dönemler
    d["fcf_son"] = d.fcf - d.fcf_dusulen
    # amortismanı Evo'da boş ya da eksi olanın 2024 FAVÖK'ü eksiktir: işinin yönü ölçülmez
    d["amortisman_yok"] = ~(g.am26 >= 0) | ~(g.am24 >= 0)
    d["f26"], d["f24"], d["satis"] = g.f26, g.f24, g.satis26
    return d.join(gecmis(d))


def gecmis(d):
    """On yılın nakdi, satışa oranla (enflasyon gerektirmez). 2016-2022 Evo'nun yıllık tabloları, 2023-2025 düzeltilmiş (yoksa Evo)."""
    n, g, m = (oku(a).reindex(d.index) for a in ("nakit_10yil.csv", "gelir_10yil.csv", "nakit.csv"))
    t = takvim().reindex(d.index)
    f = pd.DataFrame({y: n[f"c{y}"] - n[f"y{y}"].abs().fillna(0) for y in range(16, 24)})
    for y in (24, 25):
        f[y] = m[f"c{y}"] - m[f"y{y}"].abs().fillna(0) - m[f"k{y}"].abs().fillna(0)
    for y in (23, 24, 25):
        f[y] = t[y].fillna(f[y])
    s = pd.DataFrame({y: g[f"s{y}"] for y in range(16, 26)})
    f, s = f.where(s > 0), s.where(s > 0)
    m = (f / s).clip(-1, 1)
    r = pd.DataFrame({"yil_olculen": f.notna().sum(axis=1), "yil_arti": (f > 0).sum(axis=1), "marj_10": m.mean(axis=1)})
    r["fcf_10"] = (r.marj_10 * pd.concat([s[24], s[25], d.satis], axis=1).mean(axis=1)).where(r.yil_olculen >= 7)
    return r


if __name__ == "__main__":
    d = tablo()
    print("evren", len(d), "| nakdi ölçülen", int(d.fcf.notna().sum()), "| düzeltilmiş", int((d.kaynak == "düzeltilmiş").sum()), "| üç dönem de", int(d[["fcf", "fcf25", "fcf24"]].notna().all(axis=1).sum()),
          "| amortismanı eksik", " ".join(d[d.amortisman_yok & d.f26.notna()].index))
    print("on yılı ölçülebilen (en az 7 yıl)", int((d.yil_olculen >= 7).sum()))
