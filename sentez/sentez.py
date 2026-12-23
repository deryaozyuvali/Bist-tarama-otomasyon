import json,glob,csv,sys,subprocess,math,os
import openpyxl
S="/tmp/claude-0/s/504429594833/scratchpad/"; V=S+"v/"
tabs=[]
for line in open(glob.glob("/root/.claude/projects/-home-user-Bist-tarama-otomasyon/*.jsonl")[0]):
    if 'canonical_sql' not in line: continue
    o=json.loads(line); c=o.get("message",{}).get("content")
    if not isinstance(c,list): continue
    for p in c:
        if p.get("type")!="tool_result": continue
        cc=p["content"]; t=cc if isinstance(cc,str) else "".join(x.get("text","") for x in cc)
        try: d=json.loads(t)
        except Exception: continue
        if "table" not in d: continue
        Lx=[[x.strip() for x in l.strip()[1:-1].split("|")] for l in d["table"].split("\n") if l.strip()]
        tabs.append((Lx[0],Lx[2:]))
PD={}; G={}; N={}; B={}
f=lambda x: float(x) if x not in("",None) else None
for h,r in tabs:
    if h[:3]==["kod","pd","f"]: PD.update({x[0]:float(x[1]) for x in r if x[1]})
    elif h==["k","yil","ay","kalem","t","u"]:
        D=G if any(x[3]=="Satışların Maliyeti (-)" for x in r) else B
        for x in r:
            if x[4]!="": D[(x[0],x[1],x[3])]=(f(x[4]),f(x[5]))
    elif h==["k","yil","ay","kalem","t"]:
        for x in r:
            if x[4]!="": N[(x[0],x[1],x[3])]=f(x[4])
print("fiyat",len(PD),"g",len(G),"b",len(B),"n",len(N))
Y3=("MAVI","RALYH","BTCIM")
g=lambda k,y,n,i=0:(G.get((k,y,n)) or (None,None))[i]; b=lambda k,y,n:(B.get((k,y,n)) or (None,))[0]; nn=lambda k,y,n:N.get((k,y,n))
OP=['Genel Yönetim Giderleri (-)','Pazarlama, Satış ve Dağıtım Giderleri (-)','Araştırma ve Geliştirme Giderleri (-)']
CAP='Maddi ve Maddi Olmayan Duran Varlıkların Alımından Kaynaklanan Nakit Çıkışları'; KIR='Kira Sözleşmelerinden Kaynaklanan Borç Ödemelerine İlişkin Nakit Çıkışları'; CFO='İşletme Faaliyetlerinden Nakit Akışları'
# --- Sabri
p=S+"sab/tarama/ham_veri_q3.csv"; rows=list(csv.DictReader(open(p))); H=list(rows[0]); rows=[r for r in rows if r['k'] not in Y3]
for k in Y3:
    for y in("2024","2025","2026"):
        r=dict(k=k,yil=y,sat=g(k,y,'Satış Gelirleri'),smm=g(k,y,'Satışların Maliyeti (-)'),brut=g(k,y,'Brüt Kar (Zarar)'),opex=sum(g(k,y,o) or 0 for o in OP),
         fk=g(k,y,'Faaliyet Karı (Zararı)'),favok=g(k,y,'FAVÖK'),amort=g(k,y,'Amortisman'),fingid=g(k,y,'(Esas Faaliyet Dışı) Finansal Giderler (-)'),npp=g(k,y,'Net Parasal Pozisyon Kazançları (Kayıpları)'),
         evg=g(k,y,'Ertelenmiş Vergi Geliri (Gideri)'),yfg=g(k,y,'Yatırım Faaliyetlerinden Gelirler'),nk=g(k,y,'Dönem Karı (Zararı)'),ina=nn(k,y,CFO),capex=nn(k,y,CAP),tem=nn(k,y,'Ödenen Temettüler'),kira=nn(k,y,KIR),
         nakit=b(k,y,'Nakit ve Nakit Benzerleri'),alac=b(k,y,'Ticari Alacaklar'),stok=b(k,y,'Stoklar'),tborc=b(k,y,'Ticari Borçlar'),dv=b(k,y,'Toplam Dönen Varlıklar'),kvy=b(k,y,'Toplam Kısa Vadeli Yükümlülükler'),netborc=b(k,y,'Net Borç'),kvfb=b(k,y,'Toplam Kısa Vadeli Finansal Borçlar'),oz=b(k,y,'Toplam Özkaynaklar'))
        assert set(r)==set(H),set(r)^set(H); rows.append({a:("" if v is None else v) for a,v in r.items()})
