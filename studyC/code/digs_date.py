"""Give every phase a date range by fixed rules: first match wins. The name of the phase counts first, its pottery only if the name says nothing."""
import json,re,csv,collections,math
r=json.load(open('data/archaeology/merged.json')); D=list(csv.DictReader(open('data/archaeology/phase_dates.csv'))); CAL=list(csv.DictReader(open('data/archaeology/calibrate.csv')))
TAB={(x['phase'],x['region']):(int(x['from_bce']),int(x['to_bce']),x['grade']) for x in D}
def region(a,o):
    if a is None: return None
    if a>32.3 and o<78.5: return 'kashmir'
    if a>29.2 and 78.3<o<81: return 'uttarakhand'
    if 20.3<a<22.3 and o<73.6: return 'gujarat' # AUDIT: Surat and Broach are in Gujarat, not the Deccan
    if a<22.3 and 72.7<o<81 and not(a>21.4 and o<77.3): return 'deccan'
    if o<72.2 or (a<24.6 and o<73.6): return 'gujarat'
    if o<76.3 and a>24.3 and a<28.5 or (o<74.6 and a<30.2): return 'rajasthan'
    if a>26.7 and o<80.6 or (a>28 and o<80): return 'north'
    if (o>=85.8 and a<22) or (o>=82.9 and a<21.6): # AUDIT: western and southern Odisha were 'central'
        return 'odisha'
    if o>89: return 'assam'
    if 24.9<a<25.6 and 86.3<o<87.5: return 'middle' # AUDIT: Bhagalpur (Champa, Oriup) is on the middle Ganga
    if o>86.3: return 'bengal'
    if 22<a<24.5 and 83.5<o<=86.3: return 'jharkhand'
    if a>=24.95 and o>=80.9 or (a>24.5 and o>84) or (a>=25.9 and o>79.5): return 'middle'
    if 23.9<a<25.3 and 80.4<o<84: return 'vindhya'
    return 'central'
N=dict(gujarat='west (Gujarat)',rajasthan='west (Rajasthan)',north='north',deccan='Deccan',central='central',middle='middle Ganga',vindhya='Vindhya',bengal='east (Bengal)',odisha='east (Odisha)',jharkhand='east (Jharkhand)',assam='east (Assam)',kashmir='north-west hills (Kashmir)',uttarakhand='Uttarakhand')
def get(p,g,*alt):
    for q in (N[g],)+alt:
        if (p,q) in TAB: return TAB[p,q]
    c=[v for (a,b),v in TAB.items() if a==p]; 
    if not c: raise KeyError(p)
    return (max(x[0] for x in c),min(x[1] for x in c),'C') # no row for this region: the widest range anywhere, graded as a guess
