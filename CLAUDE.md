# Bu depoda çalışırken

- **KAP raporu indirmeden önce arşive bak:** `temel/ham/kap/` içinde 2026/9 döneminin 577 rapor metni ve
  568 KAP tablosu, 496 şirketin 2025/12 rapor metni (478'inin tablosu), 467 şirketin 2025/9 tablosu (özel dönemlilerde 2025/3 ya da
  2025/6) ve 15 şirketin 2025/9 rapor metni var. `python3 temel/kap_rapor.py ac KLASOR` hepsini açar; `indir` yalnız klasörde olmayanları
  indirir, `sakla` yenileri arşive ekler. GYO'lar KAP'a solo ve konsolide iki rapor koyar: hep konsolide olan alınır. Yeni halka arz olanın
  2025 yıllık raporu izahnamenin ekindedir (`izahname_2025.csv`; taranmış olanların okunan rakamları da orada).
- **Çağkan'ın FD/FAVÖK ve FD/FCF hesabı:** `temel/cagkan_excel.py` bütün evrenin Excel'ini üretir,
  `temel/cagkan_dort_kosul.py` dört koşulu geçenleri listeler (ROIC sınırı %7: kullanıcının kararı). Veri ve şirket raporuna göre yapılan düzeltmeler
  `temel/ham/cagkan/` içinde: `duzeltme.csv` (işletme nakdi, yatırım, kira, FAVÖK, net borç; her satırda kaynağı yazılı),
  `ortak_kredisi.csv` (net borca eklenen faizli ortak kredileri), `isletme_ici.csv` (işletme nakdinin içinde bırakılan fon alım satımı ve temettü;
  yalnız Not sütununda kullanılır). Azınlık payı FD'ye, duran varlık avansı yatırıma eklenmiyor; eklemek kullanıcının kararı.
- **ROIC modeli Çağkan metodu değildir:** `temel/roic_model.py` ayrı bir videonun modeli; FD/FCF ve daralma koşulu katılmaz, hendek (kullanıcının kararı)
  şimdilik bakılmaz. Evo'nun 2022-2025 esas faaliyet kârı ve özkaynağı KAP tablolarıyla tutuyor (2023 yıllık tablolar: `ham/kap/tablo_2023_12`, 137 şirket).
  Faaliyet kârı tek başına yanıltabilir: konkordato, "diğer gider"e yazılan zarar ve vade farkı ROIC'te görünmez (`YANILTAN`, `digerli`).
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
