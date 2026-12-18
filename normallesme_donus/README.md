# Normalleşme ve Dönüş Taraması (v2)

İki önceki çalışmanın birleşimi: Kâr Normalleşmesi taraması (bizim) ve KÖ taramasının
(diğer model) işe yarayan parçaları (kira dahil nakit kontrolü, çeyrek ivmesi).
Tek amaç: **araştırmaya değer adayları, nedenleriyle birlikte, dört ayrı tez altında listelemek.**

Tarama karar vermez. "Kâr neden normalleşsin?" ve "bozulma kalıcı mı?" sorularını
tablolar cevaplayamaz; bunlar her aday için elle sorulur (aşağıda 4. adım).

## 1. Evren

- Finansal olmayan BIST şirketleri (banka, sigorta, GYO, holding, aracı kurum, leasing,
  faktoring, spor, emeklilik, MKYO, GSYO, varlık yönetimi, tasarruf finansman hariç)
- Büyüklük alt sınırı yok (18.12.2026'ya kadar ≥ 2 milyar TL idi). Küçük şirketler elenmez; likidite bayrağı alır:
  son 3 ayın medyan günlük işlem hacmi (`hacim_mn`) ve fiili dolaşım oranı (`fdo`) raporda görünür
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

**Ek filtreler satırı silmez.** Sorgu, marj koşulunu geçen her şirketi döndürür ve hangi ek filtreye takıldığını
`e_borc`, `e_pahali`, `e_ek` bayraklarıyla yazar. Böylece bilançosu ya da değerlemesi zayıf ama ortamı lehte bir
şirket gözden kaybolmaz; ortam katmanı (bölüm 5) onu geri çağırabilir.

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
| −1 | Özkaynak negatif (PD/DD eksi) |
| −0,5 | Medyan günlük işlem hacmi 5 mn TL'nin altında (çok sığ) |

Risk olarak ayrıca yazılır (puan etkisi yok): günlük hacim 5–20 mn TL (sığ), fiili dolaşım %10'un altında (hakim ortak riski).

Skor 4 ve üstü "öncelikli araştırma" listesidir.

## 5. Ortam katmanı (`ortam.csv`): senin alanın

Tarama rakam okur, ortam okumaz. Kadirhan'ın TTRAK satışı tam bu boşluktadır: finansallar iyiydi, ortamı okuyup sattı.
Aynı mantıkla zayıf bir bilançoyu da ortam lehteyse alabilir. `ortam.csv` bu kararı sisteme sokmanın yeridir.

| Sütun | Anlamı |
|---|---|
| `hedef` | Hisse kodu (`BRISA`) ya da taramadaki sektör adı (`Ana Metal`). Hisse satırı sektör satırını ezer. |
| `yon` | −2 … +2. Skora eklenir (`toplam = skor + yon`). |
| `karar` | Boş ya da `al` / `izle` / `sat` / `kaçın`. Doluysa tarama sonucunu tamamen ezer. |
| `gerekce` | Ortamı neden böyle okuduğun; raporda aynen görünür. |
| `gozden_gecir` | Bu tarihten sonra görüş "süresi geçti" diye işaretlenir. |

Sonuç sınıfları (`karar` sütunu):

| Sınıf | Koşul | Ne demek |
|---|---|---|
| **Senin kararın** | `karar` dolu | Tarama ne derse desin geçerli olan senin kararın |
| **Ortam uyarısı** | Taramayı geçti, ortam ≤ −1 | Rakamlar iyi, ortam kötü: elindeyse satış, değilse kaçınma adayı (TTRAK tipi) |
| **Ortam fırsatı** | Ek filtreye takıldı, ortam ≥ +1 | Bilanço/değerleme zayıf, ortam lehte: tez taşıyacak, manuel inceleme |
| **Aday** | Taramayı geçti, ortam ≥ 0 | Normal aday listesi, `toplam` ile sıralı |
| **Elendi** | Ek filtreye takıldı, ortam ≤ 0 | Raporun sonunda nedeniyle birlikte tablo halinde durur |
| **Değer tuzağı** | D grubu | — |

Taramaya hiç girmeyen bir hisse için de (ör. elindeki bir hisse için `sat`) satır yazabilirsin; raporda ayrı bölümde görünür.

Ortamı okurken sorulacaklar: kredi koşulları ve faiz (talebi kim finanse ediyor?), kanal/bayi stokları (talep öne mi çekildi?),
sübvansiyon ve regülasyon, fiyatlama gücü, reel kur, rakiplerin davranışı, hakim ortak ve likidite.

## 6. Elle yapılacak kontrol (her öncelikli aday için)

1. **Ekonomik değişim:** Kârı ne bastırdı, normalleşmeyi ne tetikleyecek?
2. **Yapısal bozulma:** Kalıcı rekabet (Çin), müşteri kaybı, kapasite fazlası, teknoloji değişimi var mı?
3. **Sermaye ihtiyacı:** Normalleşme için ilave yatırım gerekiyor mu?
4. **Katalizör:** Piyasa bunu ne zaman görebilir (çeyrek sonuçları, faiz indirimi, kur)?
5. **Tezin iptali:** Hangi gelişme fikri geçersiz kılar?
6. **Makro / kredi:** Faiz ve kredi koşulları bu şirketin talebini nasıl etkiliyor? (TTRAK dersi)

## 7. Çalıştırma

`tarama.sql` sorgusu Fintables EVO `veri_sorgula` aracında çalıştırılır (GitHub Actions'ta değil).
Yeni çeyrekte güncellenecekler: `nakit` ve `kira` CTE'lerindeki dönemler, `pd_son` tarihi.
Gerekçe metinleri, skor ve ortam katmanı sorgu çıktısından üretilir; sonuçlar `results/normallesme_donus/`:

```
python3 gerekce_uret.py ham_cikti.md [likidite.md] --csv ../results/normallesme_donus/YYYY-MM-DD.csv \
  --latest ../results/normallesme_donus/latest.csv --md adaylar.md --ortam ortam.csv --tarih YYYY-MM-DD
```

Ortam görüşünü değiştirdiğinde sorguyu yeniden çalıştırmak gerekmez; aynı ham çıktıyla betiği yeniden çalıştırmak yeter.

## 8. Bilinen sınırlar

- Kira ödemesi satırı bazı şirketlerde boş ya da tutarsız (ör. TOASO, TEZOL'de pozitif). O
  şirketlerde serbest nakit kira öncesidir; raporda işaretlenir.
- Serbest nakit faiz öncesidir (firma düzeyi). Borçlu şirkette hissedara kalan nakit daha düşüktür.
- Serbest nakit tek bir 12 aylık dönemdir; yatırım ve işletme sermayesi dalgalanmasına açıktır.
- Çekirdek marj, amortismanı (kiralık mağaza amortismanı dahil) içerir; FAVÖK değildir.
- Normal marj, geçmişte olağanüstü yıllar varsa yanıltabilir (ör. ESCAR'ın %48'i).
- Döngüsel şirketlerde (çelik, çimento, kâğıt, enerji) "normal marj" emtia döngüsüne bağlıdır.
- C grubu, emtia fiyatı zirvesindeki şirketleri yapısal büyüme sanabilir.
- Piyasa değeri ve PD/DD tarama günüdür; fiyat değiştikçe değerleme sütunları eskir.
