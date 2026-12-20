# Mental Yatırım metodolojisi: Düzeltilmiş Değer / Temettü

Bu doküman, Mental Yatırım kanalının dört videosundan **yalnızca yayıncının anlattıkları** esas alınarak çıkarılmıştır:

- **Video 1:** Firma değeri / temettü, Gürsel örneği
- **Video 2:** Canlı yayın; MSCI, temettü vermeyenler, kırmızı bayraklar
- **Video 3:** Düzeltilmiş değer ve TMS 33
- **Video 4:** Piyasa düşerken para kazanmak; kazanma koşulu, süreklilik, kademeli satış

İşaretler:
- **[Y]** Yayıncının doğrudan söylediği kural
- **[V]** Yayıncının sayısını vermediği, taramayı mekanikleştirmek için seçilmiş varsayım. Bu parametreler `mental_bist.py` içinden değiştirilebilir.
- **[K]** Yayıncının yönteminde olmayan, kullanıcının eklediği katman. Kararı değiştirmez.

---

## 1. Temel fikir

> Hisseye ev ya da dükkân alır gibi bak: **Ne ödüyorum, karşılığında cebime ne giriyor?** [Y]

- Bugünkü **düzeltilmiş değeri** ödeyerek aldığın şirket, önümüzdeki ~10 yılda dağıtacağı temettülerle kendini geri ödüyorsa al. Hesap reel, yani dolar bazında yapılır. [Y]
- Varsayımlar doğruysa bu bir **"kazanma koşulu"** olur ve fiyat hareketi önemsizleşir. [Y]
- Yatırım fiyatla değil, **net kâr ve temettüyle** takip edilir. Kasap örneği: "İşler nasıl?" sorusunun cevabı "dükkânı 10'a satarım" değildir. [Y]
- Ne kadar kâr edeceğini kabaca bile tahmin edemediğin şirkete yatırım yapılmaz. "Ne aldığını bil." [Y]

**Kazanma koşulu (Video 4)** [Y]
- Örnek: piyasa değeri 10, kasa 4, borç 3, net kâr 2, temettü 1. Kârla 5, temettüyle 10 yılda kendini çıkarır. Fiyat her yıl düşse bile kâr sürdükçe para kazanılır: temettü cebe girer, kalan kâr borcu öder, faiz azaldıkça kâr büyür.
- Kâr zararı = alınan temettüler + o günkü piyasa değeri − alış fiyatı. Toplanan temettüler her yıl yükseldiği için, piyasa değeri sıfıra inse bile bir noktadan sonra zarar mümkün değildir ("sandviç teoremi").
- Koşul: şirket kâr etmeye ve temettü dağıtmaya **devam etmeli**. Temettü yoksa kazanç piyasanın fiyatlamasına mahkûmdur; bu spekülasyondur.
- **Süreklilik koşulu:** Kesin kazanç için kâr ve temettünün en az 10 (tercihen 15) yıl sürmesi gerekir. Buffett'ın "hendek" metaforunun asıl anlamı rekabet değil, işin sürekliliğidir. Giriş bariyeri düşük olsa da süreklilik varsa yeterlidir.
- Takip fiyatla değil, çeyreklik finansallarla yapılır. "Yaptığın işten şüphe mi ediyorsun? Aç net kâr rakamına bir daha bak."

**Hiyerarşi** [Y]

| | Temel | İyi | En iyi |
|---|---|---|---|
| Pay | Piyasa değeri | Firma değeri | **Düzeltilmiş değer** |
| Payda | FAVÖK (kullanılmaz) | Net kâr | **Temettü** |

## 2. Pay: Piyasa değerinden düzeltilmiş değere

### 2.1 Hisse sayısı ve hisse başına kâr [Y] (TMS 33 Md. 10 ve 12)
- **Pay:** Ana ortaklığa düşen net kâr. Dönem net kârı kullanılmaz.
- **Payda:** Dolaşımdaki payların ağırlıklı ortalaması. **Geri alınmış paylar yok sayılır.** Sermayeden düşülmemiş olsalar bile temettü almazlar ve oy hakları yoktur.
- Geri alınmış paylar piyasa değeri ve firma değeri hesabında da düşülür.

### 2.2 Firma değeri (FD) [Y]
```
FD = Piyasa Değeri − Nakit ve Nakit Benzerleri + Finansal Borçlar
Finansal Borçlar = KV borçlanmalar + UV borçlanmaların KV kısmı + UV borçlanmalar
```
Kiralama yükümlülükleri **dahil edilmez**. Sadece banka kredisi ve tahvil gibi gerçek finansal borçlar sayılır.

