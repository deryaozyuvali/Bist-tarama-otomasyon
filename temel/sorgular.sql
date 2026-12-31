-- Temel ön eleme için EVO (Fintables MCP) `veri_sorgula` sorguları.
-- Her sorgu en fazla 300 satır döndürür: her birini önce "LIMIT 300", sonra
-- "LIMIT 300 OFFSET 300" ile iki sayfa çalıştır, sonuçları birleştirip
-- temel/ham/<dosya>.csv olarak kaydet (temel/evo_to_csv.py).
-- Kapsam: 'default' şablonlu (banka/sigorta/leasing/faktoring hariç), 2026+ dönemi olan şirketler.
-- NOT: Yıl sabitleri (2026, 2022-2025, 2021-11-25) her çeyrekte güncellenmeli.

-- ===================== ham/gelir.csv =====================
WITH son AS (SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu, yil, ay FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026 ORDER BY hisse_senedi_kodu, yil DESC, ay DESC)
SELECT g.hisse_senedi_kodu kod, s.yil, s.ay,
SUM(CASE WHEN g.yil=s.yil AND (g.kalem LIKE 'Satış Gelirleri%' OR g.kalem='Toplam Hasılat') THEN g.try_ttm END) satis,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Brüt Kar (Zarar)' THEN g.try_ttm END) brut,
SUM(CASE WHEN g.yil=s.yil AND g.kalem IN ('Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)') THEN g.try_ttm END) opex,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Faaliyet Karı (Zararı)' THEN g.try_ttm END) faal_kar,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='FAVÖK' THEN g.try_ttm END) favok,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Amortisman' THEN g.try_ttm END) amort,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='(Esas Faaliyet Dışı) Finansal Giderler (-)' THEN g.try_ttm END) fin_gider,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Sürdürülen Faaliyetler Vergi Öncesi Karı (Zararı)' THEN g.try_ttm END) vok,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Sürdürülen Faaliyetler Vergi Geliri (Gideri)' THEN g.try_ttm END) vergi,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Dönem Karı (Zararı)' THEN g.try_ttm END) donem_kar,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Azınlık Payları' THEN g.try_ttm END) azinlik_kar,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Ana Ortaklık Payları' THEN g.try_ttm END) ana_kar,
SUM(CASE WHEN g.yil=s.yil AND (g.kalem LIKE 'Satış Gelirleri%' OR g.kalem='Toplam Hasılat') THEN g.usd_ttm END) satis_usd0,
SUM(CASE WHEN g.yil=s.yil-1 AND (g.kalem LIKE 'Satış Gelirleri%' OR g.kalem='Toplam Hasılat') THEN g.usd_ttm END) satis_usd1,
SUM(CASE WHEN g.yil=s.yil-1 AND g.kalem='Brüt Kar (Zarar)' THEN g.usd_ttm END) brut_usd1,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Brüt Kar (Zarar)' THEN g.usd_ttm END) brut_usd0,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Faaliyet Karı (Zararı)' THEN g.usd_ttm END) faal_usd0,
SUM(CASE WHEN g.yil=s.yil-1 AND g.kalem='Faaliyet Karı (Zararı)' THEN g.usd_ttm END) faal_usd1,
SUM(CASE WHEN g.yil=s.yil AND g.kalem='Ana Ortaklık Payları' THEN g.usd_ttm END) ana_usd0,
SUM(CASE WHEN g.yil=s.yil-1 AND g.kalem='Ana Ortaklık Payları' THEN g.usd_ttm END) ana_usd1,
SUM(CASE WHEN g.yil=s.yil-2 AND g.kalem='Ana Ortaklık Payları' THEN g.usd_ttm END) ana_usd2,
SUM(CASE WHEN g.yil=s.yil-3 AND g.kalem='Ana Ortaklık Payları' THEN g.usd_ttm END) ana_usd3
FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri g JOIN son s ON g.hisse_senedi_kodu=s.hisse_senedi_kodu AND g.ay=s.ay AND g.yil BETWEEN s.yil-3 AND s.yil
GROUP BY 1,2,3 ORDER BY 1 LIMIT 300;

