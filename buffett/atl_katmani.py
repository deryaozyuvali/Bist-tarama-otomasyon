"""Buffett v3.2 — ATL katmanı (altın bazında TÜM ZAMANLAR dibi). Filtre değil, sıralama katmanı.

Kaynak: kullanıcının ATL dosyası (TradingView BIST:HİSSE / XAUTRY, 1997'den, temettü düzeltmeli,
fitil dibi, hatalı mumlar ayıklanmış). Kolonlar: Hisse, "ATL'ye Uzaklık", "ATL Tarihi", "Veri Başlangıcı".

Sınıf (F1–F9'u geçen / sınırda kalan kodlar için):
  ATL'ye uzaklık <= ESIK ve U2/U3 yok  -> FIRSAT        (fiyat tarihi dipte, değer bozulmamış)
  ATL'ye uzaklık <= ESIK ve U2/U3 var  -> HAKLI DÜŞÜŞ   (fiyat bozulan değeri izliyor)
  ATL'ye uzaklık >  ESIK               -> DİPTEN UZAK
Veri başlangıcı 10 yıldan kısaysa "KISA GEÇMİŞ" notu düşülür (dip yalnızca halka arzdan beri olan dip).

Kullanım: python3 -I buffett/atl_katmani.py <atl.xlsx> KOD:U KOD:U ...   (U = '-', 'U2', 'U3', 'U2+U3')
"""
import sys
import pandas as pd

ESIK = 25.0  # %

def main(path, args):
    d = pd.read_excel(path, sheet_name=0)
    bayrak = dict(a.split(':', 1) for a in args)
    d = d[d['Hisse'].isin(bayrak)].copy()
    d['atl_uzaklik'] = (d["ATL'ye Uzaklık"] * 100).round(1)
    d['yil'] = ((d['Son Tarih'] - d['Veri Başlangıcı']).dt.days / 365.25).round(1)
    d['uyari'] = d['Hisse'].map(bayrak)
    def sinif(r):
        if r.atl_uzaklik > ESIK:
            return 'DİPTEN UZAK'
        return 'FIRSAT' if r.uyari in ('-', '') else 'HAKLI DÜŞÜŞ'
    d['sinif'] = d.apply(sinif, axis=1)
    d['not'] = d['yil'].apply(lambda y: 'KISA GEÇMİŞ' if y < 10 else '')
    d['ATL Tarihi'] = d['ATL Tarihi'].dt.date
    print(d[['Hisse', 'atl_uzaklik', 'ATL Tarihi', 'yil', 'uyari', 'sinif', 'not']]
          .sort_values('atl_uzaklik').to_string(index=False))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
