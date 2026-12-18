-- ============================================================
-- NORMALLEŞME VE DÖNÜŞ TARAMASI  (v2 — 2026-12-18)
-- Kaynak: Fintables / EVO MCP (veri_sorgula, salt okunur SQL)
-- Yöntem ve eşikler: normallesme_donus/README.md
-- Not: likidite CTE'sindeki başlangıç tarihini de güncelle.
-- Not: kira TTM'i 2026/9 dönemine göre kurulu; yeni dönemde
--      'kira' CTE'sindeki üç dönemi ve pd_son tarihini güncelle.
-- ============================================================
WITH evren AS (
  SELECT h.hisse_senedi_kodu kod, h.piyasa_degeri pd, s.baslik sektor, h.fiili_dolasim_orani fdo
  FROM hisse_senetleri h JOIN sektorler s ON s.id = h.sektor_id
  WHERE h.sektor_id NOT IN (3,4,6,23,24,25,26,27,33,35,36,39,49)
    AND h.piyasa_degeri > 0      -- büyüklük alt sınırı yok; küçükler likidite bayrağıyla işaretlenir
),
g AS (
  SELECT k.hisse_senedi_kodu kod, k.yil, k.ay,
    SUM(CASE WHEN k.kalem = 'Satış Gelirleri' THEN k.try_ttm END) satis_try,
    SUM(CASE WHEN k.kalem = 'Satış Gelirleri' THEN k.usd_ttm END) satis_usd,
    SUM(CASE WHEN k.kalem <> 'Satış Gelirleri' THEN k.try_ttm END) cekirdek_try,
    SUM(CASE WHEN k.kalem = 'Satış Gelirleri' THEN k.try_ceyreklik END) satis_q,
    SUM(CASE WHEN k.kalem <> 'Satış Gelirleri' THEN k.try_ceyreklik END) cekirdek_q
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
tarihsel AS (   -- son 4 çeyrek hariç önceki 24 çeyrek
  SELECT kod,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY marj) med_marj,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY satis_usd) med_satis_usd,
    COUNT(*) n_donem,
    SUM(CASE WHEN marj > 0 THEN 1 ELSE 0 END)::numeric / COUNT(*) pozitif_oran
  FROM g2 WHERE rn BETWEEN 5 AND 28 GROUP BY kod
),
eski AS (
  SELECT kod, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY marj) med_marj_1820, COUNT(*) n_eski
  FROM g2 WHERE yil BETWEEN 2018 AND 2020 GROUP BY kod
),
son AS (
  SELECT a.kod, a.yil, a.ay, a.satis_try, a.satis_usd, a.marj guncel_marj,
         a.marj_q son_q, b.marj_q gy_q
  FROM g2 a LEFT JOIN g2 b ON b.kod = a.kod AND b.rn = 5
  WHERE a.rn = 1
),
borc AS (
  SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu kod, try_donemsel net_borc
  FROM hisse_finansal_tablolari_bilanco_kalemleri
  WHERE kalem = 'Net Borç' AND yil >= 2026
  ORDER BY hisse_senedi_kodu, yil DESC, ay DESC
),
nakit AS (      -- TTM işletme nakdi, yatırım harcaması, işletme sermayesi katkısı
  SELECT n.hisse_senedi_kodu kod,
    SUM(CASE WHEN n.kalem = 'İşletme Faaliyetlerinden Nakit Akışları' THEN n.try_ttm END) cfo,
    SUM(CASE WHEN n.kalem = 'Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN n.try_ttm END) capex,
    SUM(CASE WHEN n.kalem = 'İşletme Sermayesinde Gerçekleşen Değişimler' THEN n.try_ttm END) isl_serm
  FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri n
  JOIN evren e ON e.kod = n.hisse_senedi_kodu
  WHERE n.yil = 2026 AND n.ay = 9
    AND n.kalem IN ('İşletme Faaliyetlerinden Nakit Akışları',
      'Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları',
      'İşletme Sermayesinde Gerçekleşen Değişimler')
  GROUP BY n.hisse_senedi_kodu
),
kira AS (       -- kira ödemesi TTM: önce hazır TTM; yoksa 9A26 + 12A25 - 9A25; o da yoksa 9A26 x 4/3.
                -- Pozitif çıkan (tutarsız) değerler kullanılmaz.
  SELECT kod,
    CASE WHEN ttm < 0 THEN ttm
         WHEN d269 IS NOT NULL AND d2512 IS NOT NULL AND d259 IS NOT NULL
              AND d269 + d2512 - d259 < 0 THEN d269 + d2512 - d259
         WHEN d269 < 0 THEN d269 * 4 / 3 END kira_ttm
  FROM (
    SELECT n.hisse_senedi_kodu kod,
      MAX(CASE WHEN n.yil = 2026 AND n.ay = 9 THEN n.try_ttm END) ttm,
      MAX(CASE WHEN n.yil = 2026 AND n.ay = 9 THEN n.try_donemsel END) d269,
      MAX(CASE WHEN n.yil = 2025 AND n.ay = 12 THEN n.try_donemsel END) d2512,
      MAX(CASE WHEN n.yil = 2025 AND n.ay = 9 THEN n.try_donemsel END) d259
    FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri n
    JOIN evren e ON e.kod = n.hisse_senedi_kodu
    WHERE n.kalem = 'Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları'
      AND ((n.yil = 2026 AND n.ay = 9) OR (n.yil = 2025 AND n.ay IN (9,12)))
    GROUP BY n.hisse_senedi_kodu
  ) k0
),
pd_gecmis AS (
  SELECT hisse_senedi_kodu kod, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY pddd) med_pddd
  FROM hisse_senedi_tarihsel_carpanlar
  WHERE tarih_europe_istanbul >= '2024-06-01' AND pddd > 0
  GROUP BY hisse_senedi_kodu
),
pd_son AS (
  SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu kod, pddd
  FROM hisse_senedi_tarihsel_carpanlar
  WHERE tarih_europe_istanbul >= '2026-12-01' AND pddd IS NOT NULL
  ORDER BY hisse_senedi_kodu, tarih_europe_istanbul DESC
),
likidite AS (  -- son 3 ayın medyan günlük işlem hacmi (hacim kolonu zaten TL)
  SELECT m.kod, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY m.hacim_15_dk_gecikmeli) hacim
  FROM mumlar_gunluk_gh m JOIN evren e ON e.kod = m.kod
  WHERE m.zaman_utc >= TIMESTAMP '2026-09-18 00:00:00'
  GROUP BY m.kod
),
b AS (
  SELECT e.kod, e.sektor, e.pd, e.fdo, li.hacim, s.yil, s.ay, s.satis_try, s.guncel_marj, s.son_q, s.gy_q,
    t.med_marj, t.n_donem, t.pozitif_oran,
    CASE WHEN x.n_eski >= 4 THEN LEAST(t.med_marj, x.med_marj_1820) ELSE t.med_marj END normal_marj,
    s.satis_usd / NULLIF(t.med_satis_usd,0) usd_oran,
    COALESCE(bo.net_borc,0) net_borc, ps.pddd, pg.med_pddd,
    n.cfo + COALESCE(n.capex,0) + COALESCE(k.kira_ttm,0) fcf,
    n.isl_serm, k.kira_ttm kira
  FROM evren e JOIN son s ON s.kod = e.kod JOIN tarihsel t ON t.kod = e.kod
  LEFT JOIN eski x ON x.kod = e.kod LEFT JOIN borc bo ON bo.kod = e.kod
  LEFT JOIN nakit n ON n.kod = e.kod LEFT JOIN kira k ON k.kod = e.kod
  LEFT JOIN pd_son ps ON ps.kod = e.kod LEFT JOIN pd_gecmis pg ON pg.kod = e.kod
  LEFT JOIN likidite li ON li.kod = e.kod
  WHERE t.n_donem >= 12 AND s.yil = 2026 AND t.pozitif_oran >= 0.8
),
c AS (
  SELECT *,
    guncel_marj / NULLIF(normal_marj,0) doluluk,
    (son_q > guncel_marj AND son_q > gy_q AND son_q > 0) donus,
    CASE
      WHEN normal_marj >= 0.07 AND guncel_marj <= 0.80*normal_marj
           AND son_q > guncel_marj AND son_q > gy_q AND son_q > 0       THEN 'B Teyitli normalleşme'
      WHEN normal_marj >= 0.07 AND guncel_marj <= 0.65*normal_marj      THEN 'A Erken normalleşme'
      WHEN med_marj >= 0.07 AND guncel_marj >= 1.2*med_marj
           AND son_q >= gy_q AND usd_oran >= 1.0                        THEN 'C Yapısal büyüme'
    END grup
  FROM b
)
SELECT
  CASE WHEN grup <> 'C Yapısal büyüme' AND usd_oran < 0.75 THEN 'D Değer tuzağı adayı' ELSE grup END grup,
  kod, sektor, ROUND(pd/1e9,1) pd_mlr,
  ROUND(normal_marj*100,1) normal_marj, ROUND(med_marj*100,1) med_marj_6y,
  ROUND(guncel_marj*100,1) ttm_marj, ROUND(son_q*100,1) son_q, ROUND(gy_q*100,1) gy_q,
  ROUND(doluluk,2) doluluk, ROUND(usd_oran,2) usd_oran,
  ROUND((pd+net_borc)/(satis_try*guncel_marj),1) fd_ebit_ttm,
  ROUND((pd+net_borc)/(satis_try*normal_marj),1) fd_ebit_normal,
  ROUND(net_borc/(satis_try*GREATEST(normal_marj,guncel_marj)),1) nb_ebit,
  ROUND(fcf/1e6) fcf_mn, ROUND((fcf - GREATEST(COALESCE(isl_serm,0),0))/1e6) fcf_isyok_mn,
  ROUND(kira/1e6) kira_mn,
  ROUND(fcf/pd*100,1) fcf_verim, ROUND(pddd,2) pddd, ROUND(med_pddd,2) med_pddd,
  -- Eleme filtreleri artık satırı silmiyor; hangi filtreye takıldığını 1/0 bayrak olarak yazıyor
  -- (EVO'da metin birleştirme fonksiyonu yok). Hepsi 0 = geçti. Biri 1 = bilanço/değerleme nedeniyle
  -- elendi, ama ortam görüşüyle (ortam.csv) geri çağrılabilir. gerekce_uret.py bayrakları metne çevirir.
  CASE WHEN grup = 'C Yapısal büyüme' THEN
         CASE WHEN net_borc > 2*satis_try*guncel_marj THEN 1 ELSE 0 END
       ELSE CASE WHEN net_borc > 3*satis_try*normal_marj THEN 1 ELSE 0 END END e_borc,
  CASE WHEN grup = 'C Yapısal büyüme' THEN
         CASE WHEN (pd+net_borc)/(satis_try*guncel_marj) > 8 THEN 1 ELSE 0 END
       ELSE CASE WHEN (pd+net_borc)/(satis_try*normal_marj) > 10 THEN 1 ELSE 0 END END e_pahali,
  CASE WHEN grup = 'C Yapısal büyüme' THEN
         CASE WHEN fcf IS NULL OR fcf <= 0 THEN 1 ELSE 0 END
       ELSE CASE WHEN pddd > 1.1*med_pddd THEN 1 ELSE 0 END END e_ek,
  ROUND(hacim/1e6,1) hacim_mn, ROUND(fdo,1) fdo
FROM c
WHERE grup IS NOT NULL
ORDER BY grup, (pd+net_borc)/(satis_try*GREATEST(normal_marj,guncel_marj))
LIMIT 300;
