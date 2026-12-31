# Bu depoda çalışırken

- **Hisse seçim metodolojisi (yazılardan, katman katman):** `metodoloji/METODOLOJI.md`. Kullanıcının gönderdiği her yazı yeni bir katman: yazarın
  dediği ile bizim eklediğimiz ayrı yazılır, BIST verisiyle sınanır, önceki katmanlarla çelişki kullanıcıyla tartışılır ve karar belgeye işlenir.
  Yazıların metni depoya konmaz. Hesaplar `temel/` içinde: 1 `temettu_degeri.py`, 2 `fiyat_varlik.py`,
  3 `isletme_sermayesi.py`, 5 `bilesik_getiri.py`, 6 `perakende.py`, 7 `sermaye_yapisi.py` ve `doviz_pozisyonu.py`, 8 `bayes.py`, 9 `guvenlik_marji.py`,
  10 `terminal_deger.py`, 11 `derin_deger.py`, 12 `firsat_maliyeti.py`, 13 `borc_yastigi.py`, 14 `hissedar_nakdi.py`, 6.4 ve 11.6 (yatırım/yıpranma, denetçi görüşü) `bakim_yatirimi.py`. **Bu çalışmaya yalnız gönderilen yazılar girer:** Çağkan, GEM ve adil değer çalışmalarının kuralı ve varsayımı kullanılmaz (kullanıcının talimatı); istisna, kullanıcının kararıyla, raporlara göre düzeltilmiş nakit, kira ve net borç rakamları (`ham/cagkan/`, `cagkan_tarama.tara()`) ve holding adlı 21 işletmenin nakdi (`holding_isletme.py`). Hepsi `katman_veri.py` üzerinden gelir; iştirak ve "diğer borç" değere eklenmez. Evo'da gelir tablosu, nakit akışı ve bilanço 2016'ya gider, yalnız hazır FAVÖK ve Net Borç satırları 2021/12'de başlar. Excel'in "Kurallar" sayfasında her kuralın kaynağı (yazı, kullanıcının kararı, bizim) yazılır. Metodolojinin kendi Excel'i `katman_excel.py`
  (`Katmanli_Hisse_Secimi.xlsx`); fiyat ve pay sayısı `ham/katman/pay.csv`'den, yenilenince bütün katmanlar aynı güne gelir. Satış kararını kullanıcı grafikten elle verir: Excel yalnız işi bozulanı haber verir ("Satış için grafiğe bak"), otomatik teknik sinyal ya da sınama kurulmaz (kullanıcının talimatı). Sık bedelli = 5 yılda en az iki yılda; tek bedelli sık değildir (kullanıcı). Geçmiş sınamalarında yalnız bugün borsada olan şirketler var. Belgenin sonundaki "Açık" satırlar kullanıcının kararını bekliyor.
- **KAP raporu indirmeden önce arşive bak:** `temel/ham/kap/` içinde 2026/9 döneminin 577 rapor metni ve
  568 KAP tablosu, 496 şirketin 2025/12 rapor metni (478'inin tablosu), 467 şirketin 2025/9 tablosu (özel dönemlilerde 2025/3 ya da
  2025/6) ve 15 şirketin 2025/9 rapor metni var; ayrıca holding adlı 21 işletmenin 2025/9 ve 2025/12 raporu ve tablosu (`*_holding_2025`). `python3 temel/kap_rapor.py ac KLASOR` hepsini açar; `indir` yalnız klasörde olmayanları
  indirir, `sakla` yenileri arşive ekler. GYO'lar KAP'a solo ve konsolide iki rapor koyar: hep konsolide olan alınır. Yeni halka arz olanın
  2025 yıllık raporu izahnamenin ekindedir (`izahname_2025.csv`; taranmış olanların okunan rakamları da orada).
- **Çağkan'ın FD/FAVÖK ve FD/FCF hesabı:** `temel/cagkan_excel.py` bütün evrenin Excel'ini üretir,
  `temel/cagkan_dort_kosul.py` dört koşulu geçenleri listeler (ROIC sınırı %7: kullanıcının kararı). Veri ve şirket raporuna göre yapılan düzeltmeler
  `temel/ham/cagkan/` içinde: `duzeltme.csv` (işletme nakdi, yatırım, kira, FAVÖK, net borç; her satırda kaynağı yazılı),
  `ortak_kredisi.csv` (net borca eklenen faizli ortak kredileri), `isletme_ici.csv` (işletme nakdinin içinde bırakılan fon alım satımı ve temettü;
  Not sütununda ve adil değerin fon düzeltmesinde kullanılır). Azınlık payı FD'ye, duran varlık avansı yatırıma eklenmiyor; eklemek kullanıcının kararı.
