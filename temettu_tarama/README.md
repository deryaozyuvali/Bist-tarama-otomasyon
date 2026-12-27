# FD / Temettü ("kira çarpanı") taraması

Yayıncının yöntemi şu: hisseyi kiralık bir ev gibi düşün. Şirketin borcunu üstlenip kasasındaki
nakdi alarak ödediğin gerçek bedel (düzeltilmiş Firma Değeri), şirketin cebine koyacağı
**temettülerle** kaç yılda geri döner?
Hedef 10 yıl veya altı. 3–5 yıl çok iyi. 15 yıla kadar sadece istisna olarak kabul edilir.

## Çalıştırma
```
python3 fd_temettu_tarama.py evo_ham_<tarih>.csv FCF_MASTER.xlsx FD_Temettu_Tarama_<tarih>.xlsx
# Yalnız yayıncının kuralları (FCF master kullanılmaz):
python3 fd_temettu_tarama.py evo_ham_<tarih>.csv - FD_Temettu_Tarama_Yayinci_<tarih>.xlsx
```
`evo_ham_*.csv` dosyası EVO (Fintables) SQL çıktısıdır; sorgu `evo_sorgu.sql` içinde: PD, nakit, finansal borç, kullanım hakkı,
geri alınmış paylar, ana ortaklık net kârı (TTM ve yıllık) ve temettü geçmişi. Sorgu kodun içinde
değil, EVO tarafında çalıştırılıyor. Yöntem ayrıntıları Excel'in `YONTEM` sayfasında.

## Sınıflar
- **A**: 5/5 yıl kâr, 5/5 yıl temettü, holding değil. FD/Temettü hem son 12 ayda hem tahminde 10 veya altı. FCF (GEM v6.2 master) temettünün en az 1 katı.
- **B**: A ile aynı, ancak FCF teyidi zayıf.
- **C**: 10–15 yıl arası, yani istisna bandı.
- **P**: Hiç temettü vermemiş ya da yeni başlamış (son 5 yılın en fazla 2'si). Nakit %10 sayılır, temettü tahmini yapılmaz. Kârın ve FCF'in küçüğü tamamen dağıtılsa FD 10 yılda dönüyorsa, ve 5 yılın en az 4'ünde kâr varsa, bu sınıfa girer. P bir alım listesi değil; dağıtım kanıtı aranacak listedir.
- **D**: Tahmine göre ucuz, ama geçmişi kesintili, holding ya da veri sorunu var. Elle incelenmeli.
- **E**: 15 yıldan fazla.

## Geri alınan paylar (`geri_alim_adet.csv`)
Bu kural video altındaki yorumlarda netleşti ve yayıncı onayladı:
- Geri alınan pay temettü ve oy hakkı almaz, bu yüzden yok sayılır. Piyasa değerinden düşülecek tutar **adet × güncel fiyat** olmalı. Bilançodaki "Geri Alınmış Paylar" tutarı TMS29 ile endekslenmiş maliyet bedelidir, pay adedi değildir.
- Paylar itfa edilip sermayeden düşülmüşse ödenmiş sermaye zaten azalmıştır. Ek düzeltme gerekmez.
- Geri alınan paylar sonradan satılabilir (PCILT 05/2026, GRSEL 07/2025). Adet son KAP bildirimlerinden toplanmalı.
- Adeti dosyada olmayan şirketlerde maliyet bedeli kullanılır ve bayrak düşülür. Önce aday listesindekilerin adedini doldur.

## Çağkan oturumundan alınan KAP düzeltmeleri (27.12.2026)
"Çağkan'ın şirket inceleme kriterleri" oturumu EVO rakamlarını KAP raporlarıyla karşılaştırdı (main: `temel/ham/cagkan/`, `temel/ham/kap/`). Bu taramayı etkileyenler alındı:
- `cagkan_kira.csv`: bilanço/dipnottan gerçek kira yükümlülüğü. Önceden "kullanım hakkı varlığı" yaklaşık değer olarak kullanılıyordu; THYAO'da bu, 212 mlr TL banka borcunu da kira sayıyordu. Dosyada olmayan şirketlerde yaklaşım sürüyor (`Kira kaynağı` sütunu).
- `cagkan_ortak_kredisi.csv`: ortaktan alınan faizli kredi finansal borca eklenir (evrende yalnız ACSEL).
- BTCIM/EGSER: kira borcu "Finansal Borçlar" dışında; bu şirketlerde kira düşülmez. Büyük "diğer finansal yükümlülük"ler bayrakta.
- `kap_ttm_duzeltme.csv`: son 12 ay ana ortaklık kârı KAP tablolarından (2026/9 + 2025 − 2025/9, 2025/9 ilk yayımlanan hâliyle) yeniden hesaplandı; 169 şirketten 10'unda EVO %5'ten fazla farklıydı, onlarda KAP rakamı kullanılıyor.
- Çağkan düzeltmelerinin çoğu (işletme nakdi, yatırım, kira ödemesi, amortisman/FAVÖK) nakit akışıyla ilgili; yayıncı yöntemi nakit akışı kullanmadığı için etkisi yok.

## Birleşik tarama (`birlesik_tarama.py`, 27.12.2026)
Bu oturumun FD hesabı (kira hariç borç, geri alınan paylar adet × fiyat, KAP'tan düzeltilmiş kâr, temettü kârı aşamaz) ile MentalYatırım oturumunun (dal `claude/gifted-gauss-8srvtd`) dolar bazlı, %8 indirgemeli geri ödemesi birleşti.
```
python3 birlesik_tarama.py evo_ham_<t>.csv evo_temettu_usd_<t>.csv FD_Temettu_Birlesik_<t>.xlsx
```
`evo_temettu_usd_*.csv`: 2022-2026 temettüleri ödeme ayının ortalama USDTRY kuruyla dolara çevrilmiş, güncel PD ve kur (EVO). Karar yalnız 5/5 kâr + 5/5 temettü evreninde: GEÇTİ = büyümesiz de ≤10 yıl; SINIRDA = büyümesiz ≤15 ya da geçmiş büyümeyle ≤10 yıl. Kurallar Excel'in YONTEM sayfasında.
