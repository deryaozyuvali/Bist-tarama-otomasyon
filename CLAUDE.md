# Bu depoda çalışırken

- **KAP raporu indirmeden önce arşive bak:** `temel/ham/kap/` içinde 2026/9 döneminin 577 rapor metni ve
  568 KAP tablosu, 13 şirketin de 2025/9 ve 2025/12 raporları var. `python3 temel/kap_rapor.py ac KLASOR` hepsini açar; `indir` yalnız klasörde olmayanları
  indirir, `sakla` yenileri arşive ekler.
- **Çağkan'ın FD/FAVÖK ve FD/FCF hesabı:** `temel/cagkan_excel.py` bütün evrenin Excel'ini üretir,
  `temel/cagkan_dort_kosul.py` dört koşulu geçenleri listeler. Veri ve şirket raporuna göre yapılan düzeltmeler
  `temel/ham/cagkan/` içinde: `duzeltme.csv` (işletme nakdi, yatırım), `ortak_kredisi.csv` (net borca eklenen faizli
  ortak kredileri). Azınlık payı FD'ye eklenmiyor; eklemek kullanıcının kararı.
