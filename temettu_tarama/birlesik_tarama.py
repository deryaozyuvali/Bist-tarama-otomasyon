"""
Birleşik tarama: bu oturumun FD hesabı + MentalYatırım oturumunun dolar bazlı, indirgemeli geri ödemesi.

Bu oturumdan (yayıncının açık kuralları ve video altı yorumlarda onayladıkları):
  * FD = PD − geri alınan paylar (adet × güncel fiyat) − nakit × güven iskontosu + finansal borç (kira HARİÇ) + faizli ortak kredisi
  * Kira yükümlülüğü KAP bilanço/dipnotundan (Çağkan oturumu: kira.csv + Excel), yoksa kullanım hakkı varlığı
  * Son 12 ay ana ortaklık kârı; EVO KAP'tan %5+ farklıysa KAP (ilk yayımlanan 2025/9 esası)
  * Temettü kârı aşamaz: taban temettü en fazla son 12 ay kârı kadar ("önce kâr olmalı"; "bir kez makyajlanır, 10 yıl makyajlanamaz")
MentalYatırım oturumundan (Video 3-4: ileriye dönük temettü, dolar bazı):
  * Temettüler ödeme ayının ortalama USDTRY kuruyla dolara; FD ve kâr bugünkü kurla
  * Geri ödeme yılı: taban temettü (2026, USD) her yıl g ile büyür, %8 ile indirgenir; FD'yi kaç yılda öder
  * g = (2025-26 ort. / 2022-23 ort.)^(1/3) − 1, [−%10, +%15] ile sınırlı
Karar (yalnız 5/5 kâr + 5/5 temettü evreni):
  GEÇTİ   = büyümesiz de ≤10 yıl   (büyüme varsayımına dayanmıyor)
  SINIRDA = büyümesiz ≤15 yıl ya da geçmiş büyümeyle ≤10 yıl
  GEÇMEDİ = diğerleri
Kullanım: python3 birlesik_tarama.py evo_ham_<t>.csv evo_temettu_usd_<t>.csv cikti.xlsx
"""
import csv
import os
import sys

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

import fd_temettu_tarama as m

ISKONTO = 0.08
G_ALT, G_UST = -0.10, 0.15


def geri_odeme(dd, d0, g, r=ISKONTO, ufuk=40):
    if dd <= 0:
        return 0.0
    if d0 <= 0:
        return None
    top = 0.0
    for yil in range(1, ufuk + 1):
        top += d0 * (1 + g) ** yil / (1 + r) ** yil
        if top >= dd:
            onceki = top - d0 * (1 + g) ** yil / (1 + r) ** yil
            return round(yil - 1 + (dd - onceki) / (top - onceki), 1)
    return None  # > 40 yıl


