# Buffett Kalite Filtresi v1 — Sonuç (2026-12-04)

Sorgu: `buffett/buffett_filtre.sql` · Veri: Fintables (2016–2025 yıllık + 2026/9 son 12 ay) · TÜFE ile reel.
Metodoloji: `docs/buffett_sentez.md` §8.

## Huni

| Aşama | Kalan |
|---|---|
| Evren (standart şablon; holding, GYO/gayrimenkul, finansallar hariç) | 461 |
| FL Likidite (ort. günlük hacim ≥ 5 mn TL, Eylül 2026'dan beri) | 417 |
| F1 Reel ROIC (10y medyan ≥ %10, son 3 dönem medyan ≥ %12, 2022+ negatif yok) | 37 |
| F2 Brüt marj (medyan ≥ %15, std ≤ 6 puan) | 14 |
| F3 Sermaye hafifliği (5y Capex / FNA ≤ %60) | 6 |
| F4 Nakit kalitesi (5y SNA > 0, FNA / FAVÖK ≥ %60) | 3 |
| F5 Bilanço (Net borç / FAVÖK ≤ 2) | 3 |
| F6 Sulandırma (2021+ bedelli toplamı ≤ %10) | **3** |

Tek başına geçen sayılar: F1 40 · F2 123 · F3 153 · F4 182 · F5 244 · F6 386.

## F1'i geçen 37 şirket (likit olanlar)

Kolonlar: `pd_mr` piyasa değeri (milyar TL) · `hcm_m` ort. günlük hacim (mn TL) · `roic10` 2016–2025 reel ROIC **ortalaması** (%) (filtre medyan kullanır; ortalama uç değerlerden etkilenir) · `roic_ttm` son 12 ay ROIC (%) · `gm` ort. brüt marj (%) · `gm_var` brüt marj varyansı (puan²; ≤ 36 ⇔ std ≤ 6 puan) · `capex_fna` 5y Capex / FNA (%) · `fna_favok` 5y FNA / FAVÖK (%) · `nb_fvk` Net borç / FAVÖK · `bdl` 2021+ bedelli toplamı (%) · `f2..f6` geçti mi (1/0).

| kod | sektör | pd_mr | hcm_m | roic10 | roic_ttm | gm | gm_var | capex_fna | fna_favok | nb_fvk | bdl | f2 | f3 | f4 | f5 | f6 | top |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **MAVI** | Tekstil, Giyim ve Deri | 24 | 218 | 30 | – | 50 | 1 | 21 | 90 | -0.5 | 0 | 1 | 1 | 1 | 1 | 1 | 5 |
| **CLEBI** | Ulaştırma | 30 | 29 | 10 | 26 | 31 | 15 | 38 | 87 | 0.8 | 0 | 1 | 1 | 1 | 1 | 1 | 5 |
| **NTGAZ** | Enerji Üretim ve Dağıtım | 6 | 40 | 7 | 23 | 23 | 25 | 60 | 71 | -0.1 | 0 | 1 | 1 | 1 | 1 | 1 | 5 |
| MRSHL | Kimya ve Plastik | 12 | 32 | 166 | 30 | 32 | 38 | 31 | 82 | 0.4 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| INDES | Teknolojik Ürün Ticareti | 6 | 62 | 67 | 48 | 5 | 0 | 30 | 78 | 0.0 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| PCILT | Destek ve Hizmet | 3 | 38 | 50 | 47 | 8 | 1 | 10 | 71 | -1.9 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| MACKO | Destek ve Hizmet | 2 | 16 | 44 | 49 | 67 | 146 | 14 | 72 | 0.2 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| FMIZP | Otomotiv Yan Sanayi | 3 | 15 | 34 | 37 | 23 | 50 | 23 | 145 | -2.9 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| BEYAZ | Destek ve Hizmet | 1 | 11 | 20 | 19 | 5 | 5 | 30 | 182 | -0.2 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| POLTK | Ana Metal | 8 | 28 | 19 | 13 | 33 | 18 | 27 | 42 | -0.7 | 0 | 1 | 1 | 0 | 1 | 1 | 4 |
| ALCTL | Haberleşme | 2 | 24 | 16 | 6 | 15 | 43 | 3 | 68 | -3.9 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| EGPRO | Kimya ve Plastik | 17 | 27 | 13 | 24 | 31 | 15 | 35 | 44 | -0.1 | 0 | 1 | 1 | 0 | 1 | 1 | 4 |
| TUPRS | Kimya ve Plastik | 637 | 7948 | 13 | 39 | 10 | 12 | 17 | 80 | -1.1 | 0 | 0 | 1 | 1 | 1 | 1 | 4 |
| SUWEN | Tekstil, Giyim ve Deri | 2 | 27 | 9 | 10 | 56 | 22 | 46 | 58 | 1.8 | 0 | 1 | 1 | 0 | 1 | 1 | 4 |
| PENTA | Teknolojik Ürün Ticareti | 3 | 16 | 38 | 16 | 7 | 0 | 11 | 46 | 1.0 | 0 | 0 | 1 | 0 | 1 | 1 | 3 |
| YEOTK | Enerji Teknolojileri | 20 | 394 | 36 | 36 | 26 | 27 | 294 | 22 | 0.9 | 0 | 1 | 0 | 0 | 1 | 1 | 3 |
| BFREN | Otomotiv Yan Sanayi | 11 | 19 | 28 | 21 | 14 | 14 | 38 | 94 | -1.1 | 300 | 0 | 1 | 1 | 1 | 0 | 3 |
| KLKIM | Kimya ve Plastik | 8 | 23 | 23 | 26 | 37 | 13 | 64 | 55 | -0.5 | 0 | 1 | 0 | 0 | 1 | 1 | 3 |
| MTRKS | Bilişim ve Yazılım | 1 | 18 | 21 | 7 | 20 | 50 | 100 | 63 | 0.3 | 0 | 0 | 0 | 1 | 1 | 1 | 3 |
| TBORG | Gıda ve İçecek | 37 | 13 | 21 | 24 | 51 | 39 | 76 | 68 | -0.2 | 0 | 0 | 0 | 1 | 1 | 1 | 3 |
| BRLSM | Enerji Teknolojileri | 2 | 86 | 20 | 18 | 14 | 29 | 57 | 11 | 0.9 | 0 | 0 | 1 | 0 | 1 | 1 | 3 |
| ASTOR | Enerji Teknolojileri | 158 | 7641 | 20 | 24 | 31 | 27 | 64 | 54 | 0.3 | 0 | 1 | 0 | 0 | 1 | 1 | 3 |
| ELITE | Gıda ve İçecek | 2 | 15 | 18 | 11 | 54 | 48 | 42 | 51 | 0.0 | 0 | 0 | 1 | 0 | 1 | 1 | 3 |
| TGSAS | Toptan ve Perakende Ticaret | 2 | 109 | 15 | 36 | 95 | 102 | 8 | 38 | -0.1 | 0 | 0 | 1 | 0 | 1 | 1 | 3 |
| GRSEL | Servis Taşımacılığı ve Araç Kiralama | 22 | 73 | 14 | 26 | 19 | 72 | 83 | 68 | -0.4 | 0 | 0 | 0 | 1 | 1 | 1 | 3 |
| LOGO | Bilişim ve Yazılım | 12 | 66 | 12 | 30 | 87 | 62 | 66 | 83 | -0.3 | 0 | 0 | 0 | 1 | 1 | 1 | 3 |
| ARASE | Enerji Üretim ve Dağıtım | 13 | 35 | 12 | 27 | 23 | 40 | 1 | 36 | 0.1 | 0 | 0 | 1 | 0 | 1 | 1 | 3 |
| TUREX | Servis Taşımacılığı ve Araç Kiralama | 4 | 51 | 6 | 15 | 18 | 8 | 117 | 71 | 0.1 | 0 | 1 | 0 | 0 | 1 | 1 | 3 |
| KCAER | Ana Metal | 19 | 136 | 6 | 14 | 17 | 8 | 65 | 52 | 0.7 | 0 | 1 | 0 | 0 | 1 | 1 | 3 |
| BESLR | Gıda ve İçecek | 6 | 19 | 4 | 12 | 21 | 10 | 67 | 19 | 1.2 | 0 | 1 | 0 | 0 | 1 | 1 | 3 |
| ATATP | Bilişim ve Yazılım | 16 | 143 | 29 | 32 | 47 | 293 | 75 | 60 | -0.2 | 0 | 0 | 0 | 0 | 1 | 1 | 2 |
| ORGE | Enerji Teknolojileri | 7 | 94 | 26 | 40 | 44 | 52 | -118 | -1 | -0.1 | 0 | 0 | 0 | 0 | 1 | 1 | 2 |
| BVSAN | İmalat | 2 | 80 | 18 | 9 | 18 | 21 | -213 | -25 | 2.1 | 0 | 1 | 0 | 0 | 0 | 1 | 2 |
| ARDYZ | Bilişim ve Yazılım | 13 | 351 | 17 | 28 | 65 | 91 | 164 | 52 | 0.4 | 0 | 0 | 0 | 0 | 1 | 1 | 2 |
| LINK | Bilişim ve Yazılım | 2 | 44 | 17 | 15 | 74 | 410 | 333 | 11 | 0.1 | 0 | 0 | 0 | 0 | 1 | 1 | 2 |
| SAYAS | Enerji Teknolojileri | 3 | 51 | 11 | 29 | 23 | 48 | 98 | 36 | -0.4 | 0 | 0 | 0 | 0 | 1 | 1 | 2 |
| KMPUR | Kimya ve Plastik | 5 | 20 | 8 | 16 | 17 | 6 | 85 | 32 | 2.4 | 0 | 1 | 0 | 0 | 0 | 1 | 2 |

## Notlar / bilinen sınırlar

- Bu bir **kalite** filtresi; **fiyat (F7) henüz uygulanmadı**. Listede olmak "ucuz" demek değil.
- MAVI'nin hesap dönemi Ocak'ta bitiyor; Eylül 2026 son 12 ay verisi yok, F5 2025 yıl sonu ile hesaplandı.
- `capex_fna` negatif (ORGE, BVSAN): 5 yıllık toplam faaliyet nakit akışı negatif → F3/F4 kalır.
- 2021 nominal yılda TÜFE %36 olduğundan reel ROIC'ler 2021'de düşük; TMS 29 (2022+) yılları zaten reel.
- Borsadan çıkmış şirketler veride yok → bu liste geriye dönük performans testi için hayatta kalma yanlılığı taşır.
- Yatırım tavsiyesi değildir; filtre çıktısı derin analiz için aday listesidir.
