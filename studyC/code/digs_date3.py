"""Version 3 of digs_date.py. Order: (1) the phase's name, then its pottery, give a range from the one date table; (2) the report's own dates for that phase replace it. Written rules for (2):
 a. both ends printed: use them. One end printed: take both ends from another season of the site, else the other end from the table, else 300 years. A range over 800 years only trims the table's range;
 b. not used: laboratory dates (uncalibrated; they built the table), and dates before the iron age in the volumes 1953-57, which come from the chronology in use before India's first radiocarbon dates (1958-59) and were given to whole cultures; and dates in GENERAL.
No phase may fill more than MAXP periods: if the text gives no tighter range, it is dropped. Plain black-and-red ware and 'Harappan-like' pottery get no wide fallback."""
import json,re,csv,collections,math; MAXP=2
r=json.load(open('data/archaeology/v3/merged.json')); D=list(csv.DictReader(open('data/archaeology/phase_dates.csv'))); CAL=list(csv.DictReader(open('data/archaeology/calibrate.csv')))
TAB={(x['phase'],x['region']):(int(x['from_bce']),int(x['to_bce']),x['grade']) for x in D}
def region(a,o):
    if a is None: return None
    if a>32.3 and o<78.5: return 'kashmir'
    if a>29.2 and 78.3<o<81 and not(a<29.75 and o<78.9): return 'uttarakhand' # Bijnor and Moradabad are plains
    if a>30.4 and 77.9<o<81: return 'uttarakhand'
    if 20.3<a<22.3 and o<73.6: return 'gujarat' # AUDIT: Surat and Broach are in Gujarat, not the Deccan
    if a<22.3 and 72.7<o<81 and not(a>21.4 and o<77.3) or a<21.7 and 73.6<=o<74.8: return 'deccan' # Tapi valley
    if o<72.2 or (a<24.6 and o<73.6): return 'gujarat'
    if o<76.3 and a>24.3 and a<28.5 and not(a<24.6 and o>75) or (o<74.6 and 24.3<a<30.2) and not(a<24.6 and o>75): return 'rajasthan'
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
        if g=='central': return 'Chalcolithic',(1750,1200,'C') # unnamed: from the start of the Malwa row to the start of the iron row; Kayatha and Ahar phases are named when found
        if g=='deccan': return 'Chalcolithic',(1700,900,'C')
        if g=='gujarat': return 'Chalcolithic',(2500,1300,'C')
        if g=='rajasthan': return 'Ahar-Banas',get('Ahar-Banas (phase not stated)',g)
        if g in('north','uttarakhand','kashmir'): return 'Chalcolithic',(1900,950,'C')
        return 'Chalcolithic',get('Chalcolithic' if g!='bengal' and g!='assam' else 'Chalcolithic black-and-red ware',g,'east (Bengal)')
    def plain(): # AUDIT: the date table has a row for plain black-and-red ware of the Doab that was never used
        if g in('north',): return 'plain black-and-red ware',TAB['black-and-red ware, plain (Doab, between OCP and PGW)','north']
        if g in('middle','vindhya'): return 'plain black-and-red ware',TAB['Chalcolithic',N[g]]
        if g=='bengal': return 'plain black-and-red ware',TAB['Chalcolithic black-and-red ware',N[g]]
        return 'black-and-red ware, not placed',None
    if h(r'aceramic|mesolith|microlith') and not P: return 'older than pottery',None
    if h(r'pre[- ]?prabhas'): return 'pre-Prabhas',None # matched 'prabhas'
    if h(r'pre-?\)?[- ]?harappa|early harappa|proto[- ]?harappa|sothi|kalibangan i\b|hakra'): return 'early Harappan',(3200,2600,'C')
    if h(r'lustrous|rangpur|prabhas'): return 'lustrous red / Rangpur',get('lustrous red ware / Rangpur III / Prabhas','gujarat') if h('lustrous|prabhas|iii') else get('Rangpur IIB-IIC / Rojdi C','gujarat')
    if h(r'painted grey|\bpgw') and h(r'late harappa'): return 'late Harappan with PGW',get('painted grey ware without iron / overlap with late Harappan','north')
    if h(r'late[- ](mature )?harappa|post[- ]harappa|cemetery h|\bbara\b|late siswal|degenerate|late phase of harapp') : return 'late Harappan',get('late Harappan (general)',g,'north' if g in('rajasthan','middle','uttarakhand','kashmir','central') else 'Deccan')
    if h(r'harappa|(?<!pre-)(?<!pre )indus (cult|civ)|urban phase'): return 'Harappan',get('mature Harappan',g,'north')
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
    if g=='kashmir' and h(r'pre[- ]?n\.?b'): return 'iron age before NBPW',TAB['pre-NBPW iron age / Semthan I',N[g]]
    if h(r'pre[- ]?n\.?b|pre[- ]northern|before n\.?b|pre[- ]maury|narhan'): return ('iron age before NBPW',pre()) if (iron or h('iron|maury')) and not h('without iron') else chal() if not h('pre-maury') else ('iron age before NBPW',pre())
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
    if h(r'early iron|iron age|with iron|iron (introduced|appears)') or (iron and h('black')): return 'iron age before NBPW',pre()
    if 'P4' in P: return nbp()
    if 'P2' in P: return 'PGW',get('painted grey ware (iron not stated)','north') if g!='rajasthan' else TAB['painted grey ware','west (Rajasthan)']
    if 'P5' in P: return 'late Harappan?',None
    if 'P1' in P: return 'OCP',get('ochre-coloured pottery','north')
    if 'P7' in P: return chal()
    if 'P3' in P: return ('iron age before NBPW',pre()) if iron else plain()
    return 'not dated',None
