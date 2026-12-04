-- Buffett filtresi — F7 fiyat/değerleme katmanı (v1.2)
-- Kalite filtresinin (buffett_filtre.sql, F0–F6) üstüne fiyat testi ekler.
-- Önce buffett_filtre.sql'in bayrak CTE'sine kadar olan gövdesi aynen tekrarlanır.
--
-- F7 tanımı (son bilanço dönemi, TTM):
--   Sahip kârı (firma düzeyi, OE) = 0,78 × Çekirdek FVÖK_TTM + Amortisman_TTM − Bakım Capex
--       Bakım Capex ≈ min(Capex_TTM, Amortisman_TTM)  (büyüme yatırımı OE'den düşülmez — Buffett 1986)
--   FD (firma değeri) = Piyasa değeri + Net borç (son bilanço)
--   OE getirisi = OE / FD  — TMS 29 sonrası rakamlar reel kabul edildiği için doğrudan REEL getiri
--   Geçme şartı: OE getirisi >= %6  VE  FD / FAVÖK_TTM <= 12
--   Bilgi amaçlı: SNA getirisi (FNA_TTM − Capex_TTM) / PD, F/K, PD/DD
-- Not: sunucu tekli eksi ifadesini desteklemiyor -> "-1 * x" kullanılır.
--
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
    CASE WHEN k.n_gm >= 7 AND 2 * k.n_gm15 >= k.n_gm AND k.var_gm <= 0.0064 THEN 1 ELSE 0 END AS f2,
    CASE WHEN n.cfo_5y > 0 AND -1.0 * n.capex_5y / n.cfo_5y <= 0.60 THEN 1 ELSE 0 END AS f3,
    CASE WHEN n.cfo_5y + n.capex_5y > 0 AND k.favok_5y > 0 AND 1.0 * n.cfo_5y / k.favok_5y >= 0.60 THEN 1 ELSE 0 END AS f4,
    CASE WHEN k.favok_ttm > 0 AND (k.net_borc_son <= 0 OR 1.0 * k.net_borc_son / k.favok_ttm <= 2) THEN 1 ELSE 0 END AS f5,
    CASE WHEN COALESCE(su.bedelli_top, 0) <= 10 THEN 1 ELSE 0 END AS f6
  FROM evren e
  LEFT JOIN skor k ON k.kod = e.kod
  LEFT JOIN nak n ON n.kod = e.kod
  LEFT JOIN sulan su ON su.kod = e.kod
  LEFT JOIN likit l ON l.kod = e.kod
),
son AS (
  SELECT hisse_senedi_kodu AS kod, yil, ay,
    ROW_NUMBER() OVER (PARTITION BY hisse_senedi_kodu ORDER BY yil DESC, ay DESC) AS rn
  FROM hisse_finansal_tablolari WHERE yil >= 2025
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
    SUM(CASE WHEN c.kalem = 'Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN c.try_ttm END) AS capex_t
  FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri c
  JOIN son s ON s.kod = c.hisse_senedi_kodu AND s.yil = c.yil AND s.ay = c.ay AND s.rn = 1
  WHERE c.kalem IN ('İşletme Faaliyetlerinden Nakit Akışları','Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları')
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
  SELECT y.kod, y.sektor, y.piyasa_degeri AS pd, y.fl, y.f1, y.f2, y.f3, y.f4, y.f5, y.f6,
    s.yil * 100 + s.ay AS donem,
    y.piyasa_degeri + t3.nb_t AS fd,
    0.78 * t1.ebit_t + t1.amort_t + CASE WHEN -1 * t2.capex_t < t1.amort_t THEN t2.capex_t ELSE -1 * t1.amort_t END AS oe,
    t1.favok_t, t1.nk_t, t2.cfo_t + t2.capex_t AS sna_t, t3.ozk_ana
  FROM bayrak y
  JOIN son s ON s.kod = y.kod AND s.rn = 1
  LEFT JOIN tg t1 ON t1.kod = y.kod
  LEFT JOIN tn t2 ON t2.kod = y.kod
  LEFT JOIN tb t3 ON t3.kod = y.kod
)
SELECT kod, donem, ROUND(CAST(pd / 1000000000 AS numeric), 1) AS pd_mr,
  ROUND(CAST(100.0 * oe / fd AS numeric), 1) AS oe_getiri,
  ROUND(CAST(100.0 * sna_t / pd AS numeric), 1) AS sna_getiri,
  ROUND(CAST(1.0 * fd / favok_t AS numeric), 1) AS fd_favok,
  ROUND(CAST(1.0 * pd / NULLIF(nk_t, 0) AS numeric), 1) AS fk,
  ROUND(CAST(1.0 * pd / NULLIF(ozk_ana, 0) AS numeric), 1) AS pddd,
  f3 + f4 + f5 + f6 AS kalite_f3_6,
  CASE WHEN fd > 0 AND oe > 0 AND 1.0 * oe / fd >= 0.06 AND favok_t > 0 AND 1.0 * fd / favok_t <= 12 THEN 1 ELSE 0 END AS f7
FROM deg
WHERE fl = 1 AND f1 = 1 AND f2 = 1
ORDER BY f3 + f4 + f5 + f6 DESC, 1.0 * oe / NULLIF(fd, 0) DESC
LIMIT 100