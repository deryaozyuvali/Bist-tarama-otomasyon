# Tarama çıktısından (EVO veri_sorgula markdown tablosu) skor, gerekçe, CSV ve rapor gövdesi üretir.
# Kullanım: python3 gerekce_uret.py ham_cikti.md sonuc.csv latest.csv adaylar.md
import csv, sys
cols="grup kod sektor pd_mlr normal_marj med_marj_6y ttm_marj son_q gy_q doluluk usd_oran fd_ebit_ttm fd_ebit_normal nb_ebit fcf_mn fcf_isyok_mn kira_mn fcf_verim pddd med_pddd".split()
rows=[]
for line in open(sys.argv[1],encoding='utf-8'):
    p=[x.strip() for x in line.strip().strip('|').split('|')]
    if len(p)!=len(cols): continue
    r=dict(zip(cols,p))
    for c in cols[3:]:
        r[c]=float(r[c]) if r[c] not in ('',) else None
    if r['kira_mn'] is not None and r['kira_mn']>0: r['kira_mn']=None   # işaret hatası: güvenilmez
    rows.append(r)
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
        why.append(f"Ucuz: marj normale dönerse FD/FVÖK {f(r['fd_ebit_normal'])} (bugünkü kârla {'hesaplanamaz, kâr yok' if r['fd_ebit_ttm']<0 else f(r['fd_ebit_ttm'])})")
        if r['fd_ebit_normal']<=5: s+=1
    else:
        why.append(f"Marj genişlemiş: çekirdek marj {pc(tm)}, 6 yıllık medyan {pc(r['med_marj_6y'])} ({f(tm/r['med_marj_6y'],1)} kat)"); why.append(f"Yavaşlama yok: son çeyrek {pc(sq)}, geçen yılın aynı çeyreği {pc(gq)}")
        why.append(f"Ucuz: bugünkü kârla FD/FVÖK {f(r['fd_ebit_ttm'])}")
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
    r['skor']=round(s,1); r['gerekce']=' | '.join(why); r['riskler']=' | '.join(risk)
order={'A':1,'B':0,'C':2,'D':3}
rows.sort(key=lambda r:(order[r['grup'][0]],-r['skor'],r['fd_ebit_normal'] if r['grup'][0]!='C' else r['fd_ebit_ttm']))
out=cols+['skor','gerekce','riskler']
for path in sys.argv[2:4]:
    with open(path,'w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=out); w.writeheader()
        for r in rows: w.writerow({k:('' if r[k] is None else r[k]) for k in out})
# markdown
L=[]
names={'B':'B. Teyitli normalleşme: kâr baskı altında, dönüş başlamış','A':'A. Erken normalleşme: kâr baskı altında, dönüş henüz yok','C':'C. Yapısal büyüme: marj normalin belirgin üstünde, hâlâ ucuz','D':'D. Değer tuzağı adayı: ucuz görünüyor ama iş küçülüyor'}
for g in 'BACD':
    grp=[r for r in rows if r['grup'][0]==g]
    L.append(f"### {names[g]} ({len(grp)} şirket)\n")
    for r in grp:
        L.append(f"**{r['kod']}** · {r['sektor']} · PD {f(r['pd_mlr'])} mlr TL · skor {f(r['skor'])}\n")
        for x in r['gerekce'].split(' | '): L.append(f"- {x}")
        for x in [y for y in r['riskler'].split(' | ') if y]: L.append(f"- ⚠ {x}")
        L.append("")
open(sys.argv[4],'w',encoding='utf-8').write('\n'.join(L))
