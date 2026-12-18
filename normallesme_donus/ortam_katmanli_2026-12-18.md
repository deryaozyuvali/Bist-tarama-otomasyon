# Normalleşme ve Dönüş: ortam katmanlı sonuç (18.12.2026)

Tarama artık iki şeyi ayrı tutuyor:

1. **Rakamlar** (`tarama.sql`): Marj kriterini geçen 133 şirketin hepsi listede (büyüklük alt sınırı kaldırıldı; 44'ü 2 milyar TL'nin altında, likidite bayrağıyla). Bilanço ya da değerleme filtresine takılanlar silinmiyor, nedenleriyle işaretleniyor.
2. **Ortam** (`ortam.csv`): Senin okuman. Hisse ya da sektör için −2…+2 yön ve istersen kesin karar (al / izle / sat / kaçın).

İkisi birleşince şu durumlar görünür oluyor:
- **Ortam uyarısı:** rakamlar iyi ama ortam kötü (TTRAK tipi satış).
- **Ortam fırsatı:** bilanço zayıf ama ortam lehte (aynı mantıkla alış).

Bu dosyadaki ortam görüşleri, 18.12 araştırmasından benim yazdığım başlangıç değerleri. `ortam.csv`'yi değiştirip betiği yeniden çalıştırınca rapor senin görüşünle yeniden oluşur. SQL'i yeniden çalıştırmak gerekmez, ham çıktı `results/normallesme_donus/ham_2026-12-18.md` dosyasında.

```
cd normallesme_donus
python3 gerekce_uret.py ../results/normallesme_donus/ham_2026-12-18.md --csv ../results/normallesme_donus/2026-12-18.csv \
  --latest ../results/normallesme_donus/latest.csv --md ortam_katmanli_2026-12-18.md --ortam ortam.csv --tarih 2026-12-18
```

(Bu komut yalnızca aşağıdaki gövdeyi yazar; bu giriş bölümü elle eklendi.)

> Yatırım tavsiyesi değildir.

---

### Senin kararın (2 şirket)

_ortam.csv'de karar alanını doldurduğun hisseler; tarama sonucu ne olursa olsun bu karar geçerli._

**AKCNS** · Taş, Toprak, Çimento · B Teyitli normalleşme · PD 29,0 mlr TL · hacim 54,9 mn TL/gün · tarama skoru 4,0 · ortam -2 (hisse) · toplam 2,0

- 🧭 Ortam: Heidelberg payı %90; fiili dolaşım ~%5. Hikâye normalleşme değil, borsadan çıkış ihtimali
- Kâr baskı altında: çekirdek marj %5,5, normal marj %10,6 (doluluk 0,52)
- Dönüş başladı: son çeyrek marjı %12,4, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%10,4) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 8,5 (bugünkü kârla 16,4)
- İş büyümüş: USD ciro tarihsel medyanın 1,91 katı
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 1.390 mn TL (FCF verimi %4,8), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,96, 2024 ortasından beri medyanı 1,52
- ⚠ Fiili dolaşım %4,9: hakim ortak kararları (alım teklifi, borsadan çıkış) fiyatı belirler

**ULKER** · Gıda ve İçecek · A Erken normalleşme · PD 21,2 mlr TL · hacim 249,9 mn TL/gün · tarama skoru 4,0 · ortam -1 (hisse) · toplam 3,0

- 🧭 Ortam: 2026 FAVÖK rehberi düşürüldü, promosyon yoğunluğu artıyor; dip görülmedi
- Kâr baskı altında: çekirdek marj %9,1, normal marj %14,3 (doluluk 0,63)
- Ucuz: marj normale dönerse FD/FVÖK 3,5 (bugünkü kârla 5,6)
- İş büyümüş: USD ciro tarihsel medyanın 1,82 katı
- Nakit üretiyor: yatırım ve kira sonrası 11.084 mn TL (FCF verimi %52,2), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,40, 2024 ortasından beri medyanı 1,05
- ⚠ Dip görülmedi: son çeyrek %5,0, geçen yılın aynı çeyreği %15,3
- ⚠ Net borç / FVÖK 2,4: yüksek tarafta
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

### Ortam uyarısı: rakamlar iyi, ortam kötü (10 şirket)

_Taramayı geçti ama ortam görüşün aleyhte. Elindeyse satış, değilse kaçınma adayı (TTRAK tipi durum)._

**KRTEK** · Tekstil, Giyim ve Deri · B Teyitli normalleşme · PD 0,7 mlr TL · hacim 5,5 mn TL/gün · tarama skoru 4,0 · ortam -1 (sektör) · toplam 3,0

- 🧭 Ortam: Reel TL değerlenmesi ve zayıf Avrupa talebi; toparlanmada en sınırlı kazanan sektörlerden
- Kâr baskı altında: çekirdek marj -%3,3, normal marj %11,1 (çekirdek faaliyet zararda)
- Dönüş başladı: son çeyrek marjı %2,8, hem son 12 ayın hem geçen yılın aynı çeyreğinin (-%0,3) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 4,9 (bugünkü kârla hesaplanamaz, kâr yok)
- Nakit üretiyor: yatırım ve kira sonrası 308 mn TL (FCF verimi %45,0), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,33, 2024 ortasından beri medyanı 0,72
- ⚠ Net borç / FVÖK 2,4: yüksek tarafta
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 5,5 mn TL

**ISDMR** · Ana Metal · B Teyitli normalleşme · PD 149,4 mlr TL · hacim 79,2 mn TL/gün · tarama skoru 3,0 · ortam -1 (hisse) · toplam 2,0

- 🧭 Ortam: Fiili dolaşım ~%5; çelik tezi EREGL üzerinden daha likit
- Kâr baskı altında: çekirdek marj %6,9, normal marj %12,9 (doluluk 0,53)
- Dönüş başladı: son çeyrek marjı %8,3, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%4,8) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 8,3 (bugünkü kârla 15,6)
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 9.884 mn TL (FCF verimi %6,6), işletme sermayesi katkısı olmadan da pozitif
- ⚠ Fiili dolaşım %5,0: hakim ortak kararları (alım teklifi, borsadan çıkış) fiyatı belirler

**SUNTK** · Tekstil, Giyim ve Deri · A Erken normalleşme · PD 5,5 mlr TL · hacim 15,8 mn TL/gün · tarama skoru 5,0 · ortam -1 (sektör) · toplam 4,0

- 🧭 Ortam: Reel TL değerlenmesi ve zayıf Avrupa talebi; toparlanmada en sınırlı kazanan sektörlerden
- Kâr baskı altında: çekirdek marj %4,3, normal marj %11,4 (doluluk 0,38)
- Ucuz: marj normale dönerse FD/FVÖK 2,8 (bugünkü kârla 7,4)
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 1.074 mn TL (FCF verimi %19,5), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,62, 2024 ortasından beri medyanı 2,54
- ⚠ Dip görülmedi: son çeyrek %7,6, geçen yılın aynı çeyreği %11,0
- ⚠ Sığ: medyan günlük hacim 15,8 mn TL

**VAKKO** · Tekstil, Giyim ve Deri · A Erken normalleşme · PD 6,5 mlr TL · hacim 5,8 mn TL/gün · tarama skoru 5,0 · ortam -1 (sektör) · toplam 4,0

- 🧭 Ortam: Reel TL değerlenmesi ve zayıf Avrupa talebi; toparlanmada en sınırlı kazanan sektörlerden
- Kâr baskı altında: çekirdek marj %1,6, normal marj %10,8 (doluluk 0,15)
- Ucuz: marj normale dönerse FD/FVÖK 3,3 (bugünkü kârla 22,2)
- İş büyümüş: USD ciro tarihsel medyanın 2,24 katı
- Bilanço sağlam: net borç / FVÖK 0,8
- Nakit üretiyor: yatırım ve kira sonrası 2.700 mn TL (FCF verimi %41,6), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,59, 2024 ortasından beri medyanı 1,14
- ⚠ Dip görülmedi: son çeyrek %2,2, geçen yılın aynı çeyreği %6,2
- ⚠ Sığ: medyan günlük hacim 5,8 mn TL

**MNDRS** · Tekstil, Giyim ve Deri · A Erken normalleşme · PD 2,2 mlr TL · hacim 12,3 mn TL/gün · tarama skoru 3,5 · ortam -1 (sektör) · toplam 2,5

- 🧭 Ortam: Reel TL değerlenmesi ve zayıf Avrupa talebi; toparlanmada en sınırlı kazanan sektörlerden
- Kâr baskı altında: çekirdek marj -%7,4, normal marj %8,6 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 3,9 (bugünkü kârla hesaplanamaz, kâr yok)
- Nakit üretiyor: yatırım ve kira sonrası 2.043 mn TL (FCF verimi %95,0), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,12, 2024 ortasından beri medyanı 0,26
- ⚠ Dip görülmedi: son çeyrek -%0,6, geçen yılın aynı çeyreği %6,2
- ⚠ USD ciro tarihsel medyanın 0,80 katı: hafif küçülme
- ⚠ Sığ: medyan günlük hacim 12,3 mn TL

**GENTS** · Mobilya ve Dekorasyon · A Erken normalleşme · PD 1,9 mlr TL · hacim 10,5 mn TL/gün · tarama skoru 3,0 · ortam -1 (sektör) · toplam 2,0

- 🧭 Ortam: İç talep zayıf, ihracatta reel kur baskısı; toparlanmada kazancı sınırlı
- Kâr baskı altında: çekirdek marj %4,8, normal marj %11,2 (doluluk 0,43)
- Ucuz: marj normale dönerse FD/FVÖK 2,5 (bugünkü kârla 5,8)
- İş büyümüş: USD ciro tarihsel medyanın 1,32 katı
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,46, 2024 ortasından beri medyanı 1,45
- ⚠ Dip görülmedi: son çeyrek %1,1, geçen yılın aynı çeyreği %27,8
- ⚠ Serbest nakit negatif: -127 mn TL (FCF verimi -%6,8), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 10,5 mn TL

