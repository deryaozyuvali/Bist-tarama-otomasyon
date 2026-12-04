# Buffett Kalite Filtresi v1.1 — Sonuç (2026-12-04)

Değişiklik (v1 → v1.1): F2 brüt marj standart sapma sınırı **6 → 8 puan** (varyans ≤ 64 puan²).
Diğer tüm eşikler v1 ile aynı (`docs/buffett_sentez.md` §8). Şirket bazlı metrikler için v1 raporundaki tabloya bakın:
`results/buffett/2026-12-04_buffett_filtre_v1.md`.

## Huni

| Aşama | v1 (6 puan) | v1.1 (8 puan) |
|---|---|---|
| Evren | 461 | 461 |
| FL Likidite | 417 | 417 |
| F1 Reel ROIC | 37 | 37 |
| F2 Brüt marj | 14 | **23** |
| F3 Sermaye hafifliği | 6 | 10 |
| F4 Nakit kalitesi | 3 | 5 |
| F5 Bilanço | 3 | 5 |
| F6 Sulandırma | 3 | **5** |

## Tüm filtreleri geçenler (5)

| kod | sektör | 10y ort. reel ROIC | TTM ROIC | ort. brüt marj | brüt marj std (≈ puan) | Capex/FNA | FNA/FAVÖK | Net borç/FAVÖK |
|---|---|---|---|---|---|---|---|---|
| MAVI | Tekstil, Giyim ve Deri | %30 | – | %50 | ~1 | %21 | %90 | -0,5 |
| MRSHL | Kimya ve Plastik | %166* | %30 | %32 | ~6,2 | %31 | %82 | 0,4 |
| FMIZP | Otomotiv Yan Sanayi | %34 | %37 | %23 | ~7,1 | %23 | %145 | -2,9 |
| CLEBI | Ulaştırma | %10 | %26 | %31 | ~3,9 | %38 | %87 | 0,8 |
| NTGAZ | Enerji Üretim ve Dağıtım | %7** | %23 | %23 | ~5,0 | %60 | %71 | -0,1 |

\* Ortalama, yatırılan sermayenin çok küçük olduğu erken yıllardan şişiyor; filtre medyan kullanır.
\** Ortalama 2021 gibi zayıf yıllarla düşüyor; medyan ≥ %10 olduğu için geçti.

## F1+F2'yi geçip sonra elenenler (18)

- **F4 (nakit kalitesi) ile elenen:** ARASE, EGPRO, ELITE, POLTK, SUWEN
- **F3 (sermaye yoğun) ile elenen, F4 geçer:** LOGO, MTRKS, TBORG
- **F3 ve F4 ikisiyle elenen:** ASTOR, BESLR, KCAER, KLKIM, ORGE, SAYAS, TUREX, YEOTK
- **F3, F4, F5 ile elenen:** BVSAN, KMPUR

Notlar: kalite filtresidir, **fiyat (F7) uygulanmadı**; yatırım tavsiyesi değildir.
