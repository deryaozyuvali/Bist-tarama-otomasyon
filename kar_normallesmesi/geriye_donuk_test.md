# Geriye dönük test: Kadirhan Öztürk'ün bilinen BIST kararları

Amaç: İki taramadan hangisinin Kadirhan'ın gerçek kararlarına daha yakın
olduğunu, karar tarihinde bilinebilen verilerle görmek.

- **Bizim tarama:** Kâr Normalleşmesi (`tarama.sql`)
- **Diğer modelin taraması:** KÖ-2 ile KÖ-6 arası, temel eşikler, "en az 3 sinyal" kuralı

Veri: Fintables/EVO. Her kararda o tarihte yayınlanmış son bilanço kullanıldı.

## Kararlar ve kullanılan bilanço

| # | Karar | Tarih | Kullanılan bilanço |
|---|---|---|---|
| A | TTRAK alım | 2023 başı (31.01.2023 alındı) | 2022/9 |
| B | TTRAK satış (model portföyden çıkış) | 20.11.2023 | 2023/9 |
| C | Lider Faktoring (LIDFA) alım | 20.11.2023 | 2023/9 |
| D | TUPRS olumlu görüş | 01.09.2023 | 2023/6 |

## Bizim tarama

| # | Sonuç | Gerekçe |
|---|---|---|
| A | Yakalamadı | Çekirdek marj %14,1, 6 yıllık medyanın (%10,6) **üstünde**. Kâr baskı altında değil, zirvede. |
| B | İşaret yok (doğru) | 9A FAVÖK marjı %21,5, rekor seviyede. |
| C | Kapsam dışı | Faktoring şirketleri evrenden hariç tutuluyor. |
| D | Yakalamadı | FAVÖK marjı %13,5, tarihsel normalin çok üstünde. |

## Diğer modelin taraması

| # | KÖ-2 | KÖ-3 | KÖ-4 | KÖ-5 | KÖ-6 | Toplam | Sonuç |
|---|---|---|---|---|---|---|---|
| A | ✓ (S/FAVÖK %5,2, sınır %5) | ✗ (zirveden −%12,7; FD/FAVÖK 9,6, medyanın üstünde) | ✗ (marj artışı 0,88 puan, sınır 1) | ✓ (ROIC %58,9) | ✓ (çeyrek marjı +2,65 puan)* | 3 | **Yakaladı**, ama ucu ucuna |
| B | ✗ (net nakit) | ✗ (zirveden −%24,8 ama FD/FAVÖK medyanın üstünde) | ✓ (16,7 → 20,1 → 21,5) | ? (ROIC verisi yok) | ✓/? (+8,4 puan; nakit verisi yok) | 1–3 | **Alım işareti verebilirdi**; Kadirhan bu tarihte satıyordu |
| C | ✗ (takip oranı düşüşü 0,38 puan, sınır 0,5) | ✗ (PD/DD medyanın üstünde) | ✓ (ROE 64 → 69 → 78) | ✓* | ✓ (çeyrek kârı > 1,15 × TTM/4) | 3 | **Yakaladı** |
| D | ✗ (net nakit) | ✗ (zirveden −%2,8) | ✓ (11,3 → 12,9 → 13,5) | ? (ROIC verisi yok) | ✓/? (+2,3 puan; nakit verisi yok) | 2–3 | Sınırda |

\* Kontrol edilemeyen alt koşullar var: KÖ-5'te emsal medyanı, KÖ-6'da nakit/satış oranının yıllık karşılaştırması.

## Sonuçlar

1. **Kadirhan'ın 2023'teki bilinen BIST alımları kâr normalleşmesi değildi.** TTRAK
   ve TUPRS'ta marjlar zirvedeydi. Tezleri yapısal talep (traktör arz açığı)
   ve yapısal arz kısıtına (Avrupa rafineri kapasitesi) dayanıyordu. Bu yüzden
   bizim tarama bu kararları yakalayamaz; zaten bunları aramak için kurulmadı.
2. **Diğer modelin taraması 2023 davranışına daha yakın.** Marj momentumu
   ölçtüğü için A ve C'yi yakalıyor, D'de sınırda. Ama A'yı tek bir eşiğin
   ucundan (%5,2'ye karşı %5) yakalıyor. Sıkı eşikte (%6) A elenir.
3. **Hiçbir tarama satış kararını açıklayamıyor.** B'de belirleyici bilgi kredi
   sıkılaşması, yani bilançoda olmayan makro bir değişkendi. Momentum taraması
   tam Kadirhan'ın sattığı anda TTRAK'a alım işareti verebilirdi.
4. **Kâr normalleşmesi teması Kadirhan için yeni (25.11.2026).** Bu tema için
   henüz sonuçlanmış bir karar yok. O yüzden bizim tarama ne doğrulanabilir ne
   de çürütülebilir.

## Sınırlar

- Örneklem dört karar. İstatistiksel bir sonuç çıkmaz, sadece yön gösterir.
- 2023 ara dönemlerinde TTM gelir tablosu, nakit akışı ve ROIC verileri
  veritabanında eksik. Bu muhtemelen TMS 29 geçişinden kaynaklanıyor. B ve D
  için bazı testler hesaplanamadı.
- Veritabanındaki geçmiş rakamların ilk yayınlanan rakamlar mı yoksa sonradan
  düzeltilmiş rakamlar mı olduğu bilinmiyor.
- Kararların tarihleri iki AI raporundaki anlatımlara dayanıyor. TTRAK satış
  adetleri şirket sunumlarından doğrulandı. Diğer tarihler doğrulanmadı.
