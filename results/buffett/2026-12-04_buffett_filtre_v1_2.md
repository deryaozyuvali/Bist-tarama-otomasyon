# BIST Buffett Filtresi v1.2 — F7 fiyat katmanı (2026-12-04)

Sorgu: `buffett/buffett_f7_fiyat.sql` (kalite: `buffett/buffett_filtre.sql` v1.1, F2 std ≤ 8 puan).
Veri: Fintables, son bilanço dönemi (çoğu 2026/9, MAVI 2026/6 — Ocak hesap dönemi), piyasa değeri güncel.

## F7 tanımı
- **Sahip kârı (OE)** = 0,78 × Çekirdek FVÖK_TTM + Amortisman_TTM − Bakım Capex; Bakım Capex ≈ min(Capex, Amortisman).
- **FD** = Piyasa değeri + Net borç (son bilanço).
- **Geçer:** OE / FD ≥ %6 (reel; TMS 29 rakamları) **ve** FD / FAVÖK_TTM ≤ 12.
- Bilgi: SNA getirisi = (FNA − Capex)_TTM / PD; F/K; PD/DD.

## Huni
461 evren → … → F6: **5** (kalite) → F7: **3**

## Kalite filtresinin tamamını geçen 5 şirket
| Kod | Dönem | PD (mr TL) | OE getirisi % | SNA getirisi % | FD/FAVÖK | F/K | PD/DD | F7 |
|---|---|---|---|---|---|---|---|---|
| **MAVI** | 2026/6 | 24,0 | 28,5 | 34,3 | 2,1 | 11,2 | 1,6 | ✅ |
| **NTGAZ** | 2026/9 | 5,6 | 25,1 | 16,4 | 2,3 | 5,3 | 0,9 | ✅ |
| **CLEBI** | 2026/9 | 29,8 | 10,9 | 19,2 | 5,6 | 8,3 | 3,3 | ✅ |
| MRSHL | 2026/9 | 11,7 | 6,1 | 2,5 | 13,0 | −115,3 | 11,0 | ❌ (FD/FAVÖK) |
| FMIZP | 2026/9 | 2,9 | 5,8 | 6,2 | 14,1 | 17,4 | 3,7 | ❌ (OE < %6, FD/FAVÖK) |

## F1+F2'yi geçip F3–F6'dan birinde/birkaçında elenenler (bilgi)
| Kod | Kalite F3–F6 (4 üzerinden) | PD (mr) | OE % | SNA % | FD/FAVÖK | F/K | PD/DD | F7 |
|---|---|---|---|---|---|---|---|---|
| ARASE | 3 | 12,7 | 55,6 | 62,6 | 1,4 | 5,1 | 0,5 | ✅ |
| TBORG | 3 | 36,6 | 25,7 | 12,3 | 2,3 | 9,4 | 1,2 | ✅ |
| SUWEN | 3 | 2,5 | 19,3 | 20,9 | 3,7 | −15,6 | 1,6 | ✅ |
| EGPRO | 3 | 16,8 | 19,0 | 8,2 | 3,9 | 7,7 | 1,4 | ✅ |
| ELITE | 3 | 2,1 | 16,3 | −4,8 | 3,8 | 12,7 | 0,7 | ✅ |
| LOGO | 3 | 11,7 | 11,2 | 10,3 | 4,2 | 12,5 | 2,4 | ✅ |
| MTRKS | 3 | 1,2 | 7,9 | −0,2 | 3,4 | 3,9 | 0,9 | ✅ |
| POLTK | 3 | 8,3 | 0,5 | 0,8 | 87,6 | −116,4 | 24,2 | ❌ |
| ORGE | 2 | 6,6 | 33,6 | 7,8 | 2,3 | 6,6 | 1,2 | ✅ |
| TUREX | 2 | 4,5 | 30,7 | −3,3 | 1,8 | 12,1 | 0,5 | ✅ |
| BESLR | 2 | 6,0 | 28,7 | −25,9 | 2,2 | 4,0 | 0,3 | ✅ |
| KLKIM | 2 | 8,2 | 27,1 | −2,4 | 2,4 | 10,1 | 1,0 | ✅ |
| SAYAS | 2 | 2,9 | 17,9 | 8,5 | 4,3 | 11,3 | 1,6 | ✅ |
| YEOTK | 2 | 20,3 | 17,8 | 0,2 | 4,2 | 8,3 | 3,1 | ✅ |
| KCAER | 2 | 18,7 | 11,9 | 6,3 | 5,4 | 21,3 | 1,2 | ✅ |
| ASTOR | 2 | 159,2 | 6,8 | −1,3 | 10,3 | 31,6 | 3,9 | ✅ |
| KMPUR | 1 | 5,1 | 15,8 | −13,8 | 4,3 | 8,8 | 1,1 | ✅ |
| BVSAN | 1 | 2,0 | 12,5 | −23,7 | 5,5 | 77,5 | 0,7 | ✅ |

## Notlar
- F7 bu evrende gevşek bir eşik: kaliteli 23 şirketin 20'si geçiyor. BIST çarpanları düşük olduğu için asıl ayırt edici olan kalite filtreleri.
- OE getirisi ile SNA getirisi arasında büyük fark (ör. BESLR, BVSAN, KMPUR, TUREX'te SNA negatif) → kâr nakde dönmüyor ya da büyüme capex'i yüksek. Bu şirketler zaten F3/F4'te eleniyor.
- Negatif F/K (MRSHL, SUWEN, POLTK): faaliyet kârı pozitif, ama finansman giderleri/parasal kayıp nedeniyle net kâr negatif. MRSHL'de FD/FAVÖK 13 ve PD/DD 11 ile pahalı.
- Tek dönemlik TTM rakamları kullanıldı; MAVI ve NTGAZ'ın çok yüksek OE getirisi geçici olabilir, normalize (çok yıllık ortalama) kâr ile teyit edilmeli.
- Yatırım tavsiyesi değildir; eleme aracıdır.