T=dict(T1=(2500,2000),T2=(2000,1600),T3=(1600,1200),T4=(1200,800),T5=(800,400),T6=(400,0))
DOAB='black-and-red ware, plain (Doab, between OCP and PGW)'
# phases whose name says nothing, placed by what the report says lies above and below them or what it compares them with
TEXT={('1983-42-59','IA'):DOAB,('1983-42-59','IB'):DOAB,('1981-34-41','I A'):DOAB,('1981-34-41','I B'):DOAB,('1972-50-37','II'):DOAB, # grey and black-and-red ware under painted grey ware
 ('1992-46-63','I'):'chalcolithic',('1966-37-39','I'):'chalcolithic',('1961-46-37','II'):'iron age',('1999-42-107','I'):'mauryan', # iron-free painted ware under iron; under NBPW, over megalithic beads; Mauryan bricks
 ('1955-Lakhabaval','II'):'kushan',('1955-Amra','II'):'kushan',('1989-17-23','post-urban 1'):'late harappan', # with Red Polished Ware; post-urban Indus
 ('1977-22-28','Chalcolithic'):'rangpur iib',('1986-31-39','Harappan'):'harappan',('1981-38-44','IA-II'):'kushan'} # the last lumps three periods, 700 BCE to 200 CE
# 'general' dates: the same pair printed for the same culture at two sites by the same plant laboratory; one luminescence date with an error of 280 years
GENERAL={'1996-1-206','1989-1-139','1982-92-110'}
SONPUR={'1956-Sonepur','1959-6-22','1960-7-12','1961-10-12','1970-9-13'} # the 1960-61 report puts the start of the site in the first quarter of the first millennium; Period II follows c. 600
def order(x): # Period number, for the rule that a phase can't start before the printed end of the one below it, nor end after the printed start of the one above
    m=re.match(r'(?:period |phase )?([ivx]+|\d)\b ?-?([a-d]?)\b|(?:period |phase )?([ivx]+)([a-d])\b',x['phase'].lower().strip())
    if not m: return None
    n=m[1] or m[3]; R='i ii iii iv v vi vii viii ix x'.split(); return (int(n) if n.isdigit() else R.index(n)+1 if n in R else 0,(m[2] or m[4] or ''))
