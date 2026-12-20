# Mental Yatırım metodolojisi: Düzeltilmiş Değer / Temettü

Bu doküman, Mental Yatırım kanalının üç videosundan **yalnızca yayıncının anlattıkları** esas alınarak çıkarılmıştır:

- **Video 1:** Firma değeri / temettü, Gürsel örneği
- **Video 2:** Canlı yayın; MSCI, temettü vermeyenler, kırmızı bayraklar
- **Video 3:** Düzeltilmiş değer ve TMS 33
- **Video 4:** Piyasa düşerken para kazanmak; kazanma koşulu, süreklilik, kademeli satış

İşaretler:
- **[Y]** Yayıncının doğrudan söylediği kural
- **[V]** Yayıncının sayısını vermediği, taramayı mekanikleştirmek için seçilmiş varsayım. Bu parametreler `mental_tarama.py` içinden değiştirilebilir.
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

## 6. Taramaya çeviri (`mental_tarama.py`)

Tarama karar vermez, **aday listesini daraltır**. Gerçek 10 yıllık projeksiyon ve yönetim değerlendirmesi elle yapılmalıdır.

| Adım | Uygulama | Kaynak |
|---|---|---|
| **Temettü verisi** | Tarama gününe kadar ödenenler + aynı takvim yılı içinde ödenmek üzere **açıklanmış** olanlar. Sonraki yıla tarihli açıklamalar o yıla aittir, dahil edilmez. | [V] |
| **Evren** | 2022–2026 takvim yıllarının her birinde nakit temettü **ve** 2021–2025 her yıl ana ortaklık kârı > 0. Standart şablon; banka, sigorta ve faktoring hariç. | [Y] |
| **Hisse sayısı** | PD'den geri alınmış payların maliyet değeri düşülür. Maliyet adet vermediği için bu bir alt sınır düzeltmesidir; bayrakla işaretlenir. | [Y] + [V] |
| **FD** | PD − nakit + Fintables "Toplam Finansal Borçlar". Bu kalem kiralama yükümlülüklerini de içerir, bu yüzden FD biraz yüksek çıkar. | [Y] |
| **DD: nakit** | Katsayı, nakit temettü / önceki yıl kârı oranına göre: ≥%40 → 0,95; %20–40 → 0,90; <%20 → 0,50 | [V] |
| **DD: finansal yatırımlar** | Nakit katsayısının %80'i ile düşülür. PD'nin %30'unu aşıyorsa karar, finansal yatırımlar hiç düşülmeden verilir (iştirak payı ya da müşteri varlığı olabilir). | [V] |
| **DD: borç** | Net borç / TTM kâr > 3 ise ×1,2; > 5 ise ×1,5 | [V] |
| **DD: konsolidasyon** | Azınlık payları eklenir (konsolide nakit ve borcun azınlığa düşen kısmı) | [V] |
| **DD: stok ve alacaklar** | Mekanik düzeltme yapılmaz, elle incelenir | – |
| **Payda** | 2026 temettüsü (USD, ödeme ayının kuruyla), 2022–23 ortalamasından 2025–26 ortalamasına USD büyüme (yıllık −%10…+%15 ile sınırlı), %8 ile indirgenir | [Y] mantık, [V] sayılar |
| **Geri ödeme yılı** | DD'nin indirgenmiş temettülerle kaç yılda geri ödendiği. ≤10 GEÇTİ, 10–15 SINIRDA, >15 GEÇMEDİ. TTM ana ortaklık kârı ≤ 0 ise ELENDİ. | [Y] |
| **Fiyat/Değer** | DD / (10 × TTM kâr). Örnekte nakit ≈ borç olduğu için fiyat yerine DD kullanılır. | [Y] 10×kâr, [V] DD ile kıyas |
| **Satış bölgesi** | Fiyat/Değer ≥ 1,50 → %50 sat; ≥ 1,60 → %80; ≥ 1,65 → tamamı. Elde olmayan hisse için "değerinin çok üstünde" anlamına gelir. Karar sütununu değiştirmez. | [Y] |
| **Alarm** | TTM kâr (USD) bir önceki yıla göre yarıya düştüyse ya da zarara döndüyse; 2026 temettüsü (USD) 2025'e göre yarıya düştüyse. Beklenti yerine geçen yıl kullanılır. Karar sütununu değiştirmez; üç taramada da gösterilir. | [Y] mantık, [V] beklenti vekili ve temettü eşiği |
| **Süreklilik vekili** | 2021–25 en düşük USD kâr, medyanın dörtte birinin altındaysa "kâr dalgalı" bayrağı. Gerçek süreklilik (hendek) elle değerlendirilir. | [Y] mantık, [V] eşik |
| **Bayraklar** | 2026'da zararlı çeyrek; TTM zarar; faaliyet nakit akışı / kâr < 0,5 ("para nerede?"); diğer alacaklar > kâr (ilişkili taraf vekili); net borç / kâr > 3; bedelli sermaye artırımı; geri alınmış pay; holding ya da aracı kurum (elle); dağıtım > kârın 1,2 katı | [Y] mantık, [V] eşikler |

### Bilinen sınırlar
- **Kiralama yükümlülükleri** standart veride finansal borçtan ayrılamıyor. Kesin hesap için KAP dipnotlarından ayrıştırılmalı.
- **İlişkili taraf alacakları** standart veride yok. "Diğer alacaklar" yalnızca kaba bir vekil.
- **İmtiyazlı paylar ve yönetim dürüstlüğü** taranmıyor, elle bakılmalı.
- **Mevsimsellik** ayrıca ele alınmadı; TTM kâr kullanıldı.
- **Enflasyon muhasebesi (TMS 29):** TRY kârlar yeniden ifade edilmiş tutarlar. Dağıtım oranında temettü nominal, kâr yeniden ifade edilmiş olduğundan oran yaklaşık.
- **Geçmiş temettü büyümesi gelecek tahmini değildir.** Yayıncının istediği, iş modelinden kurulan bir 10 yıllık projeksiyon.