def rule(x,g,label=None):
    l=' '+(label or x['label']).lower()+' '; P=set(x['present'])|set(x['doubtful']); iron='M2' in x['present']; h=lambda p:re.search(p,l)
    eh=lambda:get('early historical (before the Kushans)',g,'east' if g in('bengal','odisha','jharkhand','assam') else 'middle Ganga' if g=='vindhya' else 'west (Rajasthan, Gujarat)')
    pre=lambda:get('black-and-red ware with iron, before NBPW',g,'middle Ganga' if g in('north','jharkhand') else 'east (Bengal)' if g in('odisha','assam') else 'central') if g!='deccan' else get('black-and-red ware with iron, before early historical','deccan')
    def nbp():
        q=next((a for a in ('northern black polished ware (phase not stated)','northern black polished ware') if (a,N[g]) in TAB),None)
        if q: return 'NBPW',get(q,g)
        return 'NBPW',TAB['northern black polished ware','east'] if g in('bengal','odisha','jharkhand','assam') else TAB['northern black polished ware (phase not stated)','middle Ganga'] if g in('vindhya','uttarakhand') else TAB['northern black polished ware','west (Rajasthan)']
    def chal():
        if g=='central': return 'Chalcolithic',(2000,1000,'C')
        if g=='deccan': return 'Chalcolithic',(1700,900,'C')
        if g=='gujarat': return 'Chalcolithic',(2500,1300,'C')
        if g=='rajasthan': return 'Ahar-Banas',get('Ahar-Banas (phase not stated)',g)
        if g in('north','uttarakhand','kashmir'): return 'Chalcolithic',(1900,950,'C')
        return 'Chalcolithic',get('Chalcolithic' if g!='bengal' and g!='assam' else 'Chalcolithic black-and-red ware',g,'east (Bengal)')
    def plain(): # AUDIT: the date table has a row for plain black-and-red ware of the Doab that was never used
        if g in('north',): return 'plain black-and-red ware',TAB['black-and-red ware, plain (Doab, between OCP and PGW)','north']
        if g in('middle','vindhya'): return 'plain black-and-red ware',TAB['Chalcolithic',N[g]]
        if g=='bengal': return 'plain black-and-red ware',TAB['Chalcolithic black-and-red ware',N[g]]
        return 'black-and-red ware, not placed',(1700,500,'C')
    if h(r'aceramic|mesolith|microlith') and not P: return 'older than pottery',None
    if h(r'pre-?\)?[- ]?harappa|early harappa|proto[- ]?harappa|sothi|kalibangan i\b|hakra'): return 'early Harappan',(3200,2600,'C')
    if h(r'lustrous|rangpur|prabhas'): return 'lustrous red / Rangpur',get('lustrous red ware / Rangpur III / Prabhas','gujarat') if h('lustrous|prabhas|iii') else get('Rangpur IIB-IIC / Rojdi C','gujarat')
    if h(r'painted grey|\bpgw') and h(r'late harappa'): return 'late Harappan with PGW',get('painted grey ware without iron / overlap with late Harappan','north')
    if h(r'late[- ](mature )?harappa|post[- ]harappa|cemetery h|\bbara\b|late siswal|degenerate|late phase of harapp') : return 'late Harappan',get('late Harappan (general)',g,'north' if g in('rajasthan','middle','uttarakhand','kashmir','central') else 'Deccan')
    if h(r'harappa'): return 'Harappan',get('mature Harappan',g,'north')
    if h(r'ochre|ocp|ochrous'): return 'OCP',get('ochre-coloured pottery',g,'north')
    if h(r'copper hoard'): return 'copper hoards',get('copper hoards',g,'north' if g in('uttarakhand','rajasthan') else 'east')
    if h(r'late jorwe'): return 'late Jorwe',TAB['late Jorwe','Deccan']
    if h(r'early jorwe'): return 'early Jorwe',TAB['early Jorwe','Deccan']
    if h(r'jorwe|nevasa'): return 'Jorwe',TAB['Jorwe (phase not stated)','Deccan']
    if h(r'savalda'): return 'Savalda',TAB['Savalda','Deccan']
    if h(r'daimabad|buff and cream'): return 'Daimabad',TAB['Daimabad (buff and cream ware)','Deccan']
    if h(r'kayatha'): return 'Kayatha',TAB['Kayatha','central']
    if h(r'\bahar\b|\bahar-|banas\b') or (h('white[- ]painted black') and g in('rajasthan','central','gujarat')): # AUDIT: 'ahar' matched Maharathi; white-painted ware of Bihar isn't Ahar
        return 'Ahar-Banas',TAB['Ahar phase in Malwa (Kayatha II)','central'] if g=='central' else TAB['Ahar-Banas (phase not stated)','west (Rajasthan)']
    if h(r'malwa|navdatoli'): return 'Malwa',get('Malwa',g,'central')
    if h(r'ganeshwar|jodhpura'): return 'Ganeshwar',TAB['Ganeshwar-Jodhpura','west (Rajasthan)']
    if h(r'pre[- ]?n\.?b|pre[- ]northern|before n\.?b|pre[- ]maury|narhan'): return ('iron age before NBPW',pre()) if iron or h('iron|maury') else chal() if not h('pre-maury') else ('iron age before NBPW',pre())
    if h(r'chutu|satavah|kushan|kshatrap|gupta') and not h(r'sunga|maury|nbp|b\.?c|early satavah') and not (h('satavah') and (x.get('from_bce') or 0)>=100): return 'later than 1 BCE',None
    if h(r'n\.?\s?b\.?\s?p|northern black'): 
        if h(r'late|later|sunga') and not h(r'early and late|painted grey|pgw|late fine grey'): 
            q=('northern black polished ware late',N[g]); return ('late NBPW',TAB[q]) if q in TAB else nbp()
        if h(r'early') and not h(r'early and late|early historic'): 
            q=('northern black polished ware early',N[g]); return ('early NBPW',TAB[q]) if q in TAB else nbp()
        return nbp()
    if h(r'maury|sunga|early histor|satavah|punch|stupa'): return 'early historical',eh()
    if h(r'painted grey|\bpgw|p\.g\.w'): return 'PGW',get('painted grey ware with iron' if iron and g=='north' else 'painted grey ware (iron not stated)',g,'west (Rajasthan)') if g!='rajasthan' else TAB['painted grey ware','west (Rajasthan)']
    if h(r'megalith|stone[- ]circle|cist|cairn|menhir') and not h(r'huts|houses'): return 'megalithic',get('megaliths / cist burials','uttarakhand') if g=='uttarakhand' else get('megaliths',{'bengal':'jharkhand','odisha':'jharkhand','assam':'jharkhand','middle':'vindhya','north':'vindhya','rajasthan':'vindhya'}.get(g,g),'Deccan (Vidarbha)')
    if h(r'neolith') and not h('chalcolith'): return 'Neolithic',get('Neolithic, cord-impressed (default)' if g=='middle' else 'Neolithic',{'north':'kashmir','uttarakhand':'kashmir'}.get(g,g),'east (Bengal)')
    if h(r'chalcolith') and h(r'iron age'): return 'iron age before NBPW',pre() # AUDIT: overlap of the two
    if h(r'chalcolith|nagda'): return ('iron age before NBPW',pre()) if iron else chal()
    if h(r'early iron|iron age|with iron|iron introduced') or (iron and h('black')): return 'iron age before NBPW',pre()
    if 'P4' in P: return nbp()
    if 'P2' in P: return 'PGW',get('painted grey ware (iron not stated)','north') if g!='rajasthan' else TAB['painted grey ware','west (Rajasthan)']
    if 'P5' in P: return 'late Harappan?',(2500,1400,'C')
    if 'P1' in P: return 'OCP',get('ochre-coloured pottery','north')
    if 'P7' in P: return chal()
    if 'P3' in P: return ('iron age before NBPW',pre()) if iron else plain()
    return 'not dated',None
