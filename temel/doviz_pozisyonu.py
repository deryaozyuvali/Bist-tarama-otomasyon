"""Katman 7 eki: net döviz pozisyonunu 2026/9 KAP raporlarının dipnotundan okur ve temel/ham/doviz/pozisyon.csv'ye yazar.

    python3 temel/kap_rapor.py ac KLASOR ; python3 temel/doviz_pozisyonu.py oku KLASOR      dosyayı yeniler
    python3 temel/doviz_pozisyonu.py                                                         sınar, ekrana yazar

Satır: "Net yabancı para varlık / (yükümlülük) pozisyonu"nun ilk rakamı (TL karşılığı, türev dahil toplam). Birim, aynı rapordaki "Toplam varlıklar" ile
temel/ham/bilanco.csv'nin aktifi karşılaştırılarak bulunur. Döviz tutarları yaklaşık kurla çarpılıp TL ile tutmayan ya da birimi bulunamayan `kontrol`da işaretlidir.
"""
import re
import sys
from pathlib import Path

import pandas as pd

from fiyat_varlik import HAM

AD = re.compile(r"ne\s?t\s+(yabancı\s+para|döviz)\s*\(?(varlık\w*|\(?yükümlülük\w*|pozisyon\w*)", re.I)
SAYI = re.compile(r"\(?-?\s?\d{1,3}(?:[.,]\d{3})+(?:,\d+)?\)?|\(?-?\d+\)?(?![\w.)-])|(?<=\s)[-–—]+(?=\s|$)")


def sayi(s):
    if re.fullmatch(r"[-–—]+", s.strip()):
        return 0.0
    v = float(re.sub(r"[^\d]", "", re.sub(r",\d{1,2}(?=\)?$)", "", s)) or 0)
    return -v if "(" in s or s.strip().startswith("-") else v


def rakamlar(s):
    return [sayi(x) for x in SAYI.findall(re.sub(r"\([\d\s+=\-–.,a-z]*\d\s*[+\-–]\s*\d[\d+\-–\s]*\)?", " ", s))]


def birim(m, aktif):
    for x in re.finditer(r"toplam\s+(varlıklar|aktifler)[^\n]*", m, re.I):
        for v in [abs(sayi(y)) for y in SAYI.findall(x.group(0))]:
            for b in (1, 1e3, 1e6):
                if v > 100 and abs(v * b / aktif - 1) < .02:
                    return b


def oku(klasor):
    b = pd.read_csv(HAM / "bilanco.csv", index_col="kod").aktif
    s = []
    for y in sorted(Path(klasor).glob("txt/*_202609_0.txt")):
        k = y.name.split("_")[0]
        m = y.read_text(errors="ignore")
        L = m.split("\n")
        aday = []
        for i, l in enumerate(L):
            if AD.search(l) and not re.search(r"parasal\s*k|monetary", l, re.I) and len(l) < 400:
                g = AD.split(l, maxsplit=1)[-1]
                r = rakamlar(re.sub(r"^[^\d(–-]*", " ", " " + g))
                ek = i
                while len(r) < 2 and ek < i + 3 and ek + 1 < len(L):
                    ek += 1
                    r = rakamlar(L[ek]) or r
                r = [v for v in r]
                if len(r) >= 2:
                    aday.append((bool(re.search(r"18\s*\+|\+\s*19|^\s*(20|21|23)\b", l)), i, r))
        if not aday:
            continue
        tam = [a for a in aday if a[0]] or aday
        s.append((k, tam[0][2][0], birim(m, b.get(k, float("nan"))), " ".join(f"{v:.0f}" for v in tam[0][2][1:5]), tam[0][1] + 1))
    pd.DataFrame(s, columns=["kod", "poz", "birim", "sonrakiler", "satir"]).to_csv(HAM / "doviz/pozisyon.csv", index=False)
    print(len(s), "şirket")


REEL_KUR = {2016: 52.7, 2017: 50.8, 2018: 58.3, 2019: 58.9, 2020: 63.5, 2021: 82.5, 2022: 72.4, 2023: 69.1, 2024: 57.3, 2025: 53.3, "2026/9": 48.9}
# yıl sonu dolar kuru, 2026/9 alım gücüyle TL (2016-2021: kur x TÜFE; sonrası Evo bilançolarındaki TL / dolar oranı)
KUR_EUR = 56.5   # 2026/9; satırdaki dolar ve avro tutarlarıyla en çok tutan değer