def main():
    evo, usd_yol, cikti = sys.argv[1:4]
    klasor = os.path.dirname(os.path.abspath(evo))
    m.YAYINCI = True
    m.oku_kap_duzeltmeleri(klasor)
    ga = m.oku_geri_alim(os.path.join(klasor, "geri_alim_adet.csv"))
    with open(os.path.join(klasor, "geri_alim_acik.csv"), encoding="utf-8") as f:
        acik = {r["kod"]: r["neden"] for r in csv.DictReader(f)}
    with open(usd_yol, encoding="utf-8") as f:
        U = {r["kod"]: r for r in csv.DictReader(f)}

    out = []
    for r in m.oku_evo(evo):
        u = U[r["kod"]]
        kur = float(u["usdtry"])
        r["pd"] = float(u["pd"])                      # 27.12.2026 piyasa değeri
        r["n_tem"] = int(u["n_tem"])                  # 2022-2026, Aralık'ta açıklananlar dahil
        r["d12"] = float(u["t26"])                    # 2026 temettüsü (TL)
        s = m.hesapla(r, {}, ga, acik)
        fd = s["FD düzeltilmiş (mn)"]
        np_ttm = s["Net kâr TTM (mn)"]
        uy = [float(u[f"u{y}"]) for y in (22, 23, 24, 25, 26)]
        d0_ham = uy[4]
        np_usd = np_ttm / kur
        d0 = min(d0_ham, np_usd) if np_usd > 0 else 0.0
        tavanli = d0 < d0_ham
        bas, son = (uy[0] + uy[1]) / 2, (uy[3] + uy[4]) / 2
        g = max(G_ALT, min(G_UST, (son / bas) ** (1 / 3) - 1)) if bas > 0 and son > 0 else 0.0
        # Temettü sıçraması: 2026, 2022-25 ortalamasının 4 katından fazlaysa tek seferlik olabilir
        # ("bir kez makyajlanır, 10 yıl makyajlanamaz"); sıçramanın üstüne büyüme eklenmez.
        ort4 = sum(uy[:4]) / 4
        sicrama = ort4 > 0 and d0_ham > 4 * ort4
        if sicrama:
            g = 0.0
        dd_usd = fd / kur
        gb0 = geri_odeme(dd_usd, d0, 0.0)
        gbg = geri_odeme(dd_usd, d0, g)
        ana = r["n_kar"] == 5 and r["n_tem"] == 5 and np_ttm > 0 and fd > 0
        if ana:
            if gb0 is not None and gb0 <= 10:
                karar = "GEÇTİ"
            elif (gb0 is not None and gb0 <= 15) or (gbg is not None and gbg <= 10):
                karar = "SINIRDA"
            else:
                karar = "GEÇMEDİ"
            segment = "Ana evren (5/5 kâr + 5/5 temettü)"
        elif r["n_tem"] <= 2 and r["n_kar"] == 5 and np_ttm > 0 and fd > 0:
            segment = "Temettü güveni yok (0-2/5 yıl temettü)"
            karar = "TAKİP" if fd / np_ttm <= 10 else "-"
        elif np_ttm > 0 and fd > 0 and r["n_tem"] >= 3:
            segment = "Temettü serisi kesintili (3-4/5)" if r["n_tem"] < 5 else "Kâr serisi kesintili"
            karar = "TAKİP" if gb0 is not None and gb0 <= 10 else "-"
        elif np_ttm > 0 and fd > 0:
            segment, karar = "Kâr serisi kesintili, temettü yok/az", "-"
        else:
            segment, karar = "Hesaplanamaz (FD ≤ 0)", "-"
        bayrak = s["Bayraklar"]
        if tavanli:
            bayrak = (bayrak + " | " if bayrak else "") + f"2026 temettüsü kârın {d0_ham / np_usd:.1f} katı; taban kârla sınırlandı"
        if sicrama:
            bayrak = (bayrak + " | " if bayrak else "") + f"Temettü sıçraması: 2026, 2022-25 ortalamasının {d0_ham / ort4:.0f} katı; büyüme 0 alındı"
        if g >= G_UST - 1e-9:
            bayrak = (bayrak + " | " if bayrak else "") + "Büyüme %15 tavanında (TL→USD ve kısa kayıt şişirebilir)"
        out.append({
            "Kod": r["kod"], "Segment": segment, "Karar": karar,
            "Geri ödeme, büyümesiz (yıl)": gb0 if gb0 is not None else ">40",
            "Geri ödeme, geçmiş büyümeyle (yıl)": gbg if gbg is not None else ">40",
            "Büyüme g (USD, yıllık)": round(g, 3),
            "FD/Temettü basit (Video 1)": round(fd / (d0 * kur), 1) if d0 > 0 else None,
            "FD/Net kâr": s["FD/Net kâr (TTM)"],
            "FD (mn USD)": round(dd_usd, 1), "Taban temettü 2026 (mn USD)": round(d0, 2),
            "2026 temettüsü ham (mn USD)": round(d0_ham, 2), "Net kâr TTM (mn USD)": round(np_usd, 1),
            "Temettü USD 2022": uy[0], "2023": uy[1], "2024": uy[2], "2025": uy[3], "2026": uy[4],
            "Kâr yılı (5)": r["n_kar"], "Temettü yılı (5)": r["n_tem"],
            "PD (mn TL)": r["pd"], "Geri alınan pay (mn TL)": s["Geri alınan pay (mn)"], "Geri alım yöntemi": s["Geri alım yöntemi"],
            "Nakit (mn TL)": s["Nakit (mn)"], "Nakit iskontosu": s["Nakit iskontosu"],
            "Finansal borç, kira hariç (mn TL)": s["Finansal borç (kira hariç, mn)"],
            "Kira yükümlülüğü (mn TL)": s["Kira yükümlülüğü (mn)"], "Kira kaynağı": s["Kira kaynağı"],
            "Ortak kredisi (mn TL)": s["Ortak kredisi (mn)"], "FD (mn TL)": fd, "Net kâr TTM (mn TL)": np_ttm,
            "Bayraklar": bayrak,
        })

    sira = {"GEÇTİ": 0, "SINIRDA": 1, "TAKİP": 2, "GEÇMEDİ": 3, "-": 4}
    seg = {"Ana evren (5/5 kâr + 5/5 temettü)": 0}
    def anahtar(x):
        g0 = x["Geri ödeme, büyümesiz (yıl)"]; gg = x["Geri ödeme, geçmiş büyümeyle (yıl)"]
        return (seg.get(x["Segment"], 1), sira[x["Karar"]], g0 if isinstance(g0, float) else 99, gg if isinstance(gg, float) else 99,
                x["FD/Net kâr"] or 99)
    out.sort(key=anahtar)
    yaz(out, cikti)
    for x in out:
        if x["Karar"] in ("GEÇTİ", "SINIRDA", "TAKİP"):
            print(f"{x['Karar']:8} {x['Kod']:6} b0={x['Geri ödeme, büyümesiz (yıl)']!s:>5} bg={x['Geri ödeme, geçmiş büyümeyle (yıl)']!s:>5} "
                  f"g={x['Büyüme g (USD, yıllık)']:+.2f} FD/T={x['FD/Temettü basit (Video 1)']!s:>5} FD/NK={x['FD/Net kâr']!s:>5} {x['Segment'][:22]}")


