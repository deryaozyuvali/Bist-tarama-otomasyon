# v3 finalistleri: derin okuma (Buffett açısından)

Tarih: 2026-12-09. Kaynaklar: Dropbox `/BIST/GEM Analizleri` GEM v6.2 raporları (CLEBI 10.11, NTGAZ 06/12.11,
LOGO 19.11, KLKIM 23.11, MTRKS 23.11.2026) ve Fintables EVO'daki 2026/09 faaliyet raporları (MAVI, SUWEN; bunların GEM raporu yok).

| Sıra | Kod | Filtre durumu | GEM karnesi | TTM serbest nakit (FCF_STD) | Buffett yorumu | Karar |
|---|---|---|---|---|---|---|
| 1 | MAVI | Geçti, U2 | Yok (ayrı not: `2026-12-09_MAVI_derin_okuma.md`) | 3.547 mn TL, P/FCF 6,8 | Talep zayıfken brüt marj %51,6 → %52,9: fiyatlama gücü sağlam. Net kâr −%45'in kaynağı satış/pazarlama gideri +%9 ve vergi (909 → 1.381 mn). "Geçici sorun yaşayan iyi şirket" profiline en uyan aday | Öncelikli |
| 2 | CLEBI | Geçti | Funnel 87, Ana Liste | 4.996 mn TL, P/FCF 6,4 | CFO sıçramasının ~4,5 mlr TL'si işletme sermayesinden; arındırılınca FCF ~2,47 mlr, P/FCF ~13. Hindistan izin iptali, imtiyaz işinin siyasi riskini gösterdi. Holdinge yönetim ödemesi 707 mn TL. Marjlar daralıyor | Aday; normalize FCF ile değerle |
| 3 | LOGO | Sınırda (F8 %9) | Funnel 81, Ana Liste | 1.175 mn TL, P/FCF 9,4 | %97 brüt marj, ~%86 tekrarlayan gelir, net nakit: iş ekonomisi güçlü. Ama aktifleştirilen Ar-Ge personeli +%21, satış +%3,7; çeyreklik FCF 177 → 162 → 160; ertelenmiş gelir 3,37 → 2,59 mlr; temettü+geri alım (760) > 9A FCF (499). F8'in düşük artımsal getirisiyle aynı sinyal | Aday; sermaye dağılımı izlenmeli |
| 4 | NTGAZ | Geçti, U2 | Funnel 85, Ana Liste | ~934 mn TL (bant 877–987), P/FCF 6,0 | Ucuz, net nakit. Ama yönetim "boru hattına erken geçişleri" kendisi söylüyor: şebeke dışı pazar daralıyor (hendek aşınıyor). 3Ç birim brüt kâr −%19. BOTAŞ/EPDK fiyat bağımlılığı; grup şirketlerine niteliği açıklanmamış 77,7 mn TL gider | Ucuz ama "kalıcı avantaj" zayıf; izleme |
| 5 | KLKIM | Geçti (F4 sınırda) | Funnel 68, İzleme | −57 mn TL | Marka ve bayi ağı güçlü, net nakit 1,73 mlr. Ama alacaklar +%42, tahsilat 63 → 88 gün; net kâr −%46; 2026 rehberi düşürüldü (FAVÖK marjı %17–19, yurtdışı hacim −%20–25); kapasite kullanımı ~%50 | İzleme; FCF yeniden pozitife dönmeli |
| 6 | MTRKS | Geçti, U2 | Funnel 73, koşullu | ≈0 (kira öncesi −2,7 mn) | Yazılım geliştirme aktifleştirmesi CFO'nun tamamını yutuyor (TTM capex 451 vs CFO 448). Brüt kâr −%38; 9A net kârın büyük kısmı faaliyet dışı (yatırım geliri 84 + parasal kazanç 58). Sahip kârı yok | Elenmeli |
| — | SUWEN | Sınırda (F4 %55) | Yok | — | 2026/9A: hasılat reel −%5, net zarar 157 mn TL; U1 (gider/brüt kâr %74 → %85) | Elenmeli |

## Filtreye ders

Beş yıllık toplamlar (F3, F4) son 12 aydaki bozulmayı kaçırdı: KLKIM'de TTM FCF negatif, MTRKS'te FCF sıfır.
Öneri: **U3 uyarısı** = TTM FCF_STD (CFO − capex − kira anaparası) ≤ 0. Ayrıca CFO'nun işletme sermayesiyle
şişip şişmediği (CLEBI) ve aktifleştirilen geliştirme gideri (LOGO, MTRKS) elle kontrol edilmeli.

## U3 eklendi (v3.1)

`buffett_filtre.sql` içinde U3 uyarısı: TTM FCF_STD (EVO) ≤ 0.
Kontrol (EVO, son dönem, mn TL): CLEBI 4.996 · LOGO 1.175 · MAVI 3.547 · NTGAZ 823 · TBORG 4.127 → U3 yok;
KLKIM −340 · MTRKS −3 · SUWEN −9 → U3 var. KLKIM'de GEM'in belge düzeltmeli değeri −57; ikisi de negatif.

## MAVI GEM sonrası güncelleme (09.12.2026)

GEM: Funnel 72 (Ana Liste), Bilanço 7, Hikâye 6. Vergi yükü kalıcı, 9A serbest nakit ≈ 0, kiralar dahil net nakit 637 mn TL,
ilişkili taraf tedarikçi finansmanı nakdi destekliyor. MAVI 1. sıradan **2. sıraya** iniyor: aday, ama tez 4Ç'de stokların
nakde dönmesine bağlı. Yeni sıra: CLEBI → MAVI → LOGO → NTGAZ → (izleme) KLKIM. Ayrıntı: `2026-12-09_MAVI_derin_okuma.md` §6.
