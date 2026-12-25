"""KAP finansal rapor arşivi. Raporlar bir kez indirilir; sonraki oturumlar buradan açar.

    python3 kap_rapor.py ac KLASOR               arşivleri açar: KLASOR/txt (rapor metinleri), KLASOR/satir (KAP tabloları)
    python3 kap_rapor.py indir KLASOR liste.csv  listedekilerden klasörde olmayanları indirir (sütunlar: kod,donem,bildirim)
    python3 kap_rapor.py sakla KLASOR 2026_12    arşivlerde olmayan dosyaları bu adla yeni arşive yazar

Arşiv: temel/ham/kap/rapor_metin_*.tar.xz, tablo_*.tar.xz; bildirim numaraları bildirim_*.csv (kaynak: Evo).
"""
import csv
import html
import json
import re
import subprocess
import sys
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ARSIV = Path(__file__).resolve().parent / "ham/kap"
KAP = "https://www.kap.org.tr/tr"


def curl(url, hedef):
    for d in range(4):
        r = subprocess.run(["curl", "-sS", "-m", "180", "--compressed", "-L", "-o", str(hedef), "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip() == "200" and hedef.stat().st_size:
            return True
        time.sleep(4 * (d + 1))
    return False


def tablo(s):
    """Bildirim sayfasındaki finansal tablolar: birim, dönemler ve değeri olan satırlar"""
    hucre = r"(?:\\u003c/td\\u003e|</td>)(?:\\r|\\n|\s)*(?:\\u003ctd\\u003e|<td>)([^\\<]*)"
    alan = lambda ad: (re.search(ad + hucre, s) or ["", ""])[1]
    donem = [a + b + " " + c.strip() for a, b, c in
             re.findall(r"(Cari Dönem|Önceki Dönem)( 3 Aylık)?(?:\\u003cbr/\\u003e|<br/?>)([0-9. -]+)", s)]
    satir = []
    for p in re.split(r'(?=<tr class="[a-z]+_role_\d+-row-\d+)', s)[1:]:
        h = re.match(r'<tr class="[a-z]+_role_(\d+)-row-(\d+)', p)
        ad = re.search(r'taxonomy-field-name">([^<]*)<', p)
        etiket = re.search(r'content-tr"[^>]*>([^<]*)<', p)
        deger = {}
        for c in re.finditer(r'<td class="taxonomy-context-value col-order-class-(\d+)">(.*?)</td>', p, re.S):
            t = re.search(r'title="([^"]*)"', c[2])
            deger[c[1]] = t[1] if t else html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c[2]))).strip()
        if any(deger.values()):
            satir.append([h[1], int(h[2]), ad[1] if ad else "", html.unescape(etiket[1]) if etiket else "", deger])
    return dict(birim=alan("Sunum Para Birimi"), nitelik=alan("Finansal Tablo Niteliği"),
                donemler=list(dict.fromkeys(donem)), satir=satir)


def ekler(s):
    """{dosya no: uzantı}"""
    e = {o: u.lower() for o, u in re.findall(r'objId\\":\\"([0-9a-f]+)\\",\\"fileName\\":\\".*?\\",\\"fileExtension\\":\\"(\w+)', s)}
    for o, f in re.findall(r'file/download/([0-9a-f]+)"[^>]*>([^<]+)<', s):
        e.setdefault(o, f.rsplit(".", 1)[-1].lower())
    return e


def tek(k, r):
    ad = f"{r['kod']}_{r['donem']}"
    satir = k / "satir" / f"{ad}.json"
    metin_var = any((k / "txt").glob(f"{ad}_*.txt"))
    if satir.exists() and metin_var:
        return ad, "var"
    sayfa = k / f"{ad}.html"
    if not curl(f"{KAP}/Bildirim/{int(r['bildirim'])}", sayfa):
        return ad, "sayfa inmedi"
    s = sayfa.read_text(encoding="utf-8", errors="replace")
    sayfa.unlink()
    t = tablo(s)
    if t["satir"] and not satir.exists():
        satir.write_text(json.dumps({"kod": r["kod"], "donem": r["donem"], "bildirim": int(r["bildirim"]), **t},
                                    ensure_ascii=False), encoding="utf-8")
    if metin_var:
        return ad, "yalnız tablo indi"
    n = 0
    for i, (no, uzanti) in enumerate(ekler(s).items()):
        pdf = k / f"{ad}_{i}.pdf"
        if uzanti == "pdf" and curl(f"{KAP}/api/file/download/{no}", pdf):
            subprocess.run(["pdftotext", "-layout", pdf, k / "txt" / f"{ad}_{i}.txt"], capture_output=True, timeout=300)
            pdf.unlink()
            n += 1
        time.sleep(0.6)
    return ad, f"{len(t['satir'])} satır, {n} rapor"


def indir(k, liste):
    with open(liste, encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    with ThreadPoolExecutor(3) as ex:
        s = dict(ex.map(lambda x: tek(k, x), r))
    print(len(s), "bildirim;", sum(v == "var" for v in s.values()), "zaten vardı")
    for a, v in s.items():
        if v != "var":
            print(" ", a, v)


def ac(k):
    for p in sorted(ARSIV.glob("*.tar.xz")):
        with tarfile.open(p) as t:
            t.extractall(k, filter="data")
    print(*(f"{a}: {len(list((k / a).iterdir()))}" for a in ("txt", "satir")))


def sakla(k, etiket):
    for a, ad in (("txt", "rapor_metin"), ("satir", "tablo")):
        var = set()
        for p in ARSIV.glob(f"{ad}_*.tar.xz"):
            with tarfile.open(p) as t:
                var |= set(t.getnames())
        yeni = [p for p in sorted((k / a).iterdir()) if f"{a}/{p.name}" not in var]
        hedef = ARSIV / f"{ad}_{etiket}.tar.xz"
        assert not hedef.exists(), f"{hedef.name} zaten var"
        if yeni:
            with tarfile.open(hedef, "w:xz") as t:
                for p in yeni:
                    t.add(p, f"{a}/{p.name}")
        print(ad, len(yeni), "yeni dosya")


if __name__ == "__main__":
    is_, klasor = sys.argv[1], Path(sys.argv[2])
    for a in ("txt", "satir"):
        (klasor / a).mkdir(parents=True, exist_ok=True)
    {"ac": ac, "indir": indir, "sakla": sakla}[is_](klasor, *sys.argv[3:])