### 2.3 Düzeltilmiş değer (DD) [Y]

Kalemler birebir taşınmaz; her biri ayrı ayrı değerlendirilir.

| Kalem | Kural |
|---|---|
| **Nakit** | Kontrol bizde olmadığı için yönetime güvene göre iskontolanır. Temettü vermeyen ya da parayı şirketten uygunsuz yollarla çıkaran yönetimde ağır iskonto: 3 birim 0,05–0,1 sayılır. Dürüst yönetimde ~%10 iskonto. Dürüst ve temettü dağıtan yönetimde daha az (10'a 9,7). ROIC sermaye maliyetinden yüksekse ve iyi yatırım fırsatları varsa nakde **prim** bile verilebilir. |
| **Borç** | Kâra göre küçükse olduğu gibi alınır. Kârın katları kadarsa (10 kâra 40 borç) refinansman, likidite ve iflas riski için **ek yük** eklenir. |
| **Stok** | Nakde çevrilebilirliğine göre değerlenir. Kuyumcunun altını ≈ nakit; masa üreticisinin stoğu iskontolanır. |
| **Finansal yatırımlar** | Likit ve güvenli olanlar (Eurobond, DİBS) küçük iskontoyla nakit gibi düşülür. Riskli olanlara (batık şirket tahvili) ek iskonto uygulanır. |
| **Ticari alacaklar, ilişkili taraf alacak/borçları** | Tahsil edilebilirliğe göre düzeltilir. |
| **Konsolidasyon** | Nakit ya da borç ana şirkette mi, bağlı ortaklıkta mı? Bağlı ortaklık temettü veriyor mu? |

Yayıncıya göre pay kısmı, paydaya göre çok daha az tahmin gerektiriyor. "Sadece bu kısmı yapıp mevcut kârla karşılaştırmak bile ciddi alfa üretebilir." [Y]

## 3. Payda: İleriye dönük temettü

- Geçmiş ya da bu yılki temettü değil, **önümüzdeki 5–10 yılın temettüsü** esas alınır ve DCF'teki gibi bugüne indirgenir. [Y]
  - Video 1'deki "geçen yılın temettüsü bu yıl da dağıtılır" varsayımı yalnızca öğretmek amaçlı bir basitleştirmeydi.
- **Tahminin yapı taşları:** ciro, satışların maliyeti, faaliyet giderleri, finansman gelir ve giderleri, efektif vergi, net kâr ve dağıtım oranı. [Y]
- **Mevsimsellik:** Mevsimsel olmayan işlerde 6 aylık kâr ×2 yapılabilir. Mevsimsel işlerde (pansiyon örneği) yıl sonu kârı kullanılır. [Y]
- **Neden net kâr değil de temettü?** Net kâr makyajlanabilir; görünmeyen yıpranma ya da değer transferi olabilir. Temettü ise gerçekten hesaba yatan para. Bir kez makyajlanabilir, 10 yıl boyunca makyajlanamaz. [Y]
- **Yüksek ROIC'li, az dağıtan şirket elenmez.** Kalan kâr iyi yatırımlara gider ve temettü yıllar içinde büyür. 10 yıllık toplam bu yüzden iyi çıkabilir. [Y]
- **Temettü fiyata değil, operasyona bağlıdır.** [Y]
- **Hiç temettü vermemiş şirket:** Yöntem aynı. Ancak bu şirketlerin temettüye geçme olasılığı düşük; dağıtacaklarına ne kadar güvenilebileceği belirleyici. Kasadaki nakit de ağır iskontoya uğrar. [Y]

## 4. Kalite filtresi ve kırmızı bayraklar [Y]

- **Evren:** Son 5 yılın her birinde kâr etmiş ve temettü vermiş şirketler. Bu filtre binlerce şirketi 70–80'e indirir. Seçim bunların içinden yapılır.
- **Tercih:** 10 yıldır kârlı, her çeyrekte kâr açıklayan şirketler. Zarar eden şirket ancak nadir bir kırılım durumunda alınabilir.

**Eleme sebepleri**
- **"Para nerede?":** Ciro var, nakit ya da temettü yok. Ödüller, "çevreci berber" hikâyeleri anlatılıyor. Böyle bir şirket F/K 3–5'te de alınmaz. Düşük F/K tek başına sinyal değildir.
- **İlişkili taraflara borç:** Önemli olan tutarın şirkete ve kâra göre büyüklüğü. Yıllık kârın ~1,5 katı kadar borç verilmesi kabul edilemez.
- **Sermayeyi hisse satarak büyütmek:** İşini yaparak para kazanmayan şirket.
- **Mantıksız imtiyazlar:** %10 payla şirketi yönetmek gibi. Çalışanlara temettü imtiyazı ya da kurucu-yöneticinin %51 oy hakkı gibi mantıklı imtiyazlar kabul edilebilir.
- **Arka arkaya 3–5 yıl zarar.**
- **Dürüst olmayan yönetim.**

## 5. Karar kuralları [Y]

- **Alım:** Düzeltilmiş değer ≤ önümüzdeki **10 yılın** temettüsü, dolar bazında. İstisnai durumda 15 yıla kadar esnetilebilir; 3–5 yıl daha da iyi. Fiyat alır almaz yarıya düşse bile rahat olunacak alımlar yapılır.
- **Fiyat düşüşü alım sebebi değildir (Video 4):** "Fiyat düştü. Neden alayım ki? Alımımı gerektirecek bir durum yok." Fiyatın düşmesi üzmez, çıkması sevindirmez.
- **Alarm, yani "eyvah" anı (Video 4):** Fiyat değil, temeldeki sapma. "2 kâr bekliyordum, net kâr 1 geldi." "1 temettü bekliyordum, 0,1 verilecekmiş." Bu durumda tez yeniden incelenir.
- **Sevinilecek haberler (Video 4):** Kârı kalıcı artıran gelişmeler: yeni yatırım fırsatı, borç ödendikçe düşen faiz, vergi indirimi, teşvik, olumlu sektör düzenlemesi.
- **Değer (Video 4):** 2 kâr eden ve 1 temettü veren şirketin değeri "en az 20", yani yaklaşık **10 × kâr**. Yayıncı piyasa ortalamasını da en az F/K 10 olarak görüyor; 8'de de 11'de de satmıyor.
- **Kademeli satış (Video 4):** Değerin altında hiçbir şey yapılmaz. Değerde (20) ve %10 üstünde (22) de satılmaz; o noktada alternatiflere bakılır: aynı kirayı daha ucuza veren başka iş, mevduat faizi, Eurobond. %50 üstünde (30) payın %50'si, 32'de %30'u daha, 33'te tamamı satılır. Gelir, kârının 5–7,5 katına alınabilecek başka işlere yönlendirilir. (Video 1–3'teki "~2 katında sat" ifadesini Video 4 bu kademelerle somutlaştırıyor.)
- **Takas:** 40 yıllık kirasına satılan şirket satılıp 10 yıllık kirasına satılan alınabilir. Bu sık al-sat demek değil.
- **Tez bozulursa çıkış:** "Kentsel dönüşüm" örneği. Temel bozulduğunda biraz zararına da olsa satılır.
- **Çeşitlendirme:** Bilgi azaldıkça şirket sayısı artmalı. Yeni başlayana ~40 temettü şirketi öneriyor.

---

## 6. Taramaya çeviri (`mental_bist.py`)

Tek script, tüm BIST'i (633 hisse) tek akışta işler. Tarama karar vermez, **aday listesini daraltır**. Gerçek 10 yıllık projeksiyon ve yönetim değerlendirmesi elle yapılmalıdır.

### 6.1 Segmentler: her hisse tam olarak birine düşer

Sıra önemlidir; ilk uyan segment geçerlidir.

| Sıra | Segment | Tanım | Karar | Kaynak |
|---|---|---|---|---|
| 1 | **VERİ SORUNLU** | Piyasa değeri anormal (işlem görmeyen pay grubu) ya da kâr verisi yok | VERİ YOK | – |
| 2 | **FİNANSAL** | Banka, sigorta, faktoring, leasing, varlık yönetimi şablonu. Nakit ve borç işin kendisi olduğu için DD = PD; bankalarda kâr = "Grubun kârı" | TAKİP / SINIRDA | [V] |
| 3 | **ZARARDA** | TTM ana ortaklık kârı ≤ 0 | ELENDİ | [Y] |
| 4 | **KAYIT KISA** | 2021–2025 yıllık kâr kaydı eksik (yeni halka arz). 5 yıl kuralı doğrulanamaz | TAKİP / SINIRDA | [V] |
| 5 | **TOPARLANAN** | 2021–2025'te en az bir zarar yılı (2025 dahil). 3+ zarar yılı en fazla SINIRDA | TAKİP / SINIRDA | [V] |
| 6 | **ANA EVREN** | 2021–2025 her yıl kâr ve 2022–2026 her yıl nakit temettü. **Yayıncının evreni** | GEÇTİ / SINIRDA / GEÇMEDİ | [Y] |
| 7 | **İZLEME** | 2021–2025 her yıl kâr, temettü serisi eksik | TAKİP / SINIRDA | [Y] + [V] |

Yalnızca ANA EVREN "GEÇTİ" alabilir. Diğer segmentler yayıncının ölçüsüne göre alım adayı değildir, en fazla takip adayıdır.

### 6.2 Temettü grupları (her segmentte)

2026'da biten kesintisiz ödeme serisine göre (pencere 2022–2026):

| Grup | Tanım | Taban temettü | Büyüme | Nakit katsayısı |
|---|---|---|---|---|
| **Düzenli (5/5)** | 5 yılın hepsinde ödeme | 2026 | 2022–23 → 2025–26, −%10…+%15 | Dağıtım oranına göre |
| **Yeni düzenli** | Seri ≥ 3 yıl | 2026 | Kısa kayıttan, aynı sınırlar | Dağıtım oranına göre |
| **Yeni başlayan** | Seri 2 yıl, öncesinde ödeme yok | 2026 | 0 | 0,5 |
| **İlk temettü** | Yalnızca 2026 | 2026 | 0 | 0,5 |
| **Düzensiz** | Seri kırılmış | 5 yıllık ortalama (sıfırlar dahil) | 0 | 0,5 |
| **Hiç vermemiş** | Ödeme yok | – | – | 0,1 [Y: "10'u 1 sayarım"] |

Hiç vermemişlerde geri ödeme hesaplanamaz; DD / çekirdek kâr gösterilir (kârın tamamı dağıtılsa kaç yıl). ≤ 10 ise TAKİP.

**Not (iskonto):** Büyüme yokken %8 iskontoyla sonsuz temettü akışının bugünkü değeri tabanın 12,5 katıdır. Bu yüzden büyümesiz gruplarda DD / taban temettü > 12,5 olan şirket hiçbir ufukta geri ödeme yapamaz ve ">40" görünür.

### 6.3 Hesap adımları

| Adım | Uygulama | Kaynak |
|---|---|---|
| **Temettü verisi** | 2022–2026 takvim yılları. 2026 için Aralık içinde ödenmek üzere açıklananlar dahil, 2027 tarihliler hariç. USD'ye ödeme ayının ortalama kuruyla çevrilir. | [V] |
| **Hisse sayısı** | PD'den geri alınmış payların maliyet değeri düşülür (alt sınır düzeltmesi). | [Y] + [V] |
| **FD** | PD − nakit + "Toplam Finansal Borçlar" (kiralama dahil; ayrılamıyor). | [Y] |
| **DD: nakit** | Katsayı (düzenli ve yeni düzenli): dağıtım ≥%40 → 0,95; %20–40 → 0,90; <%20 → 0,50. Diğer gruplar tablodaki gibi. | [V] |
| **DD: finansal yatırımlar** | Nakit katsayısının %80'i ile düşülür. PD'nin %30'unu aşıyorsa hiç düşülmez. | [V] |
| **DD: borç** | Net borç / TTM kâr > 3 ise ×1,2; > 5 ise ×1,5. | [V] |
| **DD: konsolidasyon** | Azınlık payları eklenir. | [V] |
| **Çekirdek kâr** | Nakit akış tablosundaki duran varlık satış kazancı TTM kârın %25'ini aşıyorsa kârdan düşülür. Değer, DD/kâr ve sürdürülebilirlik tavanı çekirdek kârla hesaplanır. Düzeltme vergi öncesi bir kalem olduğu için yaklaşıktır. ELENDİ kararı raporlanan kârla verilir. | [Y] mantık ("net kâr makyajlanabilir"), [V] eşik |
| **Sürdürülebilirlik tavanı** | Taban temettü (USD), çekirdek TTM kârı (USD) aşamaz. Kârdan fazla dağıtılan kısmın tekrarlanmayacağı varsayılır. | [Y] mantık ("bir seferlik temettüyü yüksek gösterebilirsin, 10 yıl yapamazsın"), [V] kural |
| **Geri ödeme yılı** | DD (USD), tabandan başlayıp büyüyen ve %8 ile indirgenen temettülerle kaç yılda geri ödenir. ≤10 GEÇTİ/TAKİP, 10–15 SINIRDA. | [Y] |
| **DD temettü verimi** | Taban temettü / DD. Video 4'teki "alternatiflere bak" karşılaştırması için (mevduat, Eurobond). | [Y] mantık |
| **Fiyat/Değer ve değer bölgesi** | DD / (10 × çekirdek TTM kâr). ≤0,75: kârın 5–7,5 katı, yeniden yatırım bölgesi; <1: değerin altında; 1–1,5: değerde, alternatiflere bak; ≥1,50 %50 sat; ≥1,60 %80; ≥1,65 tamamı. Kararı değiştirmez. | [Y] |
| **Alarm** | TTM kâr (USD) geçen yılın yarısına düştüyse ya da zarara döndüyse; 2026 temettüsü (USD) 2025'in yarısına düştüyse. Kararı değiştirmez. | [Y] mantık, [V] beklenti vekili |
| **Süreklilik** | 2012–2026 arasında temettü verilen yıl sayısı gösterilir; 10'un altı bayraklanır. Ayrıca 2021–25 en düşük USD kâr medyanın dörtte birinin altındaysa "kâr dalgalı". Gerçek süreklilik (hendek) elle değerlendirilir. | [Y] (Video 4: en az 10, tercihen 15 yıl), [V] eşikler |

**Bayraklar** [Y] mantık, [V] eşikler: zarar yılları; 2026'da zararlı çeyrek; faaliyet nakit akışı / kâr < 0,5 ("para nerede?"); diğer alacaklar > kâr (ilişkili taraf vekili); net borç / kâr > 3; yıllık kira ödemesi finansal borcun %15'inden büyük (borcun önemli kısmı kiralama olabilir, FD ve DD şişkin); tek seferlik varlık satış kazancı; 2022 sonrası bedelli artırım (yıllarıyla); geri alınmış pay; holding, aracı kurum ya da büyük azınlık payı (elle); finansal yatırımlar büyük; dağıtım > kârın 1,2 katı; taban temettü kârla sınırlandı; temettü sıçraması (2026 temettüsü 2022–25 ortalamasının 4 katından fazla, tek seferlik olabilir); temettü geçmişi kısa; son bilanço 2026/9'dan eski.

**Temiz adaylar** (raporun başında): GEÇTİ ya da TAKİP, temettü ödeyen, alarm yok, Fiyat/Değer < 1, en fazla bir bayrak. Elle incelemenin başlangıç listesidir, alım listesi değil.

### 6.4 Önceki sürüme göre değişenler

Videolar parça parça geldiği için ilk sürümde üç ayrı script vardı ve bazı şirketler hiçbir listeye girmiyordu. Tek akışa geçerken giderilenler:
- 5 yıldan kısa kâr kaydı olanlar sessizce düşüyordu → **KAYIT KISA** segmenti.
- 2025 zararlı ama TTM kârlı şirketler (ör. ALFAS) iki listenin arasında kalıyordu → TOPARLANAN artık 2021–2025'e bakıyor.
- Banka, sigorta, faktoring ve leasing hiç raporlanmıyordu → **FİNANSAL** segmenti (kaba, PD bazlı).
- Kârından fazla temettü dağıtanlar (AFYON, NUHCM) tabanı şişiriyordu → **sürdürülebilirlik tavanı**.
- Varlık satış kârı (PLTUR, HLGYO, LKMNH) değeri ucuz gösteriyordu → **çekirdek kâr** ve **temettü sıçraması** bayrağı.
- Kiralama yükü ve bedelli artırım yalnızca bazı listelerde vardı → tüm evrende.
- Video 4'ün süreklilik koşulu yalnızca kâr dalgalılığıyla vekilleniyordu → 15 yıllık temettü geçmişi eklendi.
- Video 4'ün "değerde alternatiflere bak" ve "5–7,5× kâra yeniden yatır" kuralları → değer bölgesi sütunu.

### Bilinen sınırlar
- **Kiralama yükümlülükleri** standart veride finansal borçtan ayrılamıyor; yalnızca bayraklanıyor.
- **İlişkili taraf alacakları** standart veride yok. "Diğer alacaklar" kaba bir vekil.
- **İmtiyazlı paylar ve yönetim dürüstlüğü** taranmıyor.
- **Mevsimsellik** ayrıca ele alınmadı; TTM kâr kullanıldı.
- **Enflasyon muhasebesi (TMS 29):** TRY kârlar yeniden ifade edilmiş tutarlar; dağıtım oranı yaklaşık. 2022–2023 zararlarının bir kısmı TMS 29 geçişinden kaynaklanıyor olabilir.
- **Büyüme sınırı:** Düzenli ödeyenlerin çoğu +%15 tavanına dayanıyor; TL→USD dönüşümü ve temettüye geçiş etkisi kısa kayıtta büyümeyi şişiriyor. Sonuçlar bu varsayıma duyarlı.
- **Finansal segment** gerçek bir DD hesabı değildir; özsermaye kârlılığı ve sermaye yeterliliği elle incelenmeli.
- **Geçmiş temettü büyümesi gelecek tahmini değildir.** Yayıncının istediği, iş modelinden kurulan bir 10 yıllık projeksiyon.

### Çalıştırma
```
python temel_tarama/mental_bist.py <veri_klasoru> [cikti_klasoru]
python temel_tarama/mental_bist.py --yayinci <veri_klasoru> [cikti_klasoru]
python temel_tarama/atl_katmani.py <atl_excel> [cikti_klasoru]   # isteğe bağlı [K]
```

**Yayıncı modu (`--yayinci`):** Yalnızca 1–5. bölümlerde anlatılanlar. Toparlanan, kayıt kısa ve finansal segmentleri, temettü grupları, sürdürülebilirlik tavanı, çekirdek kâr ve benim eklediğim bayraklar (kiralama, varlık satışı, temettü sıçraması, dağıtım > kâr, kâr dalgalılığı, temettü geçmişi) kapanır. İlişkili taraf eşiği yayıncının söylediği kârın 1,5 katına çıkar. Yalnızca yayıncının evreni raporlanır. Yöntemin sayı vermediği yerlerdeki varsayımlar (%8 iskonto, nakit ve borç katsayıları) kaçınılmaz olarak kalır. Temettü tahmini için iki sınır gösterilir: geçmiş büyümeyle (karar) ve büyümesiz (Video 1). İkisinde de ≤ 10 yıl olanlar "sağlam" sayılır. Çıktı: `sonuc/mental_bist_yayinci.md` ve `.csv`.
Veri Fintables'tan çekilir: hisse_senetleri, finansal tablo kalemleri (bilanço, gelir, nakit akış), temettüler (2012–2026), USDTRY ve sermaye artırımları. Beklenen dosyalar script başında listelidir. Ham veri lisans gereği repoya konmaz. Sonuçlar `temel_tarama/sonuc/mental_bist.md` ve `.csv`'ye yazılır.

---

## 7. ATL katmanı (`atl_katmani.py`) [K]

**[K] = kullanıcının eklemesi.** Bu katman yayıncının yönteminde yoktur. Yayıncı fiyat grafiğine bakmaz: "Varsayımlar doğruysa fiyat hareketi önemsizleşir", "alır almaz yarıya düşse bile rahat olunacak alımlar yapılır." Bu yüzden katman **kararı değiştirmez**; yalnızca yöntemden geçen (GEÇTİ / SINIRDA / TAKİP) şirketler arasında sıralama ve zamanlama bilgisi verir.

**Veri:** Hisse fiyatının altına (XAU) bölünmüş, temettü düzeltmeli günlük seri. ATL = en düşük fitil, ATH = en yüksek fitil. Kullanıcı Excel olarak sağlar; repoya konmaz.

**Katmanlar:**
| Katman | Tanım |
|---|---|
| **DİPTE** | ATL'ye uzaklık ≤ %15 |
| **YAKIN** | ≤ %50 |
| **UZAK** | > %50 |
| **Kısa geçmiş** | Veri 2019'dan sonra başlıyor; "tüm zamanların dibi" kısa bir dönemin dibidir |

**Yayıncıyla ilişkisi:** Video 4'te açıkça "fiyat düştü, neden alayım ki?" diyor. ATL katmanı bu yüzden alım sinyali olarak kullanılmamalıdır. En fazla, yöntemden zaten geçmiş şirketler arasında ilk alımın sırasını belirlemeye yardım eder.

**Uyarı:** Altının güçlü yükseldiği dönemlerde hisselerin çoğu aynı anda dibe yaklaşır (14.12.2026'da 623 hissenin 397'si dibini 2026'da yapmış, medyan uzaklık %29). Dibe yakınlık bu yüzden piyasa geneline göre okunmalıdır.

**Çalıştırma sırası:** Önce `mental_bist.py`, sonra `atl_katmani.py <atl_excel>`.