def cal(b): return min(CAL,key=lambda c:abs(int(c['quoted_bc'])-b))
if __name__=='__main__':
    c=collections.Counter(); chk=[]; wide=[]
    for x in r:
        g=region(x['lat'],x['lon']); x['region']=g
        if g is None: x['named'],x['range']='no place',None; continue
        n,q=rule(x,g); loose=('not dated','black-and-red ware, not placed','plain black-and-red ware','late Harappan?')
        PRE=('Harappan','late Harappan','lustrous red / Rangpur','OCP','Chalcolithic','Ahar-Banas','Malwa','Jorwe','early Jorwe','late Jorwe','Kayatha','Savalda','Daimabad','Neolithic','copper hoards')
        if n in loose and re.search('[a-z]{5}',x['phase'].lower()): # AUDIT: the phase column often holds the name
            n2,q2=rule(dict(x,present=[],doubtful=[]),g,x['phase'])
            if n2 not in loose and q2: n,q=n2,q2
        t=TEXT.get((x['entry'],x['phase']))
        if x['entry'] in SONPUR and re.match(r'I ?[AB]?$',x['phase']): n,q,x['from_bce'],x['to_bce']=n,(1000,600,'B'),None,None
        if t: n,q=('plain black-and-red ware',TAB[DOAB,'north']) if t==DOAB else rule(x,g,t)
        a,b=x.get('from_bce'),x.get('to_bce'); old=x['entry'][:4]<'1958' and n in PRE; x['dated_by']='table'
        if x.get('date_basis')!='radiocarbon' and (a is not None or b is not None) and not old and x['entry'] not in GENERAL and n not in('older than pottery','later than 1 BCE'):
            if a is None or b is None: a,b=next(((y['from_bce'],y['to_bce']) for y in r if y['site'][:7]==x['site'][:7] and y['label'].lower()[:9]==x['label'].lower()[:9] and y['from_bce'] is not None and y['to_bce'] is not None and y.get('date_basis')!='radiocarbon'),(a,b)) # another season prints both ends
            a2=a if a is not None else q[0] if q and b<q[0]<=b+800 else b+300; b2=b if b is not None else q[1] if q and q[1]<a else max(a-300,-50)
            if a2-b2>800 and q and min(a2,q[0])>max(b2,q[1]): a2,b2=min(a2,q[0]),max(b2,q[1])
            over=q and min(a2,q[0])-max(b2,q[1])>=.5*(a2-b2); q=(a2,b2,q[2] if over else 'C'); x['dated_by']='report'
            if n in loose: n='dates as the report states'
        if q and x['dated_by']=='table' and order(x):
            a,b=q[:2]
            for y in r:
                if y['entry']==x['entry'] and y['site']==x['site'] and y is not x and order(y) and y.get('date_basis')!='radiocarbon' and y['entry'] not in GENERAL and y['entry'][:4]>='1958':
                    if order(y)[0]<order(x)[0] and y['to_bce'] is not None: a=min(a,y['to_bce'])
                    if order(y)[0]>order(x)[0] and y['from_bce'] is not None: b=max(b,y['from_bce'])
            if (a,b)!=q[:2] and a-b>=100: print('  cut by its neighbours',x['entry'],x['site'],x['phase'],q[:2],'->',(a,b)); q=(a,b,q[2])
        x['named'],x['range'],x['grade']=n,q and q[:2],q and q[2]; c[n]+=1
        x['survey']=int(bool(re.search(r'surface|explor|site list|ancient site|ware site|culture site|radiocarbon list|c14',x['label'].lower()+' '+(x['note'] or '').lower())) or not x.get('seen'))
        if x.get('date_basis')=='radiocarbon' and x['from_bce'] and x['from_bce']>0 and q: k=cal(x['from_bce']); chk.append((x['site'],g,n,q[:2],x['from_bce'],x['to_bce'],int(k['cal95_from_bce']),int(k['cal95_to_bce'])))
        x['T']=[] if not q else [t for t,(a,b) in T.items() if (min(a,q[0])-max(b,q[1]))>=.5*(a-b) or b<=(q[0]+q[1])/2<a]
        if len(x['T'])>MAXP: wide.append((x['entry'],x['site'],x['phase'],n,x['range'])); x['T']=[]
    print(c.most_common()); ok=[z for z in chk if z[6]>=z[3][1] and z[7]<=z[3][0]]; print('radiocarbon agrees for',len(ok),'of',len(chk)); [print('  ',z) for z in chk if z not in ok]
    print('surveys and lists',sum(x.get('survey',0) for x in r),'grades',collections.Counter(x.get('grade') for x in r if not x.get('survey'))); json.dump(r,open('data/archaeology/v3/dated.json','w'))
    print('too wide, dropped',len(wide),*wide,sep='\n  '); print('dated by',collections.Counter(x.get('dated_by') for x in r if x.get('T') and not x['survey']))
    L=collections.Counter(x['label'][:60] for x in r if x['named']=='not dated'); print(len(L),list(L)[:40])
