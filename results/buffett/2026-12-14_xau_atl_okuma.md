# XAU bazında ATL/ATH okuması — 14.12.2026

Kaynak: kullanıcının `bist_atl_ath_20261214_funnel.xlsx` dosyası (623 hisse, TradingView, XAUTRY bazında, temettü düzeltmeli; Funnel = FCF_MASTER 2026/09).

## 1. Piyasa geneli
- 623 hissenin 397'si altın bazındaki dibini 2026'da gördü. 141'i son 30 günde, 13'ü bugün gördü.
- En yüksek seviyeye uzaklığın medyanı −%92,6. ATL'ye uzaklığın medyanı %28,7.
- 10 yıldan uzun verisi olan 360 hissenin 167'si de dibini 2026'da yaptı. Yani bu kısa geçmişten doğan bir yanılsama değil; BİST altın karşısında genel olarak tarihi dipte.
- Sonuç: "ATL'ye yakın" olmak tek başına hisseye özgü bir sinyal değil, piyasanın genel durumu.

## 2. Kalite ile dibe yakınlık
| ATL'ye uzaklık | Hisse | ANA + KOŞULLU ANA | Oran | Funnel medyanı |
|---|---|---|---|---|
| %0–10 | 149 | 9 | %6 | 35,5 |
| %10–25 | 142 | 14 | %10 | 44 |
| %25–50 | 87 | 9 | %10 | 38 |
| %50–100 | 85 | 12 | %14 | 45 |
| %100+ | 160 | 47 | %29 | 59 |

Piyasa körlemesine satmıyor. Dibin dibindekiler ağırlıkla zayıf şirketler; kaliteli olanlar dipten uzak duruyor.

Dikkat edilecek iki bozulma kaynağı:
- 184 hissenin verisi 5 yıldan kısa. Bunlarda ATL çoğu zaman yalnızca halka arzdan bu yana görülen en düşük seviye.
- Eski hisselerde ATL çoğunlukla 1999–2001 krizine dayanıyor. Örneğin CLEBI'nin 1999 dibinin %1.405 üzerinde olması bugünkü değerleme hakkında bilgi vermez.

## 3. Buffett finalistleri
| Kod | ATL'ye uzaklık | ATL tarihi | Funnel | Yorum |
|---|---|---|---|---|
| CLEBI | %1.405 | 1999 | 87 | Altın bazında uzun vadeli güçlü |
| LOGO | %646 | 2011 | 81 | Altın bazında uzun vadeli güçlü |
| MAVI | %38 | 03.2022 | boş | FCF_MASTER'a henüz işlenmemiş (GEM: 72) |
| NTGAZ | %62 | 03.2022 | 85 | |
| KLKIM | %6 | 10.2026 | 63 | Fiyat, U3'ü ve izleme kararını doğruluyor |
| MTRKS | %8 | 12.2026 | 73 | Fiyat, U3'ü ve elemeyi doğruluyor |
| SUWEN | %16 | 10.2026 | 32 | Elendi |

## 4. Dibe yakın ve yüksek Funnel'lı hisseler — v3.1'den geçirilecek aday havuzu
- **10 yıldan uzun geçmiş, ANA/KOŞULLU, ATL'ye ≤%25:** TTKOM 5,8 (70), DERIM 8,2 (75), TCELL 8,8 (72), KRSTL 9,0 (74), DOHOL 10,1 (72), GSDDE 18,1 (75), BNTAS 18,6 (76), GSDHO 19,1 (83), LKMNH 19,9 (72).
- **Kısa geçmiş, Funnel ≥75:** HTTBT 3,8 (86), FRMPL 7,9 (77), OYYAT 10,4 (81, TIER 0,5), PLTUR 11,6 (79), LMKDC 12,6 (75), VBTYZ 17,7 (80).
- Bunların bir kısmı v3'ün sektör dışlamasına (holding, finans, GYO) ve 7 yıllık veri şartına takılabilir. Sektörler EVO ile doğrulanmalı.

## 5. Buffett yöntemine ATL katmanı (v3.2): tüm zaman dibi

Kullanıcı kararı: ölçü, altın bazında **tüm zamanların dibi**dir. Kaynak kullanıcının dosyasıdır (1997'den, temettü düzeltmeli, fitil dibi). Kod: `buffett/atl_katmani.py`.

Kural (sıralama katmanı; elenen hisseyi geri almaz):
- ATL'ye ≤ %25 ve U2/U3 yok → **FIRSAT**
- ATL'ye ≤ %25 ve U2/U3 var → **HAKLI DÜŞÜŞ**
- > %25 → **DİPTEN UZAK**
- Veri 10 yıldan kısaysa → **KISA GEÇMİŞ** notu (dip yalnızca halka arzdan beri)

| Kod | ATL'ye uzaklık | ATL tarihi | Veri (yıl) | Uyarı | Sınıf |
|---|---|---|---|---|---|
| KLKIM | 6,1 | 30.10.2026 | 5,6 | U3 | HAKLI DÜŞÜŞ · kısa geçmiş |
| MTRKS | 8,1 | 08.12.2026 | 5,7 | U2+U3 | HAKLI DÜŞÜŞ · kısa geçmiş |
| SUWEN | 15,7 | 22.10.2026 | 4,6 | U3 | HAKLI DÜŞÜŞ · kısa geçmiş |
| MAVI | 38,4 | 07.03.2022 | 9,5 | U2 | DİPTEN UZAK · kısa geçmiş |
| NTGAZ | 62,0 | 08.03.2022 | 5,7 | U2 | DİPTEN UZAK · kısa geçmiş |
| LOGO | 645,7 | 19.08.2011 | 26,6 | – | DİPTEN UZAK |
| CLEBI | 1.404,6 | 05.10.1999 | 29,3 | – | DİPTEN UZAK |

**Sonuç: finalistlerde FIRSAT yok.** Altın bazında tüm zaman dibine yakın olan üç hissenin üçü de uyarı taşıyor; yani dipteki ucuzluk temel bozulmayı yansıtıyor. Kaliteli finalistler (CLEBI, LOGO, MAVI, NTGAZ) tüm zaman dibinden uzak. Bu, 2. bölümdeki piyasa geneli bulgusuyla aynı: BİST'te kalite ile tarihi dip şu an çakışmıyor.

Yan bilgi (ana ölçü değil): 5 yıllık pencerede LOGO altın bazında dibe %9,6, CLEBI %31,9 uzakta; TÜFE-reel 5 yıllık dipte LOGO %0. Gram altın / TÜFE Ara.2016 0,44 → Ara.2025 1,62; altın tarihi olarak pahalı olduğu için XAU dipleri kısmen altının pahalılığını da yansıtıyor.
