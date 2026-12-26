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
- **Hata her şirkette düzeltilir** (kullanıcının talimatı): Excel bütün evren için. "FD/FCF'si 10'a yakın değil" ya da "FCF'si zaten eksi"
  diye bulunan hata bırakılmaz; bırakılan bir şey varsa kullanıcıya söylenir.
- **Son 12 ay = 2026/9 + 2025 − 2025/9.** Şirket 2025/9 rakamını 2026/9 raporunda değiştirmişse 2025 yıllık raporu eski hâle göre
  kalır ve 2025 son çeyreği yanlış çıkar. Yeni çeyrekte Evo'nun rakamını kullanmadan önce bütün şirketlerde şunlara bak:
  2025/9 sütunu ilk yayımlanan raporla aynı mı; kasanın enflasyon kaybı satırı dönem başı kasa × enflasyona uyuyor mu (uymuyorsa fark işletme
  nakdine karışmıştır); faiz, temettü, vergi, fon satırları iki raporda aynı bölümde ve doğru işaretle mi; kira satırı artı mı; KAP tablosu
  rapor PDF'iyle aynı mı. 2026/9'da bunlar 228 şirkette düzeltme gerektirdi (nedenler `cagkan_excel.py`, `NEDEN`).