### Çalıştırma
```
python temel_tarama/mental_tarama.py <veri_klasoru> [cikti_klasoru]
```
Veri Fintables'tan çekilir: hisse_senetleri, finansal tablo kalemleri, temettüler, USDTRY ve sermaye artırımları. Ham veri lisans gereği repoya konmaz. Sonuçlar `temel_tarama/sonuc/` altına yazılır.

---

## 7. İzleme listesi: temettüsü eksik ya da hiç olmayan kârlı şirketler (`izleme_listesi.py`)

Yayıncının 5 yıl kuralı bu şirketleri ana taramadan çıkarır. Onun ölçüsüne göre bunlar **alım adayı değil**, en fazla takip adayıdır. [Y]
- "Hiç dağıtmamış şirketlerin temettüye geçme oranı yüksek değil."
- "Dağıtmazlarsa kurduğun bütün sistem gider."
- "Bir seferlik temettüyü yüksek gösterebilirsin, 10 yıl boyunca yapamazsın."

**Evren:** 2021–2025 her yıl ana ortaklık kârı > 0, ama 2022–2026'da 5 yılın her birinde temettü yok. Standart şablon.

| Grup | Tanım | Uygulama |
|---|---|---|
| **Yeni düzenli** | 2026'da biten kesintisiz ödeme serisi ≥ 3 yıl | Ana yöntem. Büyüme kısa kayıttan hesaplanır (−%10…+%15 sınırı) [V] |
| **Yeni başlayan** | 2025 ve 2026'da ödemiş, 2022–2024'te ödeme yok | Taban = 2026 temettüsü, büyüme yok, nakit ×0,5 [V] |
| **İlk temettü** | Yalnızca 2026'da ödemiş ya da açıklamış | Taban = 2026 temettüsü, büyüme yok, nakit ×0,5. Tek temettü güven vermez. [V] |
| **Düzensiz** | Seri kırılmış: arada boş yıl var ya da 2026'da ödeme yok | Taban temettü = 5 yıllık ortalama (sıfırlar dahil), büyüme yok, nakit ×0,5 [V] |

Gruplar sabit yıl aralıklarına göre değil, **2026'da biten kesintisiz ödeme serisine** göre belirlenir. Böylece her şirket tam olarak bir gruba düşer (önceki sürümde 2025'te başlayıp 2026'da devam edenler yanlışlıkla "düzensiz" sayılıyordu).

**Not (iskonto):** Büyüme yokken %8 iskontoyla sonsuz temettü akışının bugünkü değeri tabanın 12,5 katıdır. Bu yüzden büyümesiz gruplarda DD / taban temettü > 12,5 olan şirket hiçbir ufukta geri ödeme yapamaz ve ">40" görünür.
| **Hiç vermemiş** | 2022–2026 arasında hiç nakit temettü yok | Nakit ×0,1 [Y: "10'u 1 sayarım"]. Geri ödeme hesaplanamaz; DD / net kâr gösterilir (kârın tamamı dağıtılsa kaç yıl) |

**Kararlar**
- **TAKİP:** Geri ödeme ≤ 10 yıl; hiç vermemişlerde DD / net kâr ≤ 10.
- **SINIRDA:** Geri ödeme 10–15 yıl.

**Ek bayrak:** Dağıtım > kârın 1,2 katı. Tek seferlik yüksek temettü olabilir.

**Not:** Yeni düzenlilerin çoğu +%15 büyüme sınırına dayanıyor; kısa kayıtta TL→USD dönüşümü ve temettüye geçiş etkisi büyümeyi şişiriyor. Bu gruptaki sonuçlar büyüme varsayımına çok duyarlı.

## 8. Toparlanan şirketler (`toparlanan.py`) [V]

**Bu bölüm yayıncının yönteminde yoktur; benim eklememdir.** Yayıncının evreni 5 yıl kesintisiz kâr ister. Ardışık zarar ve bedelli artırım onun kırmızı bayraklarıdır. Bu liste, zarardan çıkmış şirketlerin gözden kaçmaması için yalnızca takip amaçlıdır.

**Evren:** 2025 yıllık ve son 12 ay ana ortaklık kârı > 0, 2021–2024'te en az bir zarar yılı, standart bilanço şablonu.

**Hesap:** İzleme listesiyle aynı (bölüm 7): temettü serisine göre gruplar, aynı nakit ve borç katsayıları. 2022–2026'nın her yılında temettü ödemiş olanlar ayrı bir **Düzenli (5/5)** grubunda gösterilir.

**Ek bayraklar ve kural:**
- Zarar yılı sayısı ve yılları.
- 2022 sonrası bedelli sermaye artırımı.
- Son bilanço 2026/9'dan eskiyse belirtilir.
- 2021–2024'te 3 ya da daha fazla zarar yılı olan şirket en fazla **SINIRDA** alır.

**Uyarı:** 2022–2023 zararlarının bir kısmı enflasyon muhasebesine (TMS 29) geçişten kaynaklanıyor olabilir; bu, faaliyet zararıyla aynı şey değildir. Zarar yıllarını tek tek incelemek gerekir.

## 9. ATL katmanı (`atl_katmani.py`) [K]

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

**Çalıştırma sırası:** Önce `mental_tarama.py`, `izleme_listesi.py` ve `toparlanan.py`; sonra `atl_katmani.py <atl_excel>`.
