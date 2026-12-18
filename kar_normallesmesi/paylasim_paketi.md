# Kâr Normalleşmesi Taraması: paylaşım paketi

Tarih: 18.12.2026 · Veri: Fintables (EVO), son dönem 2026/9 · Evren: finansal olmayan BIST şirketleri

Bu dosya dört parçayı bir araya getirir:

1. Metodoloji
2. Sonuç listesi (34 şirket)
3. Hesaplama kodu (SQL)
4. Geriye dönük test (Kadirhan Öztürk'ün bilinen BIST kararları)

Tarama yatırım tavsiyesi değildir; araştırılacak aday listesi üretir.

---

## 1. Metodoloji
Kadirhan Öztürk'ün BIST tezinden türetildi: *"Türkiye'de fırsat düşük F/K'da değil;
ekonomik koşullar normalleşirse kârı çok hızlı büyüyebilecek şirketlerde."*

Aranan şirket: **geçmişte iyi para kazanmış, işi küçülmemiş, kârı şu an geçici
olarak baskı altında, bilançosu kötü dönemi taşıyabilecek ve piyasanın henüz
normalleşmeyi fiyatlamadığı** şirket.

### Veri ve çalıştırma

- Kaynak: Fintables (EVO MCP, `veri_sorgula`). Sorgu: [`tarama.sql`](tarama.sql)
- Bu tarama **GitHub Actions'ta çalışmıyor**. yfinance'te 6 yıllık çeyreklik
  gelir tablosu verisi yok. Claude oturumunda EVO aracıyla çalıştırılıyor.
  Sonuçlar `results/kar_normallesmesi/<TARİH>.csv` ve `latest.csv` dosyalarına yazılıyor.
- Bilançolar çeyreklik geldiği için tarama ayda bir, ya da bilanço sezonundan
  sonra çalıştırılırsa yeterli.

### Tanımlar

**Çekirdek faaliyet kârı** = Brüt Kâr − Genel Yönetim − Pazarlama/Satış/Dağıtım − Ar-Ge

"Faaliyet Kârı" kalemi kullanılmadı. Türkiye'de bu kalem *diğer faaliyet
gelirleri* içindeki kur farkı ve vade farkı yüzünden çok oynak. FAVÖK geçmişi de
veritabanında 2021 sonundan başlıyor.

Bütün marjlar **TTM** (son 12 ay) bazında hesaplanıyor.

**Normal marj** iki medyandan düşük olanı:
1. Son 4 çeyrek hariç önceki 24 çeyreğin medyanı (yaklaşık 6 yıl)
2. 2018–2020 medyanı

İkinci medyanın amacı şu: 2021–2023 arasında enflasyon muhasebesi (TMS 29)
uygulanmadan raporlanan marjlar, ucuz stokların getirdiği kazançlarla şişti. Bu
dönemi "normal" saymak, normalleşme potansiyelini olduğundan büyük gösterir.

### Filtreler

| # | Koşul | Eşik | Anlamı |
|---|---|---|---|
| 1 | Normal marj | ≥ %7 | Geçmişte gerçekten para kazanan iş |
| 2 | Pozitif marjlı dönem oranı | ≥ %80 | Tek seferlik iyi yıl değil, istikrar |
| 3 | Güncel TTM marj / normal marj | ≤ 0,65 | Kâr baskı altında |
| 4 | USD TTM ciro / tarihsel medyan | ≥ 0,85 | İş küçülmemiş (pazar konumunun yaklaşık göstergesi) |
| 5 | Net borç / normalize çekirdek FVÖK | ≤ 3 | Kötü dönemi atlatabilir |
| 6 | Normalize FD/FVÖK | ≤ 10 | Normalleşme fiyatlanmamış |
| 7 | PD/DD / 2024-06 sonrası medyanı | ≤ 1,1 | Hisse henüz yeniden fiyatlanmamış |

Evrene girme koşulları: piyasa değeri ≥ 2 milyar TL; banka, sigorta, GYO,
holding, aracı kurum, leasing, faktoring ve benzeri sektörler hariç.

### Çıktı sütunları

| Sütun | Açıklama |
|---|---|
| `normal_marj` / `guncel_marj_ttm` | Çekirdek faaliyet marjı (%) |
| `marj_dolulugu` | Güncel marj / normal marj. 0,3 değeri marjın normalin %30'unda olduğunu gösterir |
| `donus_sinyali` | Son çeyrek marjı hem TTM marjdan hem geçen yılın aynı çeyreğinden yüksekse **EVET**. Toparlanmanın erken işareti |
| `fd_ebit_guncel` | Bugünkü kârla FD/FVÖK |
| `fd_ebit_normal` | Marj normale dönerse FD/FVÖK. **Sıralama bu sütuna göre** |
| `netborc_normal_ebit` | Negatif değer net nakit demek |

### Sınırlar: tarama aday üretir, karar vermez

Bu tarama Öztürk'ün listesindeki koşulların yalnızca sayılarla ölçülebilen
kısmını kontrol ediyor. Her aday için şu soruların elle cevaplanması gerekiyor:

1. **Marj neden düştü? Çekirdek soru.** Geçici bir sebep mi (talep döngüsü,
   kur, hammadde, sıkı para politikası), yoksa yapısal mı (Çin rekabeti, pazar
   kaybı, regülasyon)? Yapısal bir düşüş normal marjı geçersiz kılar. Bu
   durumdaki hisse bir değer tuzağıdır.
2. **Rekabet avantajı korunuyor mu?** USD ciro filtresi kaba bir gösterge.
   Pazar payı verisine ayrıca bakılmalı.
3. **Geçmiş marj gerçekten tekrarlanabilir mi?** Örneğin araç kiralama, çelik
   ve enerji şirketlerinin 2021–23 marjları emtia veya ikinci el fiyat
   döngüsünün tepesinden geliyor olabilir.
4. **PD/DD karşılaştırması:** TMS 29 geçişindeki yeniden değerlemeler bazı
   şirketlerde özkaynağı sıçratmış olabilir. Yani PD/DD'nin medyana göre düşük
   görünmesi her zaman ucuzluk anlamına gelmeyebilir.
5. **Likidite:** 2 milyar TL piyasa değeri alt sınırı düşük. Pozisyon
   büyüklüğü için günlük işlem hacmine ayrıca bakılmalı.

---

## 2. Sonuç listesi (34 şirket, 18.12.2026)

Sıralama normalleşmiş FD/FAVÖK'e (`fd_ebit_normal`) göre, ucuzdan pahalıya. Marjlar yüzde, `pd_mlr_tl` milyar TL. Sütun tanımları 1. bölümdedir.

| kod | sektor | donem | pd_mlr_tl | marj_medyan_5y | marj_medyan_1820 | normal_marj | guncel_marj_ttm | son_ceyrek_marj | gy_ayni_ceyrek_marj | donus_sinyali | marj_dolulugu | usd_ciro_orani | fd_ebit_guncel | fd_ebit_normal | netborc_normal_ebit | pddd | pddd_medyan_24_26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ESCAR | Servis Taşımacılığı ve Araç Kiralama | 2026/9 | 4.3 | 48.0 | 35.8 | 48.0 | -18.2 | 2.0 | 5.0 | HAYIR | -0.38 | 1.84 | -4.1 | 1.6 | -0.3 | 0.77 | 3.47 |
| TEZOL | Kağıt ve Kağıt Ürünleri | 2026/9 | 3.0 | 14.5 | 22.8 | 14.5 | -0.5 | -0.3 | 5.2 | HAYIR | -0.03 | 1.03 | -55.6 | 1.8 | -1.6 | 0.44 | 1.49 |
| ELITE | Gıda ve İçecek | 2026/9 | 2.1 | 31.9 | 34.6 | 31.9 | 14.9 | 24.4 | 29.0 | HAYIR | 0.47 | 1.71 | 4.9 | 2.3 | 0.0 | 0.71 | 2.38 |
| KIMMR | Gıda Perakendeciliği | 2026/9 | 2.5 | 7.1 | 6.1 | 7.1 | 3.3 | 5.3 | 2.5 | EVET | 0.46 | 2.45 | 5.1 | 2.4 | 0.5 | 0.43 | 0.87 |
| DEVA | İlaç ve Sağlık | 2026/9 | 13.3 | 29.0 | 27.9 | 27.9 | 7.7 | 11.5 | -2.5 | EVET | 0.27 | 1.94 | 8.9 | 2.4 | 0.6 | 0.39 | 0.55 |
| ALKIM | Kimya ve Plastik | 2026/9 | 3.0 | 20.8 | 20.7 | 20.7 | 1.8 | 6.5 | -0.1 | EVET | 0.09 | 1.01 | 28.7 | 2.5 | 0.2 | 0.58 | 1.33 |
| AZTEK | Teknolojik Ürün Ticareti | 2026/9 | 2.0 | 12.3 | 14.3 | 12.3 | 0.8 | -0.1 | 4.6 | HAYIR | 0.07 | 1.05 | 41.9 | 2.7 | 1.2 | 1.12 | 2.23 |
| GESAN | Enerji Teknolojileri | 2026/9 | 11.9 | 26.6 | 19.0 | 26.6 | 15.9 | 11.0 | 18.3 | HAYIR | 0.60 | 2.11 | 4.7 | 2.8 | 1.1 | 0.66 | 2.02 |
| SUNTK | Tekstil, Giyim ve Deri | 2026/9 | 5.7 | 11.4 | 10.7 | 11.4 | 4.3 | 7.6 | 11.0 | HAYIR | 0.38 | 1.03 | 7.7 | 2.9 | -0.5 | 0.65 | 2.54 |
| VAKKO | Tekstil, Giyim ve Deri | 2026/9 | 6.5 | 12.9 | 10.8 | 10.8 | 1.6 | 2.2 | 6.2 | HAYIR | 0.15 | 2.24 | 22.4 | 3.3 | 0.8 | 0.60 | 1.14 |
| ODAS | Enerji Üretim ve Dağıtım | 2026/9 | 4.8 | 17.1 | 9.3 | 9.3 | -0.8 | 5.4 | 11.5 | HAYIR | -0.09 | 1.19 | -37.3 | 3.3 | -1.4 | 0.29 | 0.57 |
| YATAS | Mobilya ve Dekorasyon | 2026/9 | 2.8 | 12.0 | 12.8 | 12.0 | 3.5 | 3.4 | 5.5 | HAYIR | 0.29 | 1.79 | 11.5 | 3.3 | 2.5 | 0.20 | 0.55 |
| QUAGR | Cam, Seramik, Porselen | 2026/9 | 3.7 | 25.1 | 25.1 | 25.1 | 5.3 | 10.2 | 10.2 | HAYIR | 0.21 | 1.00 | 16.5 | 3.5 | 2.1 | 0.34 | 1.01 |
| ULKER | Gıda ve İçecek | 2026/9 | 21.6 | 16.4 | 14.3 | 14.3 | 9.1 | 5.0 | 15.3 | HAYIR | 0.63 | 1.82 | 5.6 | 3.6 | 2.4 | 0.40 | 1.05 |
| CANTE | Enerji Üretim ve Dağıtım | 2026/9 | 7.7 | 20.2 | 20.2 | 20.2 | -7.4 | -8.8 | 6.2 | HAYIR | -0.37 | 0.99 | -9.9 | 3.6 | -1.2 | 0.24 | 0.61 |
| CEMTS | Ana Metal | 2026/9 | 2.7 | 13.1 | 12.2 | 12.2 | 4.9 | 11.3 | 10.0 | EVET | 0.40 | 1.03 | 10.3 | 4.1 | 1.1 | 0.34 | 0.88 |
| EUREN | Enerji Üretim ve Dağıtım | 2026/9 | 4.3 | 12.2 | 5.7 | 12.2 | 4.6 | 3.4 | 10.0 | HAYIR | 0.38 | 1.45 | 11.5 | 4.3 | 0.8 | 0.34 | 1.37 |
| GOLTS | Taş, Toprak, Çimento | 2026/9 | 3.6 | 17.4 | 14.5 | 14.5 | 2.6 | 9.2 | 21.9 | HAYIR | 0.18 | 1.66 | 24.0 | 4.4 | 1.7 | 0.30 | 0.68 |
| TOASO | Otomotiv | 2026/9 | 143.6 | 9.7 | 9.3 | 9.3 | 1.7 | 1.9 | -0.2 | EVET | 0.18 | 2.64 | 26.4 | 4.7 | 1.2 | 1.97 | 2.19 |
| KOPOL | Kimya ve Plastik | 2026/9 | 3.2 | 16.7 | 8.3 | 16.7 | 7.7 | 7.3 | 17.4 | HAYIR | 0.46 | 0.97 | 11.2 | 5.2 | 2.3 | 0.53 | 1.79 |
| BOBET | Taş, Toprak, Çimento | 2026/9 | 5.3 | 8.5 | 8.7 | 8.5 | -7.0 | -0.8 | 1.8 | HAYIR | -0.82 | 1.62 | -6.5 | 5.4 | 1.0 | 0.74 | 1.16 |
| SUWEN | Tekstil, Giyim ve Deri | 2026/9 | 2.2 | 11.9 | 10.7 | 11.9 | 7.5 | 10.4 | 12.3 | HAYIR | 0.63 | 1.62 | 8.7 | 5.5 | 2.8 | 1.41 | 3.77 |
| KONKA | Kağıt ve Kağıt Ürünleri | 2026/9 | 2.4 | 11.6 | 14.1 | 11.6 | 3.7 | 10.3 | 5.8 | EVET | 0.32 | 0.91 | 17.8 | 5.7 | 0.0 | 0.25 | 0.73 |
| TUKAS | Gıda ve İçecek | 2026/9 | 7.9 | 22.2 | 21.6 | 21.6 | 13.0 | 12.1 | 20.6 | HAYIR | 0.60 | 1.74 | 9.6 | 5.8 | 2.6 | 0.38 | 0.85 |
| ALFAS | Enerji Teknolojileri | 2026/9 | 7.3 | 14.9 | 13.7 | 14.9 | 5.6 | -1.0 | 0.4 | HAYIR | 0.38 | 1.04 | 15.8 | 5.9 | 1.2 | 1.05 | 3.54 |
| JANTS | Otomotiv Yan Sanayi | 2026/9 | 6.8 | 14.4 | 14.9 | 14.4 | 3.1 | -0.5 | 1.1 | HAYIR | 0.21 | 1.23 | 28.8 | 6.1 | 0.4 | 0.75 | 2.53 |
| GWIND | Enerji Üretim ve Dağıtım | 2026/9 | 9.5 | 62.6 | 64.1 | 62.6 | 23.8 | 36.6 | 44.4 | HAYIR | 0.38 | 0.88 | 18.1 | 6.9 | 1.5 | 0.49 | 1.08 |
| BOSSA | Tekstil, Giyim ve Deri | 2026/9 | 5.9 | 15.5 | 20.3 | 15.5 | -0.4 | -6.7 | 3.6 | HAYIR | -0.02 | 0.93 | -290.4 | 6.9 | 1.7 | 0.45 | 0.94 |
| EGEEN | Otomotiv Yan Sanayi | 2026/9 | 12.9 | 32.2 | 34.3 | 32.2 | 7.8 | 20.5 | 7.7 | EVET | 0.24 | 0.91 | 29.0 | 7.1 | 0.0 | 1.29 | 3.56 |
| ALKA | Kağıt ve Kağıt Ürünleri | 2026/9 | 3.1 | 15.7 | 14.4 | 14.4 | 4.2 | 5.9 | 2.2 | EVET | 0.29 | 0.99 | 26.5 | 7.7 | 1.6 | 1.19 | 3.26 |
| ISDMR | Ana Metal | 2026/9 | 149.4 | 12.9 | 22.7 | 12.9 | 6.9 | 8.3 | 4.8 | EVET | 0.53 | 0.95 | 15.6 | 8.3 | -0.1 | 0.89 | 0.89 |
| TTRAK | Otomotiv | 2026/9 | 34.2 | 12.7 | 9.5 | 9.5 | -2.0 | 1.0 | 6.4 | HAYIR | -0.21 | 0.85 | -39.9 | 8.4 | 1.6 | 1.72 | 3.73 |
| AKCNS | Taş, Toprak, Çimento | 2026/9 | 28.8 | 11.0 | 10.6 | 10.6 | 5.5 | 12.4 | 10.4 | EVET | 0.52 | 1.91 | 16.3 | 8.4 | -0.1 | 0.95 | 1.52 |
| EREGL | Ana Metal | 2026/9 | 209.3 | 11.7 | 22.2 | 11.7 | 5.0 | 5.4 | 3.3 | EVET | 0.43 | 0.93 | 20.2 | 8.6 | 1.7 | 0.62 | 0.74 |

---

## 3. Hesaplama kodu (SQL)

Fintables EVO `veri_sorgula` aracında tek sorgu olarak çalışır.

```sql
-- ============================================================
-- KÂR NORMALLEŞMESİ TARAMASI  (v1 — 2026-12-18)
-- Kaynak: Fintables / EVO MCP (veri_sorgula aracı, salt okunur SQL)
-- Not: Bu sorgu GitHub Actions'ta çalışmaz (yfinance'te bu veri yok);
--      Claude oturumunda EVO aracıyla çalıştırılır. Yöntem: README.md
--
-- Ayarlanabilir eşikler (aşağıda geçtikleri yerler):
--   piyasa değeri        >= 2 milyar TL
--   normal marj          >= %7
--   tarihsel pozitif marj oranı >= %80
--   güncel marj          <= normal marjın %65'i
--   USD ciro             >= tarihsel medyan USD cironun %85'i
--   net borç             <= 3 x normalize çekirdek FVÖK
--   normalize FD/FVÖK    <= 10
--   PD/DD                <= 2024-06 sonrası medyan PD/DD'nin 1,1 katı
-- ============================================================
WITH evren AS (
  SELECT h.hisse_senedi_kodu kod, h.piyasa_degeri pd, s.baslik sektor
  FROM hisse_senetleri h JOIN sektorler s ON s.id = h.sektor_id
  -- Banka, sigorta, GYO, holding, aracı kurum, leasing, faktoring, spor,
  -- emeklilik, MKYO, GSYO, varlık yönetimi, tasarruf finansman hariç
  WHERE h.sektor_id NOT IN (3,4,6,23,24,25,26,27,33,35,36,39,49)
    AND h.piyasa_degeri >= 2000000000
),
g AS (  -- Her dönem için TTM satış ve çekirdek faaliyet kârı
  SELECT k.hisse_senedi_kodu kod, k.yil, k.ay,
    SUM(CASE WHEN k.kalem = 'Satış Gelirleri' THEN k.try_ttm END) satis_try,
    SUM(CASE WHEN k.kalem = 'Satış Gelirleri' THEN k.usd_ttm END) satis_usd,
    SUM(CASE WHEN k.kalem IN ('Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)',
        'Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)')
        THEN k.try_ttm END) cekirdek_try,
    SUM(CASE WHEN k.kalem = 'Satış Gelirleri' THEN k.try_ceyreklik END) satis_q,
    SUM(CASE WHEN k.kalem IN ('Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)',
        'Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)')
        THEN k.try_ceyreklik END) cekirdek_q
  FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri k
  JOIN evren e ON e.kod = k.hisse_senedi_kodu
  WHERE k.yil >= 2018
    AND k.kalem IN ('Satış Gelirleri','Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)',
        'Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)')
  GROUP BY k.hisse_senedi_kodu, k.yil, k.ay
),
g2 AS (
  SELECT *, cekirdek_try::numeric / NULLIF(satis_try,0) marj,
         cekirdek_q::numeric / NULLIF(satis_q,0) marj_q,
         ROW_NUMBER() OVER (PARTITION BY kod ORDER BY yil DESC, ay DESC) rn
  FROM g WHERE satis_try > 0
),
tarihsel AS (  -- Son 4 çeyrek HARİÇ önceki 24 çeyrek (~6 yıl)
  SELECT kod,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY marj) med_marj,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY satis_usd) med_satis_usd,
    COUNT(*) n_donem,
    SUM(CASE WHEN marj > 0 THEN 1 ELSE 0 END)::numeric / COUNT(*) pozitif_oran
  FROM g2 WHERE rn BETWEEN 5 AND 28 GROUP BY kod
),
eski AS (  -- Enflasyon muhasebesi öncesi / yüksek enflasyon öncesi referans
  SELECT kod, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY marj) med_marj_1820, COUNT(*) n_eski
  FROM g2 WHERE yil BETWEEN 2018 AND 2020 GROUP BY kod
),
son AS (
  SELECT a.kod, a.yil, a.ay, a.satis_try, a.satis_usd, a.marj guncel_marj,
         a.marj_q son_ceyrek_marj, b.marj_q gecen_yil_ayni_ceyrek_marj
  FROM g2 a LEFT JOIN g2 b ON b.kod = a.kod AND b.rn = 5
  WHERE a.rn = 1
),
borc AS (
  SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu kod, try_donemsel net_borc
  FROM hisse_finansal_tablolari_bilanco_kalemleri
  WHERE kalem = 'Net Borç' AND yil >= 2026
  ORDER BY hisse_senedi_kodu, yil DESC, ay DESC
),
pd_gecmis AS (  -- TMS 29 sonrası karşılaştırılabilir PD/DD geçmişi
  SELECT hisse_senedi_kodu kod, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY pddd) med_pddd
  FROM hisse_senedi_tarihsel_carpanlar
  WHERE tarih_europe_istanbul >= '2024-06-01' AND pddd > 0
  GROUP BY hisse_senedi_kodu
),
pd_son AS (
  SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu kod, pddd
  FROM hisse_senedi_tarihsel_carpanlar
  WHERE tarih_europe_istanbul >= '2026-12-01' AND pddd IS NOT NULL   -- tarama tarihine göre güncelle
  ORDER BY hisse_senedi_kodu, tarih_europe_istanbul DESC
),
birlesik AS (
  SELECT e.kod, e.sektor, s.yil, s.ay, e.pd, s.satis_try, s.satis_usd, s.guncel_marj,
    s.son_ceyrek_marj, s.gecen_yil_ayni_ceyrek_marj, t.med_marj, x.med_marj_1820,
    t.med_satis_usd, t.pozitif_oran,
    -- Normal marj: iki medyandan DÜŞÜK olanı (muhafazakâr)
    CASE WHEN x.n_eski >= 4 THEN LEAST(t.med_marj, x.med_marj_1820) ELSE t.med_marj END normal_marj,
    COALESCE(b.net_borc,0) net_borc, ps.pddd, pg.med_pddd, t.n_donem
  FROM evren e JOIN son s ON s.kod = e.kod JOIN tarihsel t ON t.kod = e.kod
  LEFT JOIN eski x ON x.kod = e.kod LEFT JOIN borc b ON b.kod = e.kod
  LEFT JOIN pd_son ps ON ps.kod = e.kod LEFT JOIN pd_gecmis pg ON pg.kod = e.kod
)
SELECT kod, sektor, yil, ay,
  ROUND(pd/1e9,1) pd_mlr_tl,
  ROUND(med_marj*100,1) marj_medyan_5y,
  ROUND(med_marj_1820*100,1) marj_medyan_1820,
  ROUND(normal_marj*100,1) normal_marj,
  ROUND(guncel_marj*100,1) guncel_marj_ttm,
  ROUND(son_ceyrek_marj*100,1) son_ceyrek_marj,
  ROUND(gecen_yil_ayni_ceyrek_marj*100,1) gy_ayni_ceyrek_marj,
  CASE WHEN son_ceyrek_marj > guncel_marj AND son_ceyrek_marj > gecen_yil_ayni_ceyrek_marj
       THEN 'EVET' ELSE 'HAYIR' END donus_sinyali,
  ROUND(guncel_marj/normal_marj,2) marj_dolulugu,
  ROUND(satis_usd/med_satis_usd,2) usd_ciro_orani,
  ROUND((pd+net_borc)/(satis_try*guncel_marj),1) fd_ebit_guncel,
  ROUND((pd+net_borc)/(satis_try*normal_marj),1) fd_ebit_normal,
  ROUND(net_borc/(satis_try*normal_marj),1) netborc_normal_ebit,
  ROUND(pddd,2) pddd, ROUND(med_pddd,2) pddd_medyan_24_26
FROM birlesik
WHERE n_donem >= 12 AND yil >= 2026                       -- güncel bilançosu olanlar
  AND normal_marj >= 0.07                                 -- geçmişte iyi iş
  AND pozitif_oran >= 0.8                                 -- istikrarlı kârlılık
  AND guncel_marj <= 0.65 * normal_marj                   -- kâr baskı altında
  AND satis_usd >= 0.85 * med_satis_usd                   -- iş küçülmemiş
  AND net_borc <= 3 * satis_try * normal_marj             -- kötü dönemi atlatabilir
  AND (pd+net_borc)/(satis_try*normal_marj) <= 10         -- normalleşme fiyatlanmamış
  AND (pddd IS NULL OR med_pddd IS NULL OR pddd <= 1.1 * med_pddd)
ORDER BY (pd+net_borc)/(satis_try*normal_marj) ASC
LIMIT 100;
```

---

## 4. Geriye dönük test
Amaç: İki taramadan hangisinin Kadirhan'ın gerçek kararlarına daha yakın
olduğunu, karar tarihinde bilinebilen verilerle görmek.

- **Bizim tarama:** Kâr Normalleşmesi (`tarama.sql`)
- **Diğer modelin taraması:** KÖ-2 ile KÖ-6 arası, temel eşikler, "en az 3 sinyal" kuralı

Veri: Fintables/EVO. Her kararda o tarihte yayınlanmış son bilanço kullanıldı.

### Kararlar ve kullanılan bilanço

| # | Karar | Tarih | Kullanılan bilanço |
|---|---|---|---|
| A | TTRAK alım | 2023 başı (31.01.2023 alındı) | 2022/9 |
| B | TTRAK satış (model portföyden çıkış) | 20.11.2023 | 2023/9 |
| C | Lider Faktoring (LIDFA) alım | 20.11.2023 | 2023/9 |
| D | TUPRS olumlu görüş | 01.09.2023 | 2023/6 |

### Bizim tarama

| # | Sonuç | Gerekçe |
|---|---|---|
| A | Yakalamadı | Çekirdek marj %14,1, 6 yıllık medyanın (%10,6) **üstünde**. Kâr baskı altında değil, zirvede. |
| B | İşaret yok (doğru) | 9A FAVÖK marjı %21,5, rekor seviyede. |
| C | Kapsam dışı | Faktoring şirketleri evrenden hariç tutuluyor. |
| D | Yakalamadı | FAVÖK marjı %13,5, tarihsel normalin çok üstünde. |

### Diğer modelin taraması

| # | KÖ-2 | KÖ-3 | KÖ-4 | KÖ-5 | KÖ-6 | Toplam | Sonuç |
|---|---|---|---|---|---|---|---|
| A | ✓ (S/FAVÖK %5,2, sınır %5) | ✗ (zirveden −%12,7; FD/FAVÖK 9,6, medyanın üstünde) | ✗ (marj artışı 0,88 puan, sınır 1) | ✓ (ROIC %58,9) | ✓ (çeyrek marjı +2,65 puan)* | 3 | **Yakaladı**, ama ucu ucuna |
| B | ✗ (net nakit) | ✗ (zirveden −%24,8 ama FD/FAVÖK medyanın üstünde) | ✓ (16,7 → 20,1 → 21,5) | ? (ROIC verisi yok) | ✓/? (+8,4 puan; nakit verisi yok) | 1–3 | **Alım işareti verebilirdi**; Kadirhan bu tarihte satıyordu |
| C | ✗ (takip oranı düşüşü 0,38 puan, sınır 0,5) | ✗ (PD/DD medyanın üstünde) | ✓ (ROE 64 → 69 → 78) | ✓* | ✓ (çeyrek kârı > 1,15 × TTM/4) | 3 | **Yakaladı** |
| D | ✗ (net nakit) | ✗ (zirveden −%2,8) | ✓ (11,3 → 12,9 → 13,5) | ? (ROIC verisi yok) | ✓/? (+2,3 puan; nakit verisi yok) | 2–3 | Sınırda |

\* Kontrol edilemeyen alt koşullar var: KÖ-5'te emsal medyanı, KÖ-6'da nakit/satış oranının yıllık karşılaştırması.

### Sonuçlar

1. **Kadirhan'ın 2023'teki bilinen BIST alımları kâr normalleşmesi değildi.** TTRAK
   ve TUPRS'ta marjlar zirvedeydi. Tezleri yapısal talep (traktör arz açığı)
   ve yapısal arz kısıtına (Avrupa rafineri kapasitesi) dayanıyordu. Bu yüzden
   bizim tarama bu kararları yakalayamaz; zaten bunları aramak için kurulmadı.
2. **Diğer modelin taraması 2023 davranışına daha yakın.** Marj momentumu
   ölçtüğü için A ve C'yi yakalıyor, D'de sınırda. Ama A'yı tek bir eşiğin
   ucundan (%5,2'ye karşı %5) yakalıyor. Sıkı eşikte (%6) A elenir.
3. **Hiçbir tarama satış kararını açıklayamıyor.** B'de belirleyici bilgi kredi
   sıkılaşması, yani bilançoda olmayan makro bir değişkendi. Momentum taraması
   tam Kadirhan'ın sattığı anda TTRAK'a alım işareti verebilirdi.
4. **Kâr normalleşmesi teması Kadirhan için yeni (25.11.2026).** Bu tema için
   henüz sonuçlanmış bir karar yok. O yüzden bizim tarama ne doğrulanabilir ne
   de çürütülebilir.

### Sınırlar

- Örneklem dört karar. İstatistiksel bir sonuç çıkmaz, sadece yön gösterir.
- 2023 ara dönemlerinde TTM gelir tablosu, nakit akışı ve ROIC verileri
  veritabanında eksik. Bu muhtemelen TMS 29 geçişinden kaynaklanıyor. B ve D
  için bazı testler hesaplanamadı.
- Veritabanındaki geçmiş rakamların ilk yayınlanan rakamlar mı yoksa sonradan
  düzeltilmiş rakamlar mı olduğu bilinmiyor.
- Kararların tarihleri iki AI raporundaki anlatımlara dayanıyor. TTRAK satış
  adetleri şirket sunumlarından doğrulandı. Diğer tarihler doğrulanmadı.
