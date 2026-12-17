# Alternatif Veri: Piyasayı "Tuhaf" Kaynaklardan Okumaya Çalışan Çalışmalar

Not: Dil sade tutuldu. "Hakemli" = bilimsel dergide başka akademisyenlerce denetlenip yayımlanmış. "Satıcı iddiası" = veriyi satan şirketin pazarlama söylemi. "Geriye dönük test (backtest)" = geçmiş veriye uygulanmış hayali strateji; gerçek işlem masrafı çoğu zaman yok.

## 1. Google aramaları ve Wikipedia: İnsanların ne aradığı borsayı söyler mi?

### Takeaway
İnternet arama verisi gerçek bir "ilgi/korku" ölçüsü; en sağlam bulgular kısa vadeli fiyat baskısı ve sonra geri dönüş (yani kalıcı kazanç değil). Meşhur "debt (borç) kelimesi %326 kazandırdı" sonucu ise sonradan yapılan tekrar çalışmalarda büyük ölçüde kelime seçimi yanlılığına bağlandı.

### Cited Findings
- Preis, Moat & Stanley (2013, Scientific Reports): Google'da "debt" (borç) aramaları haftalık arttığında Dow Jones'u satan bir strateji 2004–2011 arasında geriye dönük testte %326 kazandırmış; aynı dönemde endeksi elde tutmak yaklaşık %16 getirmiş. İşlem masrafı ve temettü dahil değil. — [Alpha Architect özet](https://alphaarchitect.com/2013/05/googling-for-profits/); [Phys.org](https://phys.org/news/2013-04-google-trends-stock-movements.html)
- Aynı çalışmada "stocks, portfolio, inflation" gibi başka finans kelimeleri de benzer ama daha düşük getiri vermiş. — [Alpha Architect](https://alphaarchitect.com/2013/05/googling-for-profits/)
- Eleştiri — Challet & Bel Hadj Ayed (2014 arXiv; 2015 Journal of Investment Strategies): Google Trends tabanlı tahmin, sadece geçmiş fiyatlardan yapılan tahminden daha iyi değil; her ikisi de haftada ~0,17% civarı performans veriyor. Kelime seçimi büyük bir yanlılık kaynağı: "2004'te finansla neyin ilgili olduğunu 2014'te soramazsınız." — [arXiv 1403.1715](https://arxiv.org/abs/1403.1715v1); [Risk.net](https://www.risk.net/journal-of-investment-strategies/2400584/does-google-trends-data-contain-more-predictability-than-price-returns)
- Aynı yazarların 2013 ön çalışması: rastgele seçilmiş finans kelimeleri, hastalık, klasik araba veya atari oyunu kelimelerinden daha fazla tahmin gücü taşımıyor. — [arXiv 1307.4643](https://ar5iv.labs.arxiv.org/html/1307.4643)
- Da, Engelberg & Gao (2011, Journal of Finance, "In Search of Attention"): hisse kodunun Google'da anormal aranması (ASVI) bireysel yatırımcı ilgisini ölçüyor; ilgi çeken hisselerde önce geçici fiyat artışı, sonra geri dönüş var; halka arzlarda arama patlaması olanların ilk gün getirisi yüksek, uzun vadede performansı kötü. — [Alpha Architect / Hull Tactical özeti](https://hulltactical.com/?p=1899); [Da vd. ilgili çalışma PDF](https://www3.nd.edu/~zda/tale2attention.pdf)
- Da, Engelberg & Gao (2015, Review of Financial Studies, "The Sum of All FEARS"): "resesyon, işsizlik, iflas" gibi korku aramalarından FEARS endeksi kurulmuş (2004–2011). Korku arttığı gün getiri düşük, sonraki ~2 günde geri dönüş (yükseliş) var; ayrıca oynaklık geçici artıyor ve hisse fonlarından tahvil fonlarına para kaçıyor. Etki, küçük yatırımcının sevdiği ve arbitrajı zor hisselerde daha güçlü. — [RFS PDF](https://www3.nd.edu/%7Epgao/papers/Rev.%20Financ.%20Stud.-2015-Da-1-32.pdf); [Çalışma makalesi](https://www3.nd.edu/%7Epgao/papers/FEARS_20131007.pdf)
- Moat, Curme, Avakian, Kenett, Stanley & Preis (2013, Scientific Reports): 2007–2012 arasında finans konulu Wikipedia sayfalarının görüntülenmesinin artması Dow Jones düşüşlerinden önce gelmiş; sayfa düzenlemelerinde böyle bir ilişki yok. — [Nature/Sci Rep](https://www.nature.com/articles/srep01801); [Warwick haberi](https://www.wbs.ac.uk/news/wikipedia-gives-early-warning-signs-for-investors/)

### Inferences
- Arama verisinin en güvenilir kullanımı "kısa süreli abartı ve sonra düzelme"yi yakalamak; uzun vadeli para makinesi değil.
- Preis tarzı sonuçlar, çok sayıda kelime denenip en iyisinin rapor edilmesi (veri madenciliği) riskine açık. Gerçek zamanlı uygulamada performans büyük olasılıkla çok daha düşük olur.

### Gaps
- Preis "debt" stratejisinin 2013 sonrası gerçek dönemde (yayın sonrası) nasıl performans verdiğine dair hakemli bir çalışma bulamadım.
- ASVI etkisinin tam süresi ("iki hafta" gibi) birincil metinden doğrulanamadı.

## 2. Sosyal medya: Twitter ruh hali, StockTwits, Reddit/WallStreetBets

### Takeaway
"Twitter ruh hali borsayı %87,6 doğrulukla tahmin ediyor" iddiası en ünlü başarısızlık örneği: tekrar edilemedi ve dayanan fon bir ayda kapandı. Reddit'te ise GameStop öncesi kaliteli analiz paylaşımlarının gerçekten bilgi taşıdığı, sonra bu bilginin kaybolduğu hakemli bir çalışmayla gösterildi.

### Cited Findings
- Bollen, Mao & Zeng (2011, Journal of Computational Science) "sakinlik" ölçüsünün Dow Jones'u tahmin ettiğini iddia etti (yaygın aktarılan rakam: yön tahmininde %87,6 doğruluk — bu rakamı bu taramada birincil kaynaktan teyit etmedim). — [Lachanski & Pav özeti](https://econjwatch.org/articles/shy-of-the-character-limit-twitter-mood-predicts-the-stock-market-revisited)
- Lachanski & Pav (2017, Econ Journal Watch): orijinal sonuçları tekrar üretemediler; anlamlı etki sadece orijinal örneklem döneminde çıktı (veri madenciliği işareti); örneklem dışında Twitter ruh halinin tahmine katkısı yok. — [Econ Journal Watch](https://econjwatch.org/articles/shy-of-the-character-limit-twitter-mood-predicts-the-stock-market-revisited); [PDF](https://econjwatch.org/file_download/1037/LachanskiPavSept2017.pdf)
- Derwent Capital Markets: Bollen'in makalesinden esinlenen "Twitter fonu" 2011'de açıldı, ilk ayda %1,86 kazandı ama yaklaşık bir ay sonra kapatıldı; kurucu sebep olarak ABD not indirimi sonrası risk iştahsızlığı ve fonun satılmasının zorluğunu gösterdi. Fon büyüklüğü kaynaklara göre 25 milyon £ ile 40 milyon $ arasında değişiyor. — [The Next Web](https://thenextweb.com/news/that-twitter-based-hedge-fund-it-was-quietly-liquidated-a-month-after-launch); [Institutional Investor](https://www.institutionalinvestor.com/article/2bsvi83cv772a1jh0t1c0/portfolio/derwent-capital-markets-closes-twitter-fund); [Wikipedia](https://en.wikipedia.org/wiki/Derwent_Capital_Markets)
- Bradley, Hanousek, Jame & Xiao (2024, Review of Financial Studies, "Place Your Bets?"): WallStreetBets'teki 5.015 "due diligence" (detaylı analiz) yazısı incelendi (2018–2021). GameStop olayından önce bu tavsiyeler gelecek getiriyi anlamlı tahmin ediyordu (bir "al" tavsiyesi bir ay sonraki getiride tüm örneklemde +%5,17, GME hariç +%2,33 ile ilişkili); GameStop sonrası bu tahmin gücü tamamen kayboldu, yazılar "fiyat baskısı/ilgi çekme" odaklı hale geldi. — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:37:y:2024:i:5:p:1409-1459.); [Alpha Architect](https://alphaarchitect.com/2024/08/wallstreetbets/)
- Başka bir çalışma: forumun genel duyarlılığı meme hisseleri (GME, AMC) hariç gelecek fiyatlar hakkında "neredeyse hiç sinyal" vermiyor; basit "WSB'yi takip et" stratejisi alfa üretmiyor. — [Oxford ORA](https://ora.ox.ac.uk/objects/uuid:6f3c53d3-f0d6-4232-b3cf-bf1696b200f9/files/dsf268587w); [arXiv 2308.09485](https://ar5iv.labs.arxiv.org/html/2308.09485)

### Inferences
- Sosyal medya sinyali popülerleştikçe ve kalabalıklaştıkça kalitesi düşüyor; WSB örneği "yayılınca bozulma"nın canlı kanıtı.

### Gaps
- StockTwits üzerine özel bir hakemli çalışma bu taramada açılıp doğrulanmadı.

## 3. Uydu görüntüleri: otoparklar, petrol tankı gölgeleri, Çin fabrikaları, gece ışıkları

### Takeaway
Uydu verisi gerçekten işe yarıyor ama kazanç dar bir pencerede (bilanço açıklaması çevresi, resmi veri açıklaması öncesi) ve parayı çoğunlukla pahalı veriyi alabilen kurumlar kazanıyor.

### Cited Findings
- Katona, Painter, Patatoukas & Zeng (JFQA, 2024; çalışma makalesi ~2018): ABD perakendecileri 2011–2017; RS Metrics ve Orbital Insight uydu görüntüleriyle otopark doluluk oranı ölçülmüş. Doluluk büyümesi çeyreklik performansı önceden haber veriyor; özellikle düşüş sinyali (kötü haber) daha güçlü. Bilanço açıklaması etrafındaki 3 günde %4–5 civarı bilgi avantajı raporlanmış. Yazarlar bunun büyük kurumlarla bireysel yatırımcı arasındaki bilgi uçurumunu büyüttüğünü vurguluyor. — [JFQA (Cambridge)](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/on-the-capital-market-consequences-of-big-data-evidence-from-outer-space/2F5F99D68D1F8940F61578F198D6C005); [Berkeley Haas](https://newsroom.haas.berkeley.edu/how-hedge-funds-use-satellite-images-to-beat-wall-street-and-main-street/)
- Mukherjee, Panayotov & Shon ("Eye in the Sky", HKUST çalışma makalesi 2019): yüzer tavanlı petrol tanklarının içindeki gölgelerden stok tahmini yapılıyor. Uydu verisi ABD resmi petrol stok açıklaması öncesi belirsizliği azaltıyor; bulutlu havalarda tahmin bozuluyor ve açıklama anındaki fiyat sıçraması daha büyük oluyor (özet "%25 daha büyük" diyor, bağlam tam doğrulanamadı). — [HKUST PDF](https://iems.ust.hk/assets/publications/working-papers-2019/iemswp2019-68.pdf); [Politika notu](https://iems.ust.hk/assets/publications/thought-leadership-briefs/tlb43/hkustiems-tlb43-eye-in-the-sky-private-satellite-government-data.pdf)
- SpaceKnow China Satellite Manufacturing Index (satıcı ürünü): Çin'de 6.000'den fazla sanayi tesisinin uydu fotoğraflarındaki değişimden PMI benzeri endeks. Resmi PMI ile aynı yönde ama daha karamsar çıkmış. Hakemli doğrulaması yok. — [National Post / PressReader](https://pressreader.com/canada/national-post-latest-edition/20160314/282205124994999); [Inquirer](https://www.inquirer.com/philly/business/satellite-data-china-russia-authoritarian-countries-gdp-reports-20180515.html)
- Gece ışıkları: St. Louis Fed hesabına göre bir dönemde Çin'in resmi reel GSYH büyümesi ~%122 iken gece ışığı verisi ~%57 büyüme ima ediyor. IMF, gece ışıklarını resmi verinin zayıf olduğu yerlerde tamamlayıcı ölçü olarak değerlendiriyor. — [St. Louis Fed](https://www.stlouisfed.org/on-the-economy/2017/september/estimating-chinese-gdp-using-night-lights-data); [IMF F&D](https://www.imf.org/-/media/files/publications/fandd/article/2019/september/satellite-images-at-night-and-economic-growth-yao.pdf.md)

### Inferences
- Uydu sinyali "kimse bilmiyor" avantajına dayalı; veri yaygınlaştıkça (ve fiyatı düştükçe) avantajın azalması beklenir.

### Gaps
- Tarım/ürün uydu görüntülemesinin emtia fiyatlarını tahmin ettiğine dair hakemli bir çalışma bu taramada bulunamadı.
- Henderson, Storeygard & Weil (2012, AER) gece ışıkları–GSYH makalesi aramada çıkmadı; bilinen bir klasik ama burada kaynakla doğrulanmadı.

## 4. Şirket jetleri, kredi kartı/konum verisi, sesin titremesi

### Takeaway
Jet takibi birkaç çarpıcı vakaya dayanıyor, sistematik getirisi kanıtlanmış değil. Kredi kartı ve telefon konum verisi ise hakemli çalışmalarda bilanço sürprizlerini öngörmede gerçekten başarılı.

### Cited Findings
- Oxford & armasuisse araştırmacıları (2018, IEEE Avrupa Güvenlik ve Gizlilik Sempozyumu, "The Real First Class?"): 36 halka açık şirketin uçak hareketlerinden 7 birleşme/satın almada alıcının hedef şirketi duyurudan ortalama ~61 gün önce ziyaret ettiği tespit edildi. Makalenin asıl amacı gizlilik açığını göstermek. — [Oxford ORA](https://ora.ox.ac.uk/objects/uuid%3A3df6e2a7-f82a-4119-9326-6c658c559b8e)
- Endüstri: Quandl jet verisi satmaya başladı; ancak bir analist "uçuş takibi tarihsel olarak pek faydalı olmadı" diyor; Occidental–Anadarko başarı vakası olarak anılıyor. — [WatersTechnology](https://www.waterstechnology.com/market-data-data-analytics/data-display-analytics/3608906/quandl-launches-corporate-jet-dataset-for-predicting-ma-activity); [The National](https://www.thenationalnews.com/business/jet-tracking-can-prove-a-gift-for-hedge-funds-sometimes-1.858870)
- Froot, Kang, Ozik & Sadka (2017, Journal of Financial Economics): ~50 milyon mobil cihazın konum verisinden mağaza trafiği ölçülmüş; çeyrek içi ölçüm satış büyümesini ve kazanç sürprizlerini açıklıyor, açıklamada ~%3,4 aşırı getiri ile ilişkili. — [EconPapers](https://econpapers.repec.org/RePEc:nbr:nberwo:22366); [NBER](https://www.nber.org/papers/w22366)
- Blankespoor, Hendricks, Piotroski & Synn (Review of Accounting Studies, 2022): kredi/banka kartı işlemlerinden haftalık gelir ölçüsü, beklenmeyen gelir ve anormal getiriyle pozitif ilişkili. — [Springer](https://link.springer.com/10.1007/s11142-022-09703-2)
- Mayew & Venkatachalam (2012, Journal of Finance, "The Power of Voice"): 691 firmanın 1.647 bilanço konferansında CEO/CFO sesi duygu analizi yazılımıyla (LVA) incelendi; olumsuz duygu durumu daha düşük gelecek getiri ve kötü performansı öngördü, olumlu duyguda ilişki yok; analistler bu sinyali fiyatlamıyor. Eleştiri: fonetik uzmanı Francisco Lacerda, LVA yazılımının bilimsel geçerliliği olmadığını, dolayısıyla sonuçların geçersiz olduğunu savundu. — [Duke Fuqua](https://www.fuqua.duke.edu/duke-fuqua-insights/vocal-cues-influence-company-performance); [Lacerda eleştirisi](https://www.ling.su.se/perilus/perilus-2012)

### Gaps
- Uygulama indirme, iş ilanı, gemi (AIS) takibi, elektrik tüketimi ve e-posta fişi verileri için hakemli getiri çalışmalarını bu taramada açıp doğrulayamadım (araç bütçesi sınırı). Bunlar çoğunlukla satıcı (Thinknum, Second Measure, Eagle Alpha vb.) pazarlamasıyla anılıyor.

## 5. Metin analizi: gazete karamsarlığı, rapor değişiklikleri

### Takeaway
Metin sinyalleri finans literatürünün en sağlam "tuhaf" bulguları arasında. En çarpıcısı: şirketler yıllık raporlarındaki metni değiştirdiğinde hisse sonraki aylarda düşük performans gösteriyor ve piyasa bunu geç fark ediyor.

### Cited Findings
- Tetlock (2007, Journal of Finance): WSJ'nin "Abreast of the Market" köşesindeki karamsarlık (1984–1999) ertesi gün piyasa fiyatlarına aşağı baskı yapıyor, sonra fiyat geri dönüyor; düşük getiri de sonraki karamsarlığı artırıyor. Yorum: medya içeriği "duygu/gürültü" taşıyor, kalıcı bilgi değil. — [Columbia PDF](https://www.columbia.edu/~pt2238/papers/Tetlock_Media_Sentiment_JF.pdf); [SSRN](https://papers.ssrn.com/abstract=685145)
- Cohen, Malloy & Nguyen (2020, Journal of Finance, "Lazy Prices"): 10-K raporunun metnini değiştiren şirketleri açığa satıp değiştirmeyenleri almak, risk faktörü bölümünde aylık 188 baz puana kadar (yılda %22+) alfa vermiş; genel strateji ise değer ağırlıklı aylık 34–58 baz puan (yılda %4–7). Getiri 18 aya kadar birikiyor, geri dönmüyor; açıklama anında tepki yok — piyasa haberi sonra öğreniyor. — [NBER](https://www.nber.org/papers/w25084); [NBER Digest](https://www.nber.org/digest/nov18/w25084.shtml)

### Gaps
- Loughran–McDonald kelime listeleri (2011 JF) ve kazanç konferansı ton çalışmaları için bu taramada kaynak açılmadı.

## 6. Yayından sonra etki azalıyor mu? ve "folklor" göstergeler

### Takeaway
Evet: yayımlanan anomaliler ortalama olarak yayından sonra zayıflıyor ama tamamen ölmüyor. "Pentagon pizza endeksi" gibi göstergeler ise belgelenmiş veri değil, anekdot.

### Cited Findings
- McLean & Pontiff (2016, Journal of Finance): hakemli dergilerde yayımlanmış 97 getiri tahmincisi incelendi; yayından sonra getiri ortalama en az ~%32 azalıyor (alt sınır), tamamen yok olmuyor; yayın sonrası bu hisselerde işlem hacmi ve açığa satış artıyor — yatırımcılar makalelerden öğreniyor. — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32); [CFA özeti](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary)
- Pentagon Pizza Endeksi: kökeni bir Domino's bayisinin (Frank Meeks) 1990 Irak'ın Kuveyt'i işgali öncesi gece siparişlerinin arttığı iddiası; 2024'ten beri X'te "Pentagon Pizza Report" hesabı Google Maps yoğunluk verisi paylaşıyor. Pentagon sözcüsü binada çok sayıda yemek seçeneği olduğunu, dış siparişlerin resmi yansıtmadığını söylüyor; sistematik kanıt yok. — [RFE/RL](https://www.rferl.org/amp/pentagon-pizza-index-washington-crises/33469395.html); [Spokesman-Review](https://www.spokesman.com/stories/2026/apr/07/what-is-the-pentagon-pizza-theory-and-is-it-accura/)

### Gaps
- Fed "dot plot", Baltık Kuru Yük Endeksi, bakır/altın oranı ve Goldman Sachs sinyalleri için bu taramada hakemli kaynak açılmadı (araç bütçesi). Diğer araştırmacılarca kapsanıyor olabilir.

## 7. Türkiye / BİST çalışmaları

### Takeaway
Türkiye'de Google Trends ve Twitter/X duygu analizinin BİST ile ilişkisini inceleyen çok sayıda tez ve Dergipark makalesi var; genel tablo "zayıf ama anlamlı, kısa vadeli" ilişki. Çoğu korelasyon/Granger nedensellik testi; gerçek işlem stratejisi testi nadir.

### Cited Findings
- Erten (yüksek lisans tezi): 2012–2017 Google Trends arama hacmi ile BIST 100 getirisi ve işlem hacmi; işlem hacmi ile arama hacmi arasında iki yönlü Granger nedensellik. — [Tezara](https://tezara.org/theses/531734)
- Yıldırım (tez): BIST 30 firmaları, 2016–2021 aylık veri, getiri ve Google aramaları Panel VAR ile incelendi. — [Tezara](https://tezara.org/theses/789194)
- "Google search and stock returns: A study on BIST 100 stocks" (YÖK Açık Bilim) ve "Google Trends search volume index in estimation of BIST" (Bilgi Üniversitesi) — sonuçlar bu taramada tam metinden doğrulanmadı. — [YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/635087); [Bilgi Üni.](https://openaccess.bilgi.edu.tr/items/9f8a538d-3311-43cc-8789-04f27204be11/full)
- Hattapoğlu: Google Trends ile yatırımcı ilgisi ve BIST 100 işlem hacmi, Haziran 2013–Mart 2026. — [Dergipark JEFR](https://dergipark.org.tr/tr/pub/jefr/article/1533709)
- Ateş & Güran (2021, Gazi Üni. Mühendislik Fak. Dergisi): Doc2Vec ile tweet duygusu; BIST 30 günlük getirileri ile Granger nedensellik bulundu. — [Dergipark](https://dergipark.org.tr/tr/download/article-file/887444)
- İmamoğlu (2025, Erciyes Üni. İİBF Dergisi): X (Twitter) duygu skoru günlük getirilerle pozitif ve anlamlı ama zayıf ilişkili. — [Dergipark](https://dergipark.org.tr/tr/download/article-file/5611084)
- DEÜ Sosyal Bilimler Enstitüsü Dergisi (2024): Türkçe BERT ile tweet duygusu ve BIST şirket kapanış fiyatları, Granger testi. — [DOAJ](https://doaj.org/article/59796dc881f54b7f9008ddf5547ccb9c); [Dergipark](https://dergipark.org.tr/en/pub/deusosbil/article/1395764)
- Havayolu şirketlerinin sosyal medya verisinden hisse değeri tahmini (tez). — [YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/106694)

### Inferences
- BİST çalışmaları büyük oranda "ilişki var mı" sorusunu soruyor; işlem maliyeti dahil, yayın sonrası test edilen gerçek bir BİST stratejisi bulamadım. Bu yüzden bu bulgular doğrudan para kazandıran sinyal olarak okunmamalı.

### Gaps
- Ekşi Sözlük verisiyle BİST ilişkisini inceleyen bir çalışma bu taramada bulunamadı.
- Türkçe haber duyarlılığı (KAP/haber metni) ile BİST getirisi üzerine özel çalışma bu taramada açılmadı.
