"""Çağkan'ın dört koşulu, FD/FCF sırasıyla. Dosya üretmez, listeyi ekrana yazar.

    python3 cagkan_dort_kosul.py [--roic 0.07] [--fd-fcf 10] [--satis -0.10] [--brut -0.15]

1. ROIC > WACC: esas faaliyet kârı x (1 - vergi) / (özkaynak + net borç) > %7.
2. Serbest nakit akışı pozitif ve sürdürülebilir: son 12 ay artı; önceki iki 12 aydan (2025/9, 2024/9) en az biri artı.
3. FD/FCF < 10.
4. İşlerde ciddi daralma yok: dolar bazında satış > -%10, brüt kâr > -%15, esas faaliyet kârı artı.
Ayrıca halka arzın üstünden en az 1 yıl geçmiş olmalı. FD/FCF'teki 10 sınırı Çağkan'ın;
ROIC sınırı kullanıcının kararı (25.12.2026, önceden %10); diğer ölçüler bizim.

Girdi: cagkan_tarama.py'nin girdileri + ham/cagkan/gelir_dort_kosul.csv (son 12 ay; mn TL, su/bu mn USD) ve
nakit_gecmis.csv (2024/9 ve 2023/9 işletme nakdi, yatırım, kira; 2024 ve 2023 kira; mn TL, 2026/9 alım gücü). İkisi de Evo'dan,
yalnız FD/FCF'si 15'in altındakiler için; 2025/9 kirası ana tablodan. Son raporu 2026/6 olan EMKEL, KONTR ve MARTI'de /9 sütunları
haziran dönemidir (MARTI'nin 2024/6'sı boş: şirketin raporu o sütuna 2023/6'yı yazmış).
Rapora göre düzeltilenler (bkz. duzeltme.csv): nakit_gecmis.csv'de ARASE yatırım; KCAER, PLTUR ve MOPAS işletme nakdi
(PLTUR ve MOPAS'ta kasanın enflasyon kaybı); TKNSA ve MOPAS kira;
gelir_dort_kosul.csv'de BTCIM ve TATGD satış, brüt kâr, gider (2025/9 ilk yayımlanan rapordan; dolar sütunları Evo'nun).
2. koşulun eski iki yılına 26.12.2026'da listedeki 39 şirkette ve yalnız bu koşuldan kalan EMKEL'de ayrıca bakıldı: 2024 rakamları
şirket raporlarıyla aynı; 2023 raporla karşılaştırılmadı, Evo'nun kendi içinde sınandı. Düzeltilmeden kalan satırlar sonucu
değiştirmiyor. Artısı en ince olanlar: GATEG (1 ve 3 mn TL), BRKSN (44) ve SKYLP (49; fon satışı satırı çıkarılırsa eksi).
27.12.2026: 2024 ve 2023'ün enflasyon satırları ayıklanınca da 39'un tamamı geçiyor; PKART'ın 2024/9'u 112'den 4-19'a iniyor
(deger_girdi.csv'de yalnız 2024 ayıklandığı için -5).
"""
import argparse

import cagkan_fd_fcf as m
import cagkan_tarama as t

GELIR, GECMIS = m.GIRDI.with_name("gelir_dort_kosul.csv"), m.GIRDI.with_name("nakit_gecmis.csv")
PIYASA = m.KOK / "temel/ham/piyasa.csv"
ARZ_SINIR = "2025-12-24"
s = m.sayi
z = lambda x: m.z(s(x))


def pencere(cfo, yat, kira):
    """12 aylık FCF: (dönem, önceki yıl, önceki yılın aynı dönemi)"""
    if any(s(x) is None for x in cfo):
        return None
    son12 = lambda a: z(a[0]) + max(0.0, z(a[1]) - z(a[2]))
    return z(cfo[0]) + z(cfo[1]) - z(cfo[2]) - son12(yat) - son12(kira)


def buyume(yeni, eski):
    return z(yeni) / s(eski) - 1 if s(eski) and s(eski) > 0 else None


def kosullar(roic_sinir=0.07, esik=m.ESIK, satis_sinir=-0.10, brut_sinir=-0.15):
    rows, _ = m.oku()
    gelir, gecmis, piyasa = t.csv_oku(GELIR), t.csv_oku(GECMIS), t.csv_oku(PIYASA)
    for x in t.tara()[0]:
        if x["fd_fcf"] is None or x["fd_fcf"] >= esik:
            continue
        r, g, n = rows[x["k"]], gelir[x["k"]], gecmis[x["k"]]
        efk, vok = z(g["brut"]) + z(g["opex"]), z(g["vok"])
        vergi = min(0.35, max(0.0, -z(g["vergi"]) / vok)) if vok > 0 else 0.25
        sermaye = s(r["ozkaynak"]) + x["net_borc"]
        roic = efk * (1 - vergi) / sermaye if efk > 0 and sermaye > 0 else 0.0
        kira = (lambda *a: a) if not x["neden"] else (lambda *a: ("", "", ""))
        w = [pencere((r["cfo_prev"], r["cfo_fy24"], n["c249"]), (r["yat_prev"], r["yat_fy24"], n["y249"]), kira(x["kira_uc"][2], n["k24"], n["k249"])),
             pencere((n["c249"], r["cfo_fy23"], n["c239"]), (n["y249"], r["yat_fy23"], n["y239"]), kira(n["k249"], n["k23"], n["k239"]))]
        satis, brut = buyume(g["su0"], g["su1"]), buyume(g["bu0"], g["bu1"])
        yield dict(x, roic=roic, w=w, satis=satis, brut=brut, arz=piyasa.get(x["k"], {}).get("halka_arz_tarihi", "")[:10],
                   gecti=(roic > roic_sinir, any(v is not None and v > 0 for v in w), True,
                          efk > 0 and satis is not None and satis > satis_sinir and (brut is None or brut > brut_sinir)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for ad, v in (("--roic", 0.07), ("--fd-fcf", m.ESIK), ("--satis", -0.10), ("--brut", -0.15)):
        ap.add_argument(ad, type=float, default=v)
    p = ap.parse_args()
    assert p.fd_fcf <= 15, "gelir ve geçmiş nakit verisi yalnız FD/FCF < 15 için var"
    a = list(kosullar(p.roic, p.fd_fcf, p.satis, p.brut))
    dort = [x for x in a if all(x["gecti"])]
    yeni_arz = [x for x in dort if x["arz"] > ARZ_SINIR]
    print(f"FD/FCF < {p.fd_fcf:g}:", len(a), "| dört koşul:", len(dort), "| halka arzı 1 yıldan yeni:", [x["k"] for x in yeni_arz])
    print("sıra kod FD/FCF | ROIC | FCF: son 12 ay, 2025/9, 2024/9 | USD satış, brüt kâr")
    f = lambda v, b: "-" if v is None else format(v, b)
    for i, x in enumerate((x for x in dort if x not in yeni_arz), 1):
        print(i, x["k"], f"{x['fd_fcf']:.2f} | {x['roic']:.1%} | {x['fcf']:.0f}", *(f(v, ".0f") for v in x["w"]), "|", f(x["satis"], "+.1%"), f(x["brut"], "+.1%"))
    print("yalnız ROIC'ten kalan, sınıra 2 puandan yakın:",
          ", ".join(f"{x['k']} {x['roic']:.1%}" for x in a if not x["gecti"][0] and x["gecti"][1] and x["gecti"][3] and x["roic"] > p.roic - 0.02))