T=dict(T1=(2500,2000),T2=(2000,1600),T3=(1600,1200),T4=(1200,800),T5=(800,400),T6=(400,1))
def cal(b): return min(CAL,key=lambda c:abs(int(c['quoted_bc'])-b))
if __name__=='__main__':
    c=collections.Counter(); chk=[]
    for x in r:
        g=region(x['lat'],x['lon']); x['region']=g
        if g is None: x['named'],x['range']='no place',None; continue
        n,q=rule(x,g); loose=('not dated','black-and-red ware, not placed','plain black-and-red ware','late Harappan?')
        if n in loose and re.search('[a-z]{5}',x['phase'].lower()): # AUDIT: the phase column often holds the name
            n2,q2=rule(dict(x,present=[],doubtful=[]),g,x['phase'])
            if n2 not in loose and q2: n,q=n2,q2
        a,b=x.get('from_bce'),x.get('to_bce'); brw=bool(re.search('black',x['label'].lower()))
        if x.get('date_basis')!='radiocarbon' and (a or b) and (n in loose or (n=='iron age before NBPW' and (brw or re.match(r'\s*period',x['label'].lower())))): # AUDIT: pottery alone placed it, but the report gives dates
            a2=a if a is not None else b+300; b2=b if b is not None else max(a-300,-50)
            if n in loose or min(a2,q[0])<=max(b2,q[1]): n,q='dates as the report states',(a2,b2,'C')
        x['named'],x['range'],x['grade']=n,q and q[:2],q and q[2]; c[n]+=1
        x['survey']=int(bool(re.search(r'surface|explor|site list|ancient site|ware site|culture site|radiocarbon list|c14',x['label'].lower()+' '+(x['note'] or '').lower())) or not x.get('seen'))
        if x.get('date_basis')=='radiocarbon' and x['from_bce'] and x['from_bce']>0 and q: k=cal(x['from_bce']); chk.append((x['site'],g,n,q[:2],x['from_bce'],x['to_bce'],int(k['cal95_from_bce']),int(k['cal95_to_bce'])))
        x['T']=[] if not q else [t for t,(a,b) in T.items() if (min(a,q[0])-max(b,q[1]))>=.5*(a-b) or b<=(q[0]+q[1])/2<a]
    print(c.most_common()); ok=[z for z in chk if z[6]>=z[3][1] and z[7]<=z[3][0]]; print('radiocarbon agrees for',len(ok),'of',len(chk)); [print('  ',z) for z in chk if z not in ok]
    print('surveys and lists',sum(x.get('survey',0) for x in r),'grades',collections.Counter(x.get('grade') for x in r if not x.get('survey'))); json.dump(r,open('data/archaeology/dated.json','w'))
    L=collections.Counter(x['label'][:60] for x in r if x['named']=='not dated'); print(len(L),list(L)[:40])