**SUMAS** · Mobilya ve Dekorasyon · A Erken normalleşme · PD 0,8 mlr TL · hacim 0,5 mn TL/gün · tarama skoru 2,5 · ortam -1 (sektör) · toplam 1,5

- 🧭 Ortam: İç talep zayıf, ihracatta reel kur baskısı; toparlanmada kazancı sınırlı
- Kâr baskı altında: çekirdek marj %15,0, normal marj %26,6 (doluluk 0,57)
- Ucuz: marj normale dönerse FD/FVÖK 3,8 (bugünkü kârla 6,7)
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 1,58, 2024 ortasından beri medyanı 4,41
- ⚠ Nakit akış verisi yok
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Çok sığ: medyan günlük hacim 0,5 mn TL, pozisyon girip çıkmak zor

**BOSSA** · Tekstil, Giyim ve Deri · A Erken normalleşme · PD 6,0 mlr TL · hacim 1,3 mn TL/gün · tarama skoru 2,5 · ortam -1 (sektör) · toplam 1,5

- 🧭 Ortam: Reel TL değerlenmesi ve zayıf Avrupa talebi; toparlanmada en sınırlı kazanan sektörlerden
- Kâr baskı altında: çekirdek marj -%0,4, normal marj %15,5 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 7,1 (bugünkü kârla hesaplanamaz, kâr yok)
- Nakit üretiyor: yatırım ve kira sonrası 954 mn TL (FCF verimi %15,8), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,46, 2024 ortasından beri medyanı 0,94
- ⚠ Dip görülmedi: son çeyrek -%6,7, geçen yılın aynı çeyreği %3,6
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Çok sığ: medyan günlük hacim 1,3 mn TL, pozisyon girip çıkmak zor
- ⚠ Fiili dolaşım %8,2: hakim ortak kararları (alım teklifi, borsadan çıkış) fiyatı belirler

**YATAS** · Mobilya ve Dekorasyon · A Erken normalleşme · PD 2,7 mlr TL · hacim 17,7 mn TL/gün · tarama skoru 2,0 · ortam -1 (sektör) · toplam 1,0

- 🧭 Ortam: İç talep zayıf, ihracatta reel kur baskısı; toparlanmada kazancı sınırlı
- Kâr baskı altında: çekirdek marj %3,5, normal marj %12,0 (doluluk 0,29)
- Ucuz: marj normale dönerse FD/FVÖK 3,3 (bugünkü kârla 11,4)
- İş büyümüş: USD ciro tarihsel medyanın 1,79 katı
- Fiyatlanmamış: PD/DD 0,20, 2024 ortasından beri medyanı 0,55
- ⚠ Dip görülmedi: son çeyrek %3,4, geçen yılın aynı çeyreği %5,5
- ⚠ Net borç / FVÖK 2,5: yüksek tarafta
- ⚠ Serbest nakit negatif: -86 mn TL (FCF verimi -%3,2), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 17,7 mn TL

**SUWEN** · Tekstil, Giyim ve Deri · A Erken normalleşme · PD 2,2 mlr TL · hacim 8,4 mn TL/gün · tarama skoru 1,0 · ortam -1 (sektör) · toplam 0,0

- 🧭 Ortam: Reel TL değerlenmesi ve zayıf Avrupa talebi; toparlanmada en sınırlı kazanan sektörlerden
- Kâr baskı altında: çekirdek marj %7,5, normal marj %11,9 (doluluk 0,63)
- Ucuz: marj normale dönerse FD/FVÖK 5,4 (bugünkü kârla 8,6)
- İş büyümüş: USD ciro tarihsel medyanın 1,62 katı
- Fiyatlanmamış: PD/DD 1,40, 2024 ortasından beri medyanı 3,77
- ⚠ Dip görülmedi: son çeyrek %10,4, geçen yılın aynı çeyreği %12,3
- ⚠ Net borç / FVÖK 2,8: yüksek tarafta
- ⚠ Serbest nakit negatif: -9 mn TL (FCF verimi -%0,4), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 8,4 mn TL

### Ortam fırsatı: bilanço ya da değerleme zayıf, ortam lehte (3 şirket)

_Taramanın bilanço veya değerleme filtresine takıldı, ama ortam görüşün lehte. Rakamlar değil tez taşıyacak: elenme nedenini bilerek, manuel inceleme._

**POLTK** · Ana Metal · A Erken normalleşme · PD 7,8 mlr TL · hacim 16,6 mn TL/gün · tarama skoru 2,5 · ortam +1 (sektör) · toplam 3,5

- 🧭 Ortam: Döngü dibinden çıkış (ton başı FAVÖK 7 çeyrektir artıyor), ilave koruma önlemleri gündemde
- ✖ Taramada elenme nedeni: normal kârla bile pahalı
- Kâr baskı altında: çekirdek marj %3,7, normal marj %19,1 (doluluk 0,19)
- Pahalı: marj normale dönerse FD/FVÖK 31,3 (bugünkü kârla 162,3)
- İş büyümüş: USD ciro tarihsel medyanın 1,59 katı
- Bilanço sağlam: net nakit
- Serbest nakit 65 mn TL
- Fiyatlanmamış: PD/DD 22,69, 2024 ortasından beri medyanı 88,55
- ⚠ Dip görülmedi: son çeyrek %4,8, geçen yılın aynı çeyreği %8,8
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -29 mn TL
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 16,6 mn TL

**BURVA** · Ana Metal · A Erken normalleşme · PD 1,4 mlr TL · hacim 12,5 mn TL/gün · tarama skoru 0,0 · ortam +1 (sektör) · toplam 1,0

- 🧭 Ortam: Döngü dibinden çıkış (ton başı FAVÖK 7 çeyrektir artıyor), ilave koruma önlemleri gündemde
- ✖ Taramada elenme nedeni: normal kârla bile pahalı
- Kâr baskı altında: çekirdek marj -%8,5, normal marj %9,6 (çekirdek faaliyet zararda)
- Pahalı: marj normale dönerse FD/FVÖK 44,7 (bugünkü kârla hesaplanamaz, kâr yok)
- İş büyümüş: USD ciro tarihsel medyanın 2,04 katı
- ⚠ Serbest nakit negatif: -86 mn TL (FCF verimi -%5,9), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 12,5 mn TL

**KBORU** · Ana Metal · C Yapısal büyüme · PD 5,7 mlr TL · hacim 73,6 mn TL/gün · tarama skoru 0,0 · ortam +1 (sektör) · toplam 1,0

- 🧭 Ortam: Döngü dibinden çıkış (ton başı FAVÖK 7 çeyrektir artıyor), ilave koruma önlemleri gündemde
- ✖ Taramada elenme nedeni: borç yüksek, serbest nakit negatif
- Marj genişlemiş: çekirdek marj %17,3, 6 yıllık medyan %13,9 (1,2 kat)
- Yavaşlama yok: son çeyrek %37,6, geçen yılın aynı çeyreği %12,5
- Ucuz: bugünkü kârla FD/FVÖK 6,9
- İş büyümüş: USD ciro tarihsel medyanın 1,91 katı
- Fiyatlanmamış: PD/DD 0,91, 2024 ortasından beri medyanı 2,41
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı
- ⚠ Net borç / FVÖK 3,3: yüksek tarafta
- ⚠ Serbest nakit negatif: -2.012 mn TL (FCF verimi -%35,6), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

### B. Teyitli normalleşme: kâr baskı altında, dönüş başlamış (19 şirket)

**TBORG** · Gıda ve İçecek · B Teyitli normalleşme · PD 33,8 mlr TL · hacim 8,4 mn TL/gün · tarama skoru 5,0 · ortam +1 (hisse) · toplam 6,0

- 🧭 Ortam: Pazar %14 küçülürken marj genişledi: rakipten pay alıyor
- Kâr baskı altında: çekirdek marj %16,8, normal marj %22,8 (doluluk 0,74)
- Dönüş başladı: son çeyrek marjı %25,5, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%20,4) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 2,6 (bugünkü kârla 3,5)
- İş büyümüş: USD ciro tarihsel medyanın 2,58 katı
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 4.127 mn TL (FCF verimi %12,2), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 1,10, 2024 ortasından beri medyanı 2,37
- ⚠ Sığ: medyan günlük hacim 8,4 mn TL
- ⚠ Fiili dolaşım %4,5: hakim ortak kararları (alım teklifi, borsadan çıkış) fiyatı belirler

**KIMMR** · Gıda Perakendeciliği · B Teyitli normalleşme · PD 2,5 mlr TL · hacim 6,9 mn TL/gün · tarama skoru 5,0

- Kâr baskı altında: çekirdek marj %3,3, normal marj %7,1 (doluluk 0,46)
- Dönüş başladı: son çeyrek marjı %5,3, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%2,5) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 2,4 (bugünkü kârla 5,1)
- İş büyümüş: USD ciro tarihsel medyanın 2,45 katı
- Bilanço sağlam: net borç / FVÖK 0,5
- Nakit üretiyor: yatırım ve kira sonrası 690 mn TL (FCF verimi %28,0), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,43, 2024 ortasından beri medyanı 0,87
- ⚠ Sığ: medyan günlük hacim 6,9 mn TL

**BRISA** · Otomotiv Yan Sanayi · B Teyitli normalleşme · PD 20,6 mlr TL · hacim 9,2 mn TL/gün · tarama skoru 4,0 · ortam +1 (hisse) · toplam 5,0

