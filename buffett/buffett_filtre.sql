-- Buffett filtresi (Borsa İstanbul) — v3 (2026-12-09)
-- Kaynak: Fintables veritabanı (EVO MCP, veri_sorgula). Salt-okuma SQL.
-- Metodoloji: docs/buffett_sentez.md, Bölüm 6–8.
--
-- Dönemler: 2016–2025 yıllık (ay=12) + 2026/9 son 12 ay (TTM, "yil=2026" olarak etiketli).
-- Reel düzeltme: 2016–2021 nominal tablolar -> (1+ROIC)/(1+TÜFE)-1.
--                2022+ TMS 29 tabloları zaten reel kabul edilir (tekrar TÜFE düşülmez).
-- v3 tutar çevrimi: veritabanı TMS 29 dönemi tutarlarını şirketin SON raporunun satın alma gücüyle tutuyor
--                (ayrıntı: 'kat' CTE'si). v2'deki Ara(yıl) TÜFE çevrimi 2022–2025'i 1,2–3,9 kat şişiriyordu.
-- Sunucu kısıtları: medyan/stddev yok (medyan >= X <=> en az yarısı >= X; std <= s <=> AVG(x^2)-AVG(x)^2 <= s^2),
--                   tekli eksi yok ("-1 * x" kullanılır), ROUND yalnız numeric alır.
--
-- Filtreler:
--   F0 Evren : standart şablon; Holding, Gayrimenkul/GYO, finansal sektörler hariç
--   FL Likidite: KALDIRILDI (v2.3). fl sütunu bilgi amaçlı hesaplanıyor (2026-09-01 sonrası ort. günlük hacim >= 5 mn TL);
--                hacmi 5 mn TL altındaki 44 şirketin hiçbiri F1+F2'yi geçmiyor.
--   F1 Reel ROIC: 2016–2025 en az 7 yıl veri, medyan >= %10; son 3 dönem (2024, 2025, TTM) medyan >= %12;
--                 2022–TTM arasında negatif dönem yok
--   F2 Brüt marj: 2016–2025 medyan >= %15, standart sapma <= 8 puan
--   F3 Bakım yatırımı (v2): 2021–2025 toplam bakım capex / toplam FAVÖK <= %45 (v2.0–2.1: %35)
--                 bakım capex (yıllık) = min(capex, amortisman). Büyüme capex'i burada cezalandırılmaz;
--                 değer yaratıp yaratmadığına F8 bakar. (v1: toplam capex / FNA <= %60)
--   F4 Nakit kalitesi: 2021–2025 toplam serbest nakit akışı > 0 ve FNA / FAVÖK >= %60
--   F5 Bilanço: Net Borç (son bilanço) / FAVÖK (TTM) <= 2 (net nakit geçer, FAVÖK > 0 şart)
--   F6 Sulandırma: 2021 sonrası bedelli sermaye artırımı oranları toplamı <= %10
--   F7 Fiyat: Sahip kârı (0,78 x Çekirdek FVÖK + Amortisman - min(Capex, Amortisman), TTM) / FD >= %6 ve FD/FAVÖK <= 12
--   F8 Sermaye tahsisi (v2.1): pencere içindeki reel net kârın >= %80'i temettü olarak dağıtıldı
--                 VEYA alıkonan reel sermayenin (net kâr - temettü + pay ihracı) artımsal reel getirisi >= %10
--                 artımsal getiri = (2024–25 ort. reel NOPAT - başlangıç ort. reel NOPAT) / alıkonan reel sermaye
--                 pencere: 2016–17 verisi varsa 2016–17 -> 2024–25 (alıkonan 2017–2024),
--                          yoksa 2018–19 -> 2024–25 (alıkonan 2019–2024). Pandemi yılı (2020) baz olmaktan çıkarıldı.
--                 reel = Aralık 2025 TL'si (nominal yıllar Haziran TÜFE'si, TMS 29 yılları şirketin son dönem TÜFE'siyle)
--                 v3: NOPAT efektif vergiyle (vergi / vergi öncesi kâr, %20–%55); artımsal getiri hem NOPAT
--                 hem net kârla >= %10 olmalı (dağıtım yolu değişmedi).
--   F9 Reel kâr büyümesi (v3): 2024–25 ort. reel net kâr > başlangıç penceresi ort. reel net kâr
--   U1 uyarı: pazarlama+yönetim / brüt kâr, TTM'de 2016–21 ortalamasından > 10 puan yüksek
--   U2 uyarı: TTM reel NOPAT, 2016–TTM zirvesinin %60'ından düşük (geçici sıkıntı mı, kalıcı mı: elle bakılır)
--   U3 uyarı (v3.1): TTM serbest nakit (FCF_STD = İFNA − MDV/MODV alımı − TFRS 16 kira anaparası) <= 0.
--                 5 yıllık toplamlar (F3, F4) son 12 aydaki bozulmayı kaçırabiliyor (KLKIM, MTRKS, 2026/9).
--
-- ROIC = Çekirdek FVÖK x (1-0,22) / (Toplam Özkaynaklar + Net Borç)
--   Çekirdek FVÖK = Brüt Kâr + Genel Yönetim + Pazarlama + Ar-Ge giderleri
--   ("Diğer faaliyet gelir/giderleri" kur farkı vb. gürültü içerdiği için dışarıda)
--   Net Borç = kısa+uzun vadeli Finansal Borçlar - Nakit (türetilmiş 'Net Borç' eski yıllarda yok)
--
-- Çalıştırma notu: Tüm evrende tek seferde zaman aşımına uğruyor. İki adımda çalıştırın:
--   (1) F1+F2 adaylarını bulun (v1.1 sorgusu / bayrak CTE'si, F3–F8 olmadan),
--   (2) gt, bl, na, likit ve son CTE'lerine "AND hisse_senedi_kodu IN (<adaylar>)" ekleyip bu sorguyu çalıştırın.

WITH
gt AS (
  SELECT kod, yil,
    SUM(CASE WHEN kalem = 'Satış Gelirleri' THEN v END) AS satis,
    SUM(CASE WHEN kalem = 'Brüt Kar (Zarar)' THEN v END) AS brut,
    SUM(CASE WHEN kalem IN ('Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)') THEN v END) AS ebit,
    SUM(CASE WHEN kalem = 'FAVÖK' THEN v END) AS favok,
    SUM(CASE WHEN kalem = 'Amortisman' THEN v END) AS amort,
    SUM(CASE WHEN kalem = 'Ana Ortaklık Payları' THEN v END) AS nk,
    SUM(CASE WHEN kalem IN ('Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)') THEN v END) AS sga,
    SUM(CASE WHEN kalem = 'Sürdürülen Faaliyetler Vergi Öncesi Karı (Zararı)' THEN v END) AS vok,
    SUM(CASE WHEN kalem = 'Sürdürülen Faaliyetler Vergi Geliri (Gideri)' THEN v END) AS vergi
  FROM (
    SELECT hisse_senedi_kodu AS kod, CASE WHEN ay = 12 THEN yil ELSE 2026 END AS yil, kalem,
           CASE WHEN ay = 12 THEN try_donemsel ELSE try_ttm END AS v
    FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri
    WHERE ((ay = 12 AND yil >= 2016 AND yil <= 2025) OR (yil = 2026 AND ay = 9))
      AND kalem IN ('Satış Gelirleri','Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)','FAVÖK','Amortisman','Ana Ortaklık Payları',
                    'Sürdürülen Faaliyetler Vergi Öncesi Karı (Zararı)','Sürdürülen Faaliyetler Vergi Geliri (Gideri)')
  ) x
  GROUP BY kod, yil
),
bl AS (
  SELECT hisse_senedi_kodu AS kod, CASE WHEN ay = 12 THEN yil ELSE 2026 END AS yil,
    SUM(CASE WHEN kalem = 'Toplam Özkaynaklar' THEN try_donemsel END) AS ozk,
    -- Net borç ham kalemlerden: kısa+uzun vadeli Finansal Borçlar - Nakit (türetilmiş 'Net Borç' eski yıllarda yok)
    COALESCE(SUM(CASE WHEN kalem = 'Finansal Borçlar' THEN try_donemsel END), 0)
      - COALESCE(SUM(CASE WHEN kalem = 'Nakit ve Nakit Benzerleri' THEN try_donemsel END), 0) AS net_borc
  FROM hisse_finansal_tablolari_bilanco_kalemleri
  WHERE ((ay = 12 AND yil >= 2016 AND yil <= 2025) OR (yil = 2026 AND ay = 9))
    AND kalem IN ('Toplam Özkaynaklar','Finansal Borçlar','Nakit ve Nakit Benzerleri')
  GROUP BY 1, 2
),
na AS (
  SELECT hisse_senedi_kodu AS kod, yil,
    SUM(CASE WHEN kalem = 'İşletme Faaliyetlerinden Nakit Akışları' THEN try_donemsel END) AS cfo,
    SUM(CASE WHEN kalem = 'Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN try_donemsel END) AS capex,
    SUM(CASE WHEN kalem = 'Ödenen Temettüler' THEN try_donemsel END) AS temettu,
    SUM(CASE WHEN kalem = 'Pay ve Diğer Özkaynağa Dayalı Araçların İhracından Kaynaklanan Nakit Girişleri' THEN try_donemsel END) AS pay_ihrac
  FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri
  WHERE ay = 12 AND yil >= 2016 AND yil <= 2025
    AND kalem IN ('İşletme Faaliyetlerinden Nakit Akışları','Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları',
                  'Ödenen Temettüler','Pay ve Diğer Özkaynağa Dayalı Araçların İhracından Kaynaklanan Nakit Girişleri')
  GROUP BY 1, 2
),
tufe_ara AS (
  SELECT EXTRACT(YEAR FROM zaman_utc + INTERVAL '3 hours') AS yil, kapanis
  FROM mumlar_gunluk_gh
  WHERE kod = 'TUFE' AND zaman_utc >= TIMESTAMP '2015-11-01 00:00:00' AND zaman_utc < TIMESTAMP '2022-01-15 00:00:00'
    AND EXTRACT(MONTH FROM zaman_utc + INTERVAL '3 hours') = 12
),
tufe AS (
  SELECT yil, kapanis / LAG(kapanis) OVER (ORDER BY yil) - 1 AS enf FROM tufe_ara
),
yil_bazli AS (
  SELECT g.kod, g.yil, g.satis, g.brut, g.favok,
    CASE WHEN g.satis > 0 THEN 1.0 * g.brut / g.satis END AS gm,
    b.net_borc,
    CASE WHEN (b.ozk + b.net_borc) > 0 THEN
      CASE WHEN g.yil <= 2021
        THEN (1 + 0.78 * g.ebit / (b.ozk + b.net_borc)) / (1 + t.enf) - 1
        ELSE 0.78 * g.ebit / (b.ozk + b.net_borc) END
    END AS roic_r
  FROM gt g
  JOIN bl b ON b.kod = g.kod AND b.yil = g.yil
  LEFT JOIN tufe t ON t.yil = g.yil
),
skor AS (
  SELECT kod,
    SUM(CASE WHEN yil <= 2025 AND roic_r IS NOT NULL THEN 1 ELSE 0 END) AS n_roic,
    SUM(CASE WHEN yil <= 2025 AND roic_r >= 0.10 THEN 1 ELSE 0 END) AS n_roic10,
    SUM(CASE WHEN yil >= 2024 AND roic_r >= 0.12 THEN 1 ELSE 0 END) AS n_son3_12,
    SUM(CASE WHEN yil >= 2024 AND roic_r IS NOT NULL THEN 1 ELSE 0 END) AS n_son3,
    MIN(CASE WHEN yil >= 2022 THEN roic_r END) AS min_roic_son5,
    AVG(CASE WHEN yil <= 2025 THEN roic_r END) AS ort_roic_10y,
    MAX(CASE WHEN yil = 2026 THEN roic_r END) AS roic_ttm,
    SUM(CASE WHEN yil <= 2025 AND gm IS NOT NULL THEN 1 ELSE 0 END) AS n_gm,
    SUM(CASE WHEN yil <= 2025 AND gm >= 0.15 THEN 1 ELSE 0 END) AS n_gm15,
    AVG(CASE WHEN yil <= 2025 THEN gm END) AS ort_gm,
    AVG(CASE WHEN yil <= 2025 THEN gm * gm END) - AVG(CASE WHEN yil <= 2025 THEN gm END) * AVG(CASE WHEN yil <= 2025 THEN gm END) AS var_gm,
    SUM(CASE WHEN yil >= 2021 AND yil <= 2025 THEN favok END) AS favok_5y,
    COALESCE(MAX(CASE WHEN yil = 2026 THEN favok END), MAX(CASE WHEN yil = 2025 THEN favok END)) AS favok_ttm,
    COALESCE(MAX(CASE WHEN yil = 2026 THEN net_borc END), MAX(CASE WHEN yil = 2025 THEN net_borc END)) AS net_borc_son
  FROM yil_bazli
  GROUP BY kod
),
son AS (
  SELECT hisse_senedi_kodu AS kod, yil, ay,
    ROW_NUMBER() OVER (PARTITION BY hisse_senedi_kodu ORDER BY yil DESC, ay DESC) AS rn
  FROM hisse_finansal_tablolari WHERE yil >= 2025
),
-- v3 reel çevrim. Veritabanı TMS 29 dönemindeki (2022/12 ve sonrası) yıllık ve TTM rakamları
-- şirketin SON raporunun satın alma gücüyle saklıyor (ör. TBORG 2024 hasılatı raporda 30,15 mr TL [Ara 2024 TL],
-- veritabanında 49,06 mr TL = x TÜFE Eyl26/Ara24). Bu yüzden:
--   2016–2021 (nominal) : k = TÜFE Ara25 / TÜFE Haz(yıl)
--   2022+ (TMS 29)      : k = TÜFE Ara25 / TÜFE(şirketin son dönem ayı)   [v2'de yanlışlıkla Ara(yıl) kullanılıyordu]
-- Sonuç: tüm tutarlar Aralık 2025 TL'si. Son dönem ayının TÜFE'si henüz yoksa en son TÜFE kullanılır.
cpi AS (
  SELECT EXTRACT(YEAR FROM zaman_utc + INTERVAL '3 hours') AS yil, EXTRACT(MONTH FROM zaman_utc + INTERVAL '3 hours') AS ay, kapanis,
    ROW_NUMBER() OVER (ORDER BY zaman_utc DESC) AS rn
  FROM mumlar_gunluk_gh
  WHERE kod = 'TUFE' AND zaman_utc >= TIMESTAMP '2016-05-01 00:00:00'
),
cpi_ref AS (SELECT MAX(CASE WHEN yil = 2025 AND ay = 12 THEN kapanis END) AS ara25, MAX(CASE WHEN rn = 1 THEN kapanis END) AS en_son FROM cpi),
baz AS (
  SELECT s.kod, COALESCE(c.kapanis, r.en_son) AS baz_cpi
  FROM son s CROSS JOIN cpi_ref r
  LEFT JOIN cpi c ON c.yil = s.yil AND c.ay = s.ay
  WHERE s.rn = 1
),
kat AS (
  SELECT g.kod, g.yil,
    CASE WHEN g.yil <= 2021 THEN r.ara25 / c.kapanis ELSE r.ara25 / b.baz_cpi END AS k
  FROM (SELECT DISTINCT kod, yil FROM gt) g
  CROSS JOIN cpi_ref r
  JOIN baz b ON b.kod = g.kod
  LEFT JOIN cpi c ON c.yil = g.yil AND c.ay = 6
),
yil_r AS (
  -- yıllık reel tutarlar (Ara 2025 TL). NOPAT efektif vergiyle: t = vergi / vergi öncesi kâr, [%20, %55] aralığına sınırlı;
  -- vergi öncesi kâr <= 0 ise %25.
  SELECT g.kod, g.yil, t.k,
    g.ebit * t.k AS ebit_r, g.favok * t.k AS favok_r, g.nk * t.k AS nk_r, g.amort * t.k AS amort_r,
    g.brut, g.sga,
    g.ebit * t.k * (1 - CASE WHEN g.vok > 0 THEN LEAST(GREATEST(-1.0 * g.vergi / g.vok, 0.20), 0.55) ELSE 0.25 END) AS nopat_r
  FROM gt g JOIN kat t ON t.kod = g.kod AND t.yil = g.yil
),
nak_ham AS (
  SELECT y.kod,
    SUM(CASE WHEN y.yil BETWEEN 2021 AND 2025 THEN n.cfo * y.k END) AS cfo_5y,
    SUM(CASE WHEN y.yil BETWEEN 2021 AND 2025 THEN n.capex * y.k END) AS capex_5y,
    SUM(CASE WHEN y.yil BETWEEN 2021 AND 2025 THEN y.favok_r END) AS favok_5y,
    -- F3 v2: bakım capex = min(capex, amortisman); amortisman yoksa capex'in tamamı bakım sayılır
    SUM(CASE WHEN y.yil BETWEEN 2021 AND 2025 THEN
      CASE WHEN y.amort_r IS NULL OR -1 * n.capex * y.k < y.amort_r THEN -1 * n.capex * y.k ELSE y.amort_r END END) AS bakim_5y,
    -- F8 pencere A: 2016–17 ort. -> 2024–25 ort., 2017–2024 alıkonan sermaye
    AVG(CASE WHEN y.yil IN (2016, 2017) THEN y.nopat_r END) AS nopat_a,
    AVG(CASE WHEN y.yil IN (2016, 2017) THEN y.nk_r END) AS nkb_a,
    SUM(CASE WHEN y.yil BETWEEN 2017 AND 2024 THEN y.nk_r END) AS nk_a,
    SUM(CASE WHEN y.yil BETWEEN 2017 AND 2024 THEN -1 * COALESCE(n.temettu, 0) * y.k END) AS tem_a,
    SUM(CASE WHEN y.yil BETWEEN 2017 AND 2024 THEN COALESCE(n.pay_ihrac, 0) * y.k END) AS ihr_a,
    -- F8 pencere B (2016–17 verisi yoksa): 2018–19 ort. -> 2024–25 ort., 2019–2024 alıkonan sermaye
    AVG(CASE WHEN y.yil IN (2018, 2019) THEN y.nopat_r END) AS nopat_b,
    AVG(CASE WHEN y.yil IN (2018, 2019) THEN y.nk_r END) AS nkb_b,
    SUM(CASE WHEN y.yil BETWEEN 2019 AND 2024 THEN y.nk_r END) AS nk_b,
    SUM(CASE WHEN y.yil BETWEEN 2019 AND 2024 THEN -1 * COALESCE(n.temettu, 0) * y.k END) AS tem_b,
    SUM(CASE WHEN y.yil BETWEEN 2019 AND 2024 THEN COALESCE(n.pay_ihrac, 0) * y.k END) AS ihr_b,
    AVG(CASE WHEN y.yil IN (2024, 2025) THEN y.nopat_r END) AS nopat_son,
    AVG(CASE WHEN y.yil IN (2024, 2025) THEN y.nk_r END) AS nk_son,
    -- F9 kâr trendi: TTM reel NOPAT / 2016–TTM en yüksek reel NOPAT
    MAX(y.nopat_r) AS nopat_zirve,
    MAX(CASE WHEN y.yil = 2026 THEN y.nopat_r END) AS nopat_ttm,
    -- U1 gider uyarısı: pazarlama+yönetim gideri / brüt kâr (oran, birimden bağımsız)
    SUM(CASE WHEN y.yil BETWEEN 2016 AND 2021 THEN -1 * y.sga END) / NULLIF(SUM(CASE WHEN y.yil BETWEEN 2016 AND 2021 THEN y.brut END), 0) AS sga_eski,
    MAX(CASE WHEN y.yil = 2026 THEN -1.0 * y.sga / NULLIF(y.brut, 0) END) AS sga_ttm
  FROM yil_r y
  LEFT JOIN na n ON n.kod = y.kod AND n.yil = y.yil
  GROUP BY y.kod
),
nak AS (
  SELECT kod, cfo_5y, capex_5y, favok_5y, bakim_5y, nopat_son, nk_son, nopat_zirve, nopat_ttm, sga_eski, sga_ttm,
    CASE WHEN nopat_a IS NOT NULL THEN 2016 ELSE 2018 END AS f8_bas_yil,
    CASE WHEN nopat_a IS NOT NULL THEN nkb_a ELSE nkb_b END AS nk_bas,
    CASE WHEN nopat_a IS NOT NULL THEN nopat_a ELSE nopat_b END AS nopat_bas,
    CASE WHEN nopat_a IS NOT NULL THEN nk_a ELSE nk_b END AS nk_r,
    CASE WHEN nopat_a IS NOT NULL THEN tem_a ELSE tem_b END AS tem_r,
    CASE WHEN nopat_a IS NOT NULL THEN ihr_a ELSE ihr_b END AS ihrac_r
  FROM nak_ham
),
sulan AS (
  SELECT hisse_senedi_kodu AS kod, SUM(ihrac_orani) AS bedelli_top
  FROM hisse_senedi_sermaye_artirimlari
  WHERE tarih_europe_istanbul >= '2021-01-01' AND ihrac_orani > 0
  GROUP BY 1
),
likit AS (
  SELECT kod, AVG(hacim_15_dk_gecikmeli) AS ort_hacim
  FROM mumlar_gunluk_gh
  WHERE zaman_utc >= TIMESTAMP '2026-09-01 00:00:00'
    AND kod IN (SELECT hisse_senedi_kodu FROM hisse_senetleri)
  GROUP BY kod
),
evren AS (
  SELECT h.hisse_senedi_kodu AS kod, s.baslik AS sektor, h.piyasa_degeri
  FROM hisse_senetleri h
  JOIN sektorler s ON s.id = h.sektor_id
  WHERE s.baslik NOT IN ('Holding','Gayrimenkul','Menkul Kıymet Yat. Ort.','Girişim Sermayesi Yat. Ort.','Bankacılık','Aracı Kurum','Faktoring','Finansal Kiralama','Sigorta','Varlık Yönetimi','Emeklilik','Tasarruf Finansman')
    AND h.hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE yil = 2025 AND ay = 12 AND finansal_tablo_sablonu = 'default')
),
bayrak AS (
  SELECT e.kod, e.sektor, e.piyasa_degeri, l.ort_hacim, k.n_roic, k.n_roic10, k.n_son3_12, k.n_son3, k.min_roic_son5, k.ort_roic_10y, k.roic_ttm,
    k.n_gm, k.n_gm15, k.ort_gm, k.var_gm, n.favok_5y, k.favok_ttm, k.net_borc_son, n.cfo_5y, n.capex_5y, n.bakim_5y, COALESCE(su.bedelli_top, 0) AS bedelli_top,
    n.f8_bas_yil, n.nk_r, n.tem_r, n.nk_r - n.tem_r + n.ihrac_r AS yeni_sermaye_r, n.nopat_son - n.nopat_bas AS nopat_artis,
    n.nk_son - n.nk_bas AS nk_artis, n.nopat_ttm, n.nopat_zirve, n.sga_eski, n.sga_ttm,
    CASE WHEN l.ort_hacim >= 5000000 THEN 1 ELSE 0 END AS fl,
    CASE WHEN k.n_roic >= 7 AND 2 * k.n_roic10 >= k.n_roic AND 2 * k.n_son3_12 >= k.n_son3 AND k.n_son3 >= 2 AND k.min_roic_son5 >= 0 THEN 1 ELSE 0 END AS f1,
    CASE WHEN k.n_gm >= 7 AND 2 * k.n_gm15 >= k.n_gm AND k.var_gm <= 0.0064 THEN 1 ELSE 0 END AS f2,
    CASE WHEN n.favok_5y > 0 AND 1.0 * n.bakim_5y / n.favok_5y <= 0.45 THEN 1 ELSE 0 END AS f3,
    CASE WHEN n.cfo_5y + n.capex_5y > 0 AND n.favok_5y > 0 AND 1.0 * n.cfo_5y / n.favok_5y >= 0.60 THEN 1 ELSE 0 END AS f4,
    CASE WHEN k.favok_ttm > 0 AND (k.net_borc_son <= 0 OR 1.0 * k.net_borc_son / k.favok_ttm <= 2) THEN 1 ELSE 0 END AS f5,
    CASE WHEN COALESCE(su.bedelli_top, 0) <= 10 THEN 1 ELSE 0 END AS f6,
    CASE WHEN n.nk_r > 0 AND (
           1.0 * n.tem_r / n.nk_r >= 0.80
        OR (n.nk_r - n.tem_r + n.ihrac_r > 0
            AND 1.0 * (n.nopat_son - n.nopat_bas) / (n.nk_r - n.tem_r + n.ihrac_r) >= 0.10
            AND 1.0 * (n.nk_son - n.nk_bas) / (n.nk_r - n.tem_r + n.ihrac_r) >= 0.10)
      ) THEN 1 ELSE 0 END AS f8,
    -- F9 reel kâr büyümesi: 2024–25 ort. reel net kâr > başlangıç (2016–17 / 2018–19) ort. reel net kâr
    CASE WHEN n.nk_son > n.nk_bas THEN 1 ELSE 0 END AS f9,
    -- U2 uyarı (eleme değil): TTM reel NOPAT zirvenin %60'ının altında
    CASE WHEN n.nopat_zirve > 0 AND 1.0 * n.nopat_ttm / n.nopat_zirve < 0.60 THEN 1 ELSE 0 END AS u2,
    -- U1 uyarı (eleme değil): pazarlama+yönetim gideri / brüt kâr, TTM'de 2016–21 ortalamasından 10 puandan fazla yüksek
    CASE WHEN n.sga_ttm - n.sga_eski > 0.10 THEN 1 ELSE 0 END AS u1
  FROM evren e
  LEFT JOIN skor k ON k.kod = e.kod
  LEFT JOIN nak n ON n.kod = e.kod
  LEFT JOIN sulan su ON su.kod = e.kod
  LEFT JOIN likit l ON l.kod = e.kod
),
tg AS (
  SELECT g.hisse_senedi_kodu AS kod,
    SUM(CASE WHEN g.kalem IN ('Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)') THEN g.try_ttm END) AS ebit_t,
    SUM(CASE WHEN g.kalem = 'Amortisman' THEN g.try_ttm END) AS amort_t,
    SUM(CASE WHEN g.kalem = 'FAVÖK' THEN g.try_ttm END) AS favok_t,
    SUM(CASE WHEN g.kalem = 'Ana Ortaklık Payları' THEN g.try_ttm END) AS nk_t
  FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri g
  JOIN son s ON s.kod = g.hisse_senedi_kodu AND s.yil = g.yil AND s.ay = g.ay AND s.rn = 1
  WHERE g.kalem IN ('Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)','Amortisman','FAVÖK','Ana Ortaklık Payları')
  GROUP BY 1
),
tn AS (
  SELECT c.hisse_senedi_kodu AS kod,
    SUM(CASE WHEN c.kalem = 'İşletme Faaliyetlerinden Nakit Akışları' THEN c.try_ttm END) AS cfo_t,
    SUM(CASE WHEN c.kalem = 'Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN c.try_ttm END) AS capex_t,
    COALESCE(SUM(CASE WHEN c.kalem = 'Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları' THEN c.try_ttm END), 0) AS kira_t
  FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri c
  JOIN son s ON s.kod = c.hisse_senedi_kodu AND s.yil = c.yil AND s.ay = c.ay AND s.rn = 1
  WHERE c.kalem IN ('İşletme Faaliyetlerinden Nakit Akışları','Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları',
                    'Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları')
  GROUP BY 1
),
tb AS (
  SELECT b.hisse_senedi_kodu AS kod,
    COALESCE(SUM(CASE WHEN b.kalem = 'Finansal Borçlar' THEN b.try_donemsel END), 0)
      - COALESCE(SUM(CASE WHEN b.kalem = 'Nakit ve Nakit Benzerleri' THEN b.try_donemsel END), 0) AS nb_t,
    SUM(CASE WHEN b.kalem = 'Ana Ortaklığa Ait Özkaynaklar' THEN b.try_donemsel END) AS ozk_ana
  FROM hisse_finansal_tablolari_bilanco_kalemleri b
  JOIN son s ON s.kod = b.hisse_senedi_kodu AND s.yil = b.yil AND s.ay = b.ay AND s.rn = 1
  WHERE b.kalem IN ('Finansal Borçlar','Nakit ve Nakit Benzerleri','Ana Ortaklığa Ait Özkaynaklar')
  GROUP BY 1
),
deg AS (
  SELECT y.kod, y.sektor, y.piyasa_degeri AS pd, y.fl, y.f1, y.f2, y.f3, y.f4, y.f5, y.f6, y.f8, y.f9, y.u1, y.u2,
    y.bakim_5y, y.favok_5y, y.f8_bas_yil, y.nk_r, y.tem_r, y.yeni_sermaye_r, y.nopat_artis,
    y.nk_artis, y.nopat_ttm, y.nopat_zirve, y.sga_eski, y.sga_ttm,
    s.yil * 100 + s.ay AS donem,
    y.piyasa_degeri + t3.nb_t AS fd,
    0.78 * t1.ebit_t + t1.amort_t + CASE WHEN -1 * t2.capex_t < t1.amort_t THEN t2.capex_t ELSE -1 * t1.amort_t END AS oe,
    t1.favok_t, t1.nk_t, t2.cfo_t + t2.capex_t AS sna_t, t2.cfo_t + t2.capex_t + t2.kira_t AS fcf_t, t3.ozk_ana
  FROM bayrak y
  JOIN son s ON s.kod = y.kod AND s.rn = 1
  LEFT JOIN tg t1 ON t1.kod = y.kod
  LEFT JOIN tn t2 ON t2.kod = y.kod
  LEFT JOIN tb t3 ON t3.kod = y.kod
)
SELECT kod, sektor, ROUND(CAST(pd / 1000000000 AS numeric), 1) AS pd_mr,
  ROUND(CAST(100.0 * bakim_5y / favok_5y AS numeric), 0) AS bakim_favok,
  f8_bas_yil, ROUND(CAST(100.0 * tem_r / nk_r AS numeric), 0) AS dagitim,
  ROUND(CAST(100.0 * nopat_artis / NULLIF(yeni_sermaye_r, 0) AS numeric), 0) AS artimsal_getiri,
  ROUND(CAST(100.0 * nk_artis / NULLIF(yeni_sermaye_r, 0) AS numeric), 0) AS artimsal_nk,
  ROUND(CAST(100.0 * nopat_ttm / NULLIF(nopat_zirve, 0) AS numeric), 0) AS ttm_zirve,
  ROUND(CAST(100.0 * sga_eski AS numeric), 0) AS sga_16_21, ROUND(CAST(100.0 * sga_ttm AS numeric), 0) AS sga_ttm,
  ROUND(CAST(100.0 * oe / fd AS numeric), 1) AS oe_getiri,
  ROUND(CAST(1.0 * fd / favok_t AS numeric), 1) AS fd_favok,
  ROUND(CAST(100.0 * fcf_t / NULLIF(pd, 0) AS numeric), 1) AS fcf_verimi,
  f3, f4, f5, f6, f8, f9, u1, u2,
  -- U3 uyarı (eleme değil): TTM FCF_STD sıfır veya negatif
  CASE WHEN fcf_t IS NULL OR fcf_t <= 0 THEN 1 ELSE 0 END AS u3,
  CASE WHEN fd > 0 AND oe > 0 AND 1.0 * oe / fd >= 0.06 AND favok_t > 0 AND 1.0 * fd / favok_t <= 12 THEN 1 ELSE 0 END AS f7
FROM deg
WHERE f1 = 1 AND f2 = 1
ORDER BY f3 + f4 + f5 + f6 + f8 + f9 DESC, 1.0 * oe / NULLIF(fd, 0) DESC
LIMIT 100
