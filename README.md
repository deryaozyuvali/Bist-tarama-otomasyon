# BIST Tarama Otomasyonu

Bu repo, Kaggle'da manuel çalıştırdığın 3 tarama scriptini GitHub Actions ile
**otomatik ve zamanlanmış** hale getirir. Script'lerin içindeki hesaplama
mantığına (RSI/MACD/OBV, mum formasyonları vb.) hiç dokunulmadı — sadece
"ne zaman, nasıl çalışsın ve sonuç nereye kaydedilsin" kısmı eklendi.

## Ne zaman ne çalışıyor?

| İş | Dosyalar | Zamanlama |
|---|---|---|
| **Günlük tarama** | `xutum_tarama_v2.py`, `xutum_tarama_haftalik_son.py` | Her hafta içi gün 09:30 (İstanbul) |
| **Mum tarama** | `mum_tarama_v1_7_strict_raw_ohlc.py` | Sadece haftanın SON işlem günü ve ayın SON işlem günü, kapanıştan sonra (18:30 İstanbul) |

Mum taramanın "hafta/ay sonu mu?" kararını `gate.py` veriyor. Bu, resmi BIST
(XIST) takvimini kullanıyor — yani resmi tatil yüzünden hafta Cuma yerine
Perşembe bitse bile doğru günü yakalıyor. Mesai günü olmayan (hafta sonu,
resmi tatil) günlerde iş otomatik olarak atlanıyor, boşuna çalışmıyor.

> Not: Türkiye 2016'dan beri yaz saati uygulamıyor (yıl boyu UTC+3), o yüzden
> cron saatleri (`06:30 UTC` ve `15:30 UTC`) yıl boyunca sabit kalıyor,
> ayarlama gerekmiyor.

## Kurulum (tek seferlik, ~10 dakika)

1. **GitHub'da yeni bir repo oluştur**
   - github.com'da sağ üstten **New repository**.
   - İsim: örneğin `bist-tarama-otomasyon`.
   - **Public** seçmeni öneririm (Private de olur ama sonuçları dışarıdan
     okuyup sana bildirim göndermemi kolaylaştırıyor; hassas bir veri değil,
     sadece hisse sinyalleri).
   - "Add a README" kutusunu **işaretleme** (bende zaten hazır bir tane var).

2. **Bu klasördeki dosyaları yükle**
   - Yeni repo sayfasında **"uploading an existing file"** linkine tıkla.
   - Bu pakette (zip) yer alan tüm dosya ve klasörleri (özellikle gizli
     `.github` klasörünü) sürükleyip bırak. (`.github/workflows` klasörünü
     GitHub web arayüzü bazen tek tek dosya sürüklemeni ister; zip'i açtıktan
     sonra `.github/workflows/gunluk-tarama.yml` ve `mum-tarama.yml`
     dosyalarını ayrı ayrı sürükleyebilirsin.)
   - "Commit changes" ile kaydet.

3. **Actions'a yazma izni ver**
   - Repo içinde **Settings → Actions → General** sayfasına git.
   - En altta **"Workflow permissions"** bölümünde
     **"Read and write permissions"** seçeneğini işaretle → Save.
   - (Bu adım atlanırsa, iş sonuçları hesaplar ama repoya kaydedemez.)

4. **Actions'ın açık olduğunu doğrula**
   - Repo üstünde **Actions** sekmesine tıkla. "I understand my workflows,
     go ahead and enable them" gibi bir onay çıkarsa onayla.
   - Sol tarafta iki workflow görmelisin: **"Günlük Tarama (09:30 İstanbul)"**
     ve **"Mum Tarama (Hafta/Ay Sonu Kapanışı)"**.

5. **Bana repo adresini gönder**
   - Repo URL'sini (örn. `https://github.com/kullaniciadi/bist-tarama-otomasyon`)
     bana ilet. Ben de her çalışmadan sonra sonuç tablosunu buradan okuyup
     sana bildirim olarak göndereceğim.

## Elle test etmek istersen

Bir workflow'un zamanlamasını beklemeden hemen çalıştırmak için:
- **Actions** sekmesi → soldan ilgili workflow'u seç → sağ üstte
  **"Run workflow"** butonu → **Run workflow**.
- Birkaç dakika sonra `results/` klasöründe yeni bir tarih klasörü ve
  güncellenmiş CSV'ler oluşur.

## Sonuçlar nerede duruyor?

- `results/gunluk/<TARİH>/` → o günün xutum tarama çıktıları
- `results/gunluk/latest_*.csv` → en güncel günlük tarama sonucu
- `results/mum/<TARİH>/` → o hafta/ay sonu mum tarama çıktıları
- `results/mum/latest.csv` → en güncel mum tarama sonucu

Bu dosyalar repo geçmişinde kalıcı olarak birikir, yani istediğin zaman
geçmiş tarihli bir taramaya da bakabilirsin.

## Dosyalar

