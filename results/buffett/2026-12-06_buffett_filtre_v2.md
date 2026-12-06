# BIST Buffett Filtresi v2 — F3 revizyonu + F8 sermaye tahsisi (2026-12-06)

Sorgu: `buffett/buffett_filtre.sql` (v2; F7 fiyat katmanı artık aynı dosyada).
Aday kümesi: FL + F1 + F2'yi geçen 23 şirket (v1.1 ile aynı; F1/F2 değişmedi).

## Değişiklikler
**F3 v1 → v2 (yatırım yükü)**
- v1: 2021–2025 toplam capex / faaliyet nakit akışı ≤ %60. Sorunları: büyüme yatırımını bakım yatırımıyla aynı cezalandırıyordu, paydadaki işletme sermayesi dalgalanması da gürültü katıyordu (FNA'daki zayıflık zaten F4'ün işi).
- v2: 2021–2025 toplam **bakım capex / FAVÖK ≤ %35**; yıllık bakım capex = min(capex, amortisman). Buffett'ın sahip kârı tanımına (1986) uygun: yalnızca "yerinde saymak" için gereken yatırım maliyet sayılıyor. Büyüme yatırımının değer yaratıp yaratmadığına F8 bakıyor.

**F8 (yeni) — sermaye tahsisi**
- Geçer: 2020–2024 reel net kârın **≥ %80'i temettü olarak dağıtıldıysa** VEYA alıkonan reel sermayenin **artımsal reel getirisi ≥ %10** ise.
- Artımsal getiri = (2024–25 ort. reel NOPAT − 2019–20 ort. reel NOPAT) / 2020–2024 alıkonan reel sermaye (net kâr − ödenen temettü + pay ihracından nakit girişi).
- Reel = Aralık 2025 TL'si; nominal yıllar (≤2021) Haziran, TMS 29 yılları Aralık TÜFE'siyle çevrildi.
- Neden piyasa değerine dayalı "1 TL testi" değil: denendi; 23 adaydan 12'si 2020 sonrası halka arz (başlangıç fiyatı yok) ve 2024–25'teki çarpan daralması MAVI/CLEBI/TBORG gibi şirketleri bile 1'in altında bırakıyordu (0,6 civarı). Bu, yönetimin değil piyasanın etkisi.

## Huni (23 aday üzerinde, kümülatif)
| Adım | Geçen |
|---|---|
| FL + F1 + F2 | 23 |
| F3 v2 bakım capex / FAVÖK ≤ %35 | 19 |
| F4 nakit kalitesi | 5 |
| F5 bilanço | 5 |
| F6 sulandırma | 5 |
| **F8 sermaye tahsisi** | **4** (MRSHL elendi) |
| F7 fiyat | **3: MAVI, NTGAZ, CLEBI** |

Sonuç v1.2 ile aynı; ancak FMIZP artık kalite tarafını tamamen geçiyor (F8'i %107 dağıtımla geçiyor), yalnızca fiyatta (F7) takılıyor. MRSHL ise artık F8'de eleniyor: 2020–2024 toplam reel net kârı negatif.

## 23 adayın F3 v2 ve F8 metrikleri
| Kod | Bakım capex / FAVÖK % | Dağıtım % | Artımsal reel getiri % | Alıkonan reel sermaye (mr TL) | F3 | F4 | F5 | F6 | F8 | F7 |
|---|---|---|---|---|---|---|---|---|---|---|
| **CLEBI** | 20 | 45 | 24 | 7,35 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **MAVI** | 19 | 22 | 21 | 21,51 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **NTGAZ** | 27 | 34 | 10 | 7,48 | ✅ | ✅ | ✅ | ✅ | ✅ (sınırda) | ✅ |
| FMIZP | 9 | 107 | 90 | −0,09 | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| MRSHL | 25 | 0 | 25 | 0,78 | ✅ | ✅ | ✅ | ✅ | ❌ (kümülatif zarar) | ❌ |
| TBORG | 44 | 43 | 24 | 18,26 | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| LOGO | 36 | 54 | 28 | 2,91 | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| MTRKS | 40 | 7 | 19 | 1,30 | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| TUREX | 36 | 0 | 14 | 4,24 | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ |
| ARASE | 0 | 18 | 29 | 26,06 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| ASTOR | 8 | 14 | 18 | 50,90 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| EGPRO | 13 | 91 | 193 | 0,79 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| ELITE | 8 | 88 | 65 | 0,57 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| KCAER | 13 | 8 | 11 | 17,12 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| KLKIM | 13 | 19 | 23 | 8,50 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| ORGE | 1 | 0 | 45 | 4,53 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| SUWEN | 27 | 9 | 14 | 4,32 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| YEOTK | 5 | 4 | 46 | 6,20 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| BVSAN | 12 | 0 | 10 | 4,08 | ✅ | ❌ | ❌ | ✅ | ✅ | ✅ |
| KMPUR | 9 | 70 | 13 | 6,84 | ✅ | ❌ | ❌ | ✅ | ✅ | ✅ |
| BESLR | 13 | 0 | 9 | 18,51 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| SAYAS | 8 | 0 | 9 | 2,21 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| POLTK | 10 | 42 | −36 | 0,24 | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |

## F3 gözden geçirme bulguları
- **TBORG F3 v2'de de kalıyor.** Yatırımının yalnızca ~%14'ü büyüme; FAVÖK'ün %44'ü sadece mevcut kapasiteyi korumaya gidiyor. Bu, Buffett ölçüsüyle gerçek bir sermaye yükü (kasa, şişe, soğutucu, dağıtım ekipmanı). Marka/moat güçlü, ama işletme "hafif" değil. F8'i (alıkonan sermayeye %24 reel getiri) ve F7'yi rahat geçiyor.
- Eşik %35 yerine %45 olsaydı TBORG, LOGO ve MTRKS de F4–F8'i geçip son listeye girerdi (6 şirket). Karar kullanıcıda: %35 = Buffett'ın "az sermaye isteyen iş" tanımına sadık; %45 = yüksek getirili ama yatırım yoğun işleri de kabul eder.
- F3 v2 bitişi değiştirmedi: v1'de F3'te elenen ama bakım yükü düşük olanlar (ASTOR, KCAER, KLKIM, YEOTK, …) zaten F4'te (serbest nakit) eleniyor. Yani büyüme yatırımı yapanlar F3'ten değil, nakit üretmedikleri için F4'ten kalıyor; bu daha doğru bir teşhis.

## Notlar ve sınırlar
- F8'in başlangıç dönemi (2019–20) pandemi yılını içeriyor; düşük baz artımsal getiriyi şişirebilir (ör. MAVI). NOPAT artışı yalnızca alıkonan sermayeden değil, fiyatlama gücü ve konjonktürden de gelir — test "alıkonan kâr boşa gitmedi" der, nedenini söylemez.
- Nominal yıllarda (2019–2021) yıl ortası TÜFE ile çevirme yaklaşık bir düzeltmedir.
- NTGAZ'ın artımsal getirisi tam eşikte (%10).
- Yatırım tavsiyesi değildir; eleme aracıdır.
