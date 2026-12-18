# Tarama çıktısından (EVO veri_sorgula markdown tablosu) skor, gerekçe, ortam katmanı, CSV ve rapor gövdesi üretir.
# Kullanım:
#   python3 gerekce_uret.py ham_cikti.md [ham2.md ...] --csv sonuc.csv --latest latest.csv --md adaylar.md [--ortam ortam.csv] [--tarih 2026-12-18]
# Ham çıktıda e_borc/e_pahali/e_ek bayrak sütunları varsa (tarama.sql'in güncel hali) elenenler de işlenir;
# 20 sütunlu eski çıktıda bayraklar 0 sayılır (hepsi geçmiş kabul edilir).
import argparse, csv, datetime
ap=argparse.ArgumentParser()
ap.add_argument('ham',nargs='+'); ap.add_argument('--csv',required=True); ap.add_argument('--latest',required=True)
ap.add_argument('--md',required=True); ap.add_argument('--ortam'); ap.add_argument('--tarih',default=str(datetime.date.today()))
A=ap.parse_args()
base="grup kod sektor pd_mlr normal_marj med_marj_6y ttm_marj son_q gy_q doluluk usd_oran fd_ebit_ttm fd_ebit_normal nb_ebit fcf_mn fcf_isyok_mn kira_mn fcf_verim pddd med_pddd".split()
flags=['e_borc','e_pahali','e_ek']
cols=base
rows={}; ek={}
num=set(base[3:]+flags+['hacim_mn','fdo'])
for path in A.ham:
    hdr=None
    for line in open(path,encoding='utf-8'):
        p=[x.strip() for x in line.strip().strip('|').split('|')]
        if not line.strip().startswith('|') or set(p)<={'---',''}: continue
        if 'kod' in p and not p[0][:1] in 'ABCD' and p[0]!=p[1]:   # başlık satırı
            hdr=p; continue
        cols_=hdr or (base+flags if len(p)==len(base)+3 else base)
        if len(p)!=len(cols_): continue
        r=dict(zip(cols_,p))
        for c in list(r):
            if c in num: r[c]=float(r[c]) if r[c]!='' else None
        if 'grup' not in r: ek[r['kod']]=r; continue          # ek sütun dosyası (ör. likidite)
        for c in flags: r.setdefault(c,0.0)
        if r['kira_mn'] is not None and r['kira_mn']>0: r['kira_mn']=None   # işaret hatası: güvenilmez
        rows[r['kod']]=r   # aynı kod iki dosyada varsa sonuncusu geçerli
for k,r in rows.items():
    for c,v in ek.get(k,{}).items():
        if c!='kod' and r.get(c) is None: r[c]=v
    r.setdefault('hacim_mn',None); r.setdefault('fdo',None)
rows=list(rows.values())
# Eleme nedenleri (bayrak → metin)
for r in rows:
    c=r['grup'][0]=='C'; e=[]
    if r['e_borc']: e.append('borç yüksek')
    if r['e_pahali']: e.append('pahalı' if c else 'normal kârla bile pahalı')
    if r['e_ek']: e.append('serbest nakit negatif' if c else 'PD/DD tarihinin üstünde')
    r['elenme']=', '.join(e)
# Ortam görüşleri
ortam={}
if A.ortam:
    lines=[l for l in open(A.ortam,encoding='utf-8') if l.strip() and not l.lstrip().startswith('#')]
    for o in csv.DictReader(lines):
        o={k:(v or '').strip() for k,v in o.items()}
        if o.get('hedef'): ortam[o['hedef']]=o
def f(x,d=1):
    s=f"{x:,.{d}f}"
    return s.replace(',','X').replace('.',',').replace('X','.')