- `xutum_tarama_v2.py`, `xutum_tarama_haftalik_son.py`,
  `mum_tarama_v1_7_strict_raw_ohlc.py` — orijinal script'lerin, **değiştirilmeden**.
- `gate.py` — mum taramanın hafta/ay sonu kontrolü (yeni).
- `.github/workflows/*.yml` — zamanlama tanımları (yeni).
- `requirements.txt` — gerekli Python paketleri.

## Temel analiz ön eleme (`temel/`)

Bir yatırımcının "şirket incelerken nelere dikkat ediyorum" videosundaki
**veriden otomatik hesaplanabilen** kriterlerin taraması. Bu bir **ön eleme**:
listeye girmek "al" demek değildir, elle inceleme listesini daraltır.

- **Veri:** EVO / Fintables MCP (`temel/sorgular.sql`). Bu veri kaynağı GitHub
  Actions'tan erişilebilir değil; veri Claude oturumunda çekilip
  `temel/ham/*.csv` olarak kaydedilir. Bilançolar çeyreklik açıklandığı için
  çeyrekte bir güncellemek yeterli.
- **KAP rapor arşivi — rapor indirmeden önce buraya bak:** 2026/9 raporlarının metinleri
  `temel/ham/kap/rapor_metin_2026_09.tar.xz` (577 dosya), KAP tabloları `tablo_2026_09.tar.xz` (568 dosya),
  bildirim numaraları `bildirim_2026_09.csv`; 2025 raporları `rapor_metin_2025_12`, tabloları `tablo_2025_12` ve
  `tablo_2025_09` (13 şirketin ikisi de `*_2025.*` içinde), numaraları `bildirim_2025.csv`. `python3 temel/kap_rapor.py ac KLASOR` hepsini açar; `indir`
  yalnız klasörde olmayanları indirir, `sakla` yenileri arşive ekler.