- 🧭 Ortam: Yenileme kanalında her segmentte pay kazanımı, fiyat artışları sürüyor
- Kâr baskı altında: çekirdek marj %9,2, normal marj %12,4 (doluluk 0,74)
- Dönüş başladı: son çeyrek marjı %10,1, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%8,1) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 4,3 (bugünkü kârla 5,8)
- İş büyümüş: USD ciro tarihsel medyanın 1,41 katı
- Nakit üretiyor: yatırım ve kira sonrası 7.157 mn TL (FCF verimi %34,7), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,68, 2024 ortasından beri medyanı 1,16
- ⚠ Sığ: medyan günlük hacim 9,2 mn TL
- ⚠ Fiili dolaşım %9,8: hakim ortak kararları (alım teklifi, borsadan çıkış) fiyatı belirler

**NUHCM** · Taş, Toprak, Çimento · B Teyitli normalleşme · PD 25,1 mlr TL · hacim 12,7 mn TL/gün · tarama skoru 4,0

- Kâr baskı altında: çekirdek marj %12,3, normal marj %17,7 (doluluk 0,70)
- Dönüş başladı: son çeyrek marjı %21,3, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%13,1) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 5,1 (bugünkü kârla 7,4)
- İş büyümüş: USD ciro tarihsel medyanın 1,46 katı
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 963 mn TL (FCF verimi %3,8), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,93, 2024 ortasından beri medyanı 1,56
- ⚠ Sığ: medyan günlük hacim 12,7 mn TL

**KONKA** · Kağıt ve Kağıt Ürünleri · B Teyitli normalleşme · PD 2,4 mlr TL · hacim 6,6 mn TL/gün · tarama skoru 4,0

- Kâr baskı altında: çekirdek marj %3,7, normal marj %11,6 (doluluk 0,32)
- Dönüş başladı: son çeyrek marjı %10,3, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%5,8) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 5,6 (bugünkü kârla 17,6)
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 9 mn TL (FCF verimi %0,4), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,25, 2024 ortasından beri medyanı 0,73
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 6,6 mn TL

**EGEEN** · Otomotiv Yan Sanayi · B Teyitli normalleşme · PD 12,6 mlr TL · hacim 83,5 mn TL/gün · tarama skoru 4,0

- Kâr baskı altında: çekirdek marj %7,8, normal marj %32,2 (doluluk 0,24)
- Dönüş başladı: son çeyrek marjı %20,5, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%7,7) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 6,9 (bugünkü kârla 28,3)
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 346 mn TL (FCF verimi %2,7), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 1,26, 2024 ortasından beri medyanı 3,56
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**MEDTR** · İlaç ve Sağlık · B Teyitli normalleşme · PD 2,0 mlr TL · hacim 3,2 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj %5,1, normal marj %21,8 (doluluk 0,23)
- Dönüş başladı: son çeyrek marjı %13,6, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%3,5) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 2,1 (bugünkü kârla 8,9)
- Bilanço sağlam: net nakit
- Serbest nakit 307 mn TL
- Fiyatlanmamış: PD/DD 0,56, 2024 ortasından beri medyanı 1,42
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -311 mn TL
- ⚠ Çok sığ: medyan günlük hacim 3,2 mn TL, pozisyon girip çıkmak zor

**ALKIM** · Kimya ve Plastik · B Teyitli normalleşme · PD 3,0 mlr TL · hacim 7,2 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj %1,8, normal marj %20,7 (doluluk 0,09)
- Dönüş başladı: son çeyrek marjı %6,5, hem son 12 ayın hem geçen yılın aynı çeyreğinin (-%0,1) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 2,5 (bugünkü kârla 28,7)
- Bilanço sağlam: net borç / FVÖK 0,2
- Fiyatlanmamış: PD/DD 0,58, 2024 ortasından beri medyanı 1,33
- ⚠ Serbest nakit negatif: -235 mn TL (FCF verimi -%7,8), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 7,2 mn TL

**ARDYZ** · Bilişim ve Yazılım · B Teyitli normalleşme · PD 14,1 mlr TL · hacim 280,0 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj %38,9, normal marj %49,6 (doluluk 0,79)
- Dönüş başladı: son çeyrek marjı %53,4, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%19,0) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 3,6 (bugünkü kârla 4,6)
- İş büyümüş: USD ciro tarihsel medyanın 5,95 katı
- Bilanço sağlam: net borç / FVÖK 0,4
- Fiyatlanmamış: PD/DD 1,85, 2024 ortasından beri medyanı 3,21
- ⚠ Serbest nakit negatif: -1.187 mn TL (FCF verimi -%8,4), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**KTSKR** · Gıda ve İçecek · B Teyitli normalleşme · PD 2,0 mlr TL · hacim 8,5 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj -%11,8, normal marj %15,4 (çekirdek faaliyet zararda)
- Dönüş başladı: son çeyrek marjı %2,7, hem son 12 ayın hem geçen yılın aynı çeyreğinin (-%188,2) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 4,6 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,28, 2024 ortasından beri medyanı 0,59
- ⚠ Serbest nakit negatif: -63 mn TL (FCF verimi -%3,2), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 8,5 mn TL

**EREGL** · Ana Metal · B Teyitli normalleşme · PD 211,3 mlr TL · hacim 2.976,7 mn TL/gün · tarama skoru 2,0 · ortam +1 (sektör) · toplam 3,0

- 🧭 Ortam: Döngü dibinden çıkış (ton başı FAVÖK 7 çeyrektir artıyor), ilave koruma önlemleri gündemde
- Kâr baskı altında: çekirdek marj %5,0, normal marj %11,7 (doluluk 0,43)
- Dönüş başladı: son çeyrek marjı %5,4, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%3,3) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 8,7 (bugünkü kârla 20,4)
- Nakit üretiyor: yatırım ve kira sonrası 26.441 mn TL (FCF verimi %12,5), işletme sermayesi katkısı olmadan da pozitif

**SNICA** · Metal Eşya ve Makine · B Teyitli normalleşme · PD 1,1 mlr TL · hacim 7,3 mn TL/gün · tarama skoru 2,5

- Kâr baskı altında: çekirdek marj %12,1, normal marj %24,0 (doluluk 0,50)
- Dönüş başladı: son çeyrek marjı %23,0, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%4,1) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 2,6 (bugünkü kârla 5,1)
- Serbest nakit 865 mn TL
- Fiyatlanmamış: PD/DD 0,20, 2024 ortasından beri medyanı 0,87
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -78 mn TL
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 7,3 mn TL

**KFEIN** · Bilişim ve Yazılım · B Teyitli normalleşme · PD 0,9 mlr TL · hacim 11,2 mn TL/gün · tarama skoru 2,0

- Kâr baskı altında: çekirdek marj %6,8, normal marj %12,3 (doluluk 0,55)
- Dönüş başladı: son çeyrek marjı %7,8, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%6,4) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 1,7 (bugünkü kârla 3,1)
- İş büyümüş: USD ciro tarihsel medyanın 2,77 katı
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,62, 2024 ortasından beri medyanı 1,78
- ⚠ Serbest nakit negatif: -194 mn TL (FCF verimi -%21,2), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 11,2 mn TL

**CEMTS** · Ana Metal · B Teyitli normalleşme · PD 2,6 mlr TL · hacim 8,2 mn TL/gün · tarama skoru 1,0 · ortam +1 (sektör) · toplam 2,0

- 🧭 Ortam: Döngü dibinden çıkış (ton başı FAVÖK 7 çeyrektir artıyor), ilave koruma önlemleri gündemde
- Kâr baskı altında: çekirdek marj %4,9, normal marj %12,2 (doluluk 0,40)
- Dönüş başladı: son çeyrek marjı %11,3, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%10,0) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 4,0 (bugünkü kârla 9,9)
- Fiyatlanmamış: PD/DD 0,32, 2024 ortasından beri medyanı 0,88
- ⚠ Serbest nakit negatif: -1.128 mn TL (FCF verimi -%44,1), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 8,2 mn TL

**FRIGO** · Gıda ve İçecek · B Teyitli normalleşme · PD 1,6 mlr TL · hacim 46,2 mn TL/gün · tarama skoru 2,0

- Kâr baskı altında: çekirdek marj -%6,8, normal marj %19,7 (çekirdek faaliyet zararda)
- Dönüş başladı: son çeyrek marjı %0,3, hem son 12 ayın hem geçen yılın aynı çeyreğinin (-%26,0) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 6,9 (bugünkü kârla hesaplanamaz, kâr yok)
- İş büyümüş: USD ciro tarihsel medyanın 1,59 katı
- Nakit üretiyor: yatırım ve kira sonrası 46 mn TL (FCF verimi %2,9), işletme sermayesi katkısı olmadan da pozitif
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**DEVA** · İlaç ve Sağlık · B Teyitli normalleşme · PD 13,4 mlr TL · hacim 20,9 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj %7,7, normal marj %27,9 (doluluk 0,27)
- Dönüş başladı: son çeyrek marjı %11,5, hem son 12 ayın hem geçen yılın aynı çeyreğinin (-%2,5) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 2,5 (bugünkü kârla 8,9)
- İş büyümüş: USD ciro tarihsel medyanın 1,94 katı
- Bilanço sağlam: net borç / FVÖK 0,6
- ⚠ Serbest nakit negatif: -2.926 mn TL (FCF verimi -%21,9), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

**IMASM** · Metal Eşya ve Makine · B Teyitli normalleşme · PD 1,4 mlr TL · hacim 13,8 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj %4,6, normal marj %13,1 (doluluk 0,35)
- Dönüş başladı: son çeyrek marjı %19,5, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%18,1) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 4,6 (bugünkü kârla 13,2)
- İş büyümüş: USD ciro tarihsel medyanın 1,51 katı
- Fiyatlanmamış: PD/DD 0,39, 2024 ortasından beri medyanı 1,33
- ⚠ Serbest nakit negatif: -630 mn TL (FCF verimi -%46,0), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 13,8 mn TL

