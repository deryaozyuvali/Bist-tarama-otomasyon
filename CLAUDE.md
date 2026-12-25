# Bu depoda çalışırken

- **KAP raporu indirmeden önce arşive bak:** `temel/ham/kap/` içinde 2026/9 döneminin 577 rapor metni ve
  568 KAP tablosu, 476 şirketin 2025/12 raporu ve tablosu, 467 şirketin 2025/9 tablosu (özel dönemlilerde 2025/3 ya da 2025/6)
  ve 13 şirketin 2025/9 rapor metni var. `python3 temel/kap_rapor.py ac KLASOR` hepsini açar; `indir` yalnız klasörde olmayanları
  indirir, `sakla` yenileri arşive ekler.
- **Çağkan'ın FD/FAVÖK ve FD/FCF hesabı:** `temel/cagkan_excel.py` bütün evrenin Excel'ini üretir,
  `temel/cagkan_dort_kosul.py` dört koşulu geçenleri listeler (ROIC sınırı %7: kullanıcının kararı). Veri ve şirket raporuna göre yapılan düzeltmeler
  `temel/ham/cagkan/` içinde: `duzeltme.csv` (işletme nakdi, yatırım, kira, FAVÖK, net borç; her satırda kaynağı yazılı),
  `ortak_kredisi.csv` (net borca eklenen faizli ortak kredileri). Azınlık payı FD'ye eklenmiyor; eklemek kullanıcının kararı.
- **Son 12 ay = 2026/9 + 2025 − 2025/9.** Şirket 2025/9 rakamını 2026/9 raporunda değiştirmişse 2025 yıllık raporu eski hâle göre
  kalır ve 2025 son çeyreği yanlış çıkar. Yeni çeyrekte Evo'nun rakamını kullanmadan önce bu iki sütunu ilk yayımlanan raporla karşılaştır.
