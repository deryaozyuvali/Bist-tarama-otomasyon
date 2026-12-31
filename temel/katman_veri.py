"""Katmanlı metodolojinin tek veri kaynağı: bilanço, nakit akışı, kâr ve şirket listesi. Yalnız bu çalışma için Evo'dan çekilen tablolar ve şirketlerin KAP tabloları kullanılır;
Çağkan ve adil değer çalışmalarının verisi, düzeltmesi ve varsayımı buraya girmez (kullanıcının talimatı).

    python3 temel/katman_veri.py KLASOR     # KAP arşivinden (kap_rapor.py ac KLASOR) ham/katman/kap_ek.csv üretir
    python3 temel/katman_veri.py            # kaç şirket ölçülebiliyor, ekrana yazar

ham/katman/ (mn TL, 2026/9 alım gücüyle; dövizle rapor edende o günün kuruyla):
  bilanco.csv      son bilanço            gelir.csv        son 12 ay ve 2024, 2025 (FAVÖK, amortisman, brüt kâr, faaliyet gideri, satış)
  nakit.csv        c: işletme nakdi, y: duran varlık ve yatırım amaçlı gayrimenkul alımı, k: kira ödemesi; 24, 25: yıllık, 259 ve 26: dokuz aylık
  nakit_10yil.csv  2016-2023, c: işletme nakdi, y: yatırım + kira          gelir_10yil.csv  s: satış 2016-2025, k: ana ortaklık kârı 2016-2023 (2016-2021 o yılın parasıyla)
  sirket.csv       ad, sektör, para birimi, ödenen faiz (son 12 ay), 2022'den beri temettü ödenen yıl sayısı
  kap_ek.csv       c, y, k: 2025/9'un ilk yayımlanan tablosu (o günün parasıyla); kira_borcu: 2026/9 bilançosu; b24, b25, b26 ve g24, g25, g26: işletme nakdindeki "diğer borçlardaki artış" ve
                   yatırım bölümündeki "diğer" satırı (2024, 2025, son 12 ay; 2026/9 alım gücü)
  doviz.csv        dövizle rapor edenler, mn dolar ya da euro: n: net borç, c, y, k: nakit akışı (26: son 12 ay), h: temettü + geri alım + sermaye girişi, n26tl: 2026/9 net borcu TL
Serbest nakit = işletme nakdi - yatırım - kira. Son 12 ay = 2026/9 + 2025 - 2025/9. Şirketler 2025/9 rakamını bir yıl sonra yeniden sınıflayabiliyor, 2025 yıllık raporu ise eski hâliyle kalıyor;
bu yüzden 2025/9 ilk yayımlanan tablodan alınır; o tablo yoksa ya da yıllık raporla tutmuyorsa Evo'dan.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HAM = Path(__file__).resolve().parent / "ham/katman"
FINANS = {"Bankacılık", "Sigorta", "Emeklilik", "Faktoring", "Finansal Kiralama", "Tasarruf Finansman", "Varlık Yönetimi", "Aracı Kurum", "Menkul Kıymet Yat. Ort.", "Girişim Sermayesi Yat. Ort."}
# adında ya da sektöründe holding olup kendi işini yapanlar (kullanıcının kararıyla içeride)
ISLETEN_HOLDING = "ALARK ATSYH AVHOL BERA BLCYT COSMO DEVA ECOGR ENDAE GRTHO ISBIR IZINV MOGAN NTHOL OSTIM OTTO PETKM POLHO RALYH TAVHL TKFEN".split()
TUFE_2025_9, TUFE_2025_12, TUFE_2026_9 = 3367.22, 3513.87, 4368.35
YATIRIM_DIGERDE = ["ARASE", "ENJSA"]   # elektrik dağıtımı, KAP tablosundan: şebeke tahsilatı işletme nakdinde, şebeke yatırımı yatırım bölümünün "diğer" satırında
ORTAK_BORCU = ["DITAS"]   # KAP tablosundan: 2025/9 raporunda finansmanda "ilişkili taraflardan alınan borç" olan para sonraki raporlarda işletme nakdinde "diğer borçlar"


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
    return b


def tablo():
    """Evrendeki her şirket için nakit ve kâr ölçüleri, mn TL"""
    e = evren()
    n, g, k = oku("nakit.csv").reindex(e.index), oku("gelir.csv").reindex(e.index), oku("kap_ek.csv").reindex(e.index)
    d = e[["unvan", "sektor", "pb", "odenen_faiz", "temettu_yil"]].copy()
    dov, c = d.pb.isin(["USD", "EUR"]), TUFE_2026_9 / TUFE_2025_9
    ilk = k.c.notna() & ~dov
    n[["y24", "y25", "y259", "y26"]] = n[["y24", "y25", "y259", "y26"]].abs().fillna(0)
    n[["k24", "k25", "k259", "k26"]] = n[["k24", "k25", "k259", "k26"]].abs().fillna(0)
    tasan = lambda y, q: (y > 1.02 * n.y25 + 1) | (q > 1.02 * n.k25 + 1)   # dokuz ayın yatırımı ya da kirası yıllıktan büyük olamaz: o tablo yıllık raporla aynı sınıflamada değil
    ilk &= ~(tasan(k.y * c, k.k * c) & ~tasan(n.y259, n.k259))
    c259, y259, k259 = n.c259.where(~ilk, k.c * c), n.y259.where(~ilk, k.y * c), n.k259.where(~ilk, k.k * c)
    d["kaynak"] = np.where(ilk, "ilk rapor", "Evo")
    d["c26"] = (n.c26 + n.c25 - c259).where(~dov, n.cttm)
    d["yat"], d["kira"] = (n.y26 + n.y25 - y259).clip(lower=n.y26), (n.k26 + n.k25 - k259).clip(lower=n.k26)
    d["fcf"] = d.c26 - (n.y26 + n.y25 - y259) - (n.k26 + n.k25 - k259)
    d["fcf25"], d["fcf24"] = n.c25 - n.y25 - n.k25, n.c24 - n.y24 - n.k24
    d["yat25"], d["yat24"], d["kira25"], d["kira24"] = n.y25, n.y24, n.k25, n.k24
    # dövizle rapor eden: her yıl kendi parasıyla, bugünkü kurla TL'ye çevrilir
    x, kur = oku("doviz.csv").drop(columns="pb").reindex(d.index[dov]), d.pb[dov].map(KUR)
    for y, ad in ((26, "fcf"), (25, "fcf25"), (24, "fcf24")):
        d.loc[dov, ad] = (x[f"c{y}"] - x[f"y{y}"].abs().fillna(0) - x[f"k{y}"].abs().fillna(0)) * kur
    # dağıtım şirketi şebeke yatırımını yatırım bölümünün "diğer" satırına yazıyor: o satır yatırımdır
    for y, ad in ((26, "fcf"), (25, "fcf25"), (24, "fcf24")):
        d.loc[YATIRIM_DIGERDE, ad] += k.loc[YATIRIM_DIGERDE, f"g{y}"].clip(upper=0)
        d.loc[ORTAK_BORCU, ad] -= k.loc[ORTAK_BORCU, f"b{y}"]
    d["diger_borc"], d["diger_yatirim"] = k[["b24", "b25", "b26"]].mean(axis=1), k[["g24", "g25", "g26"]].mean(axis=1)
    d["fcf_ort"] = d[["fcf", "fcf25", "fcf24"]].mean(axis=1, skipna=False)
    d["fcf_evo"] = n.cttm - (n.y26 + n.y25 - n.y259) - (n.k26 + n.k25 - n.k259)   # yalnız karşılaştırma için
    # amortismanı Evo'da boş ya da eksi olanın FAVÖK'ü eksiktir: ölçülmez
    d["amortisman_yok"] = ~(g.am26 >= 0) | ~(g.am24 >= 0)
    d["favok_net"], d["efk"], d["efk24"] = g.f26 - d.kira, g.f26 - g.am26.fillna(0), g.f24 - g.am24.fillna(0)
    d["f26"], d["f24"], d["satis"] = g.f26, g.f24, g.satis26
    d["kira_borcu"] = k.kira_borcu.fillna(0)
    return d.join(gecmis(d))


def gecmis(d):
    """On yılın nakdi, satışa oranla (enflasyon gerektirmez). 2016-2023 Evo'nun yıllık tabloları; 2024 ve 2025 yukarıdan."""
    n, g = oku("nakit_10yil.csv").reindex(d.index), oku("gelir_10yil.csv").reindex(d.index)
    f = pd.DataFrame({y: n[f"c{y}"] - n[f"y{y}"].abs().fillna(0) for y in range(16, 24)})
    f[24], f[25] = d.fcf24, d.fcf25
    s = pd.DataFrame({y: g[f"s{y}"] for y in range(16, 26)})
    f, s = f.where(s > 0), s.where(s > 0)
    m = (f / s).clip(-1, 1)
    r = pd.DataFrame({"yil_olculen": f.notna().sum(axis=1), "yil_arti": (f > 0).sum(axis=1), "marj_10": m.mean(axis=1)})
    r["fcf_10"] = (r.marj_10 * pd.concat([s[24], s[25], d.satis], axis=1).mean(axis=1)).where(r.yil_olculen >= 7)
    return r


