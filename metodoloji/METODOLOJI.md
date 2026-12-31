# BIST hisse seçim metodolojisi

Okunan yazılardan katman katman kuruluyor. Her yazı bir katman. Yazıların metni buraya konmaz (depo herkese açık); yalnız kendi
cümlelerimizle kurallar, kaynağı ve verilen kararlar yazılır. Sıfırdan kuruluyor: Çağkan, GEM ve adil değer çalışmalarının
kuralı ve varsayımı buraya girmez (kullanıcının talimatı, 31.12.2026). Tek istisna, kullanıcının kararıyla: şirketlerin raporlara göre düzeltilmiş nakit rakamları. Gerisi Evo'dan ve KAP raporlarından; hepsi `temel/katman_veri.py` ile. Kurallar numarasıyla, yazıdan mı bizden mi geldiği yanında yazılı.

Kural türleri: **ELEME** (geçemeyen çıkar) · **PUAN** (sıralar) · **UYARI** (elemez, yanına yazılır) · **SORU** (elle bakılır) · **İLKE** (düşünme biçimi)
Kaynak: **[Y]** yazar söylüyor · **[B]** bizim BIST uyarlamamız ya da eklememiz

## Zihniyet

1. Verim ucuzluk değildir. Bir nakit akışının değeri, istenen getiri ile sürdürülebilir büyüme arasındaki makastır. [Y, katman 1]
2. Formülün sonucu, varsayımı kadar doğrudur. Önce "bu şirket bu modele uyuyor mu", sonra "kaç eder". [Y, katman 1]
3. Büyüme dilek değil hesaptır: dağıtılmayan kâr x özkaynak kârlılığı. [Y, katman 1]
4. Fiyata "ucuz mu" diye değil, "bu fiyat hangi büyümeyi varsayıyor, şirket onu üretebilir mi" diye bakılır. [B, katman 1]
5. Fiyat ile varlık ayrı şeylerdir. Fiyat düşünce ilk soru "neden düştü" değil, "nakit akışı da bozuldu mu". [Y, katman 2]
6. Piyasa fiyat teklif eder, yol göstermez. Ama BIST'te düşenlerin çoğunda iş de bozulmuş: piyasanın yanıldığını kanıtlamak bize düşer. [Y + B, katman 2]
7. Haklı olmak yetmez, haklı çıkana kadar elde tutabilmek gerekir. Kimse satmaya zorlayamamalı: ne şirketi ne seni. [Y, katman 2]

8. Büyüme bedava değildir: işletme sermayesi ve yatırım ister. "Büyüyor" demeden önce "büyümenin parası nereden geliyor" diye sorulur. [Y, katman 3]
9. Düşük çarpan bazen ucuzluk değil, nakdin başkasına gittiğinin işaretidir. Fiyatı kim koyuyor, nakdi kim alıyor? [Y, katman 4]
10. Ortalama getiri kimsenin eline geçmez, bileşik getiri geçer. Tek büyük kayıp, birkaç iyi yılı siler. [Y, katman 5]
11. Kuralın sektörü vardır: perakendede eksi işletme sermayesi güçtür, ama yalnız büyürken. [Y + B, katman 6]
12. Borç ne iyi ne kötüdür; ölçüsü ve para birimi vardır. Sermayeyi kimin, hangi fiyattan, ne için koyduğuna bakılır. [Y, katman 7]
13. Alırken gerekçe yazılır; yeni bilanço gerekçeyi bozduysa fikir değişir. Ne her habere savrul ne eski fikre saplan. [Y, katman 8]
14. Değer bir sayı değil aralıktır; pay, kötü senaryoya göre bırakılır. [Y + B, katman 9]
15. Değerin çoğu uzak yıllardan geliyorsa bildiğin için değil, umduğun için ödüyorsun. [Y, katman 10]
16. Sağlam şirket ucuzluğu ile hurda ucuzluğu iki ayrı iştir: listesi, payı ve çıkış kuralı ayrı tutulur. [B, katman 11]
17. Satmak da bir karardır ve bedeli görünmez. Yükseldi diye satılmaz, düştü diye tutulmaz; ikisinde de işe bakılır. [Y + B, katman 12]
18. Borç, geçen yılın kârıyla değil yarının yenilemesiyle ödenir. Yenileme, şirketin değeri borcun çok üstündeyken kolaydır. [Y, katman 13]
19. Serbest nakit şirketindir, hissedarın değil. Hissedarınki faiz ödendikten sonra kalandır; borçlanarak gelen para kazanç sayılmaz. [Y, katman 14]

## Kurallar