**ALKA** · Kağıt ve Kağıt Ürünleri · B Teyitli normalleşme · PD 3,1 mlr TL · hacim 6,1 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj %4,2, normal marj %14,4 (doluluk 0,29)
- Dönüş başladı: son çeyrek marjı %5,9, hem son 12 ayın hem geçen yılın aynı çeyreğinin (%2,2) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 7,6 (bugünkü kârla 26,4)
- Fiyatlanmamış: PD/DD 1,19, 2024 ortasından beri medyanı 3,26
- ⚠ Serbest nakit negatif: -576 mn TL (FCF verimi -%18,9), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 6,1 mn TL

**TOASO** · Otomotiv · B Teyitli normalleşme · PD 144,0 mlr TL · hacim 910,3 mn TL/gün · tarama skoru 0,0

- Kâr baskı altında: çekirdek marj %1,7, normal marj %9,3 (doluluk 0,18)
- Dönüş başladı: son çeyrek marjı %1,9, hem son 12 ayın hem geçen yılın aynı çeyreğinin (-%0,2) üstünde
- Ucuz: marj normale dönerse FD/FVÖK 4,7 (bugünkü kârla 26,4)
- İş büyümüş: USD ciro tarihsel medyanın 2,64 katı
- ⚠ Serbest nakit negatif: -32.689 mn TL (FCF verimi -%22,7), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

### A. Erken normalleşme: kâr baskı altında, dönüş henüz yok (32 şirket)

**ESCAR** · Servis Taşımacılığı ve Araç Kiralama · A Erken normalleşme · PD 4,1 mlr TL · hacim 26,2 mn TL/gün · tarama skoru 5,0

- Kâr baskı altında: çekirdek marj -%18,2, normal marj %48,0 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 1,5 (bugünkü kârla hesaplanamaz, kâr yok)
- İş büyümüş: USD ciro tarihsel medyanın 1,84 katı
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 1.178 mn TL (FCF verimi %29,1), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,73, 2024 ortasından beri medyanı 3,47
- ⚠ Dip görülmedi: son çeyrek %2,0, geçen yılın aynı çeyreği %5,0
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**ODAS** · Enerji Üretim ve Dağıtım · A Erken normalleşme · PD 4,8 mlr TL · hacim 136,9 mn TL/gün · tarama skoru 5,0

- Kâr baskı altında: çekirdek marj -%0,8, normal marj %9,3 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 3,3 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 531 mn TL (FCF verimi %11,1), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,29, 2024 ortasından beri medyanı 0,57
- ⚠ Dip görülmedi: son çeyrek %5,4, geçen yılın aynı çeyreği %11,5

**EUREN** · Enerji Üretim ve Dağıtım · A Erken normalleşme · PD 4,5 mlr TL · hacim 34,5 mn TL/gün · tarama skoru 5,0

- Kâr baskı altında: çekirdek marj %4,6, normal marj %12,2 (doluluk 0,38)
- Ucuz: marj normale dönerse FD/FVÖK 4,4 (bugünkü kârla 11,8)
- İş büyümüş: USD ciro tarihsel medyanın 1,45 katı
- Bilanço sağlam: net borç / FVÖK 0,8
- Nakit üretiyor: yatırım ve kira sonrası 767 mn TL (FCF verimi %17,1), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,35, 2024 ortasından beri medyanı 1,37
- ⚠ Dip görülmedi: son çeyrek %3,4, geçen yılın aynı çeyreği %10,0
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**ERBOS** · Ana Metal · A Erken normalleşme · PD 1,5 mlr TL · hacim 3,9 mn TL/gün · tarama skoru 3,5 · ortam +1 (sektör) · toplam 4,5

- 🧭 Ortam: Döngü dibinden çıkış (ton başı FAVÖK 7 çeyrektir artıyor), ilave koruma önlemleri gündemde
- Kâr baskı altında: çekirdek marj %3,7, normal marj %11,5 (doluluk 0,32)
- Ucuz: marj normale dönerse FD/FVÖK 3,4 (bugünkü kârla 10,5)
- Nakit üretiyor: yatırım ve kira sonrası 88 mn TL (FCF verimi %5,7), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,37, 2024 ortasından beri medyanı 1,23
- ⚠ Dip görülmedi: son çeyrek -%0,9, geçen yılın aynı çeyreği %5,2
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Çok sığ: medyan günlük hacim 3,9 mn TL, pozisyon girip çıkmak zor

**GOLTS** · Taş, Toprak, Çimento · A Erken normalleşme · PD 3,6 mlr TL · hacim 20,5 mn TL/gün · tarama skoru 4,0

- Kâr baskı altında: çekirdek marj %2,6, normal marj %14,5 (doluluk 0,18)
- Ucuz: marj normale dönerse FD/FVÖK 4,3 (bugünkü kârla 23,9)
- İş büyümüş: USD ciro tarihsel medyanın 1,66 katı
- Nakit üretiyor: yatırım ve kira sonrası 934 mn TL (FCF verimi %26,0), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,30, 2024 ortasından beri medyanı 0,68
- ⚠ Dip görülmedi: son çeyrek %9,2, geçen yılın aynı çeyreği %21,9
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**PSDTC** · Toptan ve Perakende Ticaret · A Erken normalleşme · PD 0,5 mlr TL · hacim 20,6 mn TL/gün · tarama skoru 3,5

- Kâr baskı altında: çekirdek marj -%27,6, normal marj %35,7 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK -1,1 (bugünkü kârla 1,4)
- Bilanço sağlam: net nakit
- Serbest nakit 13 mn TL
- Fiyatlanmamış: PD/DD 1,67, 2024 ortasından beri medyanı 4,69
- ⚠ Dip görülmedi: son çeyrek -%15,2, geçen yılın aynı çeyreği %8,6
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -20 mn TL

**TEZOL** · Kağıt ve Kağıt Ürünleri · A Erken normalleşme · PD 3,1 mlr TL · hacim 10,1 mn TL/gün · tarama skoru 3,5

- Kâr baskı altında: çekirdek marj -%0,5, normal marj %14,5 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 1,8 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Serbest nakit 865 mn TL
- Fiyatlanmamış: PD/DD 0,44, 2024 ortasından beri medyanı 1,49
- ⚠ Dip görülmedi: son çeyrek -%0,3, geçen yılın aynı çeyreği %5,2
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -193 mn TL
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 10,1 mn TL

**FADE** · Gıda ve İçecek · A Erken normalleşme · PD 0,7 mlr TL · hacim 8,4 mn TL/gün · tarama skoru 3,5

- Kâr baskı altında: çekirdek marj %4,8, normal marj %20,5 (doluluk 0,24)
- Ucuz: marj normale dönerse FD/FVÖK 3,3 (bugünkü kârla 13,9)
- İş büyümüş: USD ciro tarihsel medyanın 2,47 katı
- Bilanço sağlam: net borç / FVÖK 0,5
- Serbest nakit 59 mn TL
- Fiyatlanmamış: PD/DD 0,29, 2024 ortasından beri medyanı 0,76
- ⚠ Dip görülmedi: son çeyrek -%1,1, geçen yılın aynı çeyreği %21,0
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -86 mn TL
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 8,4 mn TL

**IZENR** · Enerji Üretim ve Dağıtım · A Erken normalleşme · PD 8,2 mlr TL · hacim 54,1 mn TL/gün · tarama skoru 3,5

- Kâr baskı altında: çekirdek marj -%5,8, normal marj %15,3 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 6,3 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 1.391 mn TL (FCF verimi %17,0), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,41, 2024 ortasından beri medyanı 1,19
- ⚠ Dip görülmedi: son çeyrek -%1,4, geçen yılın aynı çeyreği %29,6
- ⚠ USD ciro tarihsel medyanın 0,75 katı: hafif küçülme

**ELITE** · Gıda ve İçecek · A Erken normalleşme · PD 2,1 mlr TL · hacim 7,9 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj %14,9, normal marj %31,9 (doluluk 0,47)
- Ucuz: marj normale dönerse FD/FVÖK 2,3 (bugünkü kârla 4,9)
- İş büyümüş: USD ciro tarihsel medyanın 1,71 katı
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,72, 2024 ortasından beri medyanı 2,38
- ⚠ Dip görülmedi: son çeyrek %24,4, geçen yılın aynı çeyreği %29,0
- ⚠ Serbest nakit negatif: -100 mn TL (FCF verimi -%4,7), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 7,9 mn TL

**MAKIM** · Metal Eşya ve Makine · A Erken normalleşme · PD 1,3 mlr TL · hacim 12,1 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj %13,8, normal marj %24,0 (doluluk 0,58)
- Ucuz: marj normale dönerse FD/FVÖK 3,6 (bugünkü kârla 6,2)
- Bilanço sağlam: net borç / FVÖK 0,5
- Fiyatlanmamış: PD/DD 0,90, 2024 ortasından beri medyanı 2,12
- ⚠ Dip görülmedi: son çeyrek %12,6, geçen yılın aynı çeyreği %18,7
- ⚠ Serbest nakit negatif: -166 mn TL (FCF verimi -%12,9), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 12,1 mn TL

**CANTE** · Enerji Üretim ve Dağıtım · A Erken normalleşme · PD 7,8 mlr TL · hacim 116,4 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj -%7,4, normal marj %20,2 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 3,7 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,24, 2024 ortasından beri medyanı 0,61
- ⚠ Dip görülmedi: son çeyrek -%8,8, geçen yılın aynı çeyreği %6,2
- ⚠ Serbest nakit negatif: -699 mn TL (FCF verimi -%9,0), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

**ALFAS** · Enerji Teknolojileri · A Erken normalleşme · PD 7,2 mlr TL · hacim 23,0 mn TL/gün · tarama skoru 3,0