w=csv.DictWriter(open(p,"w",newline=""),H); w.writeheader(); w.writerows(rows)
print(subprocess.run([sys.executable,"tarama/sabri_cakar_tarama.py","q3"],cwd=S+"sab",capture_output=True,text=True).stdout[:300])
SB={r['kod']:r for r in csv.DictReader(open(S+"sab/tarama/sonuc_tum_q3.csv"))}
# --- Cagkan
CT={r['kod']:r for r in csv.DictReader(open(V+"cagtum.csv"))}; CJ={r['kod']:r for r in json.load(open(V+"cag.json"))['satirlar']}
OUT={}
for k,r in CT.items():
    if k not in PD: continue
    fd=f(r['fd']); po=f(r['piyasa_degeri']); sna=f(r['sna_bakim']); roic=f(r['roic'])
    K=[r[x]=="True" for x in("K1_roic_wacc","K2_sna_surdurulebilir","K4_daralma_yok")]
    if k in Y3:
        y="2026"; efk=g(k,y,'Brüt Kar (Zarar)')+sum(g(k,y,o) or 0 for o in OP); vok=g(k,y,'Sürdürülen Faaliyetler Vergi Öncesi Karı (Zararı)'); ver=-(g(k,y,'Sürdürülen Faaliyetler Vergi Geliri (Gideri)') or 0)
        vo=min(max(ver/vok,0),.35) if vok>0 else .25
        roic=efk*(1-vo)/(b(k,y,'Toplam Özkaynaklar')+b(k,y,'Net Borç'))
        ss=[]
        for yy in("2026","2025","2024"):
            cx=-(nn(k,yy,CAP) or 0); ss.append(nn(k,yy,CFO)-min(cx,nn(k,yy,'Amortisman ve İtfa Gideri İle İlgili Düzeltmeler'))+(nn(k,yy,KIR) or 0))
        sna=ss[0]; fd=PD[k]+b(k,y,'Net Borç')+(b(k,y,'Azınlık Payları') or 0)
        su=g(k,y,'Satış Gelirleri',1)/g(k,"2025",'Satış Gelirleri',1)-1; bu=g(k,y,'Brüt Kar (Zarar)',1)/g(k,"2025",'Brüt Kar (Zarar)',1)-1
        K=[roic>.10,ss[0]>0 and sum(x>0 for x in ss)>=2,su>-.10 and bu>-.15 and efk>0]; print(k,"yeni roic",round(roic,3),"sna",[round(x/1e6) for x in ss],"fd",fd/1e6,K)
    elif fd is not None and po: fd=fd+PD[k]-po
    else: fd=None
    fs=fd/sna if fd is not None and sna and sna>0 else None
    puan=sum(K)+(fs is not None and 0<fs<10)
    OUT[k]=dict(sektor=r['sektor'],eleme=r['eleme'],fdsna=fs,roic=roic,puan=puan,eski=int(r['cekirdek_puan']),K=K,pdchg=PD[k]/po-1 if po else None,elle=CJ[k]['liste'] if k in CJ else "", cb=r['kirmizi_bayraklar'])
# --- Temettu
def ann(y,q):
    n=int(y); return sum(q**i for i in range(1,n+1))+(y-n)*q**(n+1)
def inv(X,q):
    if X<=0: return 0
    s=0
    for i in range(1,41):
        if s+q**i>=X: return i-1+(X-s)/q**i
        s+=q**i
    return math.inf
MT={}
for r in csv.DictReader(open(V+"mental.csv")):
    k=r['k']; 
    if k not in PD: continue
    dd0=f(r['dd']); dd1=dd0+PD[k]-f(r['pd']); q=(1+f(r['tem_buyume_usd']))/1.08; q0=1/1.08
    y=float(r['geri_odeme_yili']); y0=float(r['geri_odeme_g0'])
    X=ann(y,q) if math.isfinite(y) else (ann(y0,q0) if math.isfinite(y0) else None)
    MT[k]=dict(y=inv(X*dd1/dd0,q) if X else math.inf,y0=inv(X*dd1/dd0,q0) if X else math.inf,fd=dd1/(10*f(r['np_ttm'])),alarm=r['alarm'],bay=r['bayraklar'],np=f(r['np_ttm']),eskiy=y,g=f(r['tem_buyume_usd']))