-- ===================== ham/nakit.csv =====================
WITH son AS (SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu, yil, ay FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026 ORDER BY hisse_senedi_kodu, yil DESC, ay DESC)
SELECT n.hisse_senedi_kodu kod,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN n.try_ttm END) cfo,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem='Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN n.try_ttm END) capex,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem IN ('Kira Ödemeleri','Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları') THEN n.try_ttm END) kira,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem='Ödenen Temettüler' THEN n.try_ttm END) temettu_odenen,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem='İşletmenin Kendi Paylarını ve Diğer Özkaynağa Dayalı Araçlarını Almasıyla İlgili Nakit Çıkışları' THEN n.try_ttm END) geri_alim,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem IN ('Bağlı Ortaklıkların Kontrolünün Elde Edilmesine Yönelik Alışlara İlişkin Nakit Çıkışları','Bağlı Ortaklıklarda İlave Pay Alımlarına ilişkin Nakit Çıkışları','İştiraklar ve/veya İş Ortaklıkları Pay Alımı veya Sermaye Artırımı Sebebiyle Oluşan Nakit Çıkışları','Bağlı Ortaklıklardaki Kontrolün Kaybına Yol Açmayan Şekilde Ortaklık Payları Değişmelerinden Kaynaklanan Nakit Çıkışları') THEN n.try_ttm END) edinim,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem='Ödenen Faiz' THEN n.try_ttm END) odenen_faiz,
SUM(CASE WHEN n.yil=s.yil AND n.ay=s.ay AND n.kalem='Pay ve Diğer Özkaynağa Dayalı Araçların İhracından Kaynaklanan Nakit Girişleri' THEN n.try_ttm END) pay_ihrac,
SUM(CASE WHEN n.ay=12 AND n.yil=2025 AND n.kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN n.try_donemsel END) cfo_2025,
SUM(CASE WHEN n.ay=12 AND n.yil=2024 AND n.kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN n.try_donemsel END) cfo_2024,
SUM(CASE WHEN n.ay=12 AND n.yil=2023 AND n.kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN n.try_donemsel END) cfo_2023,
SUM(CASE WHEN n.ay=12 AND n.yil=2022 AND n.kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN n.try_donemsel END) cfo_2022,
SUM(CASE WHEN n.ay=12 AND n.yil=2025 AND n.kalem='Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN n.try_donemsel END) capex_2025,
SUM(CASE WHEN n.ay=12 AND n.yil=2024 AND n.kalem='Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN n.try_donemsel END) capex_2024,
SUM(CASE WHEN n.ay=12 AND n.yil=2023 AND n.kalem='Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN n.try_donemsel END) capex_2023,
SUM(CASE WHEN n.ay=12 AND n.yil=2022 AND n.kalem='Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları' THEN n.try_donemsel END) capex_2022,
SUM(CASE WHEN n.ay=12 AND n.yil=2025 AND n.kalem IN ('Kira Ödemeleri','Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları') THEN n.try_donemsel END) kira_2025,
SUM(CASE WHEN n.ay=12 AND n.yil=2024 AND n.kalem IN ('Kira Ödemeleri','Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları') THEN n.try_donemsel END) kira_2024,
SUM(CASE WHEN n.ay=12 AND n.yil=2023 AND n.kalem IN ('Kira Ödemeleri','Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları') THEN n.try_donemsel END) kira_2023,
SUM(CASE WHEN n.ay=12 AND n.yil=2022 AND n.kalem IN ('Kira Ödemeleri','Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları') THEN n.try_donemsel END) kira_2022
FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri n JOIN son s ON n.hisse_senedi_kodu=s.hisse_senedi_kodu AND ((n.yil=s.yil AND n.ay=s.ay) OR (n.ay=12 AND n.yil BETWEEN 2022 AND 2025))
GROUP BY 1 ORDER BY 1 LIMIT 300;

-- ===================== ham/amortisman.csv =====================
SELECT n.hisse_senedi_kodu kod,
SUM(CASE WHEN n.yil=2025 THEN n.try_donemsel END) amort_2025,
SUM(CASE WHEN n.yil=2024 THEN n.try_donemsel END) amort_2024,
SUM(CASE WHEN n.yil=2023 THEN n.try_donemsel END) amort_2023,
SUM(CASE WHEN n.yil=2022 THEN n.try_donemsel END) amort_2022
FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri n
WHERE n.ay=12 AND n.yil BETWEEN 2022 AND 2025 AND n.kalem='Amortisman ve İtfa Gideri İle İlgili Düzeltmeler'
AND n.hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026)
GROUP BY 1 ORDER BY 1 LIMIT 300;

-- ===================== ham/bilanco.csv =====================
WITH son AS (SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu, yil, ay FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026 ORDER BY hisse_senedi_kodu, yil DESC, ay DESC)
SELECT b.hisse_senedi_kodu kod,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Nakit ve Nakit Benzerleri' THEN b.try_donemsel END) nakit,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Ticari Alacaklar' THEN b.try_donemsel END) tic_alacak,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Ticari Borçlar' THEN b.try_donemsel END) tic_borc,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Stoklar' THEN b.try_donemsel END) stok,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Toplam Dönen Varlıklar' THEN b.try_donemsel END) donen,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Toplam Kısa Vadeli Yükümlülükler' THEN b.try_donemsel END) kvy,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Toplam Varlıklar' THEN b.try_donemsel END) aktif,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Net Borç' THEN b.try_donemsel END) net_borc,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Toplam Finansal Borçlar' THEN b.try_donemsel END) fin_borc,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Toplam Kısa Vadeli Finansal Borçlar' THEN b.try_donemsel END) kv_fin_borc,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Ana Ortaklığa Ait Özkaynaklar' THEN b.try_donemsel END) ana_ozk,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Azınlık Payları' THEN b.try_donemsel END) azinlik_ozk,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Toplam Özkaynaklar' THEN b.try_donemsel END) ozk,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Maddi Olmayan Duran Varlıklar' THEN b.try_donemsel END) modv,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Kullanım Hakkı Varlıkları' THEN b.try_donemsel END) kullanim_hakki,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Müşteri Sözleşmelerinden Doğan Varlıklar' THEN b.try_donemsel END) mus_soz_varlik,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Ticari Alacaklar' THEN b.usd_donemsel END) tic_alacak_usd0,
SUM(CASE WHEN b.yil=s.yil-1 AND b.kalem='Ticari Alacaklar' THEN b.usd_donemsel END) tic_alacak_usd1,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Net Borç' THEN b.usd_donemsel END) net_borc_usd0,
SUM(CASE WHEN b.yil=s.yil-1 AND b.kalem='Net Borç' THEN b.usd_donemsel END) net_borc_usd1,
SUM(CASE WHEN b.yil=s.yil AND b.kalem='Maddi Olmayan Duran Varlıklar' THEN b.usd_donemsel END) modv_usd0,
SUM(CASE WHEN b.yil=s.yil-1 AND b.kalem='Maddi Olmayan Duran Varlıklar' THEN b.usd_donemsel END) modv_usd1
FROM hisse_finansal_tablolari_bilanco_kalemleri b JOIN son s ON b.hisse_senedi_kodu=s.hisse_senedi_kodu AND b.ay=s.ay AND b.yil BETWEEN s.yil-1 AND s.yil
GROUP BY 1 ORDER BY 1 LIMIT 300;

-- ===================== ham/piyasa.csv =====================
SELECT h.hisse_senedi_kodu kod, h.piyasa_degeri, h.son_fiyat, h.fiili_dolasim_orani, se.baslik sektor,
(SELECT MAX(ha.ilk_islem_tarihi_europe_istanbul) FROM halka_arzlar ha WHERE ha.hisse_senedi_kodu=h.hisse_senedi_kodu) halka_arz_tarihi,
(SELECT COUNT(*) FROM hisse_senedi_sermaye_artirimlari sa WHERE sa.hisse_senedi_kodu=h.hisse_senedi_kodu AND sa.ihrac_orani>0 AND sa.tarih_europe_istanbul>=DATE '2021-11-25') bedelli_5y,
(SELECT MAX(sa.tarih_europe_istanbul) FROM hisse_senedi_sermaye_artirimlari sa WHERE sa.hisse_senedi_kodu=h.hisse_senedi_kodu AND sa.ihrac_orani>0) son_bedelli,
(SELECT COUNT(DISTINCT EXTRACT(YEAR FROM t.tarih_europe_istanbul)) FROM hisse_senedi_temettuler t WHERE t.hisse_senedi_kodu=h.hisse_senedi_kodu AND t.tarih_europe_istanbul>=DATE '2021-11-25' AND t.nakit_temettu>0) temettu_yil_5y,
(SELECT MAX(t.tarih_europe_istanbul) FROM hisse_senedi_temettuler t WHERE t.hisse_senedi_kodu=h.hisse_senedi_kodu AND t.nakit_temettu>0) son_temettu
FROM hisse_senetleri h LEFT JOIN sektorler se ON se.id=h.sektor_id
WHERE h.hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026)
ORDER BY 1 LIMIT 300;

