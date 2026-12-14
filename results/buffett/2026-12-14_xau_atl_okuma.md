# Buffett taraması × XAU ATL — 14.12.2026

Girdiler yalnızca iki kaynak:
1. Buffett v3.1 taraması (`2026-12-09_gecenler_ve_sinirda.md`, `2026-12-09_finalist_derin_okuma.md`)
2. Kullanıcının ATL dosyası `bist_atl_ath_20261214_funnel.xlsx`: altın bazında tüm zaman dibi, TradingView, 1997'den itibaren, temettü düzeltmeli.

## Kural (ATL katmanı, v3.2)
Bu bir sıralama katmanıdır; filtre değildir ve elenen hisseyi geri almaz.

| Koşul | Sınıf | Anlamı |
|---|---|---|
| ATL'ye uzaklık ≤ %25, U2/U3 yok | **FIRSAT** | Fiyat tarihi dipte, değer bozulmamış |
| ATL'ye uzaklık ≤ %25, U2/U3 var | **HAKLI DÜŞÜŞ** | Fiyat bozulan değeri izliyor |
| ATL'ye uzaklık > %25 | **DİPTEN UZAK** | |

Veri geçmişi 10 yıldan kısaysa **KISA GEÇMİŞ** notu düşülür.

Kod: `buffett/atl_katmani.py`

## Birleşik tablo
| Kod | Buffett durumu | Uyarı | ATL'ye uzaklık | ATL tarihi | ATH'ye uzaklık | Veri (yıl) | Sınıf |
|---|---|---|---|---|---|---|---|
| KLKIM | Geçti (izleme) | U3 | %6,1 | 30.10.2026 | −86,6 | 5,6 | HAKLI DÜŞÜŞ · kısa geçmiş |
| MTRKS | Geçti (elendi) | U2+U3 | %8,1 | 08.12.2026 | −92,3 | 5,7 | HAKLI DÜŞÜŞ · kısa geçmiş |
| SUWEN | Sınırda (elendi) | U3 | %15,7 | 22.10.2026 | −89,3 | 4,6 | HAKLI DÜŞÜŞ · kısa geçmiş |
| MAVI | Geçti (#2) | U2 | %38,4 | 07.03.2022 | −81,7 | 9,5 | DİPTEN UZAK · kısa geçmiş |
| NTGAZ | Geçti (#4) | U2 | %62,0 | 08.03.2022 | −79,8 | 5,7 | DİPTEN UZAK · kısa geçmiş |
| LOGO | Sınırda (#3) | – | %645,7 | 19.08.2011 | −82,5 | 26,6 | DİPTEN UZAK |
| CLEBI | Geçti (#1) | – | %1.404,6 | 05.10.1999 | −80,1 | 29,3 | DİPTEN UZAK |
| *MRSHL* | *Bant dışı* | | *%84,1* | *26.08.2019* | *−91,9* | *29,3* | |
| *FMIZP* | *Bant dışı (F9)* | | *%124,6* | *22.02.2001* | *−93,3* | *29,3* | |
| *TBORG* | *Bant dışı (F8)* | | *%240,1* | *18.02.2009* | *−84,2* | *29,3* | |
| *EGPRO* | *Bant dışı (F4)* | | *%902,8* | *13.11.1998* | *−66,3* | *29,3* | |

## Sonuç
- **Finalistlerde FIRSAT yok.** Tüm zaman dibine %25'ten yakın olan üç hissenin (KLKIM, MTRKS, SUWEN) üçü de U2 ya da U3 uyarısı taşıyor. Buradaki ucuzluk, temel bozulmanın fiyata yansıması.
- Kaliteli finalistlerin hepsi tüm zaman diplerinden uzak: CLEBI, MAVI, LOGO ve NTGAZ. ATH'ye uzaklıkları ise −80 ile −83 aralığında, yani altın bazında zirvelerinin çok altındalar ama dipte değiller.
- Kalite sırası değişmiyor: CLEBI → MAVI → LOGO → NTGAZ; KLKIM izlemede.
- ATL katmanı mevcut kararları doğruluyor: KLKIM izlemede kalıyor, MTRKS ve SUWEN elendi.