def pc(x): return ('-%'+f(-x)) if x<0 else '%'+f(x)
def mn(x): return f(x,0)+" mn TL"
for r in rows:
    g=r['grup'][0]; why=[]; risk=[]; s=0
    nm,tm,sq,gq=r['normal_marj'],r['ttm_marj'],r['son_q'],r['gy_q']
    if g in 'ABD':
        why.append(f"Kâr baskı altında: çekirdek marj {pc(tm)}, normal marj {pc(nm)}" + (' (çekirdek faaliyet zararda)' if tm<0 else f" (doluluk {f(r['doluluk'],2)})"))
        if g=='B':
            why.append(f"Dönüş başladı: son çeyrek marjı {pc(sq)}, hem son 12 ayın hem geçen yılın aynı çeyreğinin ({pc(gq)}) üstünde")
        else:
            if sq<gq: risk.append(f"Dip görülmedi: son çeyrek {pc(sq)}, geçen yılın aynı çeyreği {pc(gq)}")
            elif sq>tm: why.append(f"Son çeyrek ({pc(sq)}) son 12 ayın üstünde, ama geçen yılın aynı çeyreğini ({pc(gq)}) geçemedi"); s+=0.5
        why.append(f"{'Ucuz' if r['fd_ebit_normal']<=10 else 'Pahalı'}: marj normale dönerse FD/FVÖK {f(r['fd_ebit_normal'])} (bugünkü kârla {'hesaplanamaz, kâr yok' if r['fd_ebit_ttm']<0 else f(r['fd_ebit_ttm'])})")
        if r['fd_ebit_normal']<=5: s+=1
    else:
        why.append(f"Marj genişlemiş: çekirdek marj {pc(tm)}, 6 yıllık medyan {pc(r['med_marj_6y'])} ({f(tm/r['med_marj_6y'],1)} kat)"); why.append(f"Yavaşlama yok: son çeyrek {pc(sq)}, geçen yılın aynı çeyreği {pc(gq)}")
        why.append(f"{'Ucuz' if r['fd_ebit_ttm']<=8 else 'Pahalı'}: bugünkü kârla FD/FVÖK {f(r['fd_ebit_ttm'])}")
        risk.append("Döngüsel zirve olabilir: yüksek marjın kalıcı olduğunu gösteren yapısal neden bulunmalı")
        if r['fd_ebit_ttm']<=5: s+=1
    u=r['usd_oran']
    if u<0.75: risk.append(f"İş küçülüyor: USD ciro tarihsel medyanın {f(u,2)} katı")
    elif u<0.9: risk.append(f"USD ciro tarihsel medyanın {f(u,2)} katı: hafif küçülme"); s-=0.5
    elif u>=1.3: why.append(f"İş büyümüş: USD ciro tarihsel medyanın {f(u,2)} katı")
    nb=r['nb_ebit']
    if nb<=0: why.append("Bilanço sağlam: net nakit"); s+=1
    elif nb<=1: why.append(f"Bilanço sağlam: net borç / FVÖK {f(nb)}"); s+=1
    elif nb>=2: risk.append(f"Net borç / FVÖK {f(nb)}: yüksek tarafta")
    fc,fx=r['fcf_mn'],r['fcf_isyok_mn']
    if fc is None: risk.append("Nakit akış verisi yok")
    elif fc>0 and fx>0: why.append(f"Nakit üretiyor: yatırım ve kira sonrası {mn(fc)} (FCF verimi {pc(r['fcf_verim'])}), işletme sermayesi katkısı olmadan da pozitif"); s+=2
    elif fc>0: why.append(f"Serbest nakit {mn(fc)}"); risk.append(f"Nakit işletme sermayesi katkısına bağlı: katkı çıkınca {mn(fx)}"); s+=0.5
    else:
        risk.append(f"Serbest nakit negatif: {mn(fc)} (FCF verimi {pc(r['fcf_verim'])}), büyüme yatırımı mı, işletme sermayesi mi, kontrol edilmeli")
        if r['fcf_verim']<-20: s-=1
    if r['kira_mn'] is None: risk.append("Kira ödemesi verisi yok ya da tutarsız, nakit kira öncesi olabilir")
    if r['pddd'] and r['med_pddd']:
        q=r['pddd']/r['med_pddd']
        if q<=0.7: why.append(f"Fiyatlanmamış: PD/DD {f(r['pddd'],2)}, 2024 ortasından beri medyanı {f(r['med_pddd'],2)}"); s+=1
    if r['pddd'] is not None and r['pddd']<0: risk.append("Özkaynak negatif (PD/DD eksi): bilanço riski yüksek"); s-=1
    h,fd=r.get('hacim_mn'),r.get('fdo')
    if h is not None:
        if h<5: risk.append(f"Çok sığ: medyan günlük hacim {f(h)} mn TL, pozisyon girip çıkmak zor"); s-=0.5
        elif h<20: risk.append(f"Sığ: medyan günlük hacim {f(h)} mn TL")
    if fd is not None and fd<10: risk.append(f"Fiili dolaşım %{f(fd)}: hakim ortak kararları (alım teklifi, borsadan çıkış) fiyatı belirler")
    r['skor']=round(s,1); r['gerekce']=' | '.join(why); r['riskler']=' | '.join(risk)
