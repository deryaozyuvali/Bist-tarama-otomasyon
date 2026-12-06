# BIST Buffett Filtresi v2.1 — F8 en uzun pencere (2026-12-06)

Sorgu: `buffett/buffett_filtre.sql` (v2.1). Önceki sürüm: `2026-12-06_buffett_filtre_v2.md`.

## Değişiklik
F8 (sermaye tahsisi) başlangıç dönemi:
- **v2:** 2019–20 ort. → 2024–25 ort.; alıkonan sermaye 2020–2024. Pandemi yılı baz olarak kullanılıyordu.
- **v2.1:** 2016–17 verisi varsa 2016–17 ort. → 2024–25 ort.; alıkonan sermaye 2017–2024.
  2016–17 verisi yoksa (veri geçmişi 2018'de başlayanlar) 2018–19 ort. → 2024–25 ort.; alıkonan sermaye 2019–2024.
- Eşikler aynı: dağıtım ≥ %80 veya artımsal reel getiri ≥ %10.

## Duyarlılık testi (üç başlangıç dönemi, artımsal reel getiri %)
| Kod | 2016–17 | 2018–19 | 2019–20 | v2.1'de kullanılan |
|---|---|---|---|---|
| MAVI | 19 | 16 | 21 | 19 (2016) |
| NTGAZ | 16 | 12 | 10 | 16 (2016) |
| CLEBI | 24 | 16 | 24 | 24 (2016) |
| TBORG | 22 | 27 | 24 | 22 (2016) |
| LOGO | 18 | 25 | 28 | 18 (2016) |
| MTRKS | 23 | 22 | 19 | 23 (2016) |
| FMIZP | dağıtım %95 | %104 | %107 | dağıtımla geçer |

Finalistlerin hepsi üç pencerede de eşiğin üstünde → F8 sonucu başlangıç yılına duyarlı değil.
Duyarlı olanlar (BESLR, SAYAS, BVSAN) zaten F4'te eleniyor.

## Sonuç (23 aday)
| Adım | Geçen |
|---|---|
| FL + F1 + F2 | 23 |
| F3 (bakım capex / FAVÖK ≤ %35) | 19 |
| F4 – F6 | 5 |
| F8 | 4 (MRSHL elenir: dönem toplamı reel zarar) |
| F7 | **3: MAVI, NTGAZ, CLEBI** |

F3 eşiği %45 olursa: + **TBORG, LOGO, MTRKS** → 6 şirket (üçü de F4–F8 ve F7'yi geçiyor; TUREX F4'te kalıyor).

## v2 → v2.1 farkları (son listeyi etkilemiyor)
| Kod | v2 F8 | v2.1 F8 | Not |
|---|---|---|---|
| BESLR | ❌ (%9) | ✅ (%14) | F4'te elenir |
| SAYAS | ❌ (%9) | ✅ (%17) | F4'te elenir |
| BVSAN | ✅ (%10) | ❌ (%10'un hemen altı, 2018 bazı) | F4, F5'te elenir |
| NTGAZ | ✅ sınırda (%10) | ✅ (%16) | sınırda olmaktan çıktı |
