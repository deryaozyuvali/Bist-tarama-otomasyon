"""
Ülke borsaları: ons altın bazında konum + değerleme (F/K, PD/DD) taraması.

Ne yapar?
  1) Her ülke endeksini USD'ye çevirip ons altın (USD) fiyatına böler.
     Aylık kapanışlarla, mevcut oranın kendi tarihî dağılımındaki
     yüzdeliğini, dibe/zirveye uzaklığını ve 5 yıllık değişimini hesaplar.
  2) Her ülke için bir ya da birkaç ülke ETF'inden F/K, PD/DD ve temettü
     verimini çeker (Yahoo Finance) ve geçerli değerlerin medyanını alır.
  3) "Ucuzluk skoru" = altın-yüzdeliği sırası ile F/K sırasının ortalaması
     (0 = en ucuz, 100 = en pahalı).

Çıktılar (çalışılan klasöre):
  ulke_altin_sonuc.csv   -> tüm tablo
  ulke_altin_rapor.md    -> GitHub'da okunabilir özet

Notlar / sınırlar:
  - Fiyat endeksleri kullanılır (temettü hariç).
  - Yahoo kur verisinde ara sıra bozuk aylar olduğu için 5 aylık hareketli
    medyandan %50'den fazla sapan noktalar atılır.
  - Yahoo'nun ETF değerleme alanları tutarsızdır: funds_data içindeki
    "Price/Earnings" ve "Price/Book" çoğu ETF'de ters (E/P, B/P) gelir.
    Bu yüzden ters çevrilir, makul aralık dışındakiler (F/K < 5 gibi)
    atılır ve mümkün olan ülkelerde ikinci bir ETF ile çapraz kontrol edilir.
"""

import time
import warnings

import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")

GOLD = "GC=F"
BASLANGIC = "1999-01-01"

# piyasa adı: (endeks/ETF, kur [yerel para / USD] veya None,
#              değerleme ETF'leri [medyan alınır], grup)
PIYASALAR = {
    "Türkiye BIST100":     ("XU100.IS",   "TRY=X", ["TUR"],                  "Gelişmekte"),
    "Endonezya JKSE":      ("^JKSE",      "IDR=X", ["EIDO", "IDX"],          "Gelişmekte"),
    "Hong Kong HSI":       ("^HSI",       "HKD=X", ["EWH"],                  "Gelişmiş"),
    "Çin Şanghay":         ("000001.SS",  "CNY=X", ["MCHI", "FXI", "FLCH"],  "Gelişmekte"),
    "Filipinler":          ("EPHE",       None,    ["EPHE"],                 "Gelişmekte"),
    "Malezya KLCI":        ("^KLSE",      "MYR=X", ["EWM"],                  "Gelişmekte"),
    "Vietnam":             ("VNM",        None,    ["VNM"],                  "Sınır"),
    "Tayland":             ("THD",        None,    ["THD"],                  "Gelişmekte"),
    "Hindistan Sensex":    ("^BSESN",     "INR=X", ["INDA", "FLIN"],         "Gelişmekte"),
    "G.Kore KOSPI":        ("^KS11",      "KRW=X", ["EWY", "FLKR"],          "Gelişmekte"),
    "Tayvan TAIEX":        ("^TWII",      "TWD=X", ["EWT", "FLTW"],          "Gelişmekte"),
    "Brezilya Bovespa":    ("^BVSP",      "BRL=X", ["EWZ", "FLBR"],          "Gelişmekte"),
    "Meksika IPC":         ("^MXX",       "MXN=X", ["EWW", "FLMX"],          "Gelişmekte"),
    "Şili":                ("ECH",        None,    ["ECH"],                  "Gelişmekte"),
    "Peru":                ("EPU",        None,    ["EPU"],                  "Gelişmekte"),
    "Arjantin":            ("ARGT",       None,    ["ARGT"],                 "Sınır"),
    "G.Afrika":            ("EZA",        None,    ["EZA"],                  "Gelişmekte"),
    "Suudi Arabistan":     ("KSA",        None,    ["KSA", "FLSA"],          "Gelişmekte"),
    "Polonya":             ("EPOL",       None,    ["EPOL"],                 "Gelişmekte"),
    "Yunanistan":          ("GREK",       None,    ["GREK"],                 "Gelişmekte"),
    "ABD S&P500":          ("^GSPC",      None,    ["SPY", "IVV"],           "Gelişmiş"),
    "Kanada TSX":          ("^GSPTSE",    "CAD=X", ["EWC", "FLCA"],          "Gelişmiş"),
    "İngiltere FTSE100":   ("^FTSE",      "GBP=X", ["EWU", "FLGB"],          "Gelişmiş"),
    "Almanya DAX":         ("^GDAXI",     "EUR=X", ["EWG", "FLGR"],          "Gelişmiş"),
    "Fransa CAC40":        ("^FCHI",      "EUR=X", ["EWQ"],                  "Gelişmiş"),
    "İtalya FTSEMIB":      ("FTSEMIB.MI", "EUR=X", ["EWI"],                  "Gelişmiş"),
    "İspanya IBEX":        ("^IBEX",      "EUR=X", ["EWP"],                  "Gelişmiş"),
    "İsviçre SMI":         ("^SSMI",      "CHF=X", ["EWL", "FLSW"],          "Gelişmiş"),
    "Japonya Nikkei":      ("^N225",      "JPY=X", ["EWJ", "FLJP"],          "Gelişmiş"),
    "Avustralya ASX200":   ("^AXJO",      "AUD=X", ["EWA", "FLAU"],          "Gelişmiş"),
    "Gelişen Piy. (EEM)":  ("EEM",        None,    ["IEMG", "VWO", "EEM"],   "Endeks"),
    "Dünya (ACWI)":        ("ACWI",       None,    ["ACWI", "VT"],           "Endeks"),
}


def altin_oranlari():
    tickers = {GOLD}
    for idx, fx, _, _ in PIYASALAR.values():
        tickers.add(idx)
        if fx:
            tickers.add(fx)
    d = yf.download(sorted(tickers), start=BASLANGIC, interval="1mo",
                    progress=False, auto_adjust=False)["Close"]
    gold = d[GOLD]
    out = {}
    for ad, (idx, fx, _, _) in PIYASALAR.items():
        if idx not in d or (fx and fx not in d):
            continue
        usd = d[idx] if fx is None else d[idx] / d[fx]
        r = (usd / gold).dropna()
        r = r[r > 0]
        med = r.rolling(5, center=True, min_periods=1).median()
        r = r[(r / med).between(0.67, 1.5)]
        if len(r) < 24:
            continue
        cur, mn, mx = r.iloc[-1], r.min(), r.max()
        out[ad] = {
            "veri_baslangic": r.index[0].strftime("%Y-%m"),
            "altin_yuzdelik": (r <= cur).mean() * 100,
            "dip_tarihi": r.idxmin().strftime("%Y-%m"),
            "dibe_uzaklik_%": (cur / mn - 1) * 100,
            "zirve_tarihi": r.idxmax().strftime("%Y-%m"),
            "zirveden_%": (cur / mx - 1) * 100,
            "5y_degisim_%": (cur / r.iloc[-61] - 1) * 100 if len(r) > 61 else None,
        }
    return pd.DataFrame(out).T


PE_ARALIK = (5, 80)     # bunun dışındaki F/K değerleri Yahoo hatası sayılır
PB_ARALIK = (0.2, 15)


def _ters_ise_cevir(x, lo, hi):
    """Yahoo bazen oranı ters (E/P) verir: makul aralığa düşen formu seç."""
    if x is None or pd.isna(x) or x <= 0:
        return None
    for v in (1 / x, x):
        if lo <= v <= hi:
            return v
    return None