# Ortam katmanı: hisse görüşü sektör görüşünü ezer; karar alanı her şeyi ezer.
for r in rows:
    o=ortam.get(r['kod']) or ortam.get(r['sektor'])
    r['ortam']=int(o['yon']) if o and o.get('yon') else 0
    r['ortam_kaynak']=('hisse' if o is ortam.get(r['kod']) else 'sektör') if o else ''
    r['ortam_gerekce']=o.get('gerekce','') if o else ''
    if o and o.get('gozden_gecir') and o['gozden_gecir']<A.tarih: r['ortam_gerekce']+=' (görüşün süresi geçti, gözden geçir)'
    r['toplam']=round(r['skor']+r['ortam'],1)
    zorla=(o.get('karar','') if o else '').lower()
    gecti=not r['elenme']; d=r['grup'][0]=='D'
    if zorla: r['karar']={'al':'Aday (senin kararın)','izle':'İzle (senin kararın)','sat':'Sat (senin kararın)','kaçın':'Kaçın (senin kararın)'}.get(zorla,zorla)
    elif gecti and not d and r['ortam']<=-1: r['karar']='Ortam uyarısı'
    elif gecti and not d: r['karar']='Aday'
    elif not gecti and r['ortam']>=1: r['karar']='Ortam fırsatı'
    elif d: r['karar']='Değer tuzağı'
    else: r['karar']='Elendi'
