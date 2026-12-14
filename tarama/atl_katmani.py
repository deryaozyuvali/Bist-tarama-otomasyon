"""
ATL katmanı (kullanıcı eklentisi; Sabri Çakar'ın 3 videosunda fiyat/değerleme kriteri yoktur).

Sabri filtresinden geçen adaylara (A-D) altın (XAU) bazında ATL/ATH uzaklığını ekler,
eleme yapmadan banda ayırır ve "Sabri katmanı × ATL bandı" matrisini üretir.

Kullanım: python3 tarama/atl_katmani.py [q3|yillik] [atl_xlsx]
Girdi : tarama/sonuc_adaylar{_q3}.csv (tablo_olustur.py çıktısı), ATL/ATH xlsx
Çıktı : tarama/sonuc_atl{_q3}.csv, tarama/TABLO_ATL{_q3}.md
"""
import csv, sys, datetime
import openpyxl

MOD = sys.argv[1] if len(sys.argv) > 1 else "q3"
XLSX = sys.argv[2] if len(sys.argv) > 2 else "tarama/girdi/bist_atl_ath_20261214.xlsx"
EK = "_q3" if MOD == "q3" else ""

BANTLAR = [(0.10, "1 · ATL'de (≤%10)"), (0.25, "2 · Dibe yakın (%10–25)"), (0.50, "3 · %25–50"),
           (1.00, "4 · %50–100"), (float("inf"), "5 · Dipten uzak (>%100)")]
KISA_GECMIS_YIL = 3  # veri başlangıcı bundan kısa ise ATL ölçüsü zayıf

wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True); H = next(it)
X = {r[0]: dict(zip(H, r)) for r in it if r[0]}
son_tarih = max((x["Son Tarih"] for x in X.values() if x.get("Son Tarih")), default=None)

def bant(u):
    for esik, ad in BANTLAR:
        if u <= esik:
            return ad

rows = list(csv.DictReader(open(f"tarama/sonuc_adaylar{EK}.csv")))
ina = [c for c in rows[0] if c.startswith("ina_nk_") and c != "ina_nk_ttm"]
out = []
for r in rows:
    x = X.get(r["kod"])
    u = x.get("ATL'ye Uzaklık") if x else None
    bas = x.get("Veri Başlangıcı") if x else None
    kisa = bool(bas and son_tarih and (son_tarih - bas).days < KISA_GECMIS_YIL * 365)
    out.append({
        "kod": r["kod"], "unvan": r["unvan"], "sabri_katman": r["katman"][0],
        "atl_bandi": bant(u) if u is not None else "ATL verisi yok",
        "atl_uzaklik": u, "atl_tarihi": x["ATL Tarihi"].date() if x and x.get("ATL Tarihi") else None,
        "ath_uzaklik": x.get("ATH'ye Uzaklık") if x else None,
        "ath_tarihi": x["ATH Tarihi"].date() if x and x.get("ATH Tarihi") else None,
        "guncel_tl": x.get("Güncel TL") if x else None,
        "veri_baslangic": bas.date() if bas else None, "kisa_gecmis": kisa,
        "kirmizi_bayraklar": r["kirmizi_bayraklar"], "kalan_sartlar": r["kalan_sartlar"],
        **{c: r[c] for c in ina},
        "gem_bilanco": r["gem_bilanco"], "gem_hikaye": r["gem_hikaye"], "gem_funnel": r["gem_funnel"], "gem_sinif": r["gem_sinif"],
        "not": " · ".join(v for v in [r["not"], r.get("veri_notu", "")] if v),
    })
out.sort(key=lambda r: (r["sabri_katman"], r["atl_uzaklik"] if r["atl_uzaklik"] is not None else 9e9))

w = csv.DictWriter(open(f"tarama/sonuc_atl{EK}.csv", "w", newline=""), fieldnames=list(out[0].keys()))
w.writeheader(); w.writerows(out)

# ---- markdown ----
pct = lambda v: f"%{v*100:.0f}" if v is not None else "–"
fm = lambda v: f"{float(v):.2f}".replace(".", ",") if v not in ("", None) else "–"
KAT = ["A", "B", "C", "D"]
bant_adlari = [b for _, b in BANTLAR] + ["ATL verisi yok"]
baslik = "9'dan 9'a TTM" if MOD == "q3" else "Yıllık"
md = [f"# Sabri Çakar filtresi × ATL katmanı ({baslik})", "",
      f"ATL kaynağı: {XLSX.split('/')[-1]} (altın/XAU bazında, temettü düzeltmeli, son kapanış {son_tarih:%d.%m.%Y}).",
      "ATL katmanı kullanıcı eklentisidir; videolarda fiyat kriteri yoktur. Eleme yapmaz, yalnız banda ayırır.",
      f"⚠ = borsa geçmişi {KISA_GECMIS_YIL} yıldan kısa, ATL ölçüsü zayıf.", "",
      "## Matris (şirket sayısı)", "",
      "| Sabri katmanı | " + " | ".join(bant_adlari) + " | Toplam |", "|---" * (len(bant_adlari) + 2) + "|"]
for k in KAT:
    sat = [sum(1 for r in out if r["sabri_katman"] == k and r["atl_bandi"] == b) for b in bant_adlari]
    md.append(f"| {k} | " + " | ".join(str(s) if s else "·" for s in sat) + f" | {sum(sat)} |")
for k, ad in [("A", "A – Tüm şartlar"), ("B", "B – Bayraksız, 1-2 ideal şart eksik"),
              ("C", "C – Bayraksız, 3+ ideal şart eksik"), ("D", "D – Tek kırmızı bayrak")]:
    rr = [r for r in out if r["sabri_katman"] == k]
    md += ["", f"## {ad} ({len(rr)}) — ATL'ye yakından uzağa", "",
           "| Kod | Şirket | ATL bandı | ATL'ye | ATL tarihi | ATH'ye | Kırmızı bayrak / eksik şart | İNA/NK | GEM B/H/F | Not |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rr:
        sorun = r["kirmizi_bayraklar"] or (("eksik: " + r["kalan_sartlar"].replace(" | ", " · ")) if r["kalan_sartlar"] else "—")
        gem = "/".join(v for v in [r["gem_bilanco"], r["gem_hikaye"], r["gem_funnel"]] if v) or "—"
        md.append(f"| {r['kod']}{' ⚠' if r['kisa_gecmis'] else ''} | {r['unvan']} | {r['atl_bandi']} | {pct(r['atl_uzaklik'])} | "
                  f"{r['atl_tarihi'] or '–'} | {pct(r['ath_uzaklik'])} | {sorun} | {' · '.join(fm(r[c]) for c in ina)} | {gem} | {r['not'] or '—'} |")
open(f"tarama/TABLO_ATL{EK}.md", "w").write("\n".join(md) + "\n")
print(len(out), "aday; ATL verisi olmayan:", sum(r["atl_uzaklik"] is None for r in out))