-- ===================== ham/cagkan/rasyo_girdi.csv (cagkan_deger.py) =====================
-- Tarihler (2026-12-24, 2026/9) yeni çeyrekte güncellenir. İlk sorguyu harf aralıklarıyla böl (A-F, G-N, O-Z): en fazla 300 satır döner.
-- bas, gun, gun_fd ve çarpan ortancaları. İşi ya da muhasebesi değişenlerde (cagkan_deger.IS_DEGISTI, MALIYET) yalnız CSV'deki bas gününden sonrası:
-- WHERE'e "AND tarih_europe_istanbul >= DATE '<bas>'" ekle. *20 sütunları: tarih < DATE '2020-03-01' ve PERCENTILE_CONT yerine AVG; onlar değişmez.
SELECT hisse_senedi_kodu kod, MIN(CAST(tarih_europe_istanbul AS text)) bas, COUNT(*) gun,
COUNT(CASE WHEN tarih_europe_istanbul >= DATE '2017-03-14' THEN 1 END) gun_fd,
ROUND(CAST(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY CASE WHEN fd_favok>0 AND fd_favok<100 THEN fd_favok END) AS numeric),3) fd,
COUNT(CASE WHEN fd_favok>0 AND fd_favok<100 THEN 1 END) fd_gun,
ROUND(CAST(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY CASE WHEN fk>0 AND fk<100 THEN fk END) AS numeric),3) fk,
COUNT(CASE WHEN fk>0 AND fk<100 THEN 1 END) fk_gun,
ROUND(CAST(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY CASE WHEN pddd>0 AND pddd<50 THEN pddd END) AS numeric),3) pd,
COUNT(CASE WHEN pddd>0 AND pddd<50 THEN 1 END) pd_gun
FROM hisse_senedi_tarihsel_carpanlar
WHERE tarih_europe_istanbul <= DATE '2026-12-24' AND EXTRACT(DOW FROM tarih_europe_istanbul) NOT IN (0,6) AND hisse_senedi_kodu < 'G'
GROUP BY hisse_senedi_kodu ORDER BY kod LIMIT 300;

