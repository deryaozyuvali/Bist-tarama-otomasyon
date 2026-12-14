-- YARDIMCI ÖLÇÜ (ana ölçü değil). ATL katmanının ana ölçüsü TÜM ZAMANLAR dibidir: buffett/atl_katmani.py.
-- Bu sorgu yalnızca 5 yıllık pencere ve TÜFE-reel dip uzaklığını yan bilgi olarak üretir.
-- F1–F9 + U1–U3'ten geçen / sınırda kalan kodlara uygulanır; elenmiş hisseyi geri almaz.
--   A1: XAU 5 yıllık dibe uzaklık  = (hisse/GRAMALTIN)_son ÷ min_5y − 1   (kullanıcının ATL dosyasıyla uyumlu ölçü)
--   A2: Reel 5 yıllık dibe uzaklık = (hisse/TUFE)_son ÷ min_5y − 1         (asıl engel TÜFE; son TÜFE ayına kadar)
--   Tüm zaman ATL kullanılmaz: eski hisselerde dip 1999–2001 krizine dayanıyor, karşılaştırılamıyor.
--   Sınıf:  A1 ≤ %25 ve U2/U3 yok  → FIRSAT   (fiyat düştü, değer düşmedi)
--           A1 ≤ %25 ve U2/U3 var  → HAKLI DÜŞÜŞ (fiyat değeri izliyor)
--           A1 > %25               → DİPTEN UZAK (kaliteyse adil fiyatı bekle / F7'ye bak)
-- Tarih literallerini çalıştırma gününe göre güncelle (5y başı, TÜFE başı). Kod listesi elle verilir.
WITH g AS (SELECT zaman_utc, kapanis AS au FROM mumlar_gunluk_gh WHERE kod = 'GRAMALTIN' AND zaman_utc >= TIMESTAMP '2021-12-14'),
h AS (SELECT m.kod, m.zaman_utc, m.kapanis / g.au AS x FROM mumlar_gunluk_gh m JOIN g ON g.zaman_utc = m.zaman_utc
      WHERE m.kod IN ('CLEBI','KLKIM','MAVI','NTGAZ','MTRKS','LOGO','SUWEN') AND m.zaman_utc >= TIMESTAMP '2021-12-14'),
s AS (SELECT kod, x AS son FROM (SELECT kod, x, ROW_NUMBER() OVER (PARTITION BY kod ORDER BY zaman_utc DESC) rn FROM h) a WHERE rn = 1),
a1 AS (SELECT h.kod, ROUND(CAST(100 * (MAX(s.son) / MIN(h.x) - 1) AS numeric), 1) AS xau_dip5y,
              ROUND(CAST(100 * (MAX(s.son) / MAX(h.x) - 1) AS numeric), 1) AS xau_tepe5y
       FROM h JOIN s ON s.kod = h.kod GROUP BY h.kod),
t AS (SELECT DATE_TRUNC('month', zaman_utc + INTERVAL '3 hours') ay, kapanis tufe FROM mumlar_gunluk_gh WHERE kod = 'TUFE' AND zaman_utc >= TIMESTAMP '2021-08-01'),
p AS (SELECT kod, DATE_TRUNC('month', zaman_utc + INTERVAL '3 hours') ay, kapanis,
             ROW_NUMBER() OVER (PARTITION BY kod, DATE_TRUNC('month', zaman_utc + INTERVAL '3 hours') ORDER BY zaman_utc DESC) rn
      FROM mumlar_gunluk_gh WHERE kod IN ('CLEBI','KLKIM','MAVI','NTGAZ','MTRKS','LOGO','SUWEN') AND zaman_utc >= TIMESTAMP '2021-08-01'),
r AS (SELECT p.kod, p.ay, p.kapanis / t.tufe AS r FROM p JOIN t ON t.ay = p.ay WHERE p.rn = 1),
rs AS (SELECT kod, r AS son FROM (SELECT kod, r, ROW_NUMBER() OVER (PARTITION BY kod ORDER BY ay DESC) k FROM r) z WHERE k = 1),
a2 AS (SELECT r.kod, ROUND(CAST(100 * (MAX(rs.son) / MIN(r.r) - 1) AS numeric), 1) AS reel_dip5y
       FROM r JOIN rs ON rs.kod = r.kod GROUP BY r.kod)
SELECT a1.kod, a1.xau_dip5y, a1.xau_tepe5y, a2.reel_dip5y,
       CASE WHEN a1.xau_dip5y <= 25 THEN 'DİBE YAKIN' ELSE 'DİPTEN UZAK' END AS fiyat_bolgesi
       -- U2/U3 bayrakları buffett_filtre.sql çıktısından birleştirilir → FIRSAT / HAKLI DÜŞÜŞ
FROM a1 LEFT JOIN a2 ON a2.kod = a1.kod
ORDER BY a1.xau_dip5y;