- Kâr baskı altında: çekirdek marj %5,6, normal marj %14,9 (doluluk 0,38)
- Ucuz: marj normale dönerse FD/FVÖK 5,9 (bugünkü kârla 15,6)
- Nakit üretiyor: yatırım ve kira sonrası 1.415 mn TL (FCF verimi %19,7), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 1,04, 2024 ortasından beri medyanı 3,54
- ⚠ Dip görülmedi: son çeyrek -%1,0, geçen yılın aynı çeyreği %0,4

**AZTEK** · Teknolojik Ürün Ticareti · A Erken normalleşme · PD 2,1 mlr TL · hacim 9,1 mn TL/gün · tarama skoru 2,5

- Kâr baskı altında: çekirdek marj %0,8, normal marj %12,3 (doluluk 0,07)
- Ucuz: marj normale dönerse FD/FVÖK 2,8 (bugünkü kârla 42,8)
- Serbest nakit 840 mn TL
- Fiyatlanmamış: PD/DD 1,17, 2024 ortasından beri medyanı 2,23
- ⚠ Dip görülmedi: son çeyrek -%0,1, geçen yılın aynı çeyreği %4,6
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -596 mn TL
- ⚠ Sığ: medyan günlük hacim 9,1 mn TL

**QUAGR** · Cam, Seramik, Porselen · A Erken normalleşme · PD 3,6 mlr TL · hacim 62,9 mn TL/gün · tarama skoru 2,5

- Kâr baskı altında: çekirdek marj %5,3, normal marj %25,1 (doluluk 0,21)
- Son çeyrek (%10,2) son 12 ayın üstünde, ama geçen yılın aynı çeyreğini (%10,2) geçemedi
- Ucuz: marj normale dönerse FD/FVÖK 3,4 (bugünkü kârla 16,3)
- Fiyatlanmamış: PD/DD 0,33, 2024 ortasından beri medyanı 1,01
- ⚠ Net borç / FVÖK 2,1: yüksek tarafta
- ⚠ Serbest nakit negatif: -527 mn TL (FCF verimi -%14,7), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

**JANTS** · Otomotiv Yan Sanayi · A Erken normalleşme · PD 6,9 mlr TL · hacim 16,9 mn TL/gün · tarama skoru 2,5

- Kâr baskı altında: çekirdek marj %3,1, normal marj %14,4 (doluluk 0,21)
- Ucuz: marj normale dönerse FD/FVÖK 6,2 (bugünkü kârla 29,2)
- Bilanço sağlam: net borç / FVÖK 0,4
- Serbest nakit 263 mn TL
- Fiyatlanmamış: PD/DD 0,76, 2024 ortasından beri medyanı 2,53
- ⚠ Dip görülmedi: son çeyrek -%0,5, geçen yılın aynı çeyreği %1,1
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -786 mn TL
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 16,9 mn TL

**TTRAK** · Otomotiv · A Erken normalleşme · PD 35,4 mlr TL · hacim 31,1 mn TL/gün · tarama skoru 2,5

- Kâr baskı altında: çekirdek marj -%2,0, normal marj %9,5 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 8,6 (bugünkü kârla hesaplanamaz, kâr yok)
- Nakit üretiyor: yatırım ve kira sonrası 8.181 mn TL (FCF verimi %23,1), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 1,78, 2024 ortasından beri medyanı 3,73
- ⚠ Dip görülmedi: son çeyrek %1,0, geçen yılın aynı çeyreği %6,4
- ⚠ USD ciro tarihsel medyanın 0,85 katı: hafif küçülme

**SEKUR** · Ambalaj · A Erken normalleşme · PD 0,3 mlr TL · hacim 5,7 mn TL/gün · tarama skoru 2,0

- Kâr baskı altında: çekirdek marj -%3,1, normal marj %8,3 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 2,1 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,77, 2024 ortasından beri medyanı 2,04
- ⚠ Dip görülmedi: son çeyrek -%713,0, geçen yılın aynı çeyreği %4,1
- ⚠ Serbest nakit negatif: -781 mn TL (FCF verimi -%287,1), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 5,7 mn TL

**EDATA** · Bilişim ve Yazılım · A Erken normalleşme · PD 1,4 mlr TL · hacim 39,2 mn TL/gün · tarama skoru 2,0

- Kâr baskı altında: çekirdek marj -%0,4, normal marj %9,1 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 5,4 (bugünkü kârla hesaplanamaz, kâr yok)
- İş büyümüş: USD ciro tarihsel medyanın 1,94 katı
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 1,42, 2024 ortasından beri medyanı 2,77
- ⚠ Dip görülmedi: son çeyrek %3,2, geçen yılın aynı çeyreği %7,3
- ⚠ Serbest nakit negatif: -111 mn TL (FCF verimi -%7,7), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

**EGEPO** · İlaç ve Sağlık · A Erken normalleşme · PD 1,8 mlr TL · hacim 16,7 mn TL/gün · tarama skoru 2,0

- Kâr baskı altında: çekirdek marj %1,5, normal marj %14,6 (doluluk 0,10)
- Ucuz: marj normale dönerse FD/FVÖK 5,6 (bugünkü kârla 55,3)
- İş büyümüş: USD ciro tarihsel medyanın 2,05 katı
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,78, 2024 ortasından beri medyanı 2,33
- ⚠ Dip görülmedi: son çeyrek -%20,6, geçen yılın aynı çeyreği %3,1
- ⚠ Serbest nakit negatif: -75 mn TL (FCF verimi -%4,3), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 16,7 mn TL

**TLMAN** · Ulaştırma · A Erken normalleşme · PD 0,9 mlr TL · hacim 4,9 mn TL/gün · tarama skoru 1,5

- Kâr baskı altında: çekirdek marj %1,6, normal marj %50,1 (doluluk 0,03)
- Ucuz: marj normale dönerse FD/FVÖK 1,2 (bugünkü kârla 38,2)
- İş büyümüş: USD ciro tarihsel medyanın 1,49 katı
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,43, 2024 ortasından beri medyanı 1,28
- ⚠ Dip görülmedi: son çeyrek -%13,9, geçen yılın aynı çeyreği %14,9
- ⚠ Serbest nakit negatif: -417 mn TL (FCF verimi -%46,0), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Çok sığ: medyan günlük hacim 4,9 mn TL, pozisyon girip çıkmak zor

**MEGAP** · Kimya ve Plastik · A Erken normalleşme · PD 0,2 mlr TL · hacim 0,6 mn TL/gün · tarama skoru 1,5

- Kâr baskı altında: çekirdek marj %3,7, normal marj %8,0 (doluluk 0,46)
- Ucuz: marj normale dönerse FD/FVÖK 1,9 (bugünkü kârla 4,2)
- İş büyümüş: USD ciro tarihsel medyanın 2,41 katı
- Fiyatlanmamış: PD/DD 0,10, 2024 ortasından beri medyanı 0,35
- ⚠ Nakit akış verisi yok
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Çok sığ: medyan günlük hacim 0,6 mn TL, pozisyon girip çıkmak zor

**TUKAS** · Gıda ve İçecek · A Erken normalleşme · PD 8,1 mlr TL · hacim 107,8 mn TL/gün · tarama skoru 1,5

- Kâr baskı altında: çekirdek marj %13,0, normal marj %21,6 (doluluk 0,60)
- Ucuz: marj normale dönerse FD/FVÖK 5,9 (bugünkü kârla 9,8)
- İş büyümüş: USD ciro tarihsel medyanın 1,74 katı
- Serbest nakit 1.168 mn TL
- Fiyatlanmamış: PD/DD 0,39, 2024 ortasından beri medyanı 0,85
- ⚠ Dip görülmedi: son çeyrek %12,1, geçen yılın aynı çeyreği %20,6
- ⚠ Net borç / FVÖK 2,6: yüksek tarafta
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -773 mn TL
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**SODSN** · Kimya ve Plastik · A Erken normalleşme · PD 0,6 mlr TL · hacim 0,3 mn TL/gün · tarama skoru 1,5

- Kâr baskı altında: çekirdek marj -%11,1, normal marj %22,7 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 8,0 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 3,29, 2024 ortasından beri medyanı 8,12
- ⚠ Dip görülmedi: son çeyrek -%2,1, geçen yılın aynı çeyreği %11,4
- ⚠ Nakit akış verisi yok
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Çok sığ: medyan günlük hacim 0,3 mn TL, pozisyon girip çıkmak zor

**GESAN** · Enerji Teknolojileri · A Erken normalleşme · PD 11,8 mlr TL · hacim 266,7 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj %15,9, normal marj %26,6 (doluluk 0,60)
- Ucuz: marj normale dönerse FD/FVÖK 2,8 (bugünkü kârla 4,6)
- İş büyümüş: USD ciro tarihsel medyanın 2,11 katı
- Fiyatlanmamış: PD/DD 0,65, 2024 ortasından beri medyanı 2,02
- ⚠ Dip görülmedi: son çeyrek %11,0, geçen yılın aynı çeyreği %18,3
- ⚠ Serbest nakit negatif: -4.923 mn TL (FCF verimi -%41,6), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**KOPOL** · Kimya ve Plastik · A Erken normalleşme · PD 3,2 mlr TL · hacim 17,4 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj %7,7, normal marj %16,7 (doluluk 0,46)
- Ucuz: marj normale dönerse FD/FVÖK 5,2 (bugünkü kârla 11,2)
- Fiyatlanmamış: PD/DD 0,53, 2024 ortasından beri medyanı 1,79
- ⚠ Dip görülmedi: son çeyrek %7,3, geçen yılın aynı çeyreği %17,4
- ⚠ Net borç / FVÖK 2,3: yüksek tarafta
- ⚠ Serbest nakit negatif: -463 mn TL (FCF verimi -%14,6), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 17,4 mn TL

