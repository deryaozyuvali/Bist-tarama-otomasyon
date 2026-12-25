# Bu depoda çalışırken

- **KAP raporu indirmeden önce arşive bak:** `temel/ham/kap/` içinde 2026/9 döneminin 577 rapor metni ve
  568 KAP tablosu var. `python3 temel/kap_rapor.py ac KLASOR` hepsini açar; `indir` yalnız klasörde olmayanları
  indirir, `sakla` yenileri arşive ekler.
- **Çağkan'ın FD/FAVÖK ve FD/FCF hesabı:** `temel/cagkan_excel.py` bütün evrenin Excel'ini üretir,
  `temel/cagkan_dort_kosul.py` dört koşulu geçenleri listeler. Veri ve şirket raporuna göre yapılan düzeltmeler
  `temel/ham/cagkan/` içinde.