def etf_degerleme(etf, deneme=3):
    for i in range(deneme):
        try:
            t = yf.Ticker(etf)
            info = t.info or {}
            try:
                eh = t.funds_data.equity_holdings
                col = eh.columns[0]
                pe_f = eh.loc["Price/Earnings", col]
                pb_f = eh.loc["Price/Book", col]
            except Exception:
                pe_f = pb_f = None
            # F/K: önce funds_data (ters çevrilmiş), olmazsa info.trailingPE
            pe = _ters_ise_cevir(pe_f, *PE_ARALIK)
            if pe is None:
                tp = info.get("trailingPE")
                pe = tp if tp and PE_ARALIK[0] <= tp <= PE_ARALIK[1] else None
            # PD/DD: funds_data tutarlı biçimde B/P veriyor -> 1/x
            pb = None
            if pb_f and pb_f > 0 and PB_ARALIK[0] <= 1 / pb_f <= PB_ARALIK[1]:
                pb = 1 / pb_f
            y = info.get("yield")
            y = y * 100 if y else None   # 0 = veri yok
            return {"F/K": pe, "PD/DD": pb, "temettu_%": y}
        except Exception:
            time.sleep(2 * (i + 1))
    return {"F/K": None, "PD/DD": None, "temettu_%": None}


def degerleme(etfler):
    """Birden fazla ETF'in geçerli değerlerinin medyanı."""
    df = pd.DataFrame([etf_degerleme(e) for e in etfler], dtype=float)
    return df.median(skipna=True).to_dict()


def main():
    tablo = altin_oranlari()
    deg = {}
    for ad, (_, _, etfler, grup) in PIYASALAR.items():
        v = degerleme(etfler)
        v.update({"grup": grup, "degerleme_etf": "+".join(etfler)})
        deg[ad] = v
    tablo = tablo.join(pd.DataFrame(deg).T, how="outer")

    for c in ["altin_yuzdelik", "dibe_uzaklik_%", "zirveden_%", "5y_degisim_%",
              "F/K", "PD/DD", "temettu_%"]:
        tablo[c] = pd.to_numeric(tablo[c], errors="coerce")

    # Ucuzluk skoru: altın yüzdeliği sırası + F/K sırası (0 en ucuz)
    r1 = tablo["altin_yuzdelik"].rank(pct=True)
    r2 = tablo["F/K"].rank(pct=True)
    tablo["ucuzluk_skoru"] = pd.concat([r1, r2], axis=1).mean(axis=1) * 100
    tablo = tablo.sort_values(["ucuzluk_skoru", "altin_yuzdelik"])
    tablo.index.name = "piyasa"

    kolonlar = ["grup", "ucuzluk_skoru", "altin_yuzdelik", "dibe_uzaklik_%",
                "dip_tarihi", "zirveden_%", "zirve_tarihi", "5y_degisim_%",
                "F/K", "PD/DD", "temettu_%", "degerleme_etf", "veri_baslangic"]
    tablo = tablo[kolonlar]
    tablo.round(2).to_csv("ulke_altin_sonuc.csv", encoding="utf-8-sig")

    tarih = pd.Timestamp.now(tz="Europe/Istanbul").strftime("%Y-%m-%d")
    goster = tablo[["grup", "ucuzluk_skoru", "altin_yuzdelik", "dibe_uzaklik_%",
                    "5y_degisim_%", "F/K", "PD/DD", "temettu_%"]].round(1)
    with open("ulke_altin_rapor.md", "w", encoding="utf-8") as f:
        f.write(f"# Ülke borsaları: ons altın bazında konum ve değerleme ({tarih})\n\n")
        f.write("- `altin_yuzdelik`: endeks(USD)/ons oranının kendi geçmişindeki "
                "yüzdeliği (0 = tarihî dip).\n")
        f.write("- `F/K`, `PD/DD`, `temettu_%`: ülke ETF'inden (Yahoo Finance).\n")
        f.write("- `ucuzluk_skoru`: altın yüzdeliği sırası ile F/K sırasının "
                "ortalaması (0 = en ucuz).\n\n")
        f.write(goster.to_markdown())
        f.write("\n")
    print(goster.to_string())


if __name__ == "__main__":
    main()