**BOBET** · Taş, Toprak, Çimento · A Erken normalleşme · PD 5,2 mlr TL · hacim 16,7 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj -%7,0, normal marj %8,5 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 5,3 (bugünkü kârla hesaplanamaz, kâr yok)
- İş büyümüş: USD ciro tarihsel medyanın 1,62 katı
- Bilanço sağlam: net borç / FVÖK 1,0
- Fiyatlanmamış: PD/DD 0,73, 2024 ortasından beri medyanı 1,16
- ⚠ Dip görülmedi: son çeyrek -%0,8, geçen yılın aynı çeyreği %1,8
- ⚠ Serbest nakit negatif: -1.581 mn TL (FCF verimi -%30,3), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 16,7 mn TL

**ANGEN** · İlaç ve Sağlık · A Erken normalleşme · PD 1,4 mlr TL · hacim 11,2 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj -%11,2, normal marj %40,9 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 5,3 (bugünkü kârla hesaplanamaz, kâr yok)
- Fiyatlanmamış: PD/DD 0,72, 2024 ortasından beri medyanı 1,54
- ⚠ Dip görülmedi: son çeyrek %1,2, geçen yılın aynı çeyreği %6,1
- ⚠ Serbest nakit negatif: -274 mn TL (FCF verimi -%19,5), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 11,2 mn TL

**TMPOL** · Kimya ve Plastik · A Erken normalleşme · PD 0,9 mlr TL · hacim 107,5 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj %7,5, normal marj %12,4 (doluluk 0,61)
- Ucuz: marj normale dönerse FD/FVÖK 5,8 (bugünkü kârla 9,6)
- İş büyümüş: USD ciro tarihsel medyanın 1,65 katı
- Fiyatlanmamış: PD/DD 0,90, 2024 ortasından beri medyanı 2,03
- ⚠ Serbest nakit negatif: -24 mn TL (FCF verimi -%2,7), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**MAKTK** · Metal Eşya ve Makine · A Erken normalleşme · PD 1,0 mlr TL · hacim 9,9 mn TL/gün · tarama skoru 1,0

- Kâr baskı altında: çekirdek marj %3,4, normal marj %17,6 (doluluk 0,20)
- Ucuz: marj normale dönerse FD/FVÖK 5,9 (bugünkü kârla 30,2)
- İş büyümüş: USD ciro tarihsel medyanın 1,59 katı
- Bilanço sağlam: net borç / FVÖK 0,9
- Fiyatlanmamış: PD/DD 0,46, 2024 ortasından beri medyanı 1,56
- ⚠ Dip görülmedi: son çeyrek %5,9, geçen yılın aynı çeyreği %11,1
- ⚠ Serbest nakit negatif: -367 mn TL (FCF verimi -%37,3), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 9,9 mn TL

**IHEVA** · Dayanıklı Tüketim Ürünleri · A Erken normalleşme · PD 0,5 mlr TL · hacim 1,8 mn TL/gün · tarama skoru 0,5

- Kâr baskı altında: çekirdek marj %4,6, normal marj %9,3 (doluluk 0,50)
- Ucuz: marj normale dönerse FD/FVÖK 3,0 (bugünkü kârla 6,1)
- İş büyümüş: USD ciro tarihsel medyanın 1,44 katı
- Fiyatlanmamış: PD/DD 0,23, 2024 ortasından beri medyanı 0,47
- ⚠ Dip görülmedi: son çeyrek %0,4, geçen yılın aynı çeyreği %6,4
- ⚠ Serbest nakit negatif: -495 mn TL (FCF verimi -%91,1), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Çok sığ: medyan günlük hacim 1,8 mn TL, pozisyon girip çıkmak zor

**GWIND** · Enerji Üretim ve Dağıtım · A Erken normalleşme · PD 9,5 mlr TL · hacim 32,4 mn TL/gün · tarama skoru 0,5

- Kâr baskı altında: çekirdek marj %23,8, normal marj %62,6 (doluluk 0,38)
- Ucuz: marj normale dönerse FD/FVÖK 6,9 (bugünkü kârla 18,1)
- Fiyatlanmamış: PD/DD 0,49, 2024 ortasından beri medyanı 1,08
- ⚠ Dip görülmedi: son çeyrek %36,6, geçen yılın aynı çeyreği %44,4
- ⚠ USD ciro tarihsel medyanın 0,88 katı: hafif küçülme
- ⚠ Serbest nakit negatif: -1.010 mn TL (FCF verimi -%10,7), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

### C. Yapısal büyüme: marj normalin belirgin üstünde, hâlâ ucuz (9 şirket)

**AFYON** · Taş, Toprak, Çimento · C Yapısal büyüme · PD 4,0 mlr TL · hacim 15,2 mn TL/gün · tarama skoru 5,0

- Marj genişlemiş: çekirdek marj %16,1, 6 yıllık medyan %12,5 (1,3 kat)
- Yavaşlama yok: son çeyrek %24,4, geçen yılın aynı çeyreği %22,8
- Ucuz: bugünkü kârla FD/FVÖK 3,3
- İş büyümüş: USD ciro tarihsel medyanın 2,29 katı
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 1.327 mn TL (FCF verimi %33,1), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,46, 2024 ortasından beri medyanı 0,76
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 15,2 mn TL

**EGGUB** · Kimya ve Plastik · C Yapısal büyüme · PD 7,2 mlr TL · hacim 38,1 mn TL/gün · tarama skoru 5,0

- Marj genişlemiş: çekirdek marj %39,2, 6 yıllık medyan %19,7 (2,0 kat)
- Yavaşlama yok: son çeyrek %24,2, geçen yılın aynı çeyreği %10,7
- Ucuz: bugünkü kârla FD/FVÖK 3,8
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 442 mn TL (FCF verimi %6,1), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,68, 2024 ortasından beri medyanı 1,14
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı

**VBTYZ** · Bilişim ve Yazılım · C Yapısal büyüme · PD 1,9 mlr TL · hacim 19,8 mn TL/gün · tarama skoru 5,0

- Marj genişlemiş: çekirdek marj %14,3, 6 yıllık medyan %8,8 (1,6 kat)
- Yavaşlama yok: son çeyrek %19,9, geçen yılın aynı çeyreği -%24,8
- Ucuz: bugünkü kârla FD/FVÖK 4,4
- İş büyümüş: USD ciro tarihsel medyanın 1,96 katı
- Bilanço sağlam: net borç / FVÖK 0,9
- Nakit üretiyor: yatırım ve kira sonrası 337 mn TL (FCF verimi %17,4), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 1,60, 2024 ortasından beri medyanı 2,90
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 19,8 mn TL

**EGPRO** · Kimya ve Plastik · C Yapısal büyüme · PD 16,3 mlr TL · hacim 17,4 mn TL/gün · tarama skoru 4,0

- Marj genişlemiş: çekirdek marj %22,1, 6 yıllık medyan %16,0 (1,4 kat)
- Yavaşlama yok: son çeyrek %26,0, geçen yılın aynı çeyreği %15,7
- Ucuz: bugünkü kârla FD/FVÖK 4,5
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 1.257 mn TL (FCF verimi %7,7), işletme sermayesi katkısı olmadan da pozitif
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı
- ⚠ Sığ: medyan günlük hacim 17,4 mn TL

**TGSAS** · Toptan ve Perakende Ticaret · C Yapısal büyüme · PD 1,4 mlr TL · hacim 92,0 mn TL/gün · tarama skoru 4,0

- Marj genişlemiş: çekirdek marj %58,7, 6 yıllık medyan %46,7 (1,3 kat)
- Yavaşlama yok: son çeyrek %46,7, geçen yılın aynı çeyreği %26,3
- Ucuz: bugünkü kârla FD/FVÖK 7,4
- İş büyümüş: USD ciro tarihsel medyanın 1,69 katı
- Bilanço sağlam: net nakit
- Nakit üretiyor: yatırım ve kira sonrası 28 mn TL (FCF verimi %1,9), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 3,32, 2024 ortasından beri medyanı 6,19
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı

**YEOTK** · Enerji Teknolojileri · C Yapısal büyüme · PD 18,2 mlr TL · hacim 281,9 mn TL/gün · tarama skoru 3,5

- Marj genişlemiş: çekirdek marj %23,7, 6 yıllık medyan %17,3 (1,4 kat)
- Yavaşlama yok: son çeyrek %21,9, geçen yılın aynı çeyreği %18,7
- Ucuz: bugünkü kârla FD/FVÖK 4,0
- İş büyümüş: USD ciro tarihsel medyanın 6,55 katı
- Bilanço sağlam: net borç / FVÖK 0,9
- Serbest nakit 49 mn TL
- Fiyatlanmamış: PD/DD 2,81, 2024 ortasından beri medyanı 5,73
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı
- ⚠ Nakit işletme sermayesi katkısına bağlı: katkı çıkınca -1.561 mn TL
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**ENJSA** · Enerji Üretim ve Dağıtım · C Yapısal büyüme · PD 123,8 mlr TL · hacim 335,7 mn TL/gün · tarama skoru 3,0

- Marj genişlemiş: çekirdek marj %17,9, 6 yıllık medyan %14,3 (1,3 kat)
- Yavaşlama yok: son çeyrek %18,1, geçen yılın aynı çeyreği %13,9
- Ucuz: bugünkü kârla FD/FVÖK 4,2
- İş büyümüş: USD ciro tarihsel medyanın 1,41 katı
- Nakit üretiyor: yatırım ve kira sonrası 45.018 mn TL (FCF verimi %36,4), işletme sermayesi katkısı olmadan da pozitif
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı

**KRPLS** · Ambalaj · C Yapısal büyüme · PD 2,0 mlr TL · hacim 25,2 mn TL/gün · tarama skoru 3,0

- Marj genişlemiş: çekirdek marj %14,4, 6 yıllık medyan %7,0 (2,1 kat)
- Yavaşlama yok: son çeyrek %11,7, geçen yılın aynı çeyreği %3,8
- Ucuz: bugünkü kârla FD/FVÖK 6,1
- Bilanço sağlam: net borç / FVÖK 0,4
- Nakit üretiyor: yatırım ve kira sonrası 277 mn TL (FCF verimi %13,9), işletme sermayesi katkısı olmadan da pozitif
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı

**GENIL** · İlaç ve Sağlık · C Yapısal büyüme · PD 18,8 mlr TL · hacim 247,7 mn TL/gün · tarama skoru 3,0

- Marj genişlemiş: çekirdek marj %13,0, 6 yıllık medyan %9,6 (1,4 kat)
- Yavaşlama yok: son çeyrek %18,6, geçen yılın aynı çeyreği %9,8
- Ucuz: bugünkü kârla FD/FVÖK 7,1
- İş büyümüş: USD ciro tarihsel medyanın 1,52 katı
- Nakit üretiyor: yatırım ve kira sonrası 1.577 mn TL (FCF verimi %8,4), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 1,36, 2024 ortasından beri medyanı 4,58
- ⚠ Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

### D. Değer tuzağı adayı: ucuz görünüyor ama iş küçülüyor (8 şirket)

**ZOREN** · Enerji Üretim ve Dağıtım · D Değer tuzağı adayı · PD 5,8 mlr TL · hacim 58,6 mn TL/gün · tarama skoru 3,0

- ✖ Taramada elenme nedeni: borç yüksek, normal kârla bile pahalı
- Kâr baskı altında: çekirdek marj -%4,7, normal marj %12,6 (çekirdek faaliyet zararda)
- Pahalı: marj normale dönerse FD/FVÖK 14,9 (bugünkü kârla hesaplanamaz, kâr yok)
- Nakit üretiyor: yatırım ve kira sonrası 2.263 mn TL (FCF verimi %39,0), işletme sermayesi katkısı olmadan da pozitif
- Fiyatlanmamış: PD/DD 0,09, 2024 ortasından beri medyanı 0,26
- ⚠ Dip görülmedi: son çeyrek %7,7, geçen yılın aynı çeyreği %20,7
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,57 katı
- ⚠ Net borç / FVÖK 13,6: yüksek tarafta

**GIPTA** · İmalat · D Değer tuzağı adayı · PD 3,0 mlr TL · hacim 44,6 mn TL/gün · tarama skoru 2,0

- Kâr baskı altında: çekirdek marj -%6,0, normal marj %11,7 (çekirdek faaliyet zararda)
- Ucuz: marj normale dönerse FD/FVÖK 9,5 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,77, 2024 ortasından beri medyanı 2,55
- ⚠ Dip görülmedi: son çeyrek %9,5, geçen yılın aynı çeyreği %23,4
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,58 katı
- ⚠ Serbest nakit negatif: -272 mn TL (FCF verimi -%9,2), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**AKSUE** · Enerji Üretim ve Dağıtım · D Değer tuzağı adayı · PD 1,0 mlr TL · hacim 23,9 mn TL/gün · tarama skoru 2,0

- ✖ Taramada elenme nedeni: normal kârla bile pahalı
- Kâr baskı altında: çekirdek marj -%59,1, normal marj %43,7 (çekirdek faaliyet zararda)
- Pahalı: marj normale dönerse FD/FVÖK 32,8 (bugünkü kârla hesaplanamaz, kâr yok)
- Bilanço sağlam: net nakit
- Fiyatlanmamış: PD/DD 0,83, 2024 ortasından beri medyanı 1,69
- ⚠ Dip görülmedi: son çeyrek -%49,7, geçen yılın aynı çeyreği %26,6
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,70 katı
- ⚠ Serbest nakit negatif: -29 mn TL (FCF verimi -%2,9), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

**ZEDUR** · Enerji Üretim ve Dağıtım · D Değer tuzağı adayı · PD 0,6 mlr TL · hacim 3,4 mn TL/gün · tarama skoru 1,0

- ✖ Taramada elenme nedeni: borç yüksek, normal kârla bile pahalı
- Kâr baskı altında: çekirdek marj -%42,6, normal marj %17,7 (çekirdek faaliyet zararda)
- Son çeyrek (%19,0) son 12 ayın üstünde, ama geçen yılın aynı çeyreğini (%3,8) geçemedi
- Pahalı: marj normale dönerse FD/FVÖK 46,8 (bugünkü kârla hesaplanamaz, kâr yok)
- Fiyatlanmamış: PD/DD 0,23, 2024 ortasından beri medyanı 0,71
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,70 katı
- ⚠ Net borç / FVÖK 21,3: yüksek tarafta
- ⚠ Serbest nakit negatif: -92 mn TL (FCF verimi -%14,4), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Çok sığ: medyan günlük hacim 3,4 mn TL, pozisyon girip çıkmak zor

**VESBE** · Dayanıklı Tüketim Ürünleri · D Değer tuzağı adayı · PD 5,0 mlr TL · hacim 19,9 mn TL/gün · tarama skoru 0,5

- ✖ Taramada elenme nedeni: borç yüksek
- Kâr baskı altında: çekirdek marj -%6,2, normal marj %10,9 (çekirdek faaliyet zararda)
- Son çeyrek (%3,5) son 12 ayın üstünde, ama geçen yılın aynı çeyreğini (-%0,8) geçemedi
- Ucuz: marj normale dönerse FD/FVÖK 6,9 (bugünkü kârla hesaplanamaz, kâr yok)
- Fiyatlanmamış: PD/DD 0,12, 2024 ortasından beri medyanı 0,42
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,66 katı
- ⚠ Net borç / FVÖK 6,1: yüksek tarafta
- ⚠ Serbest nakit negatif: -8.154 mn TL (FCF verimi -%161,8), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Sığ: medyan günlük hacim 19,9 mn TL

**LIDER** · Servis Taşımacılığı ve Araç Kiralama · D Değer tuzağı adayı · PD 4,2 mlr TL · hacim 138,5 mn TL/gün · tarama skoru 0,5

- Kâr baskı altında: çekirdek marj -%0,9, normal marj %38,2 (çekirdek faaliyet zararda)
- Son çeyrek (%4,9) son 12 ayın üstünde, ama geçen yılın aynı çeyreğini (%0,4) geçemedi
- Ucuz: marj normale dönerse FD/FVÖK 7,9 (bugünkü kârla hesaplanamaz, kâr yok)
- Fiyatlanmamış: PD/DD 1,65, 2024 ortasından beri medyanı 4,93
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,71 katı
- ⚠ Net borç / FVÖK 2,1: yüksek tarafta
- ⚠ Serbest nakit negatif: -3.217 mn TL (FCF verimi -%76,9), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir

**ARTMS** · Tekstil, Giyim ve Deri · D Değer tuzağı adayı · PD 1,8 mlr TL · hacim 12,7 mn TL/gün · tarama skoru 1,0 · ortam -1 (sektör) · toplam 0,0

- 🧭 Ortam: Reel TL değerlenmesi ve zayıf Avrupa talebi; toparlanmada en sınırlı kazanan sektörlerden
- ✖ Taramada elenme nedeni: borç yüksek, normal kârla bile pahalı
- Kâr baskı altında: çekirdek marj -%3,3, normal marj %15,1 (çekirdek faaliyet zararda)
- Pahalı: marj normale dönerse FD/FVÖK 28,9 (bugünkü kârla hesaplanamaz, kâr yok)
- Fiyatlanmamış: PD/DD 0,64, 2024 ortasından beri medyanı 1,26
- ⚠ Dip görülmedi: son çeyrek -%5,4, geçen yılın aynı çeyreği -%2,2
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,39 katı
- ⚠ Net borç / FVÖK 6,1: yüksek tarafta
- ⚠ Serbest nakit negatif: -246 mn TL (FCF verimi -%14,1), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli
- ⚠ Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir
- ⚠ Sığ: medyan günlük hacim 12,7 mn TL

**VESTL** · Dayanıklı Tüketim Ürünleri · D Değer tuzağı adayı · PD 4,2 mlr TL · hacim 99,5 mn TL/gün · tarama skoru -1,0

- ✖ Taramada elenme nedeni: borç yüksek, normal kârla bile pahalı
- Kâr baskı altında: çekirdek marj -%13,2, normal marj %10,7 (çekirdek faaliyet zararda)
- Pahalı: marj normale dönerse FD/FVÖK 11,5 (bugünkü kârla hesaplanamaz, kâr yok)
- ⚠ Dip görülmedi: son çeyrek -%5,8, geçen yılın aynı çeyreği -%3,6
- ⚠ İş küçülüyor: USD ciro tarihsel medyanın 0,60 katı
- ⚠ Net borç / FVÖK 11,2: yüksek tarafta
- ⚠ Serbest nakit negatif: -34.183 mn TL (FCF verimi -%821,8), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli

### Bilanço veya değerleme nedeniyle elenenler (50 şirket)

_Marj kriterini geçtiler, filtreye takıldılar. Ortamı lehte görüyorsan ortam.csv'ye +1 yaz, "Ortam fırsatı" bölümüne taşınırlar._

