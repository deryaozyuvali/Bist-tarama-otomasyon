# Normalleşme ve Dönüş Taraması (v2)

İki önceki çalışmanın birleşimi: Kâr Normalleşmesi taraması (bizim) ve KÖ taramasının
(diğer model) işe yarayan parçaları (kira dahil nakit kontrolü, çeyrek ivmesi).
Tek amaç: **araştırmaya değer adayları, nedenleriyle birlikte, dört ayrı tez altında listelemek.**

Tarama karar vermez. "Kâr neden normalleşsin?" ve "bozulma kalıcı mı?" sorularını
tablolar cevaplayamaz; bunlar her aday için elle sorulur (aşağıda 4. adım).

## 1. Evren

- Finansal olmayan BIST şirketleri (banka, sigorta, GYO, holding, aracı kurum, leasing,
  faktoring, spor, emeklilik, MKYO, GSYO, varlık yönetimi, tasarruf finansman hariç)
- Piyasa değeri ≥ 2 milyar TL
- En az 12 çeyreklik geçmiş, 2026 bilançosu yayınlanmış
- Geçmiş çeyreklerin en az %80'inde çekirdek faaliyet kârı pozitif

## 2. Ölçüler

| Ölçü | Tanım |
|---|---|
| Çekirdek marj | (Brüt kâr + genel yönetim + pazarlama + Ar-Ge giderleri) / satış, son 12 ay. Kur farkı ve "diğer faaliyet" gürültüsü dışarıda. |
| Normal marj | Son 4 çeyrek hariç önceki 24 çeyreğin medyanı ile 2018–2020 medyanından düşük olanı (2021–23 enflasyon şişkinliğine karşı muhafazakâr). |
| Doluluk | Çekirdek marj / normal marj |
| Dönüş sinyali | Son çeyrek marjı > son 12 ay marjı **ve** > geçen yılın aynı çeyreği **ve** > 0 (mevsimselliğe karşı yıllık karşılaştırma) |
| USD ciro oranı | Son 12 ay USD satış / geçmiş 24 çeyreğin medyanı. İş gerçekten küçülüyor mu? |
| FD/FVÖK (normal) | (Piyasa değeri + net borç) / (satış × normal marj) |
| Net borç / FVÖK | Net borç / (satış × max(normal, güncel marj)) |
| Serbest nakit | Son 12 ay işletme nakdi − maddi/maddi olmayan yatırım − kira ödemeleri (TFRS 16). Ayrıca işletme sermayesinden gelen olumlu katkı çıkarılarak tekrar hesaplanır. |
| PD/DD iskontosu | Güncel PD/DD, 2024 ortasından (enflasyon muhasebesi sonrası) bu yana medyanla karşılaştırılır. |

## 3. Gruplar ve filtreler

| Grup | Tez | Koşul | Ek filtre |
|---|---|---|---|
| **B. Teyitli normalleşme** | Kâr dipten dönmeye başladı | Normal marj ≥ %7, doluluk ≤ 0,80, dönüş sinyali var | Net borç ≤ 3 × normal FVÖK; FD/FVÖK (normal) ≤ 10; PD/DD ≤ 1,1 × medyan |
| **A. Erken normalleşme** | Kâr dipte, dönüş henüz yok | Normal marj ≥ %7, doluluk ≤ 0,65 | B ile aynı |
| **C. Yapısal büyüme** | Şirket eski normalinin üstüne çıktı, piyasa fiyatlamadı | Çekirdek marj ≥ 1,2 × 6 yıllık medyan, son çeyrek ≥ geçen yıl, USD ciro ≥ medyan | Net borç ≤ 2 × FVÖK; FD/FVÖK (bugünkü) ≤ 8; serbest nakit > 0 |
| **D. Değer tuzağı adayı** | Ucuz ama iş küçülüyor | A/B koşulunu sağlıyor ama USD ciro < 0,75 × medyan | — |

Grup sırası: önce B kontrol edilir; dönüş sinyali yoksa A; marjı yüksekse C.

## 4. Skor (grup içi öncelik)

| Puan | Koşul |
|---|---|
| +2 | Serbest nakit (kira dahil) pozitif ve işletme sermayesi katkısı olmadan da pozitif |
| +0,5 | Serbest nakit pozitif ama işletme sermayesi katkısına bağlı |
| +1 | Net borç / FVÖK ≤ 1 (net nakit dahil) |
| +1 | PD/DD ≤ 0,7 × 2024 ortası sonrası medyan |
| +1 | FD/FVÖK ≤ 5 (A/B'de normal marjla, C'de bugünkü marjla) |
| +0,5 | A grubunda son çeyrek son 12 ayın üstünde (dönüşe yakın) |
| −0,5 | USD ciro medyanın 0,75–0,90 katı |
| −1 | Serbest nakit verimi −%20'den kötü |

Skor 4 ve üstü "öncelikli araştırma" listesidir.

## 5. Elle yapılacak kontrol (her öncelikli aday için)

1. **Ekonomik değişim:** Kârı ne bastırdı, normalleşmeyi ne tetikleyecek?
2. **Yapısal bozulma:** Kalıcı rekabet (Çin), müşteri kaybı, kapasite fazlası, teknoloji değişimi var mı?
3. **Sermaye ihtiyacı:** Normalleşme için ilave yatırım gerekiyor mu?
4. **Katalizör:** Piyasa bunu ne zaman görebilir (çeyrek sonuçları, faiz indirimi, kur)?
5. **Tezin iptali:** Hangi gelişme fikri geçersiz kılar?
6. **Makro / kredi:** Faiz ve kredi koşulları bu şirketin talebini nasıl etkiliyor? (TTRAK dersi)

## 6. Çalıştırma

`tarama.sql` sorgusu Fintables EVO `veri_sorgula` aracında çalıştırılır (GitHub Actions'ta değil).
Yeni çeyrekte güncellenecekler: `nakit` ve `kira` CTE'lerindeki dönemler, `pd_son` tarihi.
Gerekçe metinleri ve skor, sorgu çıktısından üretilir; sonuçlar `results/normallesme_donus/`.

## 7. Bilinen sınırlar

- Kira ödemesi satırı bazı şirketlerde boş ya da tutarsız (ör. TOASO, TEZOL'de pozitif). O
  şirketlerde serbest nakit kira öncesidir; raporda işaretlenir.
- Serbest nakit faiz öncesidir (firma düzeyi). Borçlu şirkette hissedara kalan nakit daha düşüktür.
- Serbest nakit tek bir 12 aylık dönemdir; yatırım ve işletme sermayesi dalgalanmasına açıktır.
- Çekirdek marj, amortismanı (kiralık mağaza amortismanı dahil) içerir; FAVÖK değildir.
- Normal marj, geçmişte olağanüstü yıllar varsa yanıltabilir (ör. ESCAR'ın %48'i).
- Döngüsel şirketlerde (çelik, çimento, kâğıt, enerji) "normal marj" emtia döngüsüne bağlıdır.
- C grubu, emtia fiyatı zirvesindeki şirketleri yapısal büyüme sanabilir.
- Piyasa değeri ve PD/DD tarama günüdür; fiyat değiştikçe değerleme sütunları eskir.