- **Çağkan'ın FD/FAVÖK ve FD/FCF'si (bütün evren):** `python3 temel/cagkan_excel.py` →
  `results/temel/2026-12-24/Cagkan_FD_FAVOK_FCF.xlsx`. Dört koşulu geçenler: `python3 temel/cagkan_dort_kosul.py`
  (eşik değiştirmek için `--roic 0.10 --fd-fcf 12`; veri FD/FCF 15'e kadar var).
  Veri ve rapora göre düzeltmeler (`duzeltme.csv`, `ortak_kredisi.csv`) `temel/ham/cagkan/` içinde.
- **ROIC modeli (Çağkan'dan ayrı; ROIC ve hendek videosunun sayısal kısmı):** `python3 temel/roic_model.py [--sinir 0.10]` listeyi yazar,
  `python3 temel/roic_excel.py` → `results/temel/2026-12-27/ROIC_Modeli.xlsx`. Bütün BIST, üç koşul: ROIC > %7, 5 dönemin en az 4'ünde üstünde
  (2022, 2023, 2024, 2025, son 12 ay), yeni para da yüksek getirili ya da kâr ortağa dağıtılıyor. Girdi ve düzeltmeler `temel/ham/roic/`.
  `python3 temel/roic_atl.py` → `ROIC_ATL.xlsx`: geçenlerin altın bazlı ATL'ye uzaklığı, FD/FAVÖK ve FD/FCF'si. Yeni ATL dosyaları
  `claude/colab-atl-ath-v4` dalında, `results/altin_atl_ath/`.
- **Çalıştırma:** `python temel/temel_tarama.py --tarih 2026-11-25 [--wacc 0.10] [--fd-sna 10]`
- **Çekirdek 4 kriter** (videoda "bu dördü tutuyorsa yatırım sinyalleri başlıyor"):
  K1 ROIC > WACC · K2 sürdürülebilir pozitif serbest nakit · K3 FD/SNA < 10 ·
  K4 işlerde daralma yok (vekil gösterge).
- **K2 nasıl ölçülür:** kayan 12 aylık pencereler — son açıklanan dönemin
  TTM'i ile 1 ve 2 yıl önceki aynı dönemin TTM'i (ör. 2026/9, 2025/9, 2024/9).
  Son pencere > 0 ve en az 2/3 pencere > 0 olmalı. EVO eski dönemleri son satın alma
  gücüne çektiği için tutarlar karşılaştırılabilir, ama kural yalnız işarete bakar; boş pencere sıfır
  sayılmaz. EVO'da 2023/9 TTM tüm şirketlerde boş olduğundan en fazla 3 pencere
  var. Pencere verisi: `temel/ham/sna_pencere.csv`. Negatif geçmiş pencere
  hafif bayrak olarak yazılır.
- **Kesin eleme:** finansal yapılar (aracı kurum, MKYO, GSYO; bankalar zaten
  kapsam dışı), halka arzı 1 yıldan yeni olanlar.
- **Kırmızı bayraklar / artılar:** sürekli bedelli, alacak şişmesi, değer
  tuzağı (PD/DD<1 ama ROIC<WACC), borçluyken temettü, zirve kâr, azınlık payı,
  aktifleştirme, kira ağırlığı; temettü, brüt marj, borç azaltma hikâyesi vb.
- **Nihai tablo:** `python temel/nihai_tablo.py --tarih <TARİH>` → `results/temel/<TARİH>/Nihai_Tablo.xlsx`
  (README sayfası: metodoloji ve formüller; Nihai Liste / Alt Grup / Elenenler sayfaları: FD/SNA, SNA pencereleri,
  GEM Bilanço-Hikâye-Funnel puanları (`temel/gem_karne.csv`), yeni yatırım (`temel/yatirim_degerlendirme.csv`), bayraklar ve açıklamaları).
- **Çıktı:** `results/temel/<TARİH>/ozet.md` (okunabilir rapor),
  `on_eleme.csv` (A: 4/4, B: 3/4 adaylar), `tum_sirketler.csv`,
  `results/temel/latest_on_eleme.csv`.
- Varsayımlar (WACC, bakım yatırımı = min(capex, amortisman), kira
  düzeltmesi) `temel/temel_tarama.py` başındaki açıklamada.
- **Patron/yönetici işlemleri (KAP):** `temel/kap_icerden.py`, aday şirketlerin son 12 aylık
  "Pay Alım Satım Bildirimi"lerini (MKK PDF ekleri dahil) ayrıştırır. Kurumlar/fonlar sayılmaz,
  aile içi devir/virman satış sayılmaz. Net satış ≥ sermayenin %0,25'i veya ≥25 mn TL ise
  `⛔ PATRON/YÖNETİCİ NET SATIŞ` bayrağı; net alım artı olarak yazılır. Ham veri `temel/ham/kap/`.
- **Guidance (beklenti) kontrolü:** EVO guidance tablosundaki beklentiler gerçekleşenle karşılaştırıldı
  (`temel/guidance_degerlendirme.csv`, her satır gerekçeli; ham metin `temel/ham/guidance_ham.csv`).
  Eleme kriteri değil: beklenti açıklamak artı, son iki yıl üst üste tutturamamak bayrak.
- **Azınlık hakları:** `temel/azinlik_karpayi.py`, KAP "Kâr Payı Dağıtım Tablosu"ndan kâr payı
  imtiyazını, bağışları ve YK üyelerine/çalışanlara kârdan payı çıkarır
  (`temel/ham/azinlik/karpayi_ozet.csv`). Üst yönetim ücreti + huzur hakkı 2025/12 dipnotlarından
  elle okundu (`temel/ham/azinlik/yonetici_ucret.csv`, kaynak chunk id'li). Eleme değil, bayrak:
  imtiyaz varsa, bağış net kârın ≥%5'i ise (alıcısı elle bakılır), yönetim ücretleri hem net
  kârın hem esas faaliyet kârının ≥%10'u ise.
- **İlişkili taraflar:** videodaki üç konu (patronun/grubun şirketinden satın alma, ana ortağa borç veya
  teminat, çok fazla grup içi işlem) için adayların son 3 yıllık KAP "İlişkili Taraf İşlemleri" ve
  "Finansal/Maddi Duran Varlık Edinimi" bildirimleri ile 2025/12 dipnotlarındaki TRİ tablosu ve
  "ilişkili taraflardan diğer alacaklar" okundu. Sonuç elle, kaynak bildirim numarasıyla
  `temel/iliskili_degerlendirme.csv`'de (ham metinler `temel/ham/iliskili/`). Eleme değil, bayrak;
  grup içi ≥%10 işlemler sadece `iliskili_notlar` sütununda not.
- **Patron/ortak güvenilirliği:** ortaklar hakkında adli süreç nedeniyle şirketin temerrüde
  düştüğü KAP'tan belgelenirse aynı dosyada `ortak_adli_surec` kategorisiyle ağır bayrak
  (⚠ PATRON/ORTAK) yazılır (şu an: SKYLP).

## Serbest nakit akışı tablosu (GEM v6.2 + Çağkan)

`python temel/fcf_tablo.py` → `results/temel/fcf/BIST_FCF_2024-2026.xlsx`

- 2024/9, 2025/9, 2026/9 TTM (yıllık) serbest nakit akışı, tüm BIST şirketleri için; banka, sigorta/emeklilik,
  holding (sektör veya unvan), GYO, MKYO, GSYO hesaplanmaz.
- **GEM FCF_STD** = CFO − (MDV/MODV + YAGM alımı) − kira anapara (finansman bölümü); FCF_HLD = + yatırım bölümünde
  alınan temettü. C6 (ters işaret), C7 (çeyrek kayıt sayısı) ve statüler (KESİN / KOŞULLU / NULL kodları)
  mekanik uygulanır; belge kontrolleri (C1, C9, C11, C14, TFRYK12) yapılmaz.
- **Çağkan SNA** = CFO − min(CAPEX_STD, amortisman) − kira anapara.
- Ham veri: `temel/ham/fcf/` (EVO). Ayrıntılı tanımlar Excel'in README sayfasında.