-- fs, fs_gun: günlük FD/Satış (Evo'nun fd_s sütunu boş). <YAZILIM>: cagkan_deger.YAZILIM listesi. Her gün, o gün yayımlanmış son raporla eşlenir;
-- 2021/12 ve 2022/12 dönemleri hariç (Evo'daki rakamları sonradan enflasyona göre düzeltilmiş, PD/DD ise ilk yayımlanan özkaynakla).
WITH q AS (SELECT hisse_senedi_kodu k, yil, ay, CAST(yayinlanma_tarihi_utc AT TIME ZONE 'Europe/Istanbul' AS date) y,
LEAD(CAST(yayinlanma_tarihi_utc AT TIME ZONE 'Europe/Istanbul' AS date)) OVER (PARTITION BY hisse_senedi_kodu ORDER BY yil, ay) y2
FROM hisse_finansal_tablolari WHERE hisse_senedi_kodu IN (<YAZILIM>)),
b AS (SELECT hisse_senedi_kodu k, yil, ay, SUM(CASE WHEN kalem='Ana Ortaklığa Ait Özkaynaklar' THEN CAST(try_donemsel AS numeric) END) ozk,
SUM(CASE WHEN kalem='Finansal Borçlar' THEN CAST(try_donemsel AS numeric) END) borc,
SUM(CASE WHEN kalem='Nakit ve Nakit Benzerleri' THEN CAST(try_donemsel AS numeric) END) nakit,
SUM(CASE WHEN kalem='Finansal Yatırımlar' AND satir_no=2 THEN CAST(try_donemsel AS numeric) END) fy
FROM hisse_finansal_tablolari_bilanco_kalemleri WHERE hisse_senedi_kodu IN (<YAZILIM>) GROUP BY hisse_senedi_kodu, yil, ay),
s AS (SELECT hisse_senedi_kodu k, yil, ay, MAX(CASE WHEN kalem='Satış Gelirleri' THEN CAST(try_ttm AS numeric) END) satis
FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri WHERE hisse_senedi_kodu IN (<YAZILIM>) GROUP BY hisse_senedi_kodu, yil, ay),
g AS (SELECT q.k, d.tarih_europe_istanbul t, (d.pddd*b.ozk + COALESCE(b.borc,0) - COALESCE(b.nakit,0) - COALESCE(b.fy,0))/NULLIF(s.satis,0) x
FROM hisse_senedi_tarihsel_carpanlar d
JOIN q ON q.k=d.hisse_senedi_kodu AND d.tarih_europe_istanbul>q.y AND d.tarih_europe_istanbul<=COALESCE(q.y2, DATE '2026-12-24')
JOIN b ON b.k=q.k AND b.yil=q.yil AND b.ay=q.ay JOIN s ON s.k=q.k AND s.yil=q.yil AND s.ay=q.ay
WHERE d.tarih_europe_istanbul<=DATE '2026-12-24' AND NOT (q.ay=12 AND q.yil IN (2021,2022)))
SELECT k kod, COUNT(CASE WHEN x>0 AND x<100 THEN 1 END) fs_gun,
ROUND(CAST(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY CASE WHEN x>0 AND x<100 THEN x END) AS numeric),3) fs FROM g GROUP BY k ORDER BY k LIMIT 50;

-- vok, npp, satis (son 12 ay, mn TL). 2026/9 raporu olmayanlarda son dönem; DOCO'nun TL sütunları boş, eur_ttm x kur.
SELECT hisse_senedi_kodu kod, MAX(CASE WHEN kalem='Sürdürülen Faaliyetler Vergi Öncesi Karı (Zararı)' THEN ROUND(CAST(try_ttm AS numeric)/1000000,3) END) vok,
MAX(CASE WHEN kalem='Net Parasal Pozisyon Kazançları (Kayıpları)' THEN ROUND(CAST(try_ttm AS numeric)/1000000,3) END) npp,
MAX(CASE WHEN kalem='Satış Gelirleri' THEN ROUND(CAST(try_ttm AS numeric)/1000000,3) END) satis
FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri WHERE yil=2026 AND ay=9 GROUP BY hisse_senedi_kodu ORDER BY kod LIMIT 300;

-- ozk, top (son bilanço, mn TL)
SELECT hisse_senedi_kodu kod, MAX(CASE WHEN kalem='Ana Ortaklığa Ait Özkaynaklar' THEN ROUND(CAST(try_donemsel AS numeric)/1000000,3) END) ozk,
MAX(CASE WHEN kalem='Toplam Özkaynaklar' THEN ROUND(CAST(try_donemsel AS numeric)/1000000,3) END) top
FROM hisse_finansal_tablolari_bilanco_kalemleri WHERE yil=2026 AND ay=9 GROUP BY hisse_senedi_kodu ORDER BY kod LIMIT 300;

-- ===================== ham/temettu/girdi.csv (temettu_degeri.py; 2024'ten beri temettü ödeyenler) =====================
-- d21..d27 ve m24..m26: hisse_senedi_temettuler. Her yıl için aynı kalıp; m = SUM(nakit_temettu * EXTRACT(MONTH FROM tarih_europe_istanbul)).
SELECT hisse_senedi_kodu kod, SUM(CASE WHEN tarih_europe_istanbul BETWEEN '2026-01-01' AND '2026-12-31' THEN nakit_temettu END) d26
FROM hisse_senedi_temettuler WHERE tarih_europe_istanbul >= '2021-01-01' GROUP BY 1 ORDER BY 1 LIMIT 300;
-- k23..k26 (ay=12 yıllık, 2026/9 son 12 ay): gelir tablosu 'Ana Ortaklık Payları' try_ttm; o23..o26: bilanço 'Ana Ortaklığa Ait Özkaynaklar' try_donemsel.
-- son_fiyat, piyasa_degeri, sermaye, pb: hisse_senetleri; sektor: sektorler.

-- ===================== ham/fiyat_varlik/girdi.csv (fiyat_varlik.py) =====================
-- p24, p26: düzeltilmiş kapanış, 31.12.2024 ve 30.12.2026 (mumlar_gunluk_gh; zaman_utc bir gün önce 21:00). 300'erlik sayfalar.
SELECT kod, MAX(CASE WHEN zaman_utc < TIMESTAMP '2025-01-01 00:00:00' THEN kapanis END) p24, MAX(CASE WHEN zaman_utc > TIMESTAMP '2026-12-01 00:00:00' THEN kapanis END) p26
FROM mumlar_gunluk_gh WHERE kod IN (SELECT hisse_senedi_kodu FROM hisse_senetleri) AND ((zaman_utc >= TIMESTAMP '2024-12-30 12:00:00' AND zaman_utc < TIMESTAMP '2024-12-31 12:00:00')
OR (zaman_utc >= TIMESTAMP '2026-12-29 12:00:00' AND zaman_utc < TIMESTAMP '2026-12-30 12:00:00')) GROUP BY kod ORDER BY kod LIMIT 300;
-- f24 (2024/12), f259 (2025/9), f25 (2025/12), f26 (2026/9): gelir tablosu 'FAVÖK' try_ttm; fd24, fd26: fonksiyonel para birimi USD/EUR olanlarda usd_ttm/eur_ttm.

-- ===================== Katman 3-11 (metodoloji/METODOLOJI.md) =====================
-- Hepsi 300'erlik sayfalarla; bilanço ve gelir tablosu 2026/9 alım gücüyle TL.
-- ham/isletme_sermayesi/girdi.csv: 2024/12 ve 2025/9, 2025/12, 2026/3, 2026/6, 2026/9 bilanço kalemlerinin toplamı ve dönem sayısı (ortalama için); gelir ve nakit akışı 2024/12 ve 2026/9 try_ttm
-- (Satış Gelirleri, FAVÖK, vergi, ödenen faiz, işletme sermayesi değişimi).
-- ham/perakende/girdi.csv: BIMAS, MGROS, SOKM, CRFSA, BIZIM; 2017-2026, aynı kalemler ve kira ödemesi.
-- ham/bilesik/yil_sonu.csv: her yıl 20-30 Aralık arasındaki son kapanış (mumlar_gunluk_gh). ham/bayes/fiyat.csv: aynı tablodan bilanço son günlerine göre dokuz tarih.
-- ham/bayes/favok_ceyrek.csv: 'FAVÖK' try_ceyreklik / 1e6, 2022/4 - 2026/9.
-- ham/sermaye_yapisi/bedelli.csv: yıl başına bedelli oranı toplamı (ihrac_orani > 0), 2017-2026.
-- ham/guvenlik/carpan_yil_sonu.csv (pddd, fd_favok) ve fk_yil_sonu.csv (fk): hisse_senedi_tarihsel_carpanlar, her yıl 20-30 Aralık'taki son satır (ROW_NUMBER).
-- ham/guvenlik/ozkaynak.csv: 'Ana Ortaklığa Ait Özkaynaklar' try_donemsel / 1e6; 2023/12, 2024/9, 2024/12, 2025/9, 2025/12, 2026/9.
-- ham/guvenlik/beta.csv: günlük getirinin bütün hisselerin eşit ağırlıklı ortalamasına göre eğimi, 2025-2026.
WITH g AS (SELECT kod, zaman_utc, kapanis / NULLIF(LAG(kapanis) OVER (PARTITION BY kod ORDER BY zaman_utc), 0) - 1 r FROM mumlar_gunluk_gh
WHERE zaman_utc >= '2024-12-30 12:00' AND zaman_utc < '2026-12-30 12:00' AND kod IN (SELECT hisse_senedi_kodu FROM hisse_senetleri)), p AS (SELECT zaman_utc, AVG(r) m FROM g GROUP BY zaman_utc)
SELECT g.kod, REGR_SLOPE(g.r, p.m) beta, CORR(g.r, p.m) kor, COUNT(g.r) n FROM g JOIN p ON p.zaman_utc = g.zaman_utc GROUP BY g.kod HAVING COUNT(g.r) > 350 ORDER BY g.kod LIMIT 300;
-- ham/doviz/pozisyon.csv: KAP rapor metinlerinden (python3 temel/doviz_pozisyonu.py oku KLASOR). ham/doviz/yurtdisi.csv:
SELECT hisse_senedi_kodu kod, ROUND(SUM(CASE WHEN kalem='Yurt Dışı Satışlar' THEN CAST(try_ttm AS numeric) END)/1000000,1) yd, ROUND(SUM(CASE WHEN kalem='Yurt İçi Satışlar' THEN CAST(try_ttm AS numeric) END)/1000000,1) yi,
ROUND(SUM(CASE WHEN kalem='Satış Gelirleri' THEN CAST(try_ttm AS numeric) END)/1000000,1) s FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri
WHERE yil=2026 AND ay=9 AND kalem IN ('Yurt Dışı Satışlar','Yurt İçi Satışlar','Satış Gelirleri') GROUP BY hisse_senedi_kodu ORDER BY hisse_senedi_kodu LIMIT 300;
-- ham/katman/pay.csv: hisse_senetleri.odenmis_sermaye / 1e6; fiyat = ham/fiyat_varlik/girdi.csv p26 (30.12.2026), yoksa son_fiyat..
-- ham/katman/oynaklik.csv: günlük getirinin standart sapması, 2024 (s24) ve 2026 (s26):
WITH g AS (SELECT kod, zaman_utc, LN(kapanis / NULLIF(LAG(kapanis) OVER (PARTITION BY kod ORDER BY zaman_utc), 0)) r FROM mumlar_gunluk_gh WHERE zaman_utc >= '2023-12-28 12:00' AND zaman_utc < '2026-12-30 12:00'
AND kapanis > 0 AND kod IN (SELECT hisse_senedi_kodu FROM hisse_senetleri)) SELECT kod, ROUND(CAST(STDDEV(CASE WHEN zaman_utc < '2024-12-31 12:00' THEN r END) AS numeric),5) s24,
ROUND(CAST(STDDEV(CASE WHEN zaman_utc >= '2025-12-31 12:00' THEN r END) AS numeric),5) s26 FROM g GROUP BY kod ORDER BY kod LIMIT 300;
-- ham/hissedar_nakdi/akim.csv (katman 14): bilançodan 'Net Borç' n23, n24, n25 (ay=12), n259, n26 (ay=9); nakit akışından h = 'Ödenen Temettüler' + pay geri alımı + pay satışı + 'Pay ve Diğer Özkaynağa Dayalı Araçların İhracından
-- Kaynaklanan Nakit Girişleri', o = 'Ödenen Faiz', a = 'Alınan Faiz' (bütün bölümler); 24 ve 25: try_donemsel (ay=12), 26: 2026/9 try_ttm. Hepsi / 1e6. gecmis.csv: n22 (2022/12), h23 (2023/12), aynı kalemler.
SELECT hisse_senedi_kodu kod, ROUND(SUM(CASE WHEN yil=2023 AND ay=12 THEN try_donemsel END)/1000000.0,1) n23, ROUND(SUM(CASE WHEN yil=2024 AND ay=12 THEN try_donemsel END)/1000000.0,1) n24,
ROUND(SUM(CASE WHEN yil=2025 AND ay=9 THEN try_donemsel END)/1000000.0,1) n259, ROUND(SUM(CASE WHEN yil=2025 AND ay=12 THEN try_donemsel END)/1000000.0,1) n25, ROUND(SUM(CASE WHEN yil=2026 AND ay=9 THEN try_donemsel END)/1000000.0,1) n26
FROM hisse_finansal_tablolari_bilanco_kalemleri WHERE kalem='Net Borç' AND yil>=2023 AND ay IN (9,12) GROUP BY hisse_senedi_kodu ORDER BY hisse_senedi_kodu LIMIT 300;

-- ===================== Katmanlı metodolojinin kendi verisi (katman_veri.py, bayes.py uzun geçmiş) =====================
-- 300'erlik sayfalar (LIMIT 300 OFFSET 300); tutarlar milyon TL. kap_ek.csv Evo'dan değil KAP tablolarından: python3 temel/katman_veri.py KLASOR.
-- 2016-2021 o yılın parasıyla, 2022 ve sonrası yıllıklar 2026/9 alım gücüyle. FAVÖK, Net Borç hazır satırları 2021/12'de başlar; gelir tablosu, nakit akışı ve bilanço 2016'ya gider.
-- ham/katman/bilanco.csv
WITH son AS (SELECT DISTINCT ON (hisse_senedi_kodu) hisse_senedi_kodu, yil, ay FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026 ORDER BY hisse_senedi_kodu, yil DESC, ay DESC)
SELECT b.hisse_senedi_kodu kod, s.ay,
SUM(CASE WHEN b.kalem='Nakit ve Nakit Benzerleri' THEN b.try_donemsel END) nakit,
SUM(CASE WHEN b.kalem='Ticari Alacaklar' THEN b.try_donemsel END) tic_alacak,
SUM(CASE WHEN b.kalem='Stoklar' THEN b.try_donemsel END) stok,
SUM(CASE WHEN b.kalem='Toplam Varlıklar' THEN b.try_donemsel END) aktif,
SUM(CASE WHEN b.kalem='Net Borç' THEN b.try_donemsel END) net_borc,
SUM(CASE WHEN b.kalem='Toplam Finansal Borçlar' THEN b.try_donemsel END) fin_borc,
SUM(CASE WHEN b.kalem='Toplam Kısa Vadeli Finansal Borçlar' THEN b.try_donemsel END) kv_fin_borc,
SUM(CASE WHEN b.kalem='Ana Ortaklığa Ait Özkaynaklar' THEN b.try_donemsel END) ana_ozk,
SUM(CASE WHEN b.kalem='Azınlık Payları' THEN b.try_donemsel END) azinlik_ozk,
SUM(CASE WHEN b.kalem='Toplam Özkaynaklar' THEN b.try_donemsel END) ozk,
SUM(CASE WHEN b.kalem='Maddi Olmayan Duran Varlıklar' THEN b.try_donemsel END) modv,
SUM(CASE WHEN b.kalem='Kullanım Hakkı Varlıkları' THEN b.try_donemsel END) kullanim_hakki,
SUM(CASE WHEN b.kalem='Finansal Yatırımlar' THEN b.try_donemsel END) fin_yat,
SUM(CASE WHEN b.kalem IN ('Özkaynak Yöntemiyle Değerlenen Yatırımlar','İştirakler, İş Ortaklıkları ve Bağlı Ortaklıklardaki Yatırımlar') THEN b.try_donemsel END) istirak
FROM hisse_finansal_tablolari_bilanco_kalemleri b JOIN son s ON b.hisse_senedi_kodu=s.hisse_senedi_kodu AND b.ay=s.ay AND b.yil=s.yil
GROUP BY 1,2 ORDER BY 1 LIMIT 300;
-- ham/katman/nakit.csv
SELECT hisse_senedi_kodu kod,
SUM(CASE WHEN yil=2024 AND ay=12 AND kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN try_donemsel END) c24,
SUM(CASE WHEN yil=2025 AND ay=12 AND kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN try_donemsel END) c25,
SUM(CASE WHEN yil=2025 AND ay=9 AND kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN try_donemsel END) c259,
SUM(CASE WHEN yil=2026 AND ay=9 AND kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN try_donemsel END) c26,
SUM(CASE WHEN yil=2026 AND ay=9 AND kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN try_ttm END) cttm,
SUM(CASE WHEN yil=2024 AND ay=12 AND (kalem LIKE 'Maddi ve Maddi Olmayan Duran Varlıkların Alım%' OR kalem LIKE 'Yatırım Amaçlı Gayrimenkul Alım%') THEN try_donemsel END) y24,
SUM(CASE WHEN yil=2025 AND ay=12 AND (kalem LIKE 'Maddi ve Maddi Olmayan Duran Varlıkların Alım%' OR kalem LIKE 'Yatırım Amaçlı Gayrimenkul Alım%') THEN try_donemsel END) y25,
SUM(CASE WHEN yil=2025 AND ay=9 AND (kalem LIKE 'Maddi ve Maddi Olmayan Duran Varlıkların Alım%' OR kalem LIKE 'Yatırım Amaçlı Gayrimenkul Alım%') THEN try_donemsel END) y259,
SUM(CASE WHEN yil=2026 AND ay=9 AND (kalem LIKE 'Maddi ve Maddi Olmayan Duran Varlıkların Alım%' OR kalem LIKE 'Yatırım Amaçlı Gayrimenkul Alım%') THEN try_donemsel END) y26,
SUM(CASE WHEN yil=2024 AND ay=12 AND kalem LIKE 'Kira %' AND kalem LIKE '%deme%' THEN try_donemsel END) k24,
SUM(CASE WHEN yil=2025 AND ay=12 AND kalem LIKE 'Kira %' AND kalem LIKE '%deme%' THEN try_donemsel END) k25,
SUM(CASE WHEN yil=2025 AND ay=9 AND kalem LIKE 'Kira %' AND kalem LIKE '%deme%' THEN try_donemsel END) k259,
SUM(CASE WHEN yil=2026 AND ay=9 AND kalem LIKE 'Kira %' AND kalem LIKE '%deme%' THEN try_donemsel END) k26
FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri WHERE ((yil=2024 AND ay=12) OR (yil=2025 AND ay IN (9,12)) OR (yil=2026 AND ay=9))
AND hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026) GROUP BY 1 ORDER BY 1 LIMIT 300;
-- ham/katman/gelir.csv
SELECT g.hisse_senedi_kodu kod,
MAX(CASE WHEN g.yil=2026 AND g.kalem='Amortisman' THEN g.try_ttm END) am26, MAX(CASE WHEN g.yil=2025 AND g.kalem='Amortisman' THEN g.try_ttm END) am25, MAX(CASE WHEN g.yil=2024 AND g.kalem='Amortisman' THEN g.try_ttm END) am24,
MAX(CASE WHEN g.yil=2026 AND g.kalem='FAVÖK' THEN g.try_ttm END) f26, MAX(CASE WHEN g.yil=2024 AND g.kalem='FAVÖK' THEN g.try_ttm END) f24, MAX(CASE WHEN g.yil=2026 AND g.kalem='Brüt Kar (Zarar)' THEN g.try_ttm END) brut26,
SUM(CASE WHEN g.yil=2026 AND g.kalem IN ('Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)') THEN g.try_ttm END) opex26, MAX(CASE WHEN g.yil=2026 AND g.kalem='Satış Gelirleri' THEN g.try_ttm END) satis26
FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri g WHERE ((g.yil=2026 AND g.ay=9) OR (g.yil IN (2024,2025) AND g.ay=12)) AND g.hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026) GROUP BY 1 ORDER BY 1 LIMIT 300;
-- ham/katman/sirket.csv
SELECT h.hisse_senedi_kodu kod, h.unvan, se.baslik sektor, h.fonksiyonel_para_birimi pb,
(SELECT SUM(n.try_ttm) FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri n WHERE n.hisse_senedi_kodu=h.hisse_senedi_kodu AND n.yil=2026 AND n.ay=9 AND n.kalem='Ödenen Faiz') odenen_faiz,
(SELECT COUNT(DISTINCT EXTRACT(YEAR FROM t.tarih_europe_istanbul)) FROM hisse_senedi_temettuler t WHERE t.hisse_senedi_kodu=h.hisse_senedi_kodu AND t.tarih_europe_istanbul>=DATE '2022-01-01' AND t.nakit_temettu>0) temettu_yil
FROM hisse_senetleri h LEFT JOIN sektorler se ON se.id=h.sektor_id WHERE h.hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE yil>=2026) ORDER BY 1 LIMIT 300;
-- ham/katman/nakit_10yil.csv
SELECT hisse_senedi_kodu kod,
SUM(CASE WHEN yil=2016 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c16, SUM(CASE WHEN yil=2017 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c17, SUM(CASE WHEN yil=2018 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c18, SUM(CASE WHEN yil=2019 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c19, SUM(CASE WHEN yil=2020 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c20, SUM(CASE WHEN yil=2021 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c21, SUM(CASE WHEN yil=2022 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c22, SUM(CASE WHEN yil=2023 AND kalem LIKE 'İşletme F%' THEN try_donemsel END) c23,
SUM(CASE WHEN yil=2016 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y16, SUM(CASE WHEN yil=2017 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y17, SUM(CASE WHEN yil=2018 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y18, SUM(CASE WHEN yil=2019 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y19, SUM(CASE WHEN yil=2020 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y20, SUM(CASE WHEN yil=2021 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y21, SUM(CASE WHEN yil=2022 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y22, SUM(CASE WHEN yil=2023 AND kalem NOT LIKE 'İşletme F%' THEN try_donemsel END) y23
FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri WHERE ay=12 AND yil BETWEEN 2016 AND 2023 AND (kalem='İşletme Faaliyetlerinden Nakit Akışları' OR kalem LIKE 'Maddi ve Maddi Olmayan Duran Varlıkların Alım%' OR kalem LIKE 'Yatırım Amaçlı Gayrimenkul Alım%' OR kalem='Kira Ödemeleri' OR kalem LIKE 'Kira Sözleşmelerinden Kaynaklanan Borç%')
AND hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026) GROUP BY 1 ORDER BY 1 LIMIT 300;
-- ham/katman/gelir_10yil.csv
SELECT hisse_senedi_kodu kod,
SUM(CASE WHEN yil=2016 AND kalem='Satış Gelirleri' THEN try_donemsel END) s16, SUM(CASE WHEN yil=2017 AND kalem='Satış Gelirleri' THEN try_donemsel END) s17, SUM(CASE WHEN yil=2018 AND kalem='Satış Gelirleri' THEN try_donemsel END) s18, SUM(CASE WHEN yil=2019 AND kalem='Satış Gelirleri' THEN try_donemsel END) s19, SUM(CASE WHEN yil=2020 AND kalem='Satış Gelirleri' THEN try_donemsel END) s20, SUM(CASE WHEN yil=2021 AND kalem='Satış Gelirleri' THEN try_donemsel END) s21, SUM(CASE WHEN yil=2022 AND kalem='Satış Gelirleri' THEN try_donemsel END) s22, SUM(CASE WHEN yil=2023 AND kalem='Satış Gelirleri' THEN try_donemsel END) s23, SUM(CASE WHEN yil=2024 AND kalem='Satış Gelirleri' THEN try_donemsel END) s24, SUM(CASE WHEN yil=2025 AND kalem='Satış Gelirleri' THEN try_donemsel END) s25,
SUM(CASE WHEN yil=2016 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k16, SUM(CASE WHEN yil=2017 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k17, SUM(CASE WHEN yil=2018 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k18, SUM(CASE WHEN yil=2019 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k19, SUM(CASE WHEN yil=2020 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k20, SUM(CASE WHEN yil=2021 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k21, SUM(CASE WHEN yil=2022 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k22, SUM(CASE WHEN yil=2023 AND kalem='Ana Ortaklık Payları' THEN try_donemsel END) k23
FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri WHERE ay=12 AND yil BETWEEN 2016 AND 2025 AND kalem IN ('Satış Gelirleri','Ana Ortaklık Payları') AND hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026) GROUP BY 1 ORDER BY 1 LIMIT 300;
-- ham/bayes/efk_ceyrek.csv
SELECT hisse_senedi_kodu kod, SUM(CASE WHEN yil=2016 AND ay=3 THEN try_ceyreklik END) e161, SUM(CASE WHEN yil=2016 AND ay=6 THEN try_ceyreklik END) e162, SUM(CASE WHEN yil=2016 AND ay=9 THEN try_ceyreklik END) e163, SUM(CASE WHEN yil=2016 AND ay=12 THEN try_ceyreklik END) e164, SUM(CASE WHEN yil=2017 AND ay=3 THEN try_ceyreklik END) e171, SUM(CASE WHEN yil=2017 AND ay=6 THEN try_ceyreklik END) e172, SUM(CASE WHEN yil=2017 AND ay=9 THEN try_ceyreklik END) e173, SUM(CASE WHEN yil=2017 AND ay=12 THEN try_ceyreklik END) e174, SUM(CASE WHEN yil=2018 AND ay=3 THEN try_ceyreklik END) e181, SUM(CASE WHEN yil=2018 AND ay=6 THEN try_ceyreklik END) e182, SUM(CASE WHEN yil=2018 AND ay=9 THEN try_ceyreklik END) e183, SUM(CASE WHEN yil=2018 AND ay=12 THEN try_ceyreklik END) e184, SUM(CASE WHEN yil=2019 AND ay=3 THEN try_ceyreklik END) e191, SUM(CASE WHEN yil=2019 AND ay=6 THEN try_ceyreklik END) e192, SUM(CASE WHEN yil=2019 AND ay=9 THEN try_ceyreklik END) e193, SUM(CASE WHEN yil=2019 AND ay=12 THEN try_ceyreklik END) e194, SUM(CASE WHEN yil=2020 AND ay=3 THEN try_ceyreklik END) e201, SUM(CASE WHEN yil=2020 AND ay=6 THEN try_ceyreklik END) e202, SUM(CASE WHEN yil=2020 AND ay=9 THEN try_ceyreklik END) e203, SUM(CASE WHEN yil=2020 AND ay=12 THEN try_ceyreklik END) e204, SUM(CASE WHEN yil=2021 AND ay=3 THEN try_ceyreklik END) e211, SUM(CASE WHEN yil=2021 AND ay=6 THEN try_ceyreklik END) e212, SUM(CASE WHEN yil=2021 AND ay=9 THEN try_ceyreklik END) e213, SUM(CASE WHEN yil=2021 AND ay=12 THEN try_ceyreklik END) e214, SUM(CASE WHEN yil=2022 AND ay=3 THEN try_ceyreklik END) e221, SUM(CASE WHEN yil=2022 AND ay=6 THEN try_ceyreklik END) e222, SUM(CASE WHEN yil=2022 AND ay=9 THEN try_ceyreklik END) e223
FROM hisse_finansal_tablolari_gelir_tablosu_kalemleri WHERE yil BETWEEN 2016 AND 2022 AND kalem IN ('Brüt Kar (Zarar)','Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)') AND hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026) GROUP BY 1 ORDER BY 1 LIMIT 300;
-- ham/bayes/amortisman_ceyrek.csv
SELECT hisse_senedi_kodu kod, SUM(CASE WHEN yil=2016 AND ay=3 THEN try_ceyreklik END) a161, SUM(CASE WHEN yil=2016 AND ay=6 THEN try_ceyreklik END) a162, SUM(CASE WHEN yil=2016 AND ay=9 THEN try_ceyreklik END) a163, SUM(CASE WHEN yil=2016 AND ay=12 THEN try_ceyreklik END) a164, SUM(CASE WHEN yil=2017 AND ay=3 THEN try_ceyreklik END) a171, SUM(CASE WHEN yil=2017 AND ay=6 THEN try_ceyreklik END) a172, SUM(CASE WHEN yil=2017 AND ay=9 THEN try_ceyreklik END) a173, SUM(CASE WHEN yil=2017 AND ay=12 THEN try_ceyreklik END) a174, SUM(CASE WHEN yil=2018 AND ay=3 THEN try_ceyreklik END) a181, SUM(CASE WHEN yil=2018 AND ay=6 THEN try_ceyreklik END) a182, SUM(CASE WHEN yil=2018 AND ay=9 THEN try_ceyreklik END) a183, SUM(CASE WHEN yil=2018 AND ay=12 THEN try_ceyreklik END) a184, SUM(CASE WHEN yil=2019 AND ay=3 THEN try_ceyreklik END) a191, SUM(CASE WHEN yil=2019 AND ay=6 THEN try_ceyreklik END) a192, SUM(CASE WHEN yil=2019 AND ay=9 THEN try_ceyreklik END) a193, SUM(CASE WHEN yil=2019 AND ay=12 THEN try_ceyreklik END) a194, SUM(CASE WHEN yil=2020 AND ay=3 THEN try_ceyreklik END) a201, SUM(CASE WHEN yil=2020 AND ay=6 THEN try_ceyreklik END) a202, SUM(CASE WHEN yil=2020 AND ay=9 THEN try_ceyreklik END) a203, SUM(CASE WHEN yil=2020 AND ay=12 THEN try_ceyreklik END) a204, SUM(CASE WHEN yil=2021 AND ay=3 THEN try_ceyreklik END) a211, SUM(CASE WHEN yil=2021 AND ay=6 THEN try_ceyreklik END) a212, SUM(CASE WHEN yil=2021 AND ay=9 THEN try_ceyreklik END) a213, SUM(CASE WHEN yil=2021 AND ay=12 THEN try_ceyreklik END) a214, SUM(CASE WHEN yil=2022 AND ay=3 THEN try_ceyreklik END) a221, SUM(CASE WHEN yil=2022 AND ay=6 THEN try_ceyreklik END) a222, SUM(CASE WHEN yil=2022 AND ay=9 THEN try_ceyreklik END) a223
FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri WHERE yil BETWEEN 2016 AND 2022 AND kalem='Amortisman ve İtfa Gideri İle İlgili Düzeltmeler' AND hisse_senedi_kodu IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026) GROUP BY 1 ORDER BY 1 LIMIT 300;
-- ham/bayes/fiyat_10yil.csv
WITH m AS (SELECT kod, CAST(zaman_utc AT TIME ZONE 'Europe/Istanbul' AS date) g, kapanis k FROM mumlar_gunluk_gh WHERE zaman_utc>='2017-03-01 00:00' AND zaman_utc<'2023-11-17 00:00' AND kod IN (SELECT hisse_senedi_kodu FROM hisse_finansal_tablolari WHERE finansal_tablo_sablonu='default' AND yil>=2026)) SELECT kod, MAX(CASE WHEN g=DATE '2017-03-15' THEN k END) p1703, MAX(CASE WHEN g=DATE '2017-05-22' THEN k END) p1705, MAX(CASE WHEN g=DATE '2017-08-21' THEN k END) p1708, MAX(CASE WHEN g=DATE '2017-11-15' THEN k END) p1711, MAX(CASE WHEN g=DATE '2018-03-15' THEN k END) p1803, MAX(CASE WHEN g=DATE '2018-05-21' THEN k END) p1805, MAX(CASE WHEN g=DATE '2018-08-17' THEN k END) p1808, MAX(CASE WHEN g=DATE '2018-11-15' THEN k END) p1811, MAX(CASE WHEN g=DATE '2019-03-15' THEN k END) p1903, MAX(CASE WHEN g=DATE '2019-05-20' THEN k END) p1905, MAX(CASE WHEN g=DATE '2019-08-20' THEN k END) p1908, MAX(CASE WHEN g=DATE '2019-11-15' THEN k END) p1911, MAX(CASE WHEN g=DATE '2020-03-16' THEN k END) p2003, MAX(CASE WHEN g=DATE '2020-06-22' THEN k END) p2006, MAX(CASE WHEN g=DATE '2020-08-20' THEN k END) p2008, MAX(CASE WHEN g=DATE '2020-11-16' THEN k END) p2011, MAX(CASE WHEN g=DATE '2021-03-15' THEN k END) p2103, MAX(CASE WHEN g=DATE '2021-05-20' THEN k END) p2105, MAX(CASE WHEN g=DATE '2021-08-20' THEN k END) p2108, MAX(CASE WHEN g=DATE '2021-11-15' THEN k END) p2111, MAX(CASE WHEN g=DATE '2022-03-15' THEN k END) p2203, MAX(CASE WHEN g=DATE '2022-05-20' THEN k END) p2205, MAX(CASE WHEN g=DATE '2022-08-22' THEN k END) p2208, MAX(CASE WHEN g=DATE '2022-11-15' THEN k END) p2211, MAX(CASE WHEN g=DATE '2023-03-15' THEN k END) p2303, MAX(CASE WHEN g=DATE '2023-05-22' THEN k END) p2305, MAX(CASE WHEN g=DATE '2023-08-21' THEN k END) p2308, MAX(CASE WHEN g=DATE '2023-11-15' THEN k END) p2311 FROM m GROUP BY kod ORDER BY kod LIMIT 300;
-- bayes.py XU100_10
SELECT kod, CAST(zaman_utc AT TIME ZONE 'Europe/Istanbul' AS date) gun, kapanis FROM endeks_mumlar_gunluk_gh WHERE kod='XU100' AND zaman_utc>='2017-03-01 00:00' AND zaman_utc<'2023-11-17 00:00' AND CAST(zaman_utc AT TIME ZONE 'Europe/Istanbul' AS date) IN (DATE '2017-03-15',DATE '2017-05-22',DATE '2017-08-21',DATE '2017-11-15',DATE '2018-03-15',DATE '2018-05-21',DATE '2018-08-17',DATE '2018-11-15',DATE '2019-03-15',DATE '2019-05-20',DATE '2019-08-20',DATE '2019-11-15',DATE '2020-03-16',DATE '2020-06-22',DATE '2020-08-20',DATE '2020-11-16',DATE '2021-03-15',DATE '2021-05-20',DATE '2021-08-20',DATE '2021-11-15',DATE '2022-03-15',DATE '2022-05-20',DATE '2022-08-22',DATE '2022-11-15',DATE '2023-03-15',DATE '2023-05-22',DATE '2023-08-21',DATE '2023-11-15') ORDER BY 2 LIMIT 50;
-- ham/katman/doviz.csv, n sütunları
SELECT h.hisse_senedi_kodu kod, h.fonksiyonel_para_birimi pb,
ROUND(SUM(CASE WHEN b.yil=2023 AND b.ay=12 THEN CASE WHEN h.fonksiyonel_para_birimi='USD' THEN b.usd_donemsel ELSE b.eur_donemsel END END)/1000000.0,3) n23,
ROUND(SUM(CASE WHEN b.yil=2024 AND b.ay=12 THEN CASE WHEN h.fonksiyonel_para_birimi='USD' THEN b.usd_donemsel ELSE b.eur_donemsel END END)/1000000.0,3) n24,
ROUND(SUM(CASE WHEN b.yil=2025 AND b.ay=9 THEN CASE WHEN h.fonksiyonel_para_birimi='USD' THEN b.usd_donemsel ELSE b.eur_donemsel END END)/1000000.0,3) n259,
ROUND(SUM(CASE WHEN b.yil=2025 AND b.ay=12 THEN CASE WHEN h.fonksiyonel_para_birimi='USD' THEN b.usd_donemsel ELSE b.eur_donemsel END END)/1000000.0,3) n25,
ROUND(SUM(CASE WHEN b.yil=2026 AND b.ay=9 THEN CASE WHEN h.fonksiyonel_para_birimi='USD' THEN b.usd_donemsel ELSE b.eur_donemsel END END)/1000000.0,3) n26,
ROUND(SUM(CASE WHEN b.yil=2026 AND b.ay=9 THEN b.try_donemsel END)/1000000.0,3) n26tl
FROM hisse_senetleri h JOIN hisse_finansal_tablolari_bilanco_kalemleri b ON b.hisse_senedi_kodu=h.hisse_senedi_kodu WHERE h.fonksiyonel_para_birimi IN ('USD','EUR') AND b.kalem='Net Borç' AND b.yil>=2023 GROUP BY 1,2 ORDER BY 1 LIMIT 100;
-- ham/katman/doviz.csv, c y k h sütunları
WITH t AS (SELECT n.hisse_senedi_kodu kod, n.yil, n.ay, CASE WHEN n.kalem='İşletme Faaliyetlerinden Nakit Akışları' THEN 'c' WHEN n.kalem LIKE 'Kira %' THEN 'k' WHEN n.kalem LIKE 'Maddi ve Maddi%' OR n.kalem LIKE 'Yatırım Amaçlı Gayrimenkul Alım%' THEN 'y' ELSE 'h' END tur,
CASE WHEN h.fonksiyonel_para_birimi='USD' THEN n.usd_donemsel ELSE n.eur_donemsel END v, CASE WHEN h.fonksiyonel_para_birimi='USD' THEN n.usd_ttm ELSE n.eur_ttm END ttm
FROM hisse_finansal_tablolari_nakit_akis_tablosu_kalemleri n JOIN hisse_senetleri h ON h.hisse_senedi_kodu=n.hisse_senedi_kodu WHERE h.fonksiyonel_para_birimi IN ('USD','EUR') AND n.yil>=2024
AND (n.kalem='İşletme Faaliyetlerinden Nakit Akışları' OR n.kalem LIKE 'Kira %deme%' OR n.kalem LIKE 'Maddi ve Maddi Olmayan Duran Varlıkların Alım%' OR n.kalem LIKE 'Yatırım Amaçlı Gayrimenkul Alım%' OR n.kalem='Ödenen Temettüler' OR n.kalem LIKE 'Pay ve Diğer Özkaynağa Dayalı Araçların İhrac%' OR n.kalem LIKE 'İşletmenin Kendi Pay%' OR n.kalem='Sermaye Avanslarından Nakit Girişleri'))
SELECT kod, ROUND(SUM(CASE WHEN tur='c' AND yil=2024 AND ay=12 THEN v END)/1000000.0,3) c24, ROUND(SUM(CASE WHEN tur='c' AND yil=2025 AND ay=12 THEN v END)/1000000.0,3) c25, ROUND(SUM(CASE WHEN tur='c' AND yil=2026 AND ay=9 THEN ttm END)/1000000.0,3) c26,
ROUND(SUM(CASE WHEN tur='y' AND yil=2024 AND ay=12 THEN v END)/1000000.0,3) y24, ROUND(SUM(CASE WHEN tur='y' AND yil=2025 AND ay=12 THEN v END)/1000000.0,3) y25, ROUND(SUM(CASE WHEN tur='y' AND yil=2026 AND ay=9 THEN ttm END)/1000000.0,3) y26,
ROUND(SUM(CASE WHEN tur='k' AND yil=2024 AND ay=12 THEN v END)/1000000.0,3) k24, ROUND(SUM(CASE WHEN tur='k' AND yil=2025 AND ay=12 THEN v END)/1000000.0,3) k25, ROUND(SUM(CASE WHEN tur='k' AND yil=2026 AND ay=9 THEN ttm END)/1000000.0,3) k26,
ROUND(SUM(CASE WHEN tur='h' AND yil=2024 AND ay=12 THEN v END)/1000000.0,3) h24, ROUND(SUM(CASE WHEN tur='h' AND yil=2025 AND ay=12 THEN v END)/1000000.0,3) h25, ROUND(SUM(CASE WHEN tur='h' AND yil=2026 AND ay=9 THEN ttm END)/1000000.0,3) h26 FROM t GROUP BY 1 ORDER BY 1 LIMIT 100;
