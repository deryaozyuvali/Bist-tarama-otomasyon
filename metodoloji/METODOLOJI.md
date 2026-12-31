# BIST hisse seçim metodolojisi

Okunan yazılardan katman katman kuruluyor. Her yazı bir katman. Yazıların metni buraya konmaz (depo herkese açık); yalnız kendi
cümlelerimizle kurallar, kaynağı ve verilen kararlar yazılır. Sıfırdan kuruluyor: Çağkan ve GEM çalışmaları kural kaynağı değil,
sonradan karşılaştırma için. Onların hazır verisi kullanılır.

Kural türleri: **ELEME** (geçemeyen çıkar) · **PUAN** (sıralar) · **SORU** (elle bakılır) · **İLKE** (düşünme biçimi)
Kaynak: **[Y]** yazar söylüyor · **[B]** bizim BIST uyarlamamız ya da eklememiz

## Zihniyet

1. Verim ucuzluk değildir. Bir nakit akışının değeri, istenen getiri ile sürdürülebilir büyüme arasındaki makastır. [Y, katman 1]
2. Formülün sonucu, varsayımı kadar doğrudur. Önce "bu şirket bu modele uyuyor mu", sonra "kaç eder". [Y, katman 1]
3. Büyüme dilek değil hesaptır: dağıtılmayan kâr x özkaynak kârlılığı. [Y, katman 1]
4. Fiyata "ucuz mu" diye değil, "bu fiyat hangi büyümeyi varsayıyor, şirket onu üretebilir mi" diye bakılır. [B, katman 1]

## Kurallar

| No | Tür | Kural | Kaynak |
|---|---|---|---|
| 1.1 | ELEME (yalnız bu yöntem için) | Temettü yöntemi olgun ve istikrarlı şirkete uygulanır: son 6 yılın en az 5'inde ödeme; 2024, 2025 ve son 12 ay kârlı | İlke [Y], eşikler [B] |
| 1.2 | ELEME (yalnız bu yöntem için) | Temettü son 12 ayın hem kârından hem serbest nakit akışından küçük | [B] |
| 1.3 | PUAN | Değer = gelecek yılın temettüsü / (Ke − g) | [Y] |
| 1.4 | Sınır | g = (1 − dağıtım oranı) x özkaynak kârlılığı; g < Ke | [Y] |
| 1.5 | Sınır | g reel olarak en çok %3 (şirket ekonomiden sonsuza dek hızlı büyüyemez) | Fikir [Y], %3 [B] |
| 1.6 | Sınır | Hesap reel yapılır. TMS 29 kârı ve özkaynağı reeldir; nominal Ke ile karıştırılmaz | [B] |
| 1.6a | Sınır | Ke reel %7 (kullanıcının kararı). Reel %10 ile de değeri fiyatın üstünde kalan "dayanıklı", yalnız %7 ile geçen "aday" | Karar + [B] |
| 1.7 | Sınır | Bir defalık yüksek ödeme sayılmaz: 2026 ödemesi ile üç yıl ortalamasının küçüğü | [B] |
| 1.8 | SORU | Kâr artıyor mu, eriyor mu? Eriyen kârda sabit büyüme varsayımı tutmaz | [B] |
| 1.9 | İLKE | Özkaynak kârlılığı Ke'nin altındaysa kârı şirkette tutmak değer yakar: o şirkette büyüme artı değil eksidir | Formülün sonucu [B] |

Yöntemin uygulanmadığı yerler: kârının çoğunu şirkette tutup hızlı büyüyenler (1.5 yüzünden haksız yere pahalı çıkar), GYO ve holding
(kâr çoğu kez nakit olmayan değer artışı), banka ve sigorta (enflasyon muhasebesi yok; nominal hesap ister, henüz yapılmadı).

## Katmanlar

### Katman 1: Temettü akışının değeri (Gordon büyüme modeli)

- **Kaynak:** Substack yazısı; yazar adı ve tarihi bekleniyor.
- **Hesap:** `python3 temel/temettu_degeri.py [--ke 0.07]`, veri `temel/ham/temettu/girdi.csv` (30.12.2026 kapanışı).
- **BIST sonucu:** 2026'da ödeyen finans dışı 154 şirketten 85'i düzenli ödüyor; GYO ve holdingler çıkınca 70, kârlı olanlar 51, temettüsü
  kârla karşılanan 46, nakitle de karşılanan 26. Değeri fiyatın üstünde çıkan: Ke %7'de 13; bunların 4'ü %10'da da
  geçiyor (dayanıklı), 9'u yalnız %7'de (aday). Ke %7 iken büyüme tavanı %2 olursa 9, %1 olursa 8, sıfır olursa 5 şirket kalıyor.
- **Eksik:** 2026/9 rakamı sorguda olmayan 7 şirket (AYES, BASCM, BORSK, DOCO, ISBIR, KSTUR, SUMAS) hesaba girmedi. Temettü stopajı düşülmedi.
  Özkaynak kârlılığı yalnız üç dönemden; yazar 5-10 yıl istiyor.

## Kararlar ve çelişkiler

| Konu | Durum |
|---|---|
| Çağkan ve GEM ile ilişki | Sıfırdan kuruluyor; kullanıcı itiraz ederse değişir |
| Reel Ke | **Karar (31.12.2026): %7**, kullanıcı. Yazarın %42 örneği %25 enflasyonda reel %13,6 eder |
| Ke ile risksiz getiri | **Gerilim, açık.** Yazar Ke'nin uzun vadeli risksiz getirinin üstünde olmasını istiyor. 10 yıllık tahvil Aralık 2026 sonunda %37,7: reel %7'yi ancak 10 yıllık ortalama enflasyon %28,7 olursa verir, daha düşükse tahvil daha çok kazandırır. %7'nin savunması: bugünkü reel faiz kalıcı değil, uzun vadeli normal oran alınır (yazar da aşırı faiz dönemlerinde bunu öneriyor). Önlem: 1.6a |
| Adil değer Excel'i | O çalışma reel %10 kullanıyor; değiştirilmedi |
| Şirkete göre değişen risk primi (beta) | Açık. Şimdilik herkese aynı Ke |
