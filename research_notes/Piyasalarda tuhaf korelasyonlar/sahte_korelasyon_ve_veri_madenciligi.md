# Sahte korelasyonlar, veri madenciliği ve finans anomalilerindeki tekrarlanabilirlik krizi

Not: Rapor yazarı için notlar Türkçe. Teknik terimler sade dille açıklandı. "t-değeri" = bir bulgunun şans eseri olmadığına dair güven ölçüsü; geleneksel eşik yaklaşık 2'dir (yaklaşık %5 hata payı). "R²" = bir değişkenin diğerindeki hareketin yüzde kaçını "açıkladığı".

## 1. Leinweber'in "Aptal veri madencisi numaraları" (Bangladeş tereyağı / ABD peyniri / koyun sayısı ve S&P 500)

### Takeaway
David Leinweber, yeterince veri serisi tarandığında saçma bir değişkenin bile borsayı neredeyse kusursuz "açıklayabileceğini" göstermek için bilerek bir şaka yaptı. Bangladeş tereyağı üretimiyle R² 0,75'e, buna peynir ve koyun sayısı eklenince 0,99'a ulaştı. Model örneklem dışında tamamen işe yaramazdı.

### Cited Findings
- Çalışma, Leinweber'in uydurduğu ve yıllarca yayımlamadığı bir şakaydı. Kendi ifadesiyle: "We never published it since it was supposed to be a joke." Talep çok olunca yazıya döktü. PDF'in iç başlığı "DATAMINE-June 2000". Konu Stanford Business School müfredatına da girdi — [Leinweber, "Stupid Data Miner Tricks: Overfitting the S&P 500" (PDF)](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)
- Veri: S&P 500'ün 1983–1993 arası yıllık kapanışları (yaklaşık 10 yıl) — [aynı kaynak](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)
- Bangladeş'te tereyağı üretimi tek başına S&P 500'deki değişimin %75'ini "açıkladı" (R² = 0,75) — [aynı kaynak](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)
- Bangladeş ve ABD tereyağı üretimiyle ABD peynir üretimi eklenince R² 0,95'e çıktı — [aynı kaynak](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)
- Üçüncü değişken olarak Bangladeş ve ABD'deki koyun sayısı eklenince R² 0,99 oldu. Leinweber'in yorumu: "utterly useless for anything outside the fitted period, a total crock before 1983 or after 1993... Pretty much anything would have worked, but we like sheep." — [aynı kaynak](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)
- İkinci bir numara: 1983–1992'nin 10 noktasına 9. dereceden bir polinom oturtup %100 örneklem içi uyum elde etti. Model 1993 sonu için S&P 500'ü −64.311 olarak tahmin etti (gerçek değer +445). 11 noktayla yeniden kurulan model 1994 için +82.931 tahmin etti. "Two models, each 100% accurate in-sample, and each 100% nonsense out-of-sample." — [aynı kaynak](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)
- Ana ders: "The central problem is that the market has only one past." — [aynı kaynak](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)
- Leinweber'e göre "a distressing number of people don't get that it was a joke". Bazı para yöneticileri strateji kurmak için ondan Bangladeş tereyağı verisini istemiş (Jason Zweig'in WSJ yazısına dayanan özet) — [Jason Zweig, "Data Mining Isn't a Good Bet For Stock-Market Predictions" (2009)](https://jasonzweig.com/data-mining-isnt-a-good-bet-for-stock-market-predictions/)
- Konu Leinweber'in *Nerds on Wall Street* (Wiley) kitabında da bir bölüm olarak yer alıyor — [O'Reilly](https://www.oreilly.com/library/view/nerds-on-wall/9780471369462/9780471369462_stupid_data_miner_tricks.html)

### Inferences
- Gözlem sayısı çok az (yaklaşık 10 yıllık veri), denenen seri sayısı ise çok fazla olduğunda yüksek R² neredeyse garantidir. Yüksek R² tek başına hiçbir şey kanıtlamaz.
- Bazı popüler anlatımlar "13 yıl" diyor. Orijinal metin 1983–1993'ü (yaklaşık 10–11 yıllık nokta) kullanıyor; rapor orijinali esas almalı.

### Gaps
- Leinweber'in kullandığı veri tablosu (tereyağı serisinin kaynağı) belgede yok.

## 2. Tyler Vigen'in "Spurious Correlations" örnekleri (piyasalarla ilgili)

### Takeaway
Vigen'in sitesi on binlerce değişkeni otomatik olarak birbiriyle karşılaştırıp şans eseri birlikte hareket eden çiftleri buluyor. Aralarında hisse fiyatı içeren absürt çiftler de var. Bu, "veri tarama" (data dredging) yönteminin canlı bir gösterimi.

### Cited Findings
- Site yaklaşık 25.237 değişkeni birbiriyle karşılaştırıyor ("data dredging"). Büyük veri kümelerinin şans eseri güçlü korelasyonlar üreteceği, grafiklerde y-ekseninin kırpıldığı ve yılların bağımsız gözlem olmadığı uyarısı da sitede yazıyor — [tylervigen.com](https://tylervigen.com/spurious-correlations?page=7)
- Piyasayla ilgili örnekler: Amerikan peyniri tüketimi ile BlackRock (BLK) hisse fiyatı (2002–2021); Vineland, New Jersey'de hava kalitesi ile Warner Bros. Discovery (WBD) hisse fiyatı (2006–2023) — [tylervigen.com](https://tylervigen.com/spurious-correlations?page=7)
- Diğer örnekler (arama özetine göre): Qualcomm hissesi ile hane fırın-ekmek harcaması, Delta Airlines hissesi ile "cat memes" Google aramaları, Humana hissesi ile ABD şişe su tüketimi. Kellogg's (K) hisse fiyatı için bir satırda r=0,52 (15 yıl) görünüyor — [tylervigen.com variable page](https://tylervigen.com/spurious/variable?id=25540)

### Inferences
- Vigen'in yöntemi, kötü kurgulanmış bir "BIST tarama" algoritmasının yapacağı şeyle aynı: yeterince çok değişkeni taramak, bazı değişkenleri tesadüfen "anlamlı" gösterir.

### Gaps
- Belirli bir hisse çiftinin kesin r değerini doğrulamadım (detay sayfaları açılmadı). Vigen'in 2015 kitabı (Hachette) bu aramada doğrulanmadı.

## 3. Yule ve Granger-Newbold: trendli serilerde sahte regresyon (sade anlatım)

### Takeaway
Zamanla kendi kendine sürüklenen iki seri (örneğin iki ayrı rastgele yürüyüş, ya da hem fiyatlar hem nüfus gibi trendli seriler) gerçekte tamamen bağımsız olsalar bile, standart regresyon testinde yaklaşık 4 seferden 3'ünde "anlamlı ilişki var" sonucu çıkar. Çözüm: seviyeleri değil değişimleri (getirileri) karşılaştırmak.

### Cited Findings
- Granger & Newbold (1974, Journal of Econometrics 2:111–120): Uzunluğu 50 olan iki bağımsız rastgele yürüyüş 100 kez birbirine regres edildi. "Using the traditional t test at the 5% level, the null hypothesis of no relationship between the two series would be rejected (wrongly) on approximately three-quarters of all occasions." Ortalama |t| 4,5 çıktı (beklenen yaklaşık 0,8). Doğru eşik 2,0 yerine yaklaşık 11,2 olmalıydı — [Granger & Newbold 1974 (PDF)](https://gwern.net/doc/economics/1974-granger.pdf)
- Tablo 2: Rastgele yürüyüş seviyelerinde, 1 açıklayıcıda "ilişki yok" hipotezi %76, 2'de %78, 3'te %93, 4'te %95, 5'te %96 oranında yanlışlıkla reddedildi. Aynı seriler değişimlere (farklara) çevrilince ret oranı %2–10'a, yani normal düzeye indi — [aynı kaynak](https://gwern.net/doc/economics/1974-granger.pdf)
- Uyarı işareti: yüksek R² ile birlikte çok düşük Durbin-Watson değeri (ardışık hataların birbirine bağlı olması). Yazarlar yayımlanmış çalışmalarda R²=0,997 ve DW=0,53 gibi örnekler gördüklerini yazıyor. "A high value for R² ... combined with a low value of d, is no indication of a true relationship." / "it will be the rule rather than the exception to find spurious relationships" — [aynı kaynak](https://gwern.net/doc/economics/1974-granger.pdf)
- Yule (1926) "nonsense correlations" kavramının öncüsüdür (bilinen tarih; bu oturumda birincil kaynak açılmadı, aşağıdaki Gaps bölümüne bakın).

### Inferences
- Finansta en sık yapılan hata: fiyat seviyesini (ör. BIST100 puanı) başka bir trendli makro seriyle (M2, nüfus, enflasyonla şişen nominal seriler) karşılaştırmak. Türkiye'de yüksek enflasyon nominal serilerin hepsini aynı yöne ittiği için bu risk özellikle büyüktür (çıkarım).
- Pratik kural: korelasyonu getiriler/yüzde değişimler üzerinden hesaplayın.

### Gaps
- Yule'ün 1926 JRSS makalesinin (İngiltere'de evlilik oranı ile Anglikan kilisesi evliliklerinin oranı ve ölüm oranı korelasyonu, yaklaşık 0,95) ayrıntısı bu oturumda birincil kaynaktan doğrulanmadı.

## 4. Harvey, Liu & Zhu (2016, RFS): "...and the Cross-Section of Expected Returns" — t > 3 eşiği

### Takeaway
Akademisyenler hisse getirisini "açıklayan" yüzlerce faktör yayımladı. Bu kadar çok deneme yapıldığında bazılarının şansla "anlamlı" çıkması kaçınılmazdır, bu yüzden yeni bir faktörün kabul eşiği t≈2 değil t>3 olmalı. Yazarlara göre finanstaki iddiaların çoğu muhtemelen yanlış.

### Cited Findings
- Yayın: Review of Financial Studies 29(1):5–68 (2016); NBER WP 20592 (2014) — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:29:y:2016:i:1:p:5-68.); [NBER](https://nber.org/papers/w20592)
- Yeni faktörün t-oranı 3,0'ın üzerinde olmalı. Yoğun veri madenciliği karşısında geleneksel yaklaşık 2,0 eşiği anlamsız. Yazarlar 1967'deki ilk testlerden bugüne tarihsel eşikleri de veriyor ve "most claimed research findings in financial economics are likely false" sonucuna varıyor — [NBER abstract](https://nber.org/papers/w20592)
- 313 makalede 316 faktör adayı sayılıyor (ikincil kaynakta aktarılıyor) — [Arama özeti / ilgili literatür](https://econpapers.repec.org/RePEc:nbr:nberwo:20592)

### Inferences
- Sade anlatım: 100 rastgele, işe yaramaz strateji test ederseniz %5 eşikle yaklaşık 5'i "anlamlı" çıkar. Yüzlerce araştırmacı binlerce şey denediğinde yayımlanan "keşiflerin" bir kısmı bu şanslı 5'lerdir. Eşiği 3'e çıkarmak bu şans payını büyük ölçüde azaltır.

### Gaps
- 316 sayısını birincil PDF'ten doğrudan okumadım. Literatürde yaygın olarak bu sayı kullanılıyor.

## 5. Cochrane'in "faktör hayvanat bahçesi" (2011 AFA Başkanlık Konuşması)

### Takeaway
John Cochrane, AFA başkanlık konuşması "Discount Rates"te (Journal of Finance, Ağustos 2011) eskiden tek faktörlü (CAPM) olan dünyanın artık bir "zoo of new factors" (yeni faktörler hayvanat bahçesi) haline geldiğini söyledi. Bu ifade, faktör enflasyonunu eleştiren literatürün sloganı oldu.

### Cited Findings
- "Zoo of new factors" ifadesi giriş bölümünde CAPM dönemiyle bugünün karşılaştırılmasında geçiyor — [NBER WP 16972 (PDF)](https://www.nber.org/papers/w16972.pdf); [Cochrane'in sitesi, JF versiyonu](https://www.johnhcochrane.com/s/AFA_pres_speech.pdf)

### Inferences
- Cochrane'in sorusu (hangi faktörler bağımsız bilgi taşıyor, hangileri gereksiz) Harvey-Liu-Zhu ve Hou-Xue-Zhang çalışmalarını tetikleyen ana çerçevedir.

### Gaps
- Konuşmanın tam alıntı bağlamı ve sayfa numarası doğrulanmadı.

## 6. McLean & Pontiff (2016, JF): yayın sonrası anomali getirileri düşüyor

### Takeaway
97 anomali incelendiğinde getiri, orijinal çalışmanın veri döneminin dışında (yayından önce) yaklaşık %26, yayımlandıktan sonra ise yaklaşık %58 düşüyor. Yani bir anomali yayımlandığında ortalama getirisinin yarıdan fazlası kayboluyor ama tamamen sıfırlanmıyor.

### Cited Findings
- Yayın: Journal of Finance 71(1):5–32 (2016) — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32)
- 97 değişken incelendi. Örneklem dışı getiriler 26, yayın sonrası getiriler 58 "yüzde puan" daha düşük. CFA Digest özeti "percentage points" diyor; makalede ifade, orijinal getiriye göre oransal düşüş (%26 ve %58) — [CFA Institute Digest](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary)
- Yorum: %26'lık düşüş istatistiksel yanılgının (veri madenciliğinin) üst sınırı sayılıyor. Aradaki fark (yaklaşık %32) yayın etkisinin, yani yatırımcıların öğrenip arbitraj yapmasının alt sınırı. Getirinin tamamen yok olduğu hipotezi reddediliyor — [arama özeti, makale metni](https://Www.Gwern.net/doc/economics/2016-mclean.pdf)
- Yayından sonra anomali portföylerindeki hisselerde işlem hacmi, varyans ve açığa satış artıyor. Diğer yayımlanmış anomalilerle korelasyon da yükseliyor. Bu, yatırımcıların makaleleri okuyup işlem yaptığını gösteriyor — [2013 çalışma versiyonu (Ivey PDF)](https://ivey.uwo.ca/media/3775549/pontiff.pdf)
- Not: 2013 çalışma versiyonu 82 karakteristik, yaklaşık %10 örneklem dışı ve yaklaşık %35 yayın sonrası düşüş rapor ediyordu. Yayımlanan nihai versiyonda bu rakamlar 97 değişken, %26 ve %58 oldu — [Ivey PDF (2013 taslak)](https://ivey.uwo.ca/media/3775549/pontiff.pdf); [CFA Digest (nihai)](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary)
- Arbitrajı kolay olan (düşük idiosenkratik riskli) portföylerde yayın sonrası düşüş daha büyük — [Ivey PDF](https://ivey.uwo.ca/media/3775549/pontiff.pdf)

### Inferences
- Pratik kural: bir anomali hakkında okuduğunuz "yıllık %X getiri" rakamını kabaca yarıya bölün, sonra da işlem maliyetlerini düşün.

### Gaps
- Nihai makalenin abstract metnini birebir görmedim (paywall). Rakamlar CFA Digest özetinden ve yaygın atıflardan.

## 7. Hou, Xue & Zhang (2020, RFS) "Replicating Anomalies" ve karşı görüş: Jensen, Kelly & Pedersen (2023, JF)

### Takeaway
Hou-Xue-Zhang 452 anomaliyi yeniden test etti ve mikro-cap hisselerin etkisi azaltıldığında %65'inin t≥1,96 eşiğini bile geçemediğini buldu. Jensen-Kelly-Pedersen ise farklı yöntemle (Bayesyen, küresel veri) faktörlerin çoğunun aslında tekrarlandığını savunuyor (%82,4). Gerçek muhtemelen ikisinin arasında: "Abuk subuk" anomaliler büyük ölçüde çöpken, değer, momentum ve kârlılık gibi iyi bilinen faktör aileleri daha sağlam.

### Cited Findings
- HXZ: RFS 33(5):2019–2133 (2020). 452 anomali. NYSE kırılım noktaları ve piyasa değeri ağırlıklı getirilerle %65'i |t|≥1,96'yı geçemiyor. "Trading frictions" (işlem sürtünmeleri) kategorisinin %96'sı başarısız. Eşik 2,78'e çıkınca başarısızlık %82'ye yükseliyor. Tekrarlananların ekonomik büyüklükleri de orijinalden çok daha küçük — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.); [NBER WP 23394](https://nber.org/papers/w23394); [Alpha Architect özeti](https://alphaarchitect.com/replicating-anomalies/)
- HXZ'nin sonucu: sermaye piyasaları sanılandan daha etkin — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.)
- Chen & Zimmermann (Fed FEDS 2021-037) HXZ'nin bulgusunu "65,4%" olarak aktarıyor ve replikasyon tartışmasına katkı yapıyor — [Federal Reserve FEDS 2021-037](https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf)
- JKP: Journal of Finance 78(5):2465–2518 (2023); NBER WP 28432. 93 ülkede 153 faktörlük yeni bir küresel veri seti kuruldu. Bayesyen yaklaşımla replikasyon oranı %82,4. Ana ABD örnekleminde basit yöntemle %55,6. Yazarlara göre "the majority of factors do replicate" ve faktörler küresel ölçekte de geçerli — [NBER WP 28432](https://www.nber.org/papers/w28432); [CBS Research](https://research.cbs.dk/en/publications/is-there-a-replication-crisis-in-finance/); [Alpha Architect](https://alphaarchitect.com/2024/11/factors-are-global-respectable-and-repeatable/)
- JKP'ye şüpheci bir blog yorumu: "85% seems very very high". Bu bir bilimsel çürütme değil — [Statistical Modeling blog (Columbia)](https://statmodeling.stat.columbia.edu/?p=45279)

### Inferences
- Farkın kaynağı yöntemsel: HXZ mikro-cap'leri dışlayıp her anomaliyi tek tek test ediyor. JKP faktörleri benzer kümeler halinde ele alıp Bayesyen "ön bilgi" ile küçültüyor (shrinkage). İkisi de "yayımlanan büyüklükler abartılı" noktasında hemfikir.
- Okur için: "tuhaf/sürtünme temelli" anomaliler (HXZ'de %96 başarısız) en az güvenilecek gruptur.

### Gaps
- JKP abstract metnini birebir görmedim. Rakamlar ikincil özetlerden ama birbiriyle tutarlı.

## 8. Chordia-Goyal-Saretto (p-hacking), Linnainmaa-Roberts (1963 öncesi veri), Schwert (2003)

### Takeaway
Üç farklı yöntem aynı sonuca varıyor. Rastgele üretilmiş 2 milyondan fazla stratejiyle bakıldığında doğru eşik t≈3,4–3,8 çıkıyor. 1963 öncesine uzanan elle toplanmış veride muhasebe anomalilerinin çoğu yok. Size, value, haftanın günü gibi ünlü anomaliler yayımlandıktan sonra zayıflıyor ya da kayboluyor.

### Cited Findings
- Chordia, Goyal & Saretto, "Anomalies and False Rejections", RFS 33(5):2134–2179 (2020): Gerçek veriyle rastgele üretilmiş 2 milyondan fazla (slaytlarda 2,1 milyon) strateji. Çoklu test düzeltmeli t eşikleri: zaman serisi için 3,84, kesit regresyonları için 3,38. Çoklu test hesaba katılmazsa yanlış "keşif" oranı %45,3 — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2134-2179.); [SFI WP 17-37](https://www.sfi.ch/en/publications/n-17-37-anomalies-and-false-rejections); [ABFER slaytları](https://abfer.org/media/abfer-events-2018/annual-conference/investment-finance/21-1-P-tarun-chordia.pdf)
- Linnainmaa & Roberts, "The History of the Cross-Section of Stock Returns", RFS 31(7):2606–2649 (2018): 1918–1970 dönemi muhasebe verileri el kitaplarından elle toplandı (Compustat 1962'de kuruldu). 1963 öncesi dönemde incelenen 36 anomaliden 28'inin ortalama getirisi istatistiksel olarak anlamsız. Kârlılık ve yatırım faktörlerinin o dönemde anlamlı primi yok. Sonuç: muhasebe temelli anomalilerin çoğu (yatırım dahil) "most likely an artifact of data snooping" — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:31:y:2018:i:7:p:2606-2649.); [NBER WP 22894](https://www.nber.org/papers/w22894.pdf); [Wharton PDF](https://finance.wharton.upenn.edu/~mrrobert/resources/Publications/anomaliesRFS2017.pdf)
- Schwert, "Anomalies and Market Efficiency" (Handbook of the Economics of Finance, 2003; NBER WP 9277): Size, value, haftanın günü (weekend) ve temettü verimi etkileri, onları öne çıkaran makaleler yayımlandıktan sonra "seem to have weakened or disappeared". Küçük firma Ocak etkisi zayıfladı ama bir miktar hâlâ var; küçük şirket odaklı fon yöneticilerinin getirilerinde ise görünmüyor. Mekanizma: anomaliyi kullanan uygulayıcılar onu yok ediyor — [NBER WP 9277](https://www.nber.org/papers/w9277); [NBER PDF](https://www.nber.org/papers/w9277.pdf)

### Inferences
- 1963 öncesi testi "zaman makinesi" gibi çalışır: Araştırmacılar o veriyi görmeden anomaliyi keşfetti. Anomali orada yoksa büyük ihtimalle veri madenciliği ürünüdür.

### Gaps
- Linnainmaa-Roberts'in "28/36" rakamı çalışma versiyonuna ait. Nihai versiyonda tam sayı doğrulanmadı.

## 9. Lo & MacKinlay (1990) veri gözetleme (data snooping); Sullivan, Timmermann & White (teknik kurallar ve takvim etkileri)

### Takeaway
Lo-MacKinlay, hisseleri veride zaten "işe yaradığı" görülen bir özelliğe göre gruplamanın testleri ciddi şekilde yanılttığını gösterdi. Sullivan-Timmermann-White ise 100 yıllık Dow Jones verisinde binlerce teknik kural ve takvim etkisini "kaç tane denendi" düzeltmesiyle test etti. Takvim etkileri bu düzeltmeden sonra istatistiksel anlamlılığını kaybetti.

### Cited Findings
- Lo & MacKinlay, "Data-Snooping Biases in Tests of Financial Asset Pricing Models", RFS 3 (1990): 431–468. Sıralama değişkeni bireysel hisse istatistikleriyle zayıf korelasyonlu olsa bile, sıralanmış portföylerle yapılan nominal %5'lik test "may reject the null with probability one", yani neredeyse kesin yanlış sonuç verebiliyor. Önyargı, hisse sayısı arttıkça ve portföy sayısı azaldıkça büyüyor — [NBER WP 3001](https://www.nber.org/papers/w3001); [MIT](https://web.mit.edu/~alo/www/Papers/lo-mackinlay-90c.html)
- Sullivan, Timmermann & White (1999, JF 54(5):1647–1691), "Data-Snooping, Technical Trading Rule Performance, and the Bootstrap": Brock-Lakonishok-LeBaron'un (1992) 26 kuralı yaklaşık 8.000 parametrizasyona genişletildi. White'ın "Reality Check" bootstrap yöntemi 1897–1996 dönemi Dow Jones verisine uygulandı. BLL örneklem döneminde en iyi kural veri gözetlemeyle düzeltme sonrasında bile nakdi yeniyordu. 1987–1996 örneklem dışı döneminde ise üstünlük kayboldu (bu ikinci kısım arama özetinde tam doğrulanmadı) — [Kevin Sheppard'ın sitesindeki PDF](https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf); [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691); [FMG WP dp303](https://www.fmg.ac.uk/sites/default/files/2020-11/dp303.pdf)
- Sullivan, Timmermann & White (2001, Journal of Econometrics 105(1):249–286), "Dangers of data mining: the case of calendar effects in stock returns": Tek tek bakıldığında takvim kurallarının p-değerleri çok küçük. Denenen tüm kural evreni hesaba katıldığında takvim etkileri anlamlılığını kaybediyor. 100 yıllık günlük veri kullanıldı — [EconPapers](https://econpapers.repec.org/RePEc:eee:econom:v:105:y:2001:i:1:p:249-286); [LSE Research Online](https://researchonline.lse.ac.uk/id/eprint/18482)

### Inferences
- "Ayın ilk günü", "Pazartesi etkisi", "bayram öncesi" gibi bulgular tek başına güçlü görünebilir. Ama araştırmacıların denediği takvim kurallarının sayısı düşünüldüğünde şansla açıklanabilir.

### Gaps
- SAW 1999'un nihai abstract'ındaki örneklem dışı sonuç ifadesini birebir doğrulamadım.

## 10. Pratik dersler: bir korelasyonun gerçek olup olmadığı nasıl anlaşılır

### Takeaway
Literatürden çıkan kontrol listesi: (1) makul bir ekonomik mekanizma, (2) yüksek eşik (t>3), (3) örneklem dışı ve yayın sonrası performans, (4) başka ülkeler ve dönemler, (5) seviye değil getiri/değişim kullanımı, (6) mikro-cap ve işlem maliyeti sonrası ayakta kalma, (7) kaç alternatifin denendiğinin bilinmesi.

### Cited Findings
- Eşik: HLZ t>3 — [NBER](https://nber.org/papers/w20592); CGS 3,38–3,84 — [SFI](https://www.sfi.ch/en/publications/n-17-37-anomalies-and-false-rejections)
- Örneklem dışı ve yayın sonrası %26 / %58 düşüş — [CFA Digest](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary)
- Mikro-cap'ler dışlanıp değer ağırlıklı getiri kullanılınca anomalilerin %65'i başarısız — [EconPapers HXZ](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2019-2133.)
- Farklı ülke ve dönemler: JKP'nin 93 ülkeli testi — [NBER](https://www.nber.org/papers/w28432); 1963 öncesi test — [EconPapers L&R](https://econpapers.repec.org/RePEc:oup:rfinst:v:31:y:2018:i:7:p:2606-2649.)
- Seviyeler yerine değişimler: Granger-Newbold'da ret oranı %76'dan %8'e iniyor — [Granger & Newbold](https://gwern.net/doc/economics/1974-granger.pdf)
- Ekonomik mantık: Leinweber, GDP ve faiz gibi "makul" değişkenlerle kurulan bir modelin de aynı derecede anlamsız olabileceğini vurguluyor — [Leinweber PDF](https://www.marottaonmoney.com/wp-content/uploads/2023/01/Stupid-Data-Miner-Tricks-Overfitting-The-SP-500.pdf)

### Inferences
- Rapor için önerilen "güven skalası":
  - Çok düşük: tek ülke, kısa dönem, mekanizması yok, seviye korelasyonu (tereyağı, Süper Bowl, eteklik boyu tipi).
  - Düşük-orta: takvim etkileri (yayın sonrası zayıflamış, çoklu test düzeltmesinde düşüyor).
  - Orta-yüksek: çok ülkede ve 1963 öncesinde de görülen faktör aileleri (momentum, değer). Bunlar bile yayın sonrası yaklaşık yarıya iniyor.
- BIST tarama otomasyonuyla ilgisi: çok sayıda gösterge ve parametreyi tarayan bir sistem, Chordia-Goyal-Saretto'nun "rastgele 2 milyon strateji" deneyinin küçük bir versiyonunu kendisi yapıyor. Sonuçlar mutlaka ayrı bir dönemde test edilmeli.

### Gaps
- İşlem maliyeti sonrası anomali getirilerine özel bir sayısal kaynak (ör. Novy-Marx & Velikov 2016) bu oturumda aranmadı.

## 11. Türkçe literatür / BIST'te anomalilerin zayıflaması

### Takeaway
BIST'te Ocak ve haftanın günü etkileri üzerine çok sayıda Dergipark çalışması var ve sonuçları birbiriyle çelişiyor. Birkaç çalışma, takvim anomalilerinin 1999–2003 döneminde belirgin olduğunu, sonrasında ise önemli ölçüde zayıfladığını buluyor. Yayın sonrası etkiyi doğrudan test eden bir BIST çalışması bulamadım.

### Cited Findings
- 1999–2019 dönemi altı alt döneme bölündüğünde takvim anomalileri ilk alt dönemde (1999–2003) belirgin, sonraki yıllarda ise önemli ölçüde azalmış — [Dergipark makalesi](https://dergipark.org.tr/en/download/article-file/1809922); [ilgili Dergipark kaydı](https://dergipark.org.tr/en/pub/igusbd/article/948710)
- Konak & Kendirli (2014), 2008 krizinden sonra haftanın günü etkisinin ciddi biçimde azaldığını bildiriyor. Güneysu & Yamak ile Abdioğlu & Değirmenci ise etkinin sürdüğünü öne sürüyor; sonuçlar çelişkili (bir karşılaştırmalı kaynakta aktarılıyor) — [Dergipark](https://dergipark.org.tr/en/download/article-file/787530)
- BIST 100, 2003–2016: OLS, GARCH ve EGARCH modellerinde haftanın günü etkisi bulunamadı, yani borsa zayıf formda etkin — [Marmara Açık Erişim: "BİST 100'de Haftanın Günü Anomalisi"](https://openaccess.marmara.edu.tr/entities/publication/94b19cc3-02bd-487a-97c8-3a22eddaa01e/full)
- 2007–2018 tezinde Cuma günlerinin negatif anlamlı getirisi yalnızca 2007–2010 alt döneminde görülüyor — [Marmara Açık Erişim tezi](https://openaccess.marmara.edu.tr/entities/publication/cd1fabae-e1b5-4392-8106-249d2f55102e)
- Özkan & Zeytinoğlu (2018), BIST100 1989–2016 aylık veri: "diğer Ocak ayı etkisi" yok, ama Şubat ve Ağustos etkileri olabilir. 2022 tarihli çalışmaları da Ocak yerine "diğer ay etkisi" kavramını öne çıkarıyor — [Dergipark (DPÜ SBD)](https://dergipark.org.tr/en/pub/dpusbe/article/425596); [Dergipark](https://dergipark.org.tr/tr/download/article-file/2056918)
- "Existence of the calendar effect or an illusion" başlıklı Bilgi Üniversitesi çalışması BIST'te haftanın günü anomalisinin bir yanılsama olup olmadığını sorguluyor — [Bilgi Open Access](https://openaccess.bilgi.edu.tr/items/eee98202-288c-4d8d-91b6-2da89c8bd7b5/full)
- Fintables'ta Türkçe popüler bir anlatım: "Piyasalarda Ocak etkisi neden önemli?" — [Fintables](https://fintables.com/arastirma/yazilar/davranissal-finans/piyasalarda-ocak-etkisi-neden-onemli)

### Inferences
- Farklı çalışmaların farklı dönem, endeks ve yöntemle "var / yok" demesi, Sullivan-Timmermann-White'ın uyarısının BIST'teki karşılığıdır. Yeterince alt dönem ve endeks denendiğinde bir yerde "anlamlı" sonuç çıkar.
- "Şubat/Ağustos etkisi" gibi yeni bulunan ay etkileri, yüksek çoklu test riski taşıdığı için düşük güvenle sunulmalı.

### Gaps
- BIST'te McLean-Pontiff tarzı bir "yayın sonrası" çalışması ya da HXZ tarzı toplu replikasyon (ör. 50+ anomali) bulunamadı.
- Hangi Dergipark PDF'inin hangi yazara ait olduğu bazı linklerde tam doğrulanmadı (dosya ID'leri arama özetlerinden).
