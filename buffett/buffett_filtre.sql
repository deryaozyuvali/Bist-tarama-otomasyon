-- Buffett kalite filtresi (Borsa İstanbul) — v1
-- Kaynak: Fintables veritabanı (EVO MCP, veri_sorgula). Salt-okuma SQL.
-- Metodoloji: docs/buffett_sentez.md, Bölüm 6–7.
--
-- Dönemler: 2016–2025 yıllık (ay=12) + 2026/9 son 12 ay (TTM, "yil=2026" olarak etiketli).
-- Reel düzeltme: 2016–2021 nominal tablolar -> (1+ROIC)/(1+TÜFE)-1.
--                2022+ TMS 29 tabloları zaten reel kabul edilir (tekrar TÜFE düşülmez).
-- Sunucu medyan/stddev desteklemediği için:
--   medyan >= X  <=>  gözlemlerin en az yarısı >= X
--   stddev <= s  <=>  AVG(x^2) - AVG(x)^2 <= s^2
--
-- Filtreler:
--   F0 Evren : standart şablon; Holding, Gayrimenkul/GYO, finansal sektörler hariç
--   FL Likidite: 2026-09-01 sonrası ort. günlük işlem hacmi >= 5 milyon TL
--   F1 Reel ROIC: 2016–2025 en az 7 yıl veri, medyan >= %10; son 3 dönem (2024, 2025, TTM) medyan >= %12;
--                 2022–TTM arasında negatif dönem yok
--   F2 Brüt marj: 2016–2025 medyan >= %15, standart sapma <= 6 puan
--   F3 Sermaye hafifliği: 2021–2025 toplam Capex / toplam Faaliyet Nakit Akışı <= %60 (FNA toplamı > 0)
--   F4 Nakit kalitesi: 2021–2025 toplam serbest nakit akışı > 0 ve FNA / FAVÖK >= %60
--   F5 Bilanço: Net Borç (son bilanço) / FAVÖK (TTM) <= 2 (net nakit geçer, FAVÖK > 0 şart)
--   F6 Sulandırma: 2021 sonrası bedelli sermaye artırımı oranları toplamı <= %10
--
-- ROIC = Çekirdek FVÖK x (1-0,22) / (Toplam Özkaynaklar + Net Borç)
--   Çekirdek FVÖK = Brüt Kâr + Genel Yönetim + Pazarlama + Ar-Ge giderleri
--   ("Diğer faaliyet gelir/giderleri" kur farkı vb. gürültü içerdiği için dışarıda)

WITH
gt AS (
  SELECT kod, yil,
    SUM(CASE WHEN kalem = 'Satış Gelirleri' THEN v END) AS satis,
    SUM(CASE WHEN kalem = 'Brüt Kar (Zarar)' THEN v END) AS brut,
    SUM(CASE WHEN kalem IN ('Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)') THEN v END) AS ebit,
    SUM(CASE WHEN kalem = 'FAVÖK' THEN v END) AS favok
  FROM (
    SELECT hisse_senedi_kodu AS kod, CASE WHEN ay = 12 THEN yil ELSE 2026 END AS yil, kalem,
           CASE WHEN ay = 12 THEN try_donemsel ELSE try_ttm END AS v
    FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri
    WHERE ((ay = 12 AND yil >= 2016 AND yil <= 2025) OR (yil = 2026 AND ay = 9))
      AND kalem IN ('Satış Gelirleri','Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)','FAVÖK')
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
    SUM(CASE WHEN kalem = 'Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN try_donemsel END) AS capex
  FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri
  WHERE ay = 12 AND yil >= 2021 AND yil <= 2025
    AND kalem IN ('İşletme Faaliyetlerinden Nakit Akışları','Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları')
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
nak AS (
  SELECT kod, SUM(cfo) AS cfo_5y, SUM(capex) AS capex_5y FROM na GROUP BY kod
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
    k.n_gm, k.n_gm15, k.ort_gm, k.var_gm, k.favok_5y, k.favok_ttm, k.net_borc_son, n.cfo_5y, n.capex_5y, COALESCE(su.bedelli_top, 0) AS bedelli_top,
    CASE WHEN l.ort_hacim >= 5000000 THEN 1 ELSE 0 END AS fl,
    CASE WHEN k.n_roic >= 7 AND 2 * k.n_roic10 >= k.n_roic AND 2 * k.n_son3_12 >= k.n_son3 AND k.n_son3 >= 2 AND k.min_roic_son5 >= 0 THEN 1 ELSE 0 END AS f1,
    CASE WHEN k.n_gm >= 7 AND 2 * k.n_gm15 >= k.n_gm AND k.var_gm <= 0.0036 THEN 1 ELSE 0 END AS f2,
    CASE WHEN n.cfo_5y > 0 AND -1.0 * n.capex_5y / n.cfo_5y <= 0.60 THEN 1 ELSE 0 END AS f3,
    CASE WHEN n.cfo_5y + n.capex_5y > 0 AND k.favok_5y > 0 AND 1.0 * n.cfo_5y / k.favok_5y >= 0.60 THEN 1 ELSE 0 END AS f4,
    CASE WHEN k.favok_ttm > 0 AND (k.net_borc_son <= 0 OR 1.0 * k.net_borc_son / k.favok_ttm <= 2) THEN 1 ELSE 0 END AS f5,
    CASE WHEN COALESCE(su.bedelli_top, 0) <= 10 THEN 1 ELSE 0 END AS f6
  FROM evren e
  LEFT JOIN skor k ON k.kod = e.kod
  LEFT JOIN nak n ON n.kod = e.kod
  LEFT JOIN sulan su ON su.kod = e.kod
  LEFT JOIN likit l ON l.kod = e.kod
)
-- (1) HUNİ: her filtrenin tek başına ve kümülatif geçen sayısı
-- SELECT COUNT(*) AS evren, SUM(fl) AS fl, SUM(f1) AS f1, SUM(f2) AS f2, SUM(f3) AS f3, SUM(f4) AS f4, SUM(f5) AS f5, SUM(f6) AS f6,
--   SUM(fl*f1) AS k1, SUM(fl*f1*f2) AS k2, SUM(fl*f1*f2*f3) AS k3, SUM(fl*f1*f2*f3*f4) AS k4, SUM(fl*f1*f2*f3*f4*f5) AS k5, SUM(fl*f1*f2*f3*f4*f5*f6) AS k6
-- FROM bayrak
-- (2) GEÇENLER
SELECT kod, sektor, ROUND(CAST(piyasa_degeri / 1000000000 AS numeric), 1) AS pd_mr, ROUND(CAST(ort_hacim / 1000000 AS numeric), 0) AS hacim_m,
  ROUND(CAST(100 * ort_roic_10y AS numeric), 1) AS roic_ort10, ROUND(CAST(100 * roic_ttm AS numeric), 1) AS roic_ttm, ROUND(CAST(100 * min_roic_son5 AS numeric), 1) AS roic_min5,
  ROUND(CAST(100 * ort_gm AS numeric), 1) AS gm_ort, ROUND(CAST(-100.0 * capex_5y / cfo_5y AS numeric), 0) AS capex_fna,
  ROUND(CAST(100.0 * cfo_5y / favok_5y AS numeric), 0) AS fna_favok, ROUND(CAST(1.0 * net_borc_son / favok_ttm AS numeric), 2) AS nb_favok, bedelli_top
FROM bayrak
WHERE fl = 1 AND f1 = 1 AND f2 = 1 AND f3 = 1 AND f4 = 1 AND f5 = 1 AND f6 = 1
ORDER BY ort_roic_10y DESC
LIMIT 300