| No | Tür | Kural | Kaynak |
|---|---|---|---|
| 1.1 | ELEME (yalnız bu yöntem için) | Temettü yöntemi olgun ve istikrarlı şirkete uygulanır: son 6 yılın en az 5'inde ödeme; 2024, 2025 ve son 12 ay kârlı | İlke [Y], eşikler [B] |
| 1.2 | ELEME (yalnız bu yöntem için) | Temettü son 12 ayın hem kârından hem serbest nakit akışından küçük. Net borçlu şirkette üç yılda dağıtılan, faizden sonra hissedara kalandan da küçük (kullanıcı, 31.12.2026) | [B] |
| 1.3 | PUAN | Değer = gelecek yılın temettüsü / (Ke − g) | [Y] |
| 1.4 | Sınır | g = (1 − dağıtım oranı) x özkaynak kârlılığı; g < Ke | [Y] |
| 1.5 | Sınır | g reel olarak en çok %3 (şirket ekonomiden sonsuza dek hızlı büyüyemez) | Fikir [Y], %3 [B] |
| 1.6 | Sınır | Hesap reel yapılır. TMS 29 kârı ve özkaynağı reeldir; nominal Ke ile karıştırılmaz | [B] |
| 1.6a | Sınır | Ke reel %7 (kullanıcının kararı). Reel %10 ile de değeri fiyatın üstünde kalan "dayanıklı", yalnız %7 ile geçen "aday" | Karar + [B] |
| 1.7 | Sınır | Bir defalık yüksek ödeme sayılmaz: 2026 ödemesi ile üç yıl ortalamasının küçüğü | [B] |
| 1.8 | SORU | Kâr artıyor mu, eriyor mu? Eriyen kârda sabit büyüme varsayımı tutmaz | [B] |
| 1.9 | İLKE | Özkaynak kârlılığı Ke'nin altındaysa kârı şirkette tutmak değer yakar: o şirkette büyüme artı değil eksidir | Formülün sonucu [B] |
| 1.10 | SORU | Hisse başı temettünün geçmiş artış hızı, hesaptaki g ile uyuşuyor mu; temettüsü zikzak çizende bu formül kullanılmaz | [Y] |
| 2.1 | PUAN (giriş şartı değil; kullanıcı, 31.12.2026) | Fiyat bozulması: iki yıllık reel getiri eksi %40 ya da kötüsü | Fikir [Y], ölçü [B] |
| 2.2 | AYIRMA (ana listede elemez, gruplar; kullanıcı, 31.12.2026) | İş sağlam: son 12 ay FAVÖK'ü 2024'ün reel olarak en az %90'ı, serbest nakit akışı artı (dövizle rapor edende kendi parasıyla) | Fikir [Y], ölçü [B] |
| 2.3 | UYARI (hiçbir yerde elemez) | Şirket zorla satışa düşmez: net borç / FAVÖK ≤ 2; kısa vadeli finansal borç ≤ nakit + serbest nakit; FAVÖK / ödenen faiz ≥ 3 | Fikir [Y], ölçü [B] |
| 2.4 | İLKE | Yatırımcı zorla satışa düşmez: kredili alım yok, yakında lazım olacak para hisseye konmaz | Yazıdaki şartın bizdeki karşılığı [B] |
| 3.1 | SORU | Büyüme kendini besliyor mu: vergi, amortisman kadar yatırım ve enflasyonun işletme sermayesinde erittiği düştükten sonra satıştan kalan pay (kr) sıfırdan büyük mü | Fikir [Y], ölçü [B] |
| 3.2 | UYARI | FAVÖK marjı, işletme sermayesi / satış oranından küçük | [Y] |
| 3.3 | UYARI | Net borç / FAVÖK yıldan yıla artıyor | [B] |
| 3.4 | İLKE | Büyüdükçe nakit yakan şirket ("Şirket Z") uzun vadeli tutulmaz; çok ucuzsa kısa süreli, çıkışı düşünülmüş alınır | [Y] |
| 3.5 | SORU | Satış enflasyonun altında mı büyüyor: maliyet marjı ezer, bu her sektörde geçerli | [Y] |
| 4.1 | SORU | Satış fiyatını devlet mi koyuyor, nakit lisans, imtiyaz, vergi olarak kime gidiyor | [Y] |
| 4.2 | Sınır | Devlete lisans ve imtiyaz borcu net borca eklenir (yalnız bu sorunun sorulduğu şirkette) | [B] |
| 5.1 | İLKE | Kredili alım yok. Sabit hisse sayısı kuralı yok (kullanıcı); tek hissenin ağırlığına bakılır (12.3) | [Y] |
| 5.2 | SORU | Üç senaryo (kötü, orta, iyi): kötüde kaybedilen, iyide kazanılandan belirgin küçük mü | Fikir [Y] |
| 6.1 | UYARI (perakende) | Eksi işletme sermayesiyle çalışan şirketin reel satışı küçülüyor: aldığı vade geri ödenir | Fikir [Y], ölçü [B] |
| 6.2 | UYARI (perakende) | Marjda 1 puan düşüş, kira sonrası FAVÖK'ün yarısından fazlasını götürüyor | Fikir [Y], ölçü [B] |
| 6.3 | SORU (perakende) | Nakdin ne kadarı işletme sermayesinden: %30-40 olağan, üstünde kâr değil vade besliyor | [Y] |
| 6.4 | PUAN | Karamsar nakit değerinde şirket en az yıprandığı kadar yatırım yapmış sayılır: üç yılın yatırımı yıpranmadan (kira hariç amortisman) azsa fark nakitten düşülür (kullanıcı, 31.12.2026). Yatırımı yıpranmanın yarısından az olana ayrıca not düşülür | Fikir [Y, gıda perakende #4], ölçü ve bütün sektörlere yayma [B] |
| 6.5 | SORU (perakende) | Marj nasıl arttı: fiyat artırarak, tedarikçiyi sıkıştırarak mı (kısa ömürlü), maliyet ve verimlilikle mi (kalıcı) | [Y] |
| 6.6 | SORU (perakende) | "Tedarikçimize yatırım yaptık" ya da "mağaza optimizasyonu" sözü geçiyor mu: ilki kısalan vade, ikincisi zarar eden mağaza demek olabilir | [Y] |
| 7.1 | UYARI | Son 5 yılın ikisinde ya da daha çoğunda bedelli sermaye artırımı | Fikir [Y], eşik [B] |
| 7.2 | UYARI | Ödenen faiz FAVÖK'ün yarısından çok | [B] |
| 7.3 | SORU | Net nakit piyasa değerinin %30'undan çok ve 5 yıldır temettü yok: para ne bekliyor | Fikir [Y], ölçü [B] |
| 7.4 | SORU | Bedellinin parası nereye gitti: yatırım mı, ortağın avansının mahsubu mu | [Y] |
| 7.5 | UYARI | Döviz açığı bir yıllık FAVÖK'ten ve aktifin %5'inden büyük, yurt dışı satışı yarıdan az ya da bilinmiyor | Fikir [Y], ölçü [B] |
| 8.1 | İLKE | Her hisse için tek sayfa: neden aldım, hangi rakam bozulursa yanılmışım | [Y] |
| 8.2 | UYARI (eldeki hissede) | Çeyreklik reel FAVÖK geçen yılın en az %20 altında. İlk kötü çeyrek: gerekçe yeniden sınanır, duruyorsa ekleme yapılabilir. Üst üste ikinci: ekleme yapılmaz, işin düzeldiği ilk çeyrek beklenir. Yalnız fiyatın düşmesi bu kurala girmez (kullanıcı, 31.12.2026) | Fikir [Y], ölçü [B], orta yol karar |
| 8.3 | İLKE | Sabır, vadeye göre baştan yazılır: bir yıllık alımda bir-iki kötü çeyrek yeter, uzun vadelide yetmez. Aynı ölçü almayı beklerken de işler: iyi haberler birikince listeye alınır | [Y] |
| 9.1 | PUAN | Güvenlik payı = değer / fiyat, kötü senaryoyla (Ke %10, büyüme 0) 1'in, normal senaryoyla 1,5'in üstünde. Temettü yöntemi uymayan şirkette değer, normal yılın serbest nakdinden: üç yıl ortalaması / %7; kötüde ortalama ile son yılın küçüğü / %10, büyüme yok | Fikir [Y], ölçü ve nakit yöntemi [B] |
| 9.2 | İLKE | Tek başına düşük çarpan güvenlik payı değildir | [Y + B] |
| 9.3 | İLKE | İskonto uzun süre kapanmayabilir, coşkulu piyasada bu portföy geride kalır. Asıl risk ucuzluk değil, işin sürekli kötüleşip payı eritmesi | [Y] |
| 10.1 | SORU | Değerin ne kadarı ilk 10 yıldan geliyor | Fikir [Y] |
| 10.2 | UYARI | Çarpanla biçilen değer, FAVÖK'ün nakde dönen payıyla taşınmıyor | [B] |
| 11.1 | Ayrı liste | Temkinli net varlık: nakit %100, alacak %75, stok %50, öteki varlık %40, maddi olmayan 0, eksi bütün borçlar. Piyasa değeri bunun yarısından az | Fikir [Y], oranlar [Y + B] |
| 11.2 | Ayrı liste | İkinci iskonto: normal yıl FAVÖK'üne göre çarpan sektörün yarısından az | [Y] |
| 11.3 | ELEME (ayrı listede) | Sık bedelli (7.1: 5 yılda iki ve üstü; tek bedelli sık değildir); net varlığı reel eriyen | Erime [Y], bedelli [B] |
| 11.4 | İLKE (ayrı listede) | Çok sayıda küçük pay; iş düzelince satılır | [Y] |
| 11.5 | SORU (ayrı listede) | Kusuru hangisi: kötü patron, imtiyazlı pay, kötü yönetim, küçülme, döngü ya da kamu, borç, düşük likidite. Hangi olay düzeltir: şirketin satılması, yönetim değişimi, borcun yapılandırılması, döngünün dönmesi, büyük satıcının bitmesi | [Y] |
| 11.6 | UYARI | Denetçi sınırlı olumlu görüş vermiş ya da işletmenin sürekliliğinde önemli belirsizlik yazmış | Fikir [Y], bütün listelere yayma [B] |
| 11.7 | SORU (ayrı listede) | Bir ya da iki kusur hafiflerse hisse en az 2 kat eder mi. Net varlıkta ani sıçrama da düşüş kadar şüphelidir | [Y] |
| 12.1 | İLKE | Fiyatı yükselmiş ve işi iyi giden hisse, yalnız yükseldi diye satılmaz | Fikir [Y], iş şartı [B] |
| 12.2 | UYARI (eldeki hissede) | Fiyatı yükselmiş ama FAVÖK'ü iki çeyrektir düşen hisse: ilk satış adayı. Sistem yalnız "grafiğe bak" der; satış kararını kullanıcı grafikten elle verir, otomatik teknik sinyal yok | [B], elle bakmak kullanıcının |
| 12.3 | İLKE | Tek hissenin ağırlığı büyüyünce fazlası dağıtılır; tavan %20, yalnız aşan kısım (kullanıcı, 31.12.2026) | [B] |
| 13.1 | UYARI | (Piyasa değeri + net borç) / net borç 2'nin altında | Fikir [Y], eşik [B] |
| 14.1 | PUAN | 9.1'deki nakit değeri iki yoldan bulunur, küçüğü alınır: (a) serbest nakit / getiri - net borç, (b) faizden sonra hissedara kalan / getiri (borç düşülmez, net nakit eklenir) | (b) [Y], küçüğünü almak [B] |
| 14.2 | UYARI | Üç yılın serbest nakdi artı, faizden sonra hissedara kalanı eksi | Fikir [Y], ölçü [B] |
| 14.3 | UYARI | Net borçlu şirketin üç yılda ödediği temettü ve geri alım, hissedara kalandan fazla | [B] |

Katman 1 yönteminin uygulanmadığı yerler: kârının çoğunu şirkette tutup hızlı büyüyenler (1.5 yüzünden haksız yere pahalı çıkar), GYO ve holding
(kâr çoğu kez nakit olmayan değer artışı), banka ve sigorta (enflasyon muhasebesi yok; nominal hesap ister, henüz yapılmadı).

## Katmanlar

### Katman 1: Temettü akışının değeri (Gordon büyüme modeli)

- **Kaynak:** Substack yazısı; yazar adı ve tarihi bekleniyor.
- **Hesap:** `python3 temel/temettu_degeri.py [--ke 0.07]`, veri `temel/ham/temettu/girdi.csv` (30.12.2026 kapanışı).
- **BIST sonucu:** 2026'da ödeyen finans dışı 154 şirketten 85'i düzenli ödüyor; GYO ve holdingler çıkınca 70, kârlı olanlar 51, temettüsü
  kârla karşılanan 46, nakitle de karşılanan 26, borçla ödemeyen 20. Değeri fiyatın üstünde çıkan: Ke %7'de 11, %10'da 3.
- **Eksik:** 2026/9 rakamı sorguda olmayan 7 şirket (AYES, BASCM, BORSK, DOCO, ISBIR, KSTUR, SUMAS) hesaba girmedi. Temettü stopajı düşülmedi.
  Özkaynak kârlılığı yalnız üç dönemden; yazar 5-10 yıl istiyor.

### Katman 2: Fiyatı bozulan sağlam varlık ve elde tutabilme gücü (Apollo, 2008-2009)

- **Kaynak:** Kısa yazı (İngilizce); yazar adı ve tarihi bekleniyor.
- **Hesap:** `python3 temel/fiyat_varlik.py [--dusus 0.40]`, veri `temel/ham/fiyat_varlik/girdi.csv` (31.12.2024 - 30.12.2026).
- **BIST sonucu:** 393 şirketin (finans, holding, GYO dışı) ortanca iki yıllık reel getirisi −%62. Reel %40 ve fazla düşen 306 şirketin 245'inde
  iş de bozulmuş ya da nakit yok, 61'inde iş sağlam, bunların 22'sinde borç uyarısı yok, 39'unda var.
- **Sınırı:** Yazının varlığı vadeli kredi: vadesinde anapara döner. Hissede böyle bir gün yok. Yazı ayrıca ayakta kalanın hikâyesi;
  aynı işi yapıp satmaya zorlananlar anlatılmıyor.
- **Eksik:** Geçmişte bu kuralın kazandırıp kazandırmadığı sınanmadı. Perakendecide ödenen faizin içinde kira ve vade farkı olabilir
  (MGROS, SOKM, BIZIM): 2.3'te haksız yere kalmış olabilirler. 2024 kârı çok düşük olanlarda FAVÖK artışı abartılı görünür (KENT, KNFRT).

Katman 3-11'in yazarı aynı (12 ve 13 başka): Substack "jfjgfjk'nin Hatıra Defteri". Geçmiş sınamalarının hepsinde ortak sınır: yalnız bugün borsada olan şirketler var, batan
ve çıkarılanlar yok. Sonuçlar olduğundan iyi görünür; en çok katman 11'i etkiler. Getiriler reel, temettü ve bölünmeye göre düzeltilmiş kapanışla.

### Katman 3: Büyümenin parası, "Şirket Z" (tarih yok)

- **Özü:** İşletme sermayesi yoğun şirkette büyüme nakit yer; marj, işletme sermayesi, borç ve faiz birlikte bakılır.
- **Hesap düzeltmesi:** Yazının %15 büyüme örneğinde nakit −33 değil **−69** (35'lik bir kalem unutulmuş). Marjın işletme sermayesi oranından küçük olması büyümeyi
  imkânsız kılmaz; sınır büyüme = k / (w − k) (k: satıştan kalan nakit payı, w: işletme sermayesi / satış).
- **Hesap:** `temel/isletme_sermayesi.py`, veri `temel/ham/isletme_sermayesi/girdi.csv`.
- **BIST sonucu:** 392 şirketin 149'unda enflasyon düzeltmesinden sonra büyümeye para kalmıyor. 2024 sonundan bugüne: yazarın ölçüsünde kötü olanların (marj < w, 228 şirket)
  reel getirisi −%65, FAVÖK'ünü koruyan %38; ötekilerin −%56 ve %51. Bizim ölçümüzde fark daha az (−%65 / −%61). Bu yüzden 3.2 uyarı, 3.1 soru; ikisi de elemez.

### Katman 4: Telekom (5 Eylül 2026)

- **Özü:** Devletin fiyatı baskılayıp lisans ve imtiyazla nakdi aldığı şirkette düşük çarpan kalıcıdır.
- **BIST sonucu:** Yıl içi ortanca FD/FAVÖK 2026'da TCELL 2,3, TTKOM 2,7; 2017'de 4,4 ve 5,3. Raporlarda net borcun dışında duran devlete borç: TTKOM 135,8 mlr TL (30.12.2026 çarpanı 2,15 → 3,3), TCELL 38,6 mlr TL (2,2 → 2,5).
  TTKOM serbest nakdi eksi olduğu için 2.2'den geçmiyor, TCELL geçiyor.
- **Yazardan, sonradan eklenen:** Yazar bu şirketlerde daha yüksek risk primi istiyor (kararımız: herkese %7, 4.1 soru). Devlete ödemeler yüzünden operatörlerin 2028'e kadar artı serbest nakit üretmesinin beklenmediğini yazıyor:
  TCELL'in geçmiş üç yıldan hesaplanan nakit değeri bu yüzden iyimser olabilir. Lehte olan: tarife zammı artık yılda iki kez. Kur ve enflasyon şoku yılları bu şirketlere ayrıca zarar veriyor.
- **Eksik:** Fiyatı devletin koyduğu öteki sektörler (elektrik, gaz, havalimanı, ilaç) tek tek işaretlenmedi.

### Katman 5: Bileşik getirinin karanlık yüzü (9 Ağustos 2026)

- **Özü:** Beklenen %16 getirili bir oyunda (%70 ihtimalle +%40, %30 ihtimalle −%40) gerçekleşen bileşik getiri %8,6. Asimetri ara, 2-3 hisseye yığılma, kredi kullanma.
- **Hesap:** `temel/bilesik_getiri.py`, veri `temel/ham/bilesik/yil_sonu.csv` (362 şirket, 2016-2026).
- **BIST sonucu:** Yıllık ortalama reel getiri %20,7, bileşiği %2,2. Şirketlerin %43'ü on yılda reel kaybettirdi. Rastgele seçip on yıl tutunca reel kaybetme ihtimali: 1 hisse %44, 3 hisse %24, 5 hisse %15, 10 hisse %5, 20 hisse %1.
- **Tutmayan:** "Oynaklığı düşük olan güvenlidir" BIST'te çıkmadı: en sakin beşte birin %52'si, en oynağın %26'sı kaybettirdi. Oynaklık kural yapılmadı.

### Katman 6: Gıda perakende (Temmuz - 1 Ağustos 2026, dört yazı)

- **Özü:** Eksi işletme sermayesi, büyüme, ince marj, yatırım. Marj kira düşüldükten sonra ölçülür; değer normal yılın serbest nakdiyle bulunur.
- **Hesap:** `temel/perakende.py`, veri `temel/ham/perakende/girdi.csv`.
- **BIST sonucu:** İşletme sermayesi avantajı 2017'den 2026'ya dört şirkette eridi (BIMAS satışın −%4,3'ünden −%0,2'sine, SOKM −%14,5'ten −%5,4'e, CRFSA −%13,1'den −%4,0'e, MGROS −%12,7'den −%7,6'ya).
  Kira sonrası marj hepsinde düştü (BIMAS %7,1 → %4,6; SOKM %7,8 → %0,4; CRFSA −%1,3). 6.1: BIZIM ve CRFSA. 6.2: SOKM ve BIZIM (CRFSA zaten eksi).
- **2.3'e etkisi:** Perakendecide ödenen faizin içinde vade farkı ve kira var; faiz karşılama uyarısı orada tek başına kullanılmaz.
- **Yazardan, sonradan eklenen:** Yatırım satışın %2-3'ü olağan. İyi bir mağaza parasını yaklaşık 2,5 yılda çıkarır. Çok hızlı büyüyenin sonradan mağaza kapatma ihtimali yüksek. Büyüyemeyen perakendeci borçlanır, düşüş hızlı olur.
  Oturmuş büyük zincirde marj ortalamasına döner (sınanmadı). Fiyatı BIM belirler. Pazar doydukça ayıran şey verimlilik yatırımı olacak. "Şimdi al sonra öde" büyürse tahsilat süresini uzatabilir.
- **6.4'ün sonucu:** `temel/bakim_yatirimi.py`; 2024 ve 2025 KAP tablolarından. Ölçülen 463 şirketin 78'inde üç yılın yatırımı yıpranmanın yarısından az. Güvenlik payını kaybedenler: BAKAB, BRKSN, AYDEM (amortismanı yeniden değerlenmiş santrallerden, gerçek ihtiyacı daha az olabilir). Tablosu olmayanda yalnız son 12 ay kullanılır.
  ARASE kural dışında: şebeke yatırımını başka satıra yazıyor, serbest nakdinden zaten düşülmüş.

### Katman 7: Sermaye yapısı (6-27 Haziran 2026, dört yazı) ve döviz borcu notu (tarih yok)

- **Özü:** Ölçülü borç sermaye maliyetini düşürür. Kabul edilen artırım: hisse pahalıyken ya da tek sorun borçken. Kötü artırım: hisse ucuzken, ortağın avansını mahsup için, umutsuz şirkete. Döviz geliri olmadan döviz açığı kumardır.
- **Hesap düzeltmeleri:** %4 büyüme örneğinde değer 246 değil **270**. Bedelli örneğinde 100 x 4,5 = **450 TL, piyasa değerinin %45'i** (yazıda 45 TL ve %4,5). İki şirketin karşılaştırması da eşit şartta değil: birinden 50 sermaye çıkarılmış.
- **Hesap:** `temel/sermaye_yapisi.py` (`temel/ham/sermaye_yapisi/bedelli.csv`), `temel/doviz_pozisyonu.py` (`temel/ham/doviz/`: 2026/9 raporlarının dipnotu ve yurt dışı satış).
- **BIST sonucu, bedelli:** On yılda hiç bedelli yapmayanın ortanca reel getirisi 1,51 kat; bir yıl yapanın 0,84, iki yıl 0,72, üç ve üstü 0,36. Bütün katmanlardaki en belirgin ayrım. Neden mi sonuç mu olduğu bilinmiyor: zor durumdaki şirket bedelliye gider.
- **BIST sonucu, borç:** 2024 sonunda net borcu 1-3 yıllık FAVÖK olanlar iki yılda −%57,5, net nakitliler −%61, 3'ün üstündekiler −%71. Ölçülü borç zarar vermemiş, 3'ün üstü vermiş.
- **BIST sonucu, döviz:** TL ile rapor edip açığı okunabilen 377 şirketin 199'unda açık var, 74'ü 7.5'e takılıyor. Katman 2'nin uyarısızlarından yalnız KCAER, katman 1 listesinden yalnız AKSA; ikisinin de yurt dışı satış payı Evo'da yok, raporundan bakılmalı.
- **Sınırı:** Yurt içinde dövizle ya da dövize bağlı fiyatla satan (elektrik üreticisi, bakır, petrokimya, AVM) bu ölçüde haksız uyarı alabilir. Dipnotu okunamayanlar (CLEBI, FMIZP) uyarısız sayılmaz.
  "Döviz borcunun maliyeti sonunda TL maliyetine eşitlenir" sınanmadı. Bildiğimiz: dolar 2016 sonundan bugüne TL enflasyonuna göre yılda %0,8 ucuzladı, ama 2021'de bir yılda %30 pahalandı ve bugün on yıllık ortalamasının %21 altında. Ortalamaya dönerse borç reel %27 büyür.

### Katman 8: Bayes ve yatırım disiplini (24 Mayıs 2026)

- **Özü:** Fikir veriyle güncellenir; kötü haber fiyata yavaş girer.
- **Hesap:** `temel/bayes.py`, veri `temel/ham/bayes/` (639 şirketin çeyreklik FAVÖK'ü, sekiz dönem).
- **BIST sonucu, kısa süre (2024-2026):** Yön doğru, etki küçük. Çeyreklik reel FAVÖK'ü yarıdan çok düşen, sonraki iki dönemde piyasanın 4,3 puan gerisinde kaldı; üst üste ikinci kötüden sonra −4,2 puan.
- **Yazarla ayrıldığımız yer:** Yazar uzun vadeli alımda kötü bir-iki çeyreği ekleme fırsatı da sayıyor. Karar orta yol (8.2): ilkinde olabilir, ikincisinden sonra düzelme beklenir. Söz konusu olan fiyatın değil işin düşmesi.
- **"İki kötü çeyrek", uzun geçmiş (31.12.2026):** Önce "kâr verisi 2022 sonunda başlıyor" denmişti, yanlıştı: Evo'da gelir tablosu, nakit akışı ve bilanço 2016'ya gidiyor, yalnız hazır FAVÖK satırı 2021 sonunda başlıyor. FAVÖK
  parçalarından hesaplandı, sınama 34 çeyreğe çıktı (2017 1. çeyrek - 2022 3. çeyrek ve 2024 1. çeyrek - 2026 3. çeyrek; arada enflasyon muhasebesine geçiş yılı karşılaştırılamıyor). 1.662 örnek, 1.288'inin bir yıllık fiyatı var:

  | Ne zaman alınırsa | Sonraki çeyrek işi artıda | Bir yıl sonra işi artıda | Bir yılda ortanca hisseden fark | Ortanca hisseyi geçen |
  |---|---|---|---|---|
  | Herhangi bir çeyrek | %52 | %54 | 0 | %50 |
  | İlk kötü çeyrekten sonra | %41 | %64 | 0 puan | %49 |
  | Üst üste ikinci kötüden sonra | %30 | %61 | −5 puan | %45 |
  | İki kötüden sonra düzelen ilk çeyrekte | %56 | %45 | +3 puan | %53 |

  İş çoğu kez düzeliyor (bir kısmı kendiliğinden: karşılaştırılan çeyrek kötü), ama ikinci kötü çeyrekte alan ortancanın gerisinde kalmış. Düzelmeyi bekleyen az da olsa önde. Yıldan yıla değişiyor: 2019'da +4, 2021 ve 2022'de −14 puan. 8.2 kararını destekliyor, etkisi küçük; tek başına alım nedeni değil.

### Katman 9: Güvenlik marjı (19 Mayıs 2026)

- **Özü:** Temkinli değer ile fiyat arasında pay bırak.
- **Hesap düzeltmesi:** Yazarın örneğindeki "20 puanlık marj" (Ke %40, beklenen %60) aslında fiyatın değerin yalnız **%12,5** altında olması demek (1,60 / 1,40 = 1,14). Pay, getiri farkıyla değil değer / fiyatla ölçülür.
- **Hesap:** `temel/guvenlik_marji.py`, veri `temel/ham/guvenlik/` (2017-2026, 3.491 şirket-yıl).
- **BIST sonucu:** PD/DD'si en düşük beşte bir üç yılda ortanca 1,48 kat, en yüksek 1,07; yarısını kaybeden %11'e karşı %24. FD/FAVÖK'te fark daha az (1,31 / 1,09), F/K'da çok az (1,26 / 1,15). "Kötü yılda korur" çıkmadı: kötü yıllarda fark yok.

### Katman 10: Terminal değer #1 (22 Şubat 2026)

- **Özü:** İndirgenmiş nakit akışında değerin çoğu son yıldan sonraki tahminden gelir; onu çarpanla değil nakitle sına.
- **Hesap notu:** Yazının iki yöntemi ancak yaklaşık %3,5 sonsuz büyümeyle aynı yere çıkıyor; sermaye maliyetindeki indirim yapılmazsa toplam değer %8 düşüyor.
- **Hesap:** `temel/terminal_deger.py`.
- **BIST sonucu:** Reel Ke %7, büyüme %3 iken değerin %32'si ilk 10 yıldan; Ke %10, büyüme 0 iken %61'i. 242 şirkette FAVÖK'ün serbest nakde dönen ortanca payı %17. Kendi geçmiş çarpanını Ke %10 ve sıfır büyümeyle taşıyan 32 şirket.
  FAVÖK'ten nakde dönüş: FROTO %88, CLEBI %82, AKSA %77, BIMAS %44, NTGAZ %35, TBORG %28, TCELL %6.

### Katman 11: Derin değer (24 Ocak - 14 Şubat 2026, dört yazı)

- **Özü:** Kimsenin istemediği şirketi çok büyük iskontoyla al, düzelince sat. İki iskonto: temkinli net varlık ve normal kâr. Çok sayıda küçük pay.
- **Hesap:** geçmiş `temel/guvenlik_marji.py`, bugünkü liste `temel/derin_deger.py`.
- **BIST sonucu, geçmiş:** En düşük PD/DD'li beşte birin içinde zarar edenler üç yılda ortanca 1,89 kat, kâr edenler 1,32 (ilk yıl zarar edenler geride: −%9). Yıllar eşitlenince fark 1,81 / 1,61'e iniyor; örnek küçük (118) ve batanlar eksik.
  Ucuzların içinde son 3 yılda bedelli yapanlar 0,79, yapmayanlar 1,67: "kötü patron" bedelliyle geldiğinde para kazandırmamış. "Betası düşüktür" çıkmadı (0,98).
- **BIST sonucu, bugün (30.12.2026 fiyatıyla):** 567 şirketten 198'inin PD/DD'si 0,5'in altında. Piyasa değeri temkinli net varlığın yarısından az
  olan 9: RUBNS, EUHOL, MERIT, MNDRS, YYAPI, EDIP, IHGZT ve net varlığı eridiği için elenen ASGYO, OZGYO. Çift iskontolu yalnız RUBNS; Sektörün kendisi pahalıysa karşılaştırma borsanın ortancasıyla yapılır. Yazarın istediği
  "düzinelerce" pay bugün bu ölçüyle dolmuyor.
- **Düzeltme (31.12.2026):** ilk hesap eski tarihli piyasa değeri kullanıyordu; ayrıca tek çeyrekten gelen FAVÖK artık "normal yıl" sayılmıyor (EUHOL).
- **Yazardan, sonradan eklenen:** "İnceleyince beğendiğinden kaçın, cesaret edemediğini al": kötünün iyisi zaten doğru fiyatlanmıştır. Bizim 11.3 (sık bedelliyi elemek) buna ters; dayanağı BIST sonucu. Hisse 3-5 kat yapınca satılır.
  Holdingde FD/FAVÖK azınlık payı düzeltilmeden ucuz görünür.
- **11.6'nın sonucu:** Son yıllık raporunun görüş sayfası okunabilen 366 şirketin 14'ünde çekince var: AKSUE ALVES ARZUM BALAT BIOEN BJKAS BRMEN BTCIM DGNMO DITAS INTEK PSDTC TEZOL ULUSE. Ana listeden yalnız ALVES. Dokuz derin değer şirketinin
  yedisinde çekince bulunmadı, EUHOL ve MNDRS okunamadı. Okunamayan sayfa "temiz" sayılmaz.

### Katman 12: Satmanın görünmeyen bedeli (Flo, "Undiscovered Compounders", 13 Mart 2026)

- **Özü:** Milyonlarca benzetim (2001-2025): en pahalı hata, büyük kazananı satmak. Kaybedeni sat, kazananı koru, az işlem yap; 10 hisse yeter, 15'ten çoğu gereksiz.
- **Eleştiri:** Kayıp, satılan hisse yerine sonradan en iyi çıkanı koyarak ölçülüyor; hisse sayısı arttıkça bu ölçü kendiliğinden büyür, getirinin düştüğünü göstermez. "Az işlem yap" ile "en iyi 5 dışında her şeyi her yıl sat"
  (yazının en iyi sonucu) birbiriyle çelişiyor. Yöntem bölümü bize gelen metinde yok.
- **Hesap:** `temel/firsat_maliyeti.py` (362 şirket, 2017-2026, 8.000 deneme).
- **BIST sonucu, tersi:** 10 hisseyle on yıl: hiç satmama ortanca 1,91 kat; her yıl en kötü üçü satma 1,73; en iyi üçü satma 3,86. İki beş yılda da sıra aynı. Bunun çoğu seçimden değil dağıtmaktan geliyor:
  ağırlıklar her yıl eşitlenince üçü 3,45, 4,43, satışsız 3,83. En çok yükselen beşte bir, sonraki yıl piyasanın 6-9 puan gerisinde.
  **Bu fark batanların görünmemesiyle şişiyor:** kaybedenlere para eklemek gerçekte bazen sıfıra gider.
- **BIST sonucu, asıl ayıran iş:** Fiyatı yükselmişlerde FAVÖK'ü iki çeyrek iyi olan, sonraki iki dönemde piyasayı 10 puan geçti; iki çeyrek kötü olan 5 puan geride kaldı (2025-2026). Düşmüşlerde iş fark yaratmadı.
- **BIST sonucu, ağırlık:** 10 hisse, satış yok: tavansız 1,91 (kötü %5'lik uç 0,98); hiçbir hisse %20'yi geçirilmezse 3,08 (1,32). 5 hisse, %30 tavan: 2,69; tavansız 20 hisse: 2,05. Sayıdan çok ağırlık belirliyor.

### Katman 13: Borcu değerle ölçmek (kısa İngilizce not; yazar ve tarih yok)

- **Özü:** Borç / FAVÖK sabit kalsa da şirketin değeri düşünce borcu yenilemek zorlaşır. Merton (1974): hisse, varlıklar üzerinde bir alım hakkıdır; temerrüde uzaklık değer / borç ile oynaklıktan çıkar.
- **Not:** Model bir varsayımdır, kanıt değil. "V" piyasadan alınınca piyasanın kötümserliği de içine girer.
- **Hesap:** `temel/borc_yastigi.py` (`temel/ham/katman/`: pay sayısı, 30.12.2026 fiyatı, oynaklık).
- **BIST sonucu:** 2024 sonunda net borçlu 187 şirket. Borç / FAVÖK'ü en yüksek dörtte birin %36'sı reel %75'ten çok kaybetti, %19'u bedelli yaptı; en düşükte %6 ve %4. Değer / borç'un en ince dörtte birinde %32 ve %13, en kalında %17 ve %4.
  Yani BIST'te borç / FAVÖK daha iyi ayırdı; değer / borç onun yanına ekleniyor, yerine geçmiyor. FAVÖK'ünün 2 katından çok borçlu olup yastığı da ince olanların %17'si bedelli yaptı, kalın olanların %6'sı.
- **Bugün:** 262 net borçlu şirketin 83'ü 13.1'e takılıyor. Borç / FAVÖK'ü 2'nin altında olduğu hâlde takılanlar: ALVES, BESLR, BIZIM, DGATE, KOTON, SUWEN, TKNSA.

### Katman 14: Hissedara düşen serbest nakit (jfjgfjk'nin Hatıra Defteri; tarih yok)

- **Özü:** Hisseyi uzun vadede faizden sonra hissedara kalan nakit belirler. Yazar klasik formüldeki net borçlanmayı atıyor: borç alınca zengin olunmaz. Kısa yol: net borçtaki azalış + temettü + geri alım - bedelli.
  Değer = gelecek yılki tutar / (özsermaye maliyeti - büyüme). Aşırı borçlu şirkette hissedar nakdi yerine serbest nakit ve sermaye maliyeti kullanılmalı.
- **Not:** Hesapları doğru (120 / 0,20 = 600). Kısa yolda "net borçtaki değişim" azalış olarak okunmalı, artış değil. Vergi: nakit akış tablosundan gidilirse ödenen vergi zaten faizin vergi avantajını içerir, faiz bir daha (1 - vergi) ile çarpılmaz.
  Örnekteki %20 büyüme enflasyonun altındaysa şirket reel olarak küçülüyordur; biz bu yüzden reel hesaplıyoruz.
- **Bizim eklediğimiz [B]:** Kısa yol 2026/9 alım gücüyle hesaplanınca kendiliğinden reel faizi düşer: borçlunun borcu, nakitlinin nakdi enflasyonla erir. Nakit değeri artık iki yoldan bulunuyor, küçüğü yazılıyor (14.1).
- **Hesap:** `temel/hissedar_nakdi.py` (`temel/ham/hissedar_nakdi/`). Net borç satırı Evo'da 2021 sonunda başlıyor; daha eski yıllar bilançodaki borç kalemlerinden kurulabilir, "uzun vadede belirler" iddiası henüz sınanmadı.
- **BIST sonucu, asıl kazanç:** Üç yılın serbest nakdi artı olan 177 şirketin 61'inde (%34) hissedara kalan eksi. Net borcu FAVÖK'ün 4 katını aşanlarda bu %52, net nakitlilerde %21.
- **BIST sonucu, getiri:** İki yılda ayırma gücü zayıf: 2024 sonunda en yüksek verimli dörtte bir reel -%61, en düşük -%65; sıra korelasyonu 0,10 (serbest nakitte 0,03). %75'ten çok kaybedenler %17'ye %30. 2023 verimiyle 2024 getirisi: en düşük -%20, en yüksek -%2.
- **BIST sonucu, "borçlanıp temettü ödemezler":** Tutmuyor. Dağıttığı, FAVÖK'ünün %10'unu geçen 76 şirketin 52'sinde hissedara kalan dağıtılana yetmemiş, 39'u net borçlu (FROTO 0,90, BRISA 0,61, DOAS 0,23, TTRAK 0,18; AKSA, SISE, TOASO, ENJSA eksi).
- **Sınır:** Şirket alımı, uzun vadeli fona giden para, yeni mağaza kiraları ve kur farkı da net borcu değiştirir; hızlı büyüyen şirketi cezalandırır (MAVI, SOKM). Dövizle rapor edenler kendi parasıyla ölçülür (`ham/katman/doviz.csv`): PGSUS bu ölçümle listeden çıktı, uçak borcu nakdinden hızlı artıyor.

## Yazılarla karşılaştırma (31.12.2026)

Bütün yazılar baştan okunup bu belgeyle karşılaştırıldı; atlanan noktalar 1.10, 3.4, 3.5, 6.4-6.6, 8.3, 9.3, 11.5-11.7 olarak ve katmanların "sonradan eklenen" satırlarında duruyor.
Bize metin olarak gelmeyenler: yazıların tablo, grafik ve resimleri (Gordon çarpan tabloları, telekom tüvitleri, bileşik getiri benzetimi, terminal değer modeli, katman 12'nin grafikleri ve yöntem bölümü). SORU türündeki kuralların çoğu Excel'de hesaplanmaz, elle bakılır.

## Excel

`python3 temel/katman_excel.py` -> `results/temel/2026-12-31/Katmanli_Hisse_Secimi.xlsx`: Ana liste, Ucuz çıkmayanlar, Nakdi eksi olanlar, Derin değer, Bütün şirketler, Kurallar. Öteki Excel'lerden ayrı durur (kullanıcının kararı). "Kurallar" sayfasında her satırın hangi yazıdan ya da kimin kararından geldiği yazar.

**Yeniden kuruluş (31.12.2026).** Kullanıcı eski çalışmaların bu taramaya karıştığını fark etti. Karışan seçim kuralı değil veri ve varsayımdı. Önce hepsi çıkarıldı, sonra kullanıcı düzeltilmiş nakit rakamlarını geri istedi. Son hâl:
- **Geri gelen:** serbest nakit, yatırım, kira, net borç ve kira sonrası FAVÖK'ün şirket raporlarına göre düzeltilmiş hâli (faizli ortak kredileri, fon alım satımı ve kart komisyonu dahil), holding adlı 21 işletmenin nakdi.
  Evo'nun ham tablosuyla kurulan ara liste yanlış beş şirket sokmuştu (DERIM, YKSLN, KLMSN, MASFN, TATGD): düzeltmelerin değeri burada görüldü.
- **Dışarıda kalan:** iştirak, yatırım ve "diğer borç" kalemlerinin değere eklenmesi (iştirak soru olarak yazılıyor), 30 kat çarpan sınırı, %30 enflasyon beklentisi.
- **Yeni:** on yılın nakdi bilgi olarak [B]; dövizle rapor edenlerde hissedara kalan nakit kendi parasıyla.
- **Dönemler:** düzeltilmiş nakit birbirine değmeyen üç 12 aydır (2026/9, 2025/9, 2024/9); holdinglerde son 12 ay ile 2025 ve 2024 yılı. Geçmişi kısa olanda elde olanların ortalaması alınır, şirket 3. gruba yazılır.
- **Ana liste, 20 şirket:** 1) NTGAZ PCILT TUPRS YUNSA ARASE MACKO; 2) AFYON BNTAS ULUUN GSDDE LILAK TEZOL GOKNR DYOBY; 3) AAGYO AKSGY EDIP KRTEK MCARD SSAAT.
- **İlk listeye (22) göre çıkan ikisi:** MERIT (değeri işten değil iştirak ve yatırımlarından geliyordu), PGSUS (avroyla ölçülünce faizden sonra hissedara kalan eksi, uçak borcu artıyor).

## Kararlar ve çelişkiler

| Konu | Durum |
|---|---|
| Çağkan, GEM ve adil değer ile ilişki | **Karar (31.12.2026), kullanıcı:** kuralı ve varsayımı bu çalışmaya girmez. **İstisna, kullanıcı (sonraki karar):** raporlara göre düzeltilmiş nakit rakamları geri alındı, değerli bulundu |
| Reel Ke | **Karar (31.12.2026): %7**, kullanıcı. Yazarın %42 örneği %25 enflasyonda reel %13,6 eder |
| Ke ile risksiz getiri | **Karar (31.12.2026), kullanıcı: %7 kalır**, tahvil karşılaştırması bilinerek. Gerilim sürüyor: Yazar Ke'nin uzun vadeli risksiz getirinin üstünde olmasını istiyor. 10 yıllık tahvil Aralık 2026 sonunda %37,7: reel %7'yi ancak 10 yıllık ortalama enflasyon %28,7 olursa verir, daha düşükse tahvil daha çok kazandırır. %7'nin savunması: bugünkü reel faiz kalıcı değil, uzun vadeli normal oran alınır (yazar da aşırı faiz dönemlerinde bunu öneriyor). Önlem: 1.6a |
| Adil değer Excel'i | O çalışma reel %10 kullanıyor; değiştirilmedi |
| Şirkete göre değişen risk primi (beta) | **Karar (31.12.2026), kullanıcı:** herkese aynı Ke; borç ve öteki riskler uyarı olarak görünür |
| Katman 1 ile 2: borç | Katman 1 borca bakmıyordu. 2.3 ona uyarı olarak eklendi: "dayanıklı" dörtten FROTO uyarı aldı (net borç / FAVÖK 3,1; faizi 1,9 kat karşılıyor; FAVÖK 2024'e göre −%22). AKSA ve SUNTK da aldı |
| Katman 1 ile 2: düşen fiyat | Katman 1 yüksek verimi tuzak sayıyor, katman 2 düşen fiyatı fırsat. Çelişki değil: ayıran, nakit akışının bozulup bozulmadığı (2.2) |
| Borç kuralı eleme mi uyarı mı | **Karar (31.12.2026, şimdilik): her yerde uyarı**, kullanıcı. Öneri düşen hissede elemeydi; yeni bir katman borç konusunu açarsa yeniden bakılır. Katman 7 açtı: ölçülü borcun zararı görülmedi, 3'ün üstü kötü. **Karar (31.12.2026): uyarı kalır**, kullanıcı |
| Katman 2 ile 11: sağlam iş mi, kötü iş mi | **Karar (31.12.2026): iki ayrı liste**, kullanıcı. Derin değer toplamın en çok %10-15'i, hisse başına en çok %1 |
| Katman 3 ve 6 ile 2.2: serbest nakit artı olmalı mı | **Karar (31.12.2026): ayrı liste**, kullanıcı. Düzeltme: 31 şirketin yalnız 12'sinde nakdi yiyen yatırım (TTKOM MEGMT CIMSA ALTNY EUPWR YIGIT TRILC ISKPL BEYAZ HTTBT TUREX SEGMN); 19'unda yatırımdan önce de eksi, para işletme sermayesinde. Listede iki grup |
| Katman 4: devletin koyduğu fiyat | **Karar (31.12.2026): Ke bütün şirketlerde %7**, kullanıcı. Ayrı oran yok; 4.1 soru olarak kalır |
| Katman 5: kaç hisse | **Karar (31.12.2026): sabit sayı kuralı yok**, kullanıcı sordu, sınama da sayının değil ağırlığın belirlediğini gösterdi. Tek hissede %20 tavan (12.3): **karar, evet** |
| Katman 7: sık bedelli | **Karar (31.12.2026):** ana listede uyarı, derin değerde eleme; tek bedelli sık değildir, kullanıcı. Sık = 5 yılda iki ve üstü yılda. Sınama: sonraki üç yılda sık yapan 0,57 kat, bir kez yapan 0,81, yapmayan 1,27 (farkın bir kısmı dönemlerden gelir) |
| Katman 9: ne kadar pay | **Karar (31.12.2026): 9.1**, kullanıcı. CLEBI 0,97 ile "sınırda" kalır |
| Katman 10 ile adil değer Excel'i | **Karar (31.12.2026): o Excel'e dokunulmaz**, kullanıcı |
| Katman 8 ve 11: ne zaman satılır | Çelişki değil, iki ayrı listenin iki kuralı: ana listede gerekçe bozulunca, derin değerde iş düzelince |
| Katman 12 ile 5 ve 11: kazananı satma | **Karar (31.12.2026), kullanıcı:** %20'yi aşan kısım dağıtılır. Satışı kullanıcı grafikten, elle takip eder. Sistemin işi iki çeyrektir bozulan şirketi haber vermek (8.2, 12.2; Excel'de "Satış için grafiğe bak"). Otomatik teknik kural kurulmaz |
| Katman 13 ile 2: düşen fiyat | **Karar (31.12.2026), kullanıcı:** 13.1 uyarı kalır; düşen hissede net borcu olmayan öne alınır |
| Katman 14 ile 9 (nakit yöntemi) | **Karar (31.12.2026), kullanıcı: kalır.** eski yöntem net borcu düşüyor ama brüt borcun faizini görmüyordu; iki yolun küçüğü alınıyor |
| Katman 14 ile 1.2: temettü neyle karşılanmalı | **Karar (31.12.2026), kullanıcı:** faizden sonra kalanla da karşılaştırılır; FROTO ve AKSA temettü listesinden çıktı. Bizim ayrıntımız: kural yalnız net borçluya uygulanıyor, kasasından ödeyene not düşülüyor (NTGAZ 0,98, EGPRO, BASGZ, MAVI, TBORG); herkese uygulansa beşi de çıkardı |
| Katman 6 ile 9: yatırımını kısan şirketin nakdi | **Karar (31.12.2026), kullanıcı:** karamsar hesapta yatırım en az yıpranma kadar sayılır (6.4). BAKAB, BRKSN ve AYDEM güvenlik payını kaybediyor |
| Katman 8: iş kötüyken ekleme (8.2) | **Karar (31.12.2026), kullanıcı: orta yol.** İlk kötü çeyrekte gerekçe duruyorsa eklenebilir; ikinci kötüden sonra eklenmez, ilk düzelen çeyrek beklenir. %20 tavanı (12.3) her durumda geçerli |
| Giriş kapısı: 2.1 ve 2.2 ana listeye girişi kesiyordu | **Karar (31.12.2026), kullanıcı:** ana liste, güvenlik payı (9.1) olan herkes; ölçü aynı. 2.1 belgede puan olduğu hâlde Excel'de şart yapılmıştı: payı olan 22 şirketin 16'sı görünmüyordu. Üç grup: işi sağlam, işi geriliyor, ayrı incelenmeli (bugünkü üyeler Excel bölümünde). Kapıdan geçip ucuz çıkmayan 59 şirket ayrı sayfada |
| Holding adlı işletmeler | Adında holding geçen ama kendi işini yapanlar (DEVA, PETKM, TAVHL, TKFEN) ile holdingler nakit ölçüsüne girmiyor: ucuz olup olmadıkları bilinmiyordu. **Karar (31.12.2026), kullanıcı: eklensin.** 21 şirketin nakdi ve seçim ölçüsü `temel/holding_isletme.py`; hiçbiri güvenlik payını geçmiyor. TKFEN'in 2025 raporunda sınırlı olumlu görüş ve süreklilik belirsizliği var |
