# Kâr Normalleşmesi Taraması

Kadirhan Öztürk'ün BIST tezinden türetildi: *"Türkiye'de fırsat düşük F/K'da değil;
ekonomik koşullar normalleşirse kârı çok hızlı büyüyebilecek şirketlerde."*

Aranan şirket: **geçmişte iyi para kazanmış, işi küçülmemiş, kârı şu an geçici
olarak baskı altında, bilançosu kötü dönemi taşıyabilecek ve piyasanın henüz
normalleşmeyi fiyatlamadığı** şirket.

## Veri ve çalıştırma

- Kaynak: Fintables (EVO MCP, `veri_sorgula`). Sorgu: [`tarama.sql`](tarama.sql)
- Bu tarama **GitHub Actions'ta çalışmıyor**. yfinance'te 6 yıllık çeyreklik
  gelir tablosu verisi yok. Claude oturumunda EVO aracıyla çalıştırılıyor.
  Sonuçlar `results/kar_normallesmesi/<TARİH>.csv` ve `latest.csv` dosyalarına yazılıyor.
- Bilançolar çeyreklik geldiği için tarama ayda bir, ya da bilanço sezonundan
  sonra çalıştırılırsa yeterli.

## Tanımlar

**Çekirdek faaliyet kârı** = Brüt Kâr − Genel Yönetim − Pazarlama/Satış/Dağıtım − Ar-Ge

"Faaliyet Kârı" kalemi kullanılmadı. Türkiye'de bu kalem *diğer faaliyet
gelirleri* içindeki kur farkı ve vade farkı yüzünden çok oynak. FAVÖK geçmişi de
veritabanında 2021 sonundan başlıyor.

Bütün marjlar **TTM** (son 12 ay) bazında hesaplanıyor.

**Normal marj** iki medyandan düşük olanı:
1. Son 4 çeyrek hariç önceki 24 çeyreğin medyanı (yaklaşık 6 yıl)
2. 2018–2020 medyanı

İkinci medyanın amacı şu: 2021–2023 arasında enflasyon muhasebesi (TMS 29)
uygulanmadan raporlanan marjlar, ucuz stokların getirdiği kazançlarla şişti. Bu
dönemi "normal" saymak, normalleşme potansiyelini olduğundan büyük gösterir.

## Filtreler

| # | Koşul | Eşik | Anlamı |
|---|---|---|---|
| 1 | Normal marj | ≥ %7 | Geçmişte gerçekten para kazanan iş |
| 2 | Pozitif marjlı dönem oranı | ≥ %80 | Tek seferlik iyi yıl değil, istikrar |
| 3 | Güncel TTM marj / normal marj | ≤ 0,65 | Kâr baskı altında |
| 4 | USD TTM ciro / tarihsel medyan | ≥ 0,85 | İş küçülmemiş (pazar konumunun yaklaşık göstergesi) |
| 5 | Net borç / normalize çekirdek FVÖK | ≤ 3 | Kötü dönemi atlatabilir |
| 6 | Normalize FD/FVÖK | ≤ 10 | Normalleşme fiyatlanmamış |
| 7 | PD/DD / 2024-06 sonrası medyanı | ≤ 1,1 | Hisse henüz yeniden fiyatlanmamış |

Evrene girme koşulları: piyasa değeri ≥ 2 milyar TL; banka, sigorta, GYO,
holding, aracı kurum, leasing, faktoring ve benzeri sektörler hariç.

## Çıktı sütunları

| Sütun | Açıklama |
|---|---|
| `normal_marj` / `guncel_marj_ttm` | Çekirdek faaliyet marjı (%) |
| `marj_dolulugu` | Güncel marj / normal marj. 0,3 değeri marjın normalin %30'unda olduğunu gösterir |
| `donus_sinyali` | Son çeyrek marjı hem TTM marjdan hem geçen yılın aynı çeyreğinden yüksekse **EVET**. Toparlanmanın erken işareti |
| `fd_ebit_guncel` | Bugünkü kârla FD/FVÖK |
| `fd_ebit_normal` | Marj normale dönerse FD/FVÖK. **Sıralama bu sütuna göre** |
| `netborc_normal_ebit` | Negatif değer net nakit demek |

## Sınırlar: tarama aday üretir, karar vermez

Bu tarama Öztürk'ün listesindeki koşulların yalnızca sayılarla ölçülebilen
kısmını kontrol ediyor. Her aday için şu soruların elle cevaplanması gerekiyor:

1. **Marj neden düştü? Çekirdek soru.** Geçici bir sebep mi (talep döngüsü,
   kur, hammadde, sıkı para politikası), yoksa yapısal mı (Çin rekabeti, pazar
   kaybı, regülasyon)? Yapısal bir düşüş normal marjı geçersiz kılar. Bu
   durumdaki hisse bir değer tuzağıdır.
2. **Rekabet avantajı korunuyor mu?** USD ciro filtresi kaba bir gösterge.
   Pazar payı verisine ayrıca bakılmalı.
3. **Geçmiş marj gerçekten tekrarlanabilir mi?** Örneğin araç kiralama, çelik
   ve enerji şirketlerinin 2021–23 marjları emtia veya ikinci el fiyat
   döngüsünün tepesinden geliyor olabilir.
4. **PD/DD karşılaştırması:** TMS 29 geçişindeki yeniden değerlemeler bazı
   şirketlerde özkaynağı sıçratmış olabilir. Yani PD/DD'nin medyana göre düşük
   görünmesi her zaman ucuzluk anlamına gelmeyebilir.
5. **Likidite:** 2 milyar TL piyasa değeri alt sınırı düşük. Pozisyon
   büyüklüğü için günlük işlem hacmine ayrıca bakılmalı.