YONTEM = [
    ("Neyi birleştirdi", "Bu oturumun FD hesabı (yayıncının açık kuralları ve onayladığı yorumlar) + MentalYatırım oturumunun dolar bazlı, indirgemeli geri ödemesi (Video 3-4: ileriye dönük temettü, dolar bazı)."),
    ("FD", "PD (27.12.2026) − geri alınan paylar (adet × güncel fiyat) − nakit × güven iskontosu + finansal borç (kira hariç) + faizli ortak kredisi. Kira yükümlülüğü KAP'tan (Çağkan oturumu kira.csv ve Cagkan_FD_FAVOK_FCF.xlsx), yoksa ≈ kullanım hakkı varlığı. Bilanço 2026/9."),
    ("Nakit iskontosu", "Temettü/kâr yılına göre: 5/5 %95, 4 %70, 3 %40, daha az %10 ('10 milyara 1 milyar')."),
    ("Kâr", "Son 12 ay ana ortaklık kârı (TMS 33). EVO, KAP tablolarından hesaplanandan %5+ farklıysa KAP rakamı (kap_ttm_duzeltme.csv)."),
    ("Temettü", "2022-2026 takvim yılları, Aralık 2026'da ödenecek açıklananlar dahil. Her ödeme, ödeme ayının ortalama USDTRY kuruyla dolara çevrildi (EVO mumlar_gunluk_gh)."),
    ("Taban temettü", "2026 temettüsü (USD), son 12 ay kârını (bugünkü kurla USD) aşamaz. Aşan kısım tekrarlanmaz sayılır."),
    ("Büyüme", "g = (2025-26 ortalaması / 2022-23 ortalaması)^(1/3) − 1, yıllık −%10 ile +%15 arası. Geçmiş büyüme gelecek tahmini değildir; yayıncı iş modelinden 10 yıllık projeksiyon istiyor."),
    ("Temettü sıçraması", "2026 temettüsü 2022-25 ortalamasının 4 katından fazlaysa tek seferlik olabilir; o şirkette büyüme 0 alınır (karar büyümesiz sütuna kalır) ve bayrak düşülür."),
    ("Geri ödeme", "FD (USD), tabandan başlayıp g ile büyüyen ve %8 ile indirgenen temettülerle kaç yılda ödeniyor. %8 MentalYatırım'ın varsayımı; yayıncı oran vermedi. Büyümesiz ve %8 iskontoyla sonsuz akışın değeri tabanın 12,5 katı: FD/taban > 12,5 olan hiçbir sürede ödeyemez (>40)."),
    ("Karar", "Yalnız ana evrende (2021-25 her yıl kâr, 2022-26 her yıl temettü). GEÇTİ: büyümesiz de ≤10 yıl. SINIRDA: büyümesiz ≤15 ya da geçmiş büyümeyle ≤10 yıl. Diğer segmentler en fazla TAKİP: temettü güveni yoksa FD/net kâr ≤10, temettü serisi kesintiliyse büyümesiz geri ödeme ≤10."),
    ("Basit ölçü", "FD/Temettü basit (Video 1) = FD / taban temettü, indirgemesiz; karşılaştırma için."),
    ("Bilinen sınırlar", "Kâr ve bilanço TMS 29 ile 30.09.2026 alım gücünde, bugünkü kurla USD'ye çevrildi (yaklaşık). Finansal yatırımlar, borç yükü çarpanı ve azınlık payı (MentalYatırım varsayımları) uygulanmadı; yayıncı bunlara sayı vermedi. İmtiyaz, ilişkili taraf ve yönetim elle bakılmalı."),
]


def yaz(out, yol):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "SONUC"
    basl = list(out[0].keys())
    ws.append(basl)
    renk = {"GEÇTİ": "C6EFCE", "SINIRDA": "FFF2CC", "TAKİP": "DDEBF7", "GEÇMEDİ": "FCE4D6", "-": "EDEDED"}
    for x in out:
        ws.append([x[k] for k in basl])
        ws.cell(ws.max_row, 3).fill = PatternFill("solid", fgColor=renk[x["Karar"]])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions
    for i, k in enumerate(basl, 1):
        ws.column_dimensions[get_column_letter(i)].width = 70 if k == "Bayraklar" else (30 if k == "Segment" else 12)
    ws2 = wb.create_sheet("YONTEM")
    ws2.append(["Başlık", "Açıklama"])
    for r in YONTEM:
        ws2.append(list(r))
    ws2.column_dimensions["A"].width = 18
    ws2.column_dimensions["B"].width = 150
    wb.save(yol)


if __name__ == "__main__":
    main()