KALEM = {"c": "CashFlowsFromUsedInOperatingActivities", "y": "PurchaseOfPropertyPlantEquipmentAndIntangibleAssetsClassified", "k": "PaymentsOfLeaseLiabilities"}
BIRIM = {"TL": 1, "1000 TL": 1e3, "1.000 TL": 1e3, "Bin TL": 1e3, "1.000.000 TL": 1e6, "Milyon TL": 1e6}


def kap_ek(k):
    from bakim_yatirimi import sayi
    out, ek = {}, {}
    for p in sorted((k / "satir").glob("*_2025??.json")) + sorted((k / "satir").glob("*_202609.json")):
        kod, don = p.stem.split("_")
        o = json.loads(p.read_text(encoding="utf-8"))
        c = BIRIM.get(o.get("birim"))
        if not c:
            continue
        def deger(s, sut="4"):
            v = s[4].get(sut)
            return 0.0 if v in (None, "") else (-1 if str(v).strip().startswith(("(", "-")) else 1) * abs(sayi(v)) * c / 1e6
        r, kira, yag, bolum, e = {}, 0.0, 0.0, "", {}
        for s in o["satir"]:
            if s[3].startswith("YATIRIM FAAL"):
                bolum = "y"
            elif s[3].startswith("FİNANSMAN FAAL"):
                bolum = "f"
            for ad, a in KALEM.items():
                if a in s[2] and ad not in r and deger(s):
                    r[ad] = deger(s)
            if s[3].startswith("Yatırım Amaçlı Gayrimenkul Alım"):
                yag += abs(deger(s))
            if "LeasingDebtsTo" in s[2]:
                kira += abs(deger(s))
            if s[0].startswith("5") and s[3].startswith("Faaliyetler ile İlgili Diğer Borçlardaki Artış"):
                e["b"], e["b0"] = deger(s), deger(s, "5")
            if bolum == "y" and s[3].startswith("Diğer Nakit Girişleri"):
                e["g"], e["g0"] = deger(s), deger(s, "5")
        x = out.setdefault(kod, {})
        ek[kod, don] = e if "c" in r else None
        if don == "202509" and "c" in r:
            x.update(c=r["c"], y=abs(r.get("y", 0)) + yag, k=abs(r.get("k", 0)))
        if don == "202609":
            x["kira_borcu"] = kira
    c9, c12 = TUFE_2026_9 / TUFE_2025_9, TUFE_2026_9 / TUFE_2025_12
    for kod, x in out.items():
        e12, e9, e26 = (ek.get((kod, q)) for q in ("202512", "202509", "202609"))
        for a in "bg":
            if e12 is not None:
                x[a + "24"], x[a + "25"] = e12.get(a + "0", 0) * c12, e12.get(a, 0) * c12
                if e26 is not None:
                    x[a + "26"] = e26.get(a, 0) + e12.get(a, 0) * c12 - (e9.get(a, 0) * c9 if e9 is not None else e26.get(a + "0", 0))
    pd.DataFrame(out).T.round(3).sort_index(axis=1).to_csv(HAM / "kap_ek.csv", index_label="kod")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        kap_ek(Path(sys.argv[1]))
    d = tablo()
    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
    print("evren", len(d), "| son 12 ay nakdi ölçülen", int(d.fcf.notna().sum()), "| üç pencere de", int(d.fcf_ort.notna().sum()), "| 2025/9'u ilk rapordan", int((d.kaynak == "ilk rapor").sum()),
          "| amortismanı eksik", " ".join(d[d.amortisman_yok & d.f26.notna()].index))
    f = d[(d.fcf - d.fcf_evo).abs() > .1 * d.satis.abs()]
    print("ilk rapordan alınınca nakdi satışın %10'undan çok değişen", len(f)); print(f[["fcf", "fcf_evo", "satis"]].round(0).to_string())
    print("on yılı ölçülebilen (en az 7 yıl)", int((d.yil_olculen >= 7).sum()), "| yıl sayısı ortancası", d.yil_olculen.median())