- **Excel'ler ayrı ayrı durur** (kullanıcının talimatı): yeni bir çalışma var olan Excel'e sayfa olarak eklenmez, kendi dosyasında verilir.
- **Adil değer (dört rasyo, Nakit akışı, DCF):** `temel/cagkan_deger.py` tek Excel üretir (`Cagkan_Adil_Deger.xlsx`); iki dönem kullanıcının isteğiyle aynı sayfada iki ana
  sütun: "Tüm yıllar" (bütün geçmişin ortanca çarpanları) ve "2020 öncesi" (2020 Mart'tan önceki ortalamalar), ikisinin altında da rasyolar, Nakit akışı ve DCF.
  Kullanıcıya verilen Excel'de şirket adından sonra ATL'ye uzaklık var: `--atl` (kod,uzaklik,tarih CSV'si, kullanıcının özel ATL listesinden) ve depo dışında bir `--cikti` ile.
  Depo herkese açık olduğu için ATL listesi, puanlar ve o sütunlu Excel depoya konmaz. Girdileri `temel/ham/cagkan/rasyo_girdi.csv` ve `deger_girdi.csv` (sütunların kaynağı
  modülün başında, sorguları `temel/sorgular.sql`'de; yeni çeyrekte yenilenir). Şirketin türüne uygun rasyo yeşil hücre: gayrimenkulde PD/DD, yazılımda FD/Satış, ötekilerde
  FD/FAVÖK; F/K yalnız bilgi. İşi değişen şirkette eski işinin çarpanları sayılmaz (`IS_DEGISTI`): yeni çeyrekte raporların 1. notuna ve satıştaki sıçramalara bak. Çağkan formül
  vermiyor: varsayımlar (FCF x 10, %10 reel getiri, sıfır büyüme, çarpan sınırları) bizim ve bütün şirketlerde aynı; enflasyon beklentileri (2026 %30, 2027 %25, 2028 %20)
  kullanıcının. İştirak, azınlık payı ve kart komisyonu yalnız burada hesaba girer.
- **Satışta ya da fon satırında nakit olmayan değer artışı olabilir:** ATATP ve ESCOM satışına yatırımlarının değer artışını yazıyor. Nakit akışındaki "finansal
  yatırımlardaki artış" satırı da fonun kâğıt üstündeki kazancını içerir: gerçek alım satım = satır + kâra yazılıp nakit akışında geri çıkarılmamış fon kazancı
  (`isletme_ici.csv`, kaynak sütunu). KRVGD ve SSAAT'ın raporunda bu dağılım yok, satır olduğu gibi duruyor.
- **Hata her şirkette düzeltilir** (kullanıcının talimatı): Excel bütün evren için. "FD/FCF'si 10'a yakın değil" ya da "FCF'si zaten eksi"
  diye bulunan hata bırakılmaz; bırakılan bir şey varsa kullanıcıya söylenir.
- **Son 12 ay = 2026/9 + 2025 − 2025/9.** Şirket 2025/9 rakamını 2026/9 raporunda değiştirmişse 2025 yıllık raporu eski hâle göre
  kalır ve 2025 son çeyreği yanlış çıkar. Yeni çeyrekte Evo'nun rakamını kullanmadan önce bütün şirketlerde şunlara bak:
  2025/9 sütunu ilk yayımlanan raporla aynı mı; kasanın enflasyon kaybı satırı dönem başı kasa × enflasyona uyuyor mu (uymuyorsa fark işletme
  nakdine karışmıştır); faiz, temettü, vergi, fon satırları iki raporda aynı bölümde ve doğru işaretle mi; kira satırı artı mı; KAP tablosu
  rapor PDF'iyle aynı mı. 2026/9'da bunlar 255 şirkette düzeltme gerektirdi (nedenler `cagkan_excel.py`, `NEDEN`).
- **2025 yıllık raporunu 9 aylıkla da karşılaştır** (255'in 46'sındaki hata böyle bulundu): kira, yatırım, ödenen faiz, borç ödemesi,
  şirket alımı yıl sonunda 9 aydakinden küçük olamaz, küçükse fark işletme nakdindedir (SELVA, MERCN, KNFRT); kira yılda 9 aydakiyle aynıysa
  son çeyrek başka satırdadır (DESA); faiz ve kur farkı iki raporda da geri eklenmiş mi (ARZUM, DARDL); bilançoda kredi var, finansmanda girişi
  yok mu (SKYLP); ilişkili taraf ödemesi iki raporda aynı bölümde mi (EKGYO); "Diğer", "birleşme etkisi", yedek, azınlık payı satırları
  nakit mi (FORTE, SANEL); sermaye artırımı bedelsiz mi (MERKO); satır bilançodaki değişimle ters işaretli mi (SURGY). Kredi akışını
  bilançodaki borçla sınamak yalnız ipucu verir: kur farkını özkaynağa yazan (KCAER) ve dövizle rapor eden şirketlerde yanıltır.
- **FAVÖK'te amortisman var mı, bak:** Evo'nun FAVÖK'ü esas faaliyet kârı + nakit akışındaki amortisman satırı. Bu satır KAP tablosunda yoksa
  FAVÖK amortismansız çıkar; amortisman üç dönem için de dipnotlardan eklenir (2026/9'da ERBOS, KRTEK, PKENT, USAK, YAYLA). 2025 yıllık
  amortismanının 9 aylıktan küçük olması tek başına hata değildir: kârdan düşülen amortisman da aynıysa FAVÖK doğrudur (`AMORTISMAN` listesi).
