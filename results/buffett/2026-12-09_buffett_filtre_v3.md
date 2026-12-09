# BIST Buffett Filtresi v3: enflasyon çevrimi düzeltildi, F8 sıkılaştı, F9 eklendi (2026-12-09)

Sorgu: `buffett/buffett_filtre.sql` (v3). Değişikliklerin çıkış noktası, Tuborg üzerine 10 kriterlik bir videoyla yaptığımız karşılaştırma.

## v3'te ne değişti

1. **Veri hatası düzeltildi (en önemli değişiklik).** Fintables, enflasyon muhasebesi (TMS 29) dönemine ait tutarları, yani 2022/12 ve sonrası yıllık ve son 12 ay rakamlarını, şirketin **son raporunun satın alma gücüyle** saklıyor.
   - Kanıt 1: TBORG'un 2024 hasılatı kendi raporunda 30,15 mr TL (Aralık 2024 TL'si). Veritabanında 49,06 mr TL. Aradaki oran 1,627; bu da tam olarak TÜFE Eylül 2026 / TÜFE Aralık 2024.
   - Kanıt 2: MAVI'de oran 1,216 ve hem 2024 hem 2025 için aynı.
   - v2 bu rakamları "kendi yılının Aralık TL'si" sayıp bir kez daha enflasyonla büyütüyordu. Hata oranı 2022 için yaklaşık 3,9 kat, 2025 için yaklaşık 1,24 kat.
   - Oranlara dayanan F1 (ROIC) ve F2 (brüt marj) bundan etkilenmedi. Tutar toplayan F3, F4 ve F8 etkilendi.
2. **F8 sıkılaştı.**
   - NOPAT artık sabit %22 vergiyle değil, şirketin efektif vergisiyle hesaplanıyor (vergi / vergi öncesi kâr, %20–%55 arasına sınırlı).
   - Artımsal getirinin **hem NOPAT hem net kârla** %10 veya üstünde olması gerekiyor.
   - Dağıtım yolu (kârın en az %80'ini dağıtmak) değişmedi.
3. **F9 eklendi (reel kâr büyümesi):** 2024–25 ortalama reel net kâr, başlangıç penceresinin ortalamasından yüksek olmalı.
4. **İki uyarı eklendi. Bunlar eleme yapmıyor, sadece işaretliyor:**
   - **U1:** Pazarlama ve yönetim giderinin brüt kâra oranı, son 12 ayda 2016–21 ortalamasından 10 puandan fazla yüksek.
   - **U2:** Son 12 ayın reel NOPAT'ı, 2016'dan bugüne zirvesinin %60'ının altında.

## Huni (23 aday, kümülatif)

| Adım | Geçen | Elenen |
|---|---|---|
| F1 + F2 | 23 | |
| F3 bakım yatırımı / FAVÖK ≤ %45 | 23 | |
| F4 nakit kalitesi | 9 | |
| F5, F6 | 9 | |
| F8 sermaye tahsisi (v3) | 5 | TBORG, LOGO, FMIZP, TUREX |
| F9 reel kâr büyümesi | 5 | |
| F7 fiyat | **5** | |

## Son liste

| Kod | Şirket | Bakım / FAVÖK % | FNA / FAVÖK % | Dağıtım % | Artımsal getiri, NOPAT % | Artımsal getiri, net kâr % | TTM / zirve % | Sahip kârı getirisi % | FD/FAVÖK | Uyarı |
|---|---|---|---|---|---|---|---|---|---|---|
| CLEBI | Çelebi Hava Servisi | 18 | 86 | 46 | 24 | 35 | 100 | 11,8 | 5,2 | — |
| KLKIM | Kalekim Kimyevi Maddeler (yeni) | 13 | 62 | 13 | 22 | 17 | 61 | 27,5 | 2,4 | U2 sınırda |
| MAVI | Mavi Giyim | 19 | 96 | 22 | 19 | 17 | 44 | 23,9 | 2,4 | **U2** |
| NTGAZ | Naturelgaz | 27 | 74 | 29 | 24 | 34 | 39 | 25,8 | 2,2 | **U2** |
| MTRKS | Matriks Finansal Teknolojiler | 40 | 69 | 10 | 28 | 28 | 29 | 8,2 | 3,3 | **U2** |

KLKIM'in F8 penceresi 2018–19'dan başlıyor; diğerlerininki 2016–17'den.

## v2.2'ye göre değişenler

- **TBORG çıktı.** F8'de artımsal getiri NOPAT ile %7, net kârla %5 (v2.2'de %22 görünüyordu).
  - Sebep 1: Efektif vergi %45; biz sabit %22 kullanıyorduk.
  - Sebep 2: 2024–25 kâr rakamları hatalı çevrimle şişmişti.
  - Bu sonuç videodaki "içeride kalan 23 milyar, reel kâr yalnızca yaklaşık 0,5 milyar arttı" bulgusuyla örtüşüyor.
  - Ayrıca U1 uyarısı da var: pazarlama ve yönetim gideri brüt kârın %53'ünden %69'una çıktı.
- **LOGO çıktı.** Artımsal getiri NOPAT ile yaklaşık %10, net kârla %9; eşiğin hemen altında. Sınırda bir durum.
- **KLKIM girdi.** v2'de FNA / FAVÖK oranı 2021'in yanlış ağırlıklandırılması yüzünden %60'ın altında kalıyordu. Doğru çevrimle %62 ve F4'ü geçiyor, ama sınırda.

## U2 uyarısı: Buffett açısından nasıl okunmalı

MAVI, NTGAZ ve MTRKS'nin son 12 aylık reel faaliyet kârı, zirve yıllarının (2022–23) yarısının altında. Bu nedenle U2'yi eleme kriteri yapmadık.
- Buffett'ın en iyi alımlarının bir kısmı, iyi şirketlerin **geçici** sıkıntıda olduğu dönemlerde yapıldı.
- Ama bu durum geçici değil de kalıcıysa (rekabet aşınması, talep kaybı) şirket hendeğini kaybediyor olabilir.
- Hangisinin geçerli olduğuna bu üç şirket için faaliyet raporu okunarak elle bakılmalı.
- U2 eleme yapılsaydı liste **CLEBI ve KLKIM**'e inerdi.

Yatırım tavsiyesi değildir; eleme aracıdır.
