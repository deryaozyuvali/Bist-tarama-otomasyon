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