print("MAVI np",MT['MAVI']['np'])
# --- GEM hafif
ham={k:{r['kod']:r for r in csv.DictReader(open(V+f"ham_{k}.csv"))} for k in("gelir","nakit")}
ws=openpyxl.load_workbook(V+"pfcf.xlsx",data_only=True)["P-FCF"]; P={r[0]:r for r in ws.iter_rows(min_row=2,values_only=True) if r[0]}
AG=["Faiz karşılama < 2","SNA 3 yıl","SNA 2 yıl negatif","tek seferlik"]
res=[]
for k,o in OUT.items():
    s=SB.get(k); bl=[x for x in (s['kirmizi_bayraklar'].split(" | ") if s else []) if x]
    ag=[x for x in bl if any(a in x for a in AG)]; hf=[x for x in bl if x not in ag]
    if k in Y3: br=g(k,"2026",'Brüt Kar (Zarar)');op=sum(g(k,"2026",z) or 0 for z in OP);nk=g(k,"2026",'Dönem Karı (Zararı)');cf=nn(k,"2026",CFO);fcf=(cf+(nn(k,"2026",CAP) or 0)+(nn(k,"2026",KIR) or 0)+(nn(k,"2026",'Yatırım Amaçlı Gayrimenkul Alımından Kaynaklanan Nakit Çıkışları') or 0))/1e6
    else:
        gr=ham['gelir'][k]; br=f(gr['brut']) or 0;op=f(gr['opex']) or 0;nk=f(gr['donem_kar']);cf=f(ham['nakit'].get(k,{}).get('cfo') or "");fcf=P[k][2] if k in P else None
    efk=br+op
    o.update(kod=k,pd=PD[k]/1e6,sabri=(s['katman'][:1] if s['katman']!="Elendi" else "Elendi") if s else "yok",agir=ag,hafif=hf,m=MT.get(k),cfoni=cf/nk if cf is not None and nk and nk>0 else None,efkalarm=nk is not None and nk>0 and nk>efk,nk=nk,efk=efk,gfcf=fcf,pfcf=PD[k]/1e6/fcf if fcf and fcf>0 else None,fun=P[k][7] if k in P else None,kar3=s and "3 yıl net kâr > 0" not in s['kalan_sartlar'])
    res.append(o)
json.dump(res,open(S+"out/res.json","w"),ensure_ascii=False)
R={o['kod']:o for o in res}
A=[o for o in res if not o['eleme']]
print("evren",len(res),"kapsam",len(A)); k1=[o for o in A if o['sabri']!="yok" and not o['agir']]; k2=[o for o in k1 if o['puan']==4]
print("sabri verisi",sum(o['sabri']!="yok" for o in A),"agir bayraksiz",len(k1),"+4/4",len(k2),"tum 4/4",sum(o['puan']==4 for o in A))
print("4/4 giren/cikan",[o['kod'] for o in A if o['puan']==4 and o['eski']<4],[o['kod'] for o in A if o['puan']<4 and o['eski']==4])
fm=lambda x,n=1:"-" if x is None else(">40" if x==math.inf else f"{x:.{n}f}")
def show(o):
    m=o['m']; print(o['kod'],o['sektor'][:18],"|S",o['sabri'],o['agir'],o['hafif'],"3k" if o['kar3'] else "3yKARYOK","|C",o['puan'],fm(o['fdsna']),fm(o['roic'],2),o['elle'],"|T",(fm(m['y']),fm(m['y0']),fm(m['fd'],2),m['alarm'][:30]) if m else None,"|G cfo/nk",fm(o['cfoni'],2),"EFKALARM" if o['efkalarm'] else "","fcf",fm(o['gfcf'],0),"p/fcf",fm(o['pfcf']),"fun",o['fun'],"pd%",fm((o['pdchg'] or 0)*100))
print("== K1+K2"); [show(o) for o in sorted(k2,key=lambda o:o['fdsna'])]
print("== 4/4 ama agir"); [show(o) for o in A if o['puan']==4 and o not in k2]
print("== temettu gecen, kalanlar"); [show(R[k]) for k,m in MT.items() if m['y']<=15 and k in R and R[k] not in k2]
print("== Sabri A/B, 3/4"); [show(o) for o in k1 if o['sabri'] in "AB" and o['puan']==3]