| Kod | Sektör | Grup | PD (mlr TL) | Elenme nedeni | TTM / normal marj | Son çeyrek / geçen yıl | Net borç/EBIT | FD/normal EBIT | FCF verimi |
|---|---|---|---|---|---|---|---|---|---|
| FMIZP | Otomotiv Yan Sanayi | B | 2,7 | normal kârla bile pahalı | %16,7 / %22,3 | %16,9 / %12,4 | -2,6 | 12,2 | %6,4 |
| DNISI | Kimya ve Plastik | B | 1,6 | normal kârla bile pahalı | %1,2 / %11,6 | %6,1 / -%3,5 | -1,0 | 18,9 | %2,9 |
| DURDO | Ambalaj | B | 2,3 | normal kârla bile pahalı | %2,1 / %10,5 | %7,7 / %6,7 | 2,9 | 10,1 | %6,4 |
| ARZUM | Dayanıklı Tüketim Ürünleri | B | 0,5 | borç yüksek | -%11,6 / %9,1 | %1,9 / -%13,7 | 3,6 | 4,9 | %91,8 |
| AYDEM | Enerji Üretim ve Dağıtım | B | 10,9 | borç yüksek | %12,8 / %33,4 | %23,7 / %18,2 | 4,3 | 6,4 | -%3,0 |
| BLUME | Turizm | B | 5,3 | normal kârla bile pahalı | %4,3 / %24,9 | %21,9 / %0,5 | 0,2 | 42,5 | -%1,9 |
| KATMR | Metal Eşya ve Makine | B | 2,4 | borç yüksek | %17,5 / %27,0 | %22,1 / %10,6 | 3,8 | 7,5 | -%24,7 |
| ORMA | Mobilya ve Dekorasyon | B | 3,0 | borç yüksek | %7,6 / %13,8 | %9,8 / %0,2 | 4,4 | 8,5 | - |
| ORCAY | Gıda ve İçecek | B | 0,3 | borç yüksek, normal kârla bile pahalı | %5,8 / %11,7 | %10,6 / %7,9 | 10,3 | 12,7 | -%200,7 |
| BFREN | Otomotiv Yan Sanayi | A | 10,9 | normal kârla bile pahalı | %4,5 / %9,6 | %3,5 / %10,8 | -0,9 | 31,6 | %3,5 |
| TATEN | Enerji Üretim ve Dağıtım | A | 3,6 | borç yüksek | %26,1 / %49,9 | %32,0 / %47,7 | 4,6 | 7,1 | %3,8 |
| AKFYE | Enerji Üretim ve Dağıtım | A | 18,9 | borç yüksek | %15,3 / %48,9 | %18,6 / %21,4 | 3,2 | 8,7 | %12,9 |
| ESEN | Enerji Üretim ve Dağıtım | A | 3,0 | borç yüksek, normal kârla bile pahalı | -%6,9 / %26,7 | %0,0 / %25,3 | 22,6 | 29,2 | %48,6 |
| NATEN | Enerji Üretim ve Dağıtım | A | 2,1 | borç yüksek, normal kârla bile pahalı | -%29,2 / %25,0 | -%9,6 / %3,4 | 24,6 | 29,5 | %41,9 |
| MAGEN | Enerji Üretim ve Dağıtım | A | 6,7 | borç yüksek, normal kârla bile pahalı | -%1,3 / %26,5 | %4,7 / %24,2 | 22,2 | 36,8 | %19,5 |
| GOODY | Otomotiv Yan Sanayi | A | 2,4 | PD/DD tarihinin üstünde | -%0,3 / %7,0 | -%0,5 / -%10,7 | 0,2 | 1,2 | %149,4 |
| DOKTA | Otomotiv Yan Sanayi | A | 4,1 | borç yüksek, normal kârla bile pahalı | %4,0 / %7,5 | %1,9 / %7,2 | 7,0 | 10,3 | %19,8 |
| HATSN | İmalat | A | 5,3 | normal kârla bile pahalı | -%28,0 / %13,3 | -%25,0 / %0,6 | 0,6 | 10,5 | %4,1 |
| LUKSK | Tekstil, Giyim ve Deri | A | 1,2 | normal kârla bile pahalı | -%8,5 / %18,8 | -%14,7 / -%16,7 | 0,3 | 10,7 | %5,6 |
| BAGFS | Kimya ve Plastik | A | 1,8 | borç yüksek, normal kârla bile pahalı | %2,1 / %12,1 | -%4,8 / %4,4 | 8,7 | 11,1 | %80,6 |
| SNPAM | Tekstil, Giyim ve Deri | A | 5,3 | normal kârla bile pahalı | -%12,8 / %22,1 | -%1,1 / %16,2 | -0,5 | 26,3 | %4,3 |
| SONME | Tekstil, Giyim ve Deri | A | 6,3 | normal kârla bile pahalı | %49,4 / %79,2 | %47,5 / %68,4 | -3,7 | 113,1 | %0,4 |
| AKSA | Kimya ve Plastik | A | 38,6 | borç yüksek, normal kârla bile pahalı | %6,6 / %13,1 | %2,4 / -%0,1 | 3,8 | 10,3 | %19,1 |
| AVOD | Gıda ve İçecek | A | 0,4 | borç yüksek | -%0,6 / %8,5 | -%1,6 / -%5,3 | 5,5 | 8,1 | %137,6 |
| SANFM | Kimya ve Plastik | A | 2,3 | borç yüksek, normal kârla bile pahalı | -%2,1 / %8,9 | %9,2 / %13,0 | 4,9 | 22,8 | %0,8 |
| KSTUR | Turizm | A | 5,5 | normal kârla bile pahalı | %25,3 / %43,3 | -%73,9 / -%5,8 | -0,9 | 23,8 | - |
| ECILC | İlaç ve Sağlık | A | 29,6 | normal kârla bile pahalı | -%6,7 / %8,1 | -%3,4 / -%5,2 | 2,1 | 34,9 | -%1,5 |
| DARDL | Gıda ve İçecek | A | 1,9 | borç yüksek | %1,8 / %9,6 | %1,1 / -%1,8 | 3,8 | 5,0 | -%38,1 |
| KRVGD | Gıda ve İçecek | A | 3,0 | borç yüksek | %3,2 / %7,5 | -%0,6 / %5,9 | 4,2 | 6,7 | -%9,5 |
| SISE | Cam, Seramik, Porselen | A | 94,3 | borç yüksek | -%2,4 / %13,2 | -%0,9 / %6,2 | 4,3 | 7,0 | -%17,2 |
| KONTR | Enerji Teknolojileri | A | 2,3 | borç yüksek | -%9,7 / %13,4 | -%79,4 / %4,1 | 6,3 | 7,4 | - |
| SDTTR | Savunma | A | 6,2 | normal kârla bile pahalı | -%1,4 / %26,2 | -%31,7 / %30,5 | 1,1 | 10,3 | -%3,9 |
| PARSN | Otomotiv Yan Sanayi | A | 3,5 | borç yüksek, normal kârla bile pahalı | -%11,6 / %11,6 | -%14,9 / -%11,8 | 8,0 | 12,9 | -%6,8 |
| TARKM | Kimya ve Plastik | A | 6,3 | normal kârla bile pahalı | %12,6 / %19,8 | %10,1 / %13,6 | 2,2 | 13,6 | -%9,6 |
| SASA | Kimya ve Plastik | A | 67,2 | borç yüksek, normal kârla bile pahalı | %4,7 / %13,5 | %3,3 / %1,5 | 11,9 | 17,9 | -%11,5 |
| ADEL | İmalat | A | 4,6 | borç yüksek, normal kârla bile pahalı | -%0,4 / %10,9 | %7,7 / %8,9 | 9,6 | 23,4 | -%8,1 |
| USAK | Cam, Seramik, Porselen | A | 0,8 | borç yüksek | %6,2 / %14,0 | %0,9 / %21,3 | 3,2 | 4,2 | -%254,9 |
| MANAS | Enerji Üretim ve Dağıtım | A | 1,5 | borç yüksek, normal kârla bile pahalı, PD/DD tarihinin üstünde | -%53,2 / %18,7 | -%143,7 / -%46,9 | 7,8 | 25,8 | %25,0 |
| YYLGD | Gıda ve İçecek | A | 6,3 | borç yüksek | %6,3 / %11,0 | %0,1 / %9,2 | 5,2 | 7,2 | -%62,0 |
| HKTM | Metal Eşya ve Makine | A | 1,4 | borç yüksek, normal kârla bile pahalı | -%5,8 / %7,1 | -%13,7 / %43,8 | 4,6 | 24,3 | -%12,9 |
| ISSEN | Kimya ve Plastik | A | 1,6 | borç yüksek | %5,3 / %18,9 | %12,1 / %22,9 | 3,9 | 5,6 | -%75,8 |
| BARMA | Ambalaj | A | 1,0 | borç yüksek, normal kârla bile pahalı | %5,0 / %16,6 | %2,9 / %9,5 | 9,6 | 10,9 | -%39,6 |
| KLSYN | Mobilya ve Dekorasyon | A | 6,2 | normal kârla bile pahalı, PD/DD tarihinin üstünde | %4,9 / %23,3 | -%2,2 / %1,5 | 1,7 | 12,4 | -%10,9 |
| MRSHL | Kimya ve Plastik | C | 10,9 | pahalı | %10,4 / %7,6 | %4,2 / %2,7 | 0,7 | 27,7 | %1,8 |
| GSDDE | Ulaştırma | C | 1,3 | serbest nakit negatif | %31,0 / %8,8 | %30,0 / %20,3 | -4,7 | 5,7 | -%3,1 |
| TUREX | Servis Taşımacılığı ve Araç Kiralama | C | 4,3 | serbest nakit negatif | %19,0 / %11,8 | %16,3 / %14,2 | -0,1 | 3,6 | -%6,4 |
| YAPRK | Tarım, Hayvancılık, Balıkçılık | C | 1,9 | serbest nakit negatif | %72,5 / %23,2 | %65,2 / -%6,7 | -0,7 | 23,4 | -%5,8 |
| ISKPL | Kimya ve Plastik | C | 3,8 | borç yüksek, pahalı, serbest nakit negatif | %15,2 / %11,9 | %12,0 / %6,1 | 3,9 | 13,6 | -%4,4 |
| KRONT | Haberleşme | C | 3,3 | pahalı, serbest nakit negatif | %24,0 / %3,3 | %21,1 / %8,3 | -0,3 | 137,2 | -%1,4 |
| SMRTG | Enerji Teknolojileri | C | 6,0 | borç yüksek, serbest nakit negatif | %16,9 / %11,6 | %18,3 / %12,3 | 5,1 | 10,8 | -%49,5 |