def tutuyor(poz, kalan):
    v = [0.0] + [float(x) for x in str(kalan).split()]
    return poz == 0 or any((a or b) and abs((a * 48.9 + b * KUR_EUR) / poz - 1) < .05 for a in v for b in v)


def hesapla():
    d = pd.read_csv(HAM / "doviz/pozisyon.csv", index_col="kod")
    b, p = pd.read_csv(HAM / "bilanco.csv", index_col="kod"), pd.read_csv(HAM / "piyasa.csv", index_col="kod")
    g, i = pd.read_csv(HAM / "fiyat_varlik/girdi.csv", index_col="kod"), pd.read_csv(HAM / "doviz/yurtdisi.csv", index_col="kod")
    d = d.join(b[["ana_ozk", "net_borc", "aktif"]]).join(p[["sektor", "piyasa_degeri"]]).join(g[["f26", "fd24"]]).join(i)
    d = d[d.fd24.isna() & d.birim.notna()].copy()   # dövizle rapor edenin "yabancı parası" TL'dir
    d["kontrol"] = [not tutuyor(a, k) for a, k in zip(d.poz, d.sonrakiler)]
    d["acik"] = -(d.poz * d.birim).clip(upper=0)
    d["acik_favok"], d["acik_ozk"] = d.acik / d.f26.where(d.f26 > 0), d.acik / d.ana_ozk.where(d.ana_ozk > 0)
    d["yurtdisi"] = d.yd / d.s.where(d.s > 0)
    d["uyari"] = (d.acik > 0) & ~(d.acik_favok < 1) & ~(d.yurtdisi >= .5) & ((d.acik / d.aktif) > .05)
    return d


def main():
    pd.set_option("display.width", 200)
    pd.set_option("display.max_rows", 200)
    print("reel dolar kuru (2026/9 TL):", REEL_KUR)
    v = pd.Series(REEL_KUR)
    print("on yıllık ortalama", round(v[:-1].mean(), 1), "| bugün ondan", f"{v.iloc[-1] / v[:-1].mean() - 1:.0%}", "| 2016'dan yıllık reel değişim", f"{(v.iloc[-1] / v.iloc[0]) ** (1 / 9.75) - 1:.1%}", "| en kötü yıl", f"{v.pct_change().max():.0%}",
          "| 2021 sonundan bugüne", f"{v.iloc[-1] / v[2021] - 1:.0%}", "| ortalamaya dönüş", f"{v[:-1].mean() / v.iloc[-1] - 1:+.0%}")
    d = hesapla()
    print("okunan (TL ile rapor eden)", len(d), "| döviz açığı olan", int((d.acik > 0).sum()), "| açığı bir yıllık FAVÖK'ten büyük ya da FAVÖK'ü eksi, aktifin %5'inden çok ve yurt dışı satışı yarıdan az ya da bilinmeyen", int(d.uyari.sum()))
    a = d[d.uyari].sort_values("acik_ozk", ascending=False)
    a["acik_mn"] = a.acik / 1e6
    print(a[["sektor", "acik_mn", "acik_favok", "acik_ozk", "yurtdisi", "kontrol"]].round(2).to_string())
    import fiyat_varlik
    f = fiyat_varlik.hesapla()
    f = f[(f.getiri <= -.4) & f.is_saglam & f.dayanir].index
    print("\nKatman 2'nin uyarısızları: uyarılı", [k for k in f if k in a.index], "| okunamayan", [k for k in f if k not in d.index])
    k1 = "FROTO NTGAZ CLEBI TBORG AKSA PCILT BASGZ YUNSA MAVI LOGO ARASE SUNTK EGPRO".split()
    print("Katman 1 listesi: uyarılı", [k for k in k1 if k in a.index], "| okunamayan", [k for k in k1 if k not in d.index])
    print(d[d.index.isin(list(f) + k1)][["acik", "acik_favok", "yurtdisi"]].assign(acik=lambda x: x.acik / 1e6).round(2).to_string())


if __name__ == "__main__":
    if sys.argv[1:2] == ["oku"]:
        oku(sys.argv[2])
    else:
        main()
