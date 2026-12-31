"""Katman 6 ve 11'in sonradan eklenen iki ölçüsü (KAP arşivinden; `python3 temel/kap_rapor.py ac KLASOR` ile açılır).

    python3 temel/bakim_yatirimi.py KLASOR      # ham/katman/yatirim.csv ve ham/katman/denetci.csv üretir
    python3 temel/bakim_yatirimi.py             # sonucu yazar

yatirim.csv : 2024, 2025 ve son 12 ay (2026/9 + 2025 - 2025/9), 2026/9 alım gücüyle mn TL: am = amortisman - kira anapara ödemesi, yt = duran varlık alımı.
              Yatırımı yıpranmasından az olan şirketin serbest nakdi olduğundan yüksek görünür (gıda perakende #4: bakım yatırımını kısan nakdini geçici artırır).
              Yeniden değerlenen varlıkta (elektrik santrali) amortisman gerçek yenileme ihtiyacından büyük olabilir.
denetci.csv : son yıllık raporda denetçinin sınırlı olumlu görüşü ya da "işletmenin sürekliliğiyle ilgili önemli belirsizlik" paragrafı (derin değer #3).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from temettu_degeri import tufe

HAM = Path(__file__).resolve().parent / "ham/katman"
YATIRIM_ISLETMEDE = {"ARASE"}   # şebeke yatırımı işletme bölümünde, serbest nakitten zaten düşülmüş; tablodaki yatırım satırı eksik
KALEM = {"am": ("AdjustmentsForDepreciationAndAmortisationExpense",), "yt": ("PurchaseOfPropertyPlantEquipmentAndIntangibleAssetsClassified",), "kira": ("PaymentsOfLeaseLiabilities",)}


def sayi(v):
    v = str(v).strip("()- ")
    return float(re.sub(r"[.,](?=\d{3}(?:\D|$))", "", v) or 0)


def satir(p):
    o = json.loads(p.read_text(encoding="utf-8"))
    if o.get("birim") not in ("TL", "1000 TL", "1.000 TL", "Bin TL", "1.000.000 TL", "Milyon TL"):
        return None
    c = {"TL": 1, "1000 TL": 1e3, "1.000 TL": 1e3, "Bin TL": 1e3}.get(o["birim"], 1e6) / 1e6
    r = {}
    for s in o["satir"]:
        for ad, a in KALEM.items():
            if any(x in s[2] for x in a) and (ad, 0) not in r:
                for i, y in enumerate(("4", "5")):
                    v = s[4].get(y) or 0
                    r[ad, i] = abs(sayi(v)) * c
    return r


def yaz(k):
    b, out = tufe(2026, 9), {}
    for p in sorted((k / "satir").glob("*_202512.json")):
        kod = p.name.split("_")[0]
        y, q = satir(p), k / "satir" / f"{kod}_202609.json"
        d = satir(q) if q.exists() else None
        if not y or not d:
            continue
        r = {}
        for ad in KALEM:
            g = lambda t, i: t.get((ad, i), 0.0)
            c = b / tufe(2025, 12)
            r[ad + "24"], r[ad + "25"] = g(y, 1) * c, g(y, 0) * c
            r[ad + "26"] = g(d, 0) + g(y, 0) * c - g(d, 1)
        out[kod] = r
    t = pd.DataFrame(out).T
    for y in (24, 25, 26):
        t[f"am{y}"] = (t[f"am{y}"] - t[f"kira{y}"]).clip(lower=0)
    t[[f"{a}{y}" for a in ("am", "yt") for y in (24, 25, 26)]].round(1).to_csv(HAM / "yatirim.csv", index_label="kod")
    kucuk = lambda s: s.replace("İ", "i").replace("I", "ı").lower()
    s = {}
    for p in sorted((k / "txt").glob("*_2025*.txt")) + sorted((k / "txt").glob("*_202603_*.txt")) + sorted((k / "txt").glob("*_202606_*.txt")):
        if "_202509_" in p.name:
            continue
        m = re.sub(r"\s+", " ", kucuk(p.read_text(encoding="utf-8", errors="ignore")))[:70000]
        if len(m) < 5000:
            continue
        n = [ad for ad, d in (("sınırlı olumlu görüş", r"sınırlı olumlu görüş"), ("işletmenin sürekliliği belirsiz", r"(?:\d\) |inanıyoruz\. |geçiniz )işletmenin sürekliliği(?:yle| ile) ilgili önemli belirsizlik"),
                              ("görüş vermekten kaçınma", r"görüş (?:bildirmekten|vermekten) kaçın")) if re.search(d, m)]
        e = s.setdefault(p.name.split("_")[0], [set(), 0])
        e[0] |= set(n)
        e[1] |= int("bağımsız denet" in m and "görüş" in m)
    pd.DataFrame({a: ("; ".join(sorted(v[0])), v[1]) for a, v in s.items()}, index=["gorus", "okundu"]).T.to_csv(HAM / "denetci.csv", index_label="kod")


def hesapla(yat, bakim):
    """yat, bakim: son 12 ayın düzeltilmiş yatırımı ve yıpranması (isletme_sermayesi); 2024 ve 2025 KAP tablosundan. Tablosu olmayanda yalnız son 12 ay."""
    d = pd.read_csv(HAM / "yatirim.csv", index_col="kod").reindex(yat.index)
    d["am26"], d["yt26"] = bakim.fillna(d.am26), yat.fillna(d.yt26)
    am, yt = d[["am24", "am25", "am26"]].clip(lower=0).mean(axis=1), d[["yt24", "yt25", "yt26"]].clip(lower=0).mean(axis=1)
    y = pd.DataFrame({"yat_oran": np.where(am > 0, yt / am, np.nan), "eksik_yat": (am - yt).clip(lower=0)}, index=d.index)
    y.loc[y.index.isin(YATIRIM_ISLETMEDE), ["yat_oran", "eksik_yat"]] = [np.nan, 0]
    return y


if __name__ == "__main__":
    if len(sys.argv) > 1:
        yaz(Path(sys.argv[1]))
    import katman_excel
    d = katman_excel.veri()
    g = pd.read_csv(HAM / "denetci.csv", index_col="kod")
    print("ölçülen", int(d.yat_oran.notna().sum()), "| yatırımı yıpranmanın yarısından az", int((d.yat_oran < .5).sum()), "| denetçi raporu okunan", int(g.okundu.sum()), "| çekinceli", " ".join(g[g.gorus.notna()].index))
    a = d[(d.k1 | d.k2) & (d.nd_n / d.fiyat >= 1)]
    ek = a.eksik_yat.fillna(0) / .10 / a.pay_mn
    print(pd.DataFrame({"yatırım/yıpranma": a.yat_oran, "eksik": a.eksik_yat, "nakit/fiyat": a.nd_n / a.fiyat, "kötü, önce": (a.nd_k + ek) / a.fiyat, "kötü": a.nd_k / a.fiyat, "denetçi": a.denetci}).round(2).to_string())