# Taramaya hiç girmeyen ama ortam görüşü yazılmış hisseler (ör. elindeki bir hisse için sat görüşü)
disarida=[o for k,o in ortam.items() if k.isupper() and k.isalnum() and k not in {r['kod'] for r in rows}]
order={'A':1,'B':0,'C':2,'D':3}
rows.sort(key=lambda r:(order[r['grup'][0]],-r['toplam'],r['fd_ebit_normal'] if r['grup'][0]!='C' else r['fd_ebit_ttm']))
out=base+['hacim_mn','fdo','elenme','skor','ortam','toplam','karar','ortam_gerekce','gerekce','riskler']
for path in (A.csv,A.latest):
    with open(path,'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=out); w.writeheader()
        for r in rows: w.writerow({k:('' if r[k] is None else r[k]) for k in out})
# markdown
L=[]
def kart(r,neden=True):
    L.append(f"**{r['kod']}** · {r['sektor']} · {r['grup']} · PD {f(r['pd_mlr'])} mlr TL" + (f" · hacim {f(r['hacim_mn'])} mn TL/gün" if r['hacim_mn'] is not None else '') + f" · tarama skoru {f(r['skor'])}"
             + (f" · ortam {r['ortam']:+d} ({r['ortam_kaynak']}) · toplam {f(r['toplam'])}" if r['ortam_kaynak'] else '') + "\n")
    if r['ortam_gerekce']: L.append(f"- 🧭 Ortam: {r['ortam_gerekce']}")
    if r['elenme']: L.append(f"- ✖ Taramada elenme nedeni: {r['elenme']}")
    for x in r['gerekce'].split(' | '): L.append(f"- {x}")
    for x in [y for y in r['riskler'].split(' | ') if y]: L.append(f"- ⚠ {x}")
    L.append("")
bol=[('Senin kararın',lambda r:'senin kararın' in r['karar'],'ortam.csv\'de karar alanını doldurduğun hisseler; tarama sonucu ne olursa olsun bu karar geçerli.'),
     ('Ortam uyarısı: rakamlar iyi, ortam kötü',lambda r:r['karar']=='Ortam uyarısı','Taramayı geçti ama ortam görüşün aleyhte. Elindeyse satış, değilse kaçınma adayı (TTRAK tipi durum).'),
     ('Ortam fırsatı: bilanço ya da değerleme zayıf, ortam lehte',lambda r:r['karar']=='Ortam fırsatı','Taramanın bilanço veya değerleme filtresine takıldı, ama ortam görüşün lehte. Rakamlar değil tez taşıyacak: elenme nedenini bilerek, manuel inceleme.')]
for ad,fn,acik in bol:
    grp=[r for r in rows if fn(r)]
    if not grp: continue
    L.append(f"### {ad} ({len(grp)} şirket)\n\n_{acik}_\n")
    for r in grp: kart(r)
names={'B':'B. Teyitli normalleşme: kâr baskı altında, dönüş başlamış','A':'A. Erken normalleşme: kâr baskı altında, dönüş henüz yok','C':'C. Yapısal büyüme: marj normalin belirgin üstünde, hâlâ ucuz','D':'D. Değer tuzağı adayı: ucuz görünüyor ama iş küçülüyor'}
for g in 'BACD':
    grp=[r for r in rows if r['grup'][0]==g and r['karar'] in ('Aday','Değer tuzağı')]
    L.append(f"### {names[g]} ({len(grp)} şirket)\n")
    for r in grp: kart(r)
el=[r for r in rows if r['karar']=='Elendi']
if el:
    L.append(f"### Bilanço veya değerleme nedeniyle elenenler ({len(el)} şirket)\n\n_Marj kriterini geçtiler, filtreye takıldılar. Ortamı lehte görüyorsan ortam.csv'ye +1 yaz, \"Ortam fırsatı\" bölümüne taşınırlar._\n")
    L.append("| Kod | Sektör | Grup | PD (mlr TL) | Elenme nedeni | TTM / normal marj | Son çeyrek / geçen yıl | Net borç/EBIT | FD/normal EBIT | FCF verimi |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in el:
        L.append(f"| {r['kod']} | {r['sektor']} | {r['grup'][0]} | {f(r['pd_mlr'])} | {r['elenme']} | {pc(r['ttm_marj'])} / {pc(r['normal_marj'])} | {pc(r['son_q'])} / {pc(r['gy_q'])} | {f(r['nb_ebit'])} | {f(r['fd_ebit_normal'])} | {pc(r['fcf_verim']) if r['fcf_verim'] is not None else '-'} |")
    L.append("")
if disarida:
    L.append(f"### Taramada olmayan ama ortam görüşü yazdığın hisseler ({len(disarida)})\n")
    for o in disarida: L.append(f"- **{o['hedef']}** · ortam {o.get('yon','')} · karar {o.get('karar','') or '-'} · {o.get('gerekce','')}")
    L.append("")
open(A.md,'w',encoding='utf-8').write('\n'.join(L))
from collections import Counter
print(Counter(r['karar'] for r in rows), 'dışarıda:', [o['hedef'] for o in disarida])
