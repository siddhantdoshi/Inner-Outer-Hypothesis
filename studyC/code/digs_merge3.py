"""Version 3 of digs_merge.py: same job, with the faults of the second audit corrected. Writes data/archaeology/v3/ only. Run from studyC/.
Rules added: (a) evidence counts only from digs: entries headed EXPLORATION, museum lists and chance finds go, unless the text reports a trench at that site; (b) laboratory lists (dates, seeds, wood) can show a trait present, never absent;
(c) bones, P7 and P5 need their words in the text, 1953-57 included; (d) 'pottery' counts as seen only where a ware is described; (e) a phase coded by two readers of one entry is one phase; (f) places: printed point, else a known place, else the district town if that can't be more than about 50 km off, else dropped."""
import json,re,glob,collections,csv,math,unicodedata
DIR='data/archaeology/'
T={e:(f'part{a:02d}',f'part{b:02d}') for e,a,b in json.load(open(DIR+'twice.json'))}; T.update({e:(f'more{a}',f'more{b}') for e,a,b in json.load(open(DIR+'twice_more.json'))}); KIND=json.load(open(DIR+'more_kind.json')); hb=json.load(open(DIR+'horse_bones.json')); B={tuple(x) for x in hb['bones']}; Q={tuple(x) for x in hb['doubtful']}
rows=[]; second=collections.defaultdict(set)
for f in sorted(glob.glob(DIR+'coded/*.jsonl')):
    p=f.split('/')[-1][:-6]
    for l in open(f):
        x=json.loads(l); x['part']=p
        if x['entry'] in T and T[x['entry']][1]==p: second[x['entry']]|=set(x.get('present') or []); continue
        rows.append(x)
for x in rows:
    P,DD=set(x.get('present') or []),set(x.get('doubtful') or [])
    if x['entry'] in T: u={c for c in P if c not in second[x['entry']]}; DD|=u; P-=u
    P.discard('A1') if not x['part'].startswith('more') else 0; DD.discard('A1') if not x['part'].startswith('more') else 0; k=(x['entry'],x['phase'])
    if k in B: P.add('A1')
    if k in Q: DD.add('A1')
    x['present'],x['doubtful']=sorted(P),sorted(DD-P)
rows=[x for x in rows if x['phase'] is not None]
DUG={('1997-47-153','balathal'),('1961-26-22','warthan'),('1992-79-106','dhuliapur'),('1996-52-134','pipari'),('1984-73-68','deoposh')} # headed EXPLORATION, but the text reports trenches at these sites
NOTDUG={'1974-15-87','1960-41-68','1961-51-109'} # museum gifts, a building-site dump, surface megaliths
# AUDIT 1: the start of four early volumes was read twice, by 'old' and by a second reader, and counted as two seasons
import difflib; z=lambda s:re.sub(r'[^a-z]','',(s or '').lower().split('(')[0]); OLD=collections.defaultdict(set)
for x in rows:
    if x['part']=='old': OLD[x['entry'][:4]].add(z(x['site']))
n0=len(rows); rows=[x for x in rows if not(x['entry'] in('1953-2-16','1954-2-13','1955-2-12','1956-2-9') and any(difflib.SequenceMatcher(None,z(x['site']),o).ratio()>.85 for o in OLD[x['entry'][:4]]))]; print('double readings removed',n0-len(rows))
# AUDIT 2b: the same entry and phase coded by two readers outside the twice-read list is one phase: first reader's name and dates, finds of both
zz=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'(?i)^(phase|period|stage) ','',(s or '').strip()).lower())[:13]; U={}; out=[]; nd=0
for x in sorted(rows,key=lambda x:(x['part'].startswith('more'),x['part'])):
    k=(x['entry'],z(x['site'])[:9],zz(x['phase']))
    if k in U and U[k]['part']!=x['part']:
        y=U[k]; nd+=1
        for f in('present','doubtful','seen'): y[f]=sorted(set(y.get(f) or [])|set(x.get(f) or []))
        y['doubtful']=[c for c in y['doubtful'] if c not in y['present']]; y['from_bce'],y['to_bce'],y['date_basis']=(y['from_bce'],y['to_bce'],y['date_basis']) if (y['from_bce'] is not None or y['to_bce'] is not None) else (x['from_bce'],x['to_bce'],x['date_basis']); continue
    U.setdefault(k,x); out.append(x)
rows=out; print('phases coded twice in one entry, joined',nd)
# AUDIT 2: cattle known only from figurines or painted pots, and 'bones seen' where the entry names no animal
TX={}; WS=lambda s:re.sub(r'\s+',' ',s)
for f in glob.glob(DIR+'parts/[pm]*.txt'):
    for e in open(f).read().split('##### ')[1:]: k=e.split()[0]; TX[k]=TX.get(k,'')+e
V={v[:4]:WS(v) for v in re.split(r'#{8} VOLUME ',open(DIR+'parts/old.txt').read())[1:]} # 1953-57 are whole volumes: take what follows each naming of the site
for x in rows:
    if x['entry'] not in TX or x['part']=='old' or x['entry'] in('1953-2-16','1954-2-13','1955-2-12','1956-2-9'):
        v=V.get(x['entry'][:4]); w=(x['site'] or '').split('(')[0].strip()[:8]
        if v and len(w)>3: x['text']=' '.join(v[m.start():m.start()+3500] for m in re.finditer(re.escape(w),v,re.I))
HEAD={k:re.split(r'[—–]|\.\s*-|\.—',WS(t.split('\n',1)[1]).strip(),maxsplit=1)[0][:160] for k,t in TX.items()}
LAB={k for k,t in TX.items() if not re.search(r'(?i)exc|explor',HEAD[k]) and re.search(r'\b(TF|PRL|BS)-? ?\d|(?i:charcoal|wood remains|grains|seeds|plant|pollen|skelet)',t) and k not in('1989-14-19','1997-1-173','1972-6-76x')}
ne=len(rows); rows=[x for x in rows if x['entry'] not in NOTDUG and x['site'] and not re.match(r'(?i)unnamed|not named|site \d',x['site']) and not(x['site'].startswith('Kiratapur')) and not(re.search(r'(?i)explor',HEAD.get(x['entry'],'')) and not re.search(r'(?i)excavat',HEAD.get(x['entry'],'')) and not any(x['entry']==e and z(x['site']).startswith(q) for e,q in DUG))]; print('phases from surveys, museum lists and unnamed sites dropped',ne-len(rows)); print('laboratory lists',sorted(LAB))
SP=r'(?i)\b(cattle|sheep|goats?|buffalo|deer|pigs?|horses?|dogs?|bos|ovis|capra|sus|antelope|fish(?!-? ?hook)|nilgai|sambh?ar|chital|boar|oxen|ox|cows?|elephant|camel|equus|bovine|bovid)\b'; BO=r'(?i)\b(bones|skelet\w*|faun\w+|animal remains|osteolog\w*|jaws?|teeth|species|domesticated)\b'; nf=nb=0
text=lambda x:x.get('text') or WS(TX.get(x['entry'],''))
named=lambda t:any(re.search(SP,t[max(0,m.start()-250):m.end()+250]) for m in re.finditer(BO,t)) # an animal named near a mention of bones, so that painted deer don't count
for x in rows:
    P,D=set(x['present']),set(x['doubtful'])
    if 'A3' in P and ('bones' not in (x.get('seen') or []) or re.search(r'(?i)(A3|bulls?)[^;]*(figur|terracotta|painted|toy)|(figur|terracotta|painted)[^;]*bull',x.get('note') or '')): P.discard('A3'); D.add('A3'); nf+=1
    if 'bones' in (x.get('seen') or []) and text(x) and not named(text(x)): x['seen']=[s for s in x['seen'] if s!='bones']; nb+=1
    x['present'],x['doubtful']=sorted(P),sorted(D-P)
# one rule for P7: present only if the entry names one of the cultures; finds of a whole site, copied under each phase, are doubtful
CU=r'(?i)kayatha|\bjorwe|\bahar\b|\bbanas\b|banasian|sa[vw]alda|navda ?toli|malwa[\'\u2019]?[- ](ware|cultur|fabric|pott|type|paint|phase|period|like|jorwe|settle|chalc|people|level|house|occup)|(ware|cultur|fabric|pottery|type|phase)s? of malwa|(at|from|of) prakash\b|prakash, district|ahar,'; np=nr=0
COPIED={('1957','ujjain'):'M2',('2000','dadupur'):'M2',('1965','sugh'):'M2',('1986','khokhra'):'M2 A2',('1992','pachkheri'):'M2',('1968','inamgaon'):'C2 C3'}
HAND5={('1957','motidharai','I'):('present','P8',1),('1978','hulaskhera','II'):('present','M9',0),('1997','amilkoni','NBPW'):('seen','graves',0),('1971','theur',None):('seen','*',0),('1995','damderkhera',None):('seen','*',0),
 ('1975-66-52','koldihawa','neolithic'):('present','C1',1),('1995-15-24','bagasra','1'):('present','P6',1),('1996-41-91','brass','Sunga-Kushan'):('present','P6',1),('1989-71-87','manamunda',None):('doubtful','P4',1),('1991-56-94','manamunda',None):('doubtful','P4',1)} # five corrections from the audit; then five from searching every report for crops, cord marks, hoards and named wares that no phase carried
for x in rows:
    for (y,s,ph),(f,c,add) in HAND5.items():
        if x['entry'].startswith(y) and z(x['site']).startswith(s) and ph in(None,x['phase']):
            x[f]=sorted(set(x[f])|{c}) if add else [] if c=='*' else [q for q in x[f] if q!=c]; print('hand correction',x['entry'],x['site'],x['phase'])
for x in rows:
    P,X=set(x['present']),set(x['doubtful'])
    if 'P7' in P and text(x) and not re.search(CU,text(x)): P.discard('P7'); X.add('P7'); np+=1
    for (y,s),cs in COPIED.items():
        if x['entry'].startswith(y) and z(x['site']).startswith(s):
            for q in cs.split():
                if q in P: P.discard(q); X.add(q); nr+=1
    if z(x['site']).startswith('gufkral') and 'C2' in P: P.discard('C2'); X.add('C2'); nr+=1
    x['present'],x['doubtful']=sorted(P),sorted(X-P); x['chosen']='later' if KIND.get(x['entry'])=='later' else 'early'
WARE=r'(?i)\bwares?\b|fabric|slipped|burnish|\bpainted|cord-|hand-?made|wheel-? ?(made|turned)|gritty'; nw=n5=0
for x in rows:
    P,X,S=set(x['present']),set(x['doubtful']),set(x.get('seen') or []); t=text(x)
    if 'P5' in P and t and not re.search(r'(?i)harapp|indus (cult|civ|val)|\bbara\b|siswal|jhukar|cemetery.h|rangpur|prabhas',t): P.discard('P5'); X.add('P5'); n5+=1
    if 'pottery' in S and not any(c[0]=='P' for c in P|X):
        m=re.match(r'(?i)(?:period |phase )?([ivx]+)\b',x['phase'] or ''); seg=re.split(r'(?i)\b(?:sub-)?(?:period|phase|stage)s? ?(?=[ivx]+\b)',t); seg=[q for q in seg if m and re.match(r'(?i)'+m[1]+r'\b',q)]; q=' '.join(seg) if seg else t
        if (q and not re.search(WARE,q)) or re.search(r'(?i)(pottery|wares?)[^;]{0,25}not (described|named|assigned|typed|classified|affil)|ware types not named|wares not named|not described separately',x.get('note') or ''): S.discard('pottery'); nw+=1
    x['present'],x['doubtful'],x['seen'],x['lab']=sorted(P),sorted(X-P),sorted(S),int(x['entry'] in LAB); x.pop('text',None)
print('P5 with no Harappan word made doubtful',n5,'; pottery seen but no ware described',nw)
print('P7 without a named culture made doubtful',np,'; copied finds made doubtful',nr)
print('cattle from figurines made doubtful',nf,'; bones without any animal named',nb)
norm=lambda s:re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower())
G={}
for l in open(DIR+'sa.txt'):
    c=l.rstrip('\n').split('\t')
    for n in {c[1],c[2],*c[3].split(',')}:
        k=norm(n)
        if len(k)>2 and (k not in G or int(c[14] or 0)>G[k][2]): G[k]=(float(c[4]),float(c[5]),int(c[14] or 0),c[2])
ALIAS=dict(burdwan='bardhaman',ahmadabad='ahmedabad',poona='pune',kutch='bhuj',kachchh='bhuj',banaskantha='palanpur',sabarkantha='himatnagar',kaira='kheda',broach='bharuch',hissar='hisar',gurgaon='gurugram',saran='chapra',santalparganas='dumka',westnimar='khargone',eastnimar='khandwa',nimar='khargone',westkhandesh='dhule',eastkhandesh='jalgaon',jullundur='jalandhar',puri='puri',kalahandi='bhawanipatna',phulbani='phulbani',midnapore='medinipur',sonbhadra='robertsganj',kanpurdehat='akbarpur',vidisha='vidisha',bhir='bid',osmanabad='osmanabad',singhbhum='chaibasa',mayurbhanj='baripada',garohills='tura',jaintiahills='jowai',kamrup='guwahati',karbianglong='diphu',northcacharhills='haflong',ropar='rupnagar',rupar='rupnagar',madhyasaurashtra='rajkot',centraldelhi='delhi',southnewdelhi='delhi',newdelhi='delhi',northkanara='karwar',uttarakannada='karwar',dharwar='dharwad',anantnag='anantnag',pulwama='pulwama',garhwal='pauri',paurigarhwal='pauri',tehrigarhwal='newtehri',palamau='daltonganj',monghyr='munger',sahebganj='sahibganj',vaishali='hajipur',rohtas='sasaram',bhojpur='ara',shahabad='ara',ballia='ballia',maharajganj='maharajganj',siddharthnagar='naugarh',mirzapur='mirzapur',gopalganj='gopalganj',champaran='motihari',nadia='krishnanagar',malda='ingrazbazar',birbhum='suri',murshidabad='baharampur',kathua='kathua',surguja='ambikapur',mahasamund='mahasamund',bastar='jagdalpur',panchmahals='godhra',kheri='lakhimpur',kushinagar='padrauna',ganganagar='sriganganagar',ambedkarnagar='akbarpur',santkabirnagar='khalilabad',bhabua='bhabua',kaimur='bhabua',malkangiri='malkangiri',ganjam='chhatrapur',bargarh='bargarh',thane='thane',kolaba='alibag',raigad='alibag')
HAND=dict(zip('fatehgarhsahib kurukshetra sorath halar gohilwad nimad amraoti baramulla mikirandnorthcacharhills mikir kashmirsouth roopnagar nawadah dharwar parganas nalgondax'.split(),[(30.65,76.39),(29.97,76.85),(20.9,70.4),(22.47,70.06),(21.76,72.15),(21.82,75.61),(20.93,77.75),(34.2,74.35),(25.2,93.0),(25.8,93.4),(33.8,75.0),(30.97,76.53),(24.88,85.53),(15.46,75.01),(22.7,88.6),(17,79)]))
HAND.update(ahmadnagar=(19.09,74.74),ballia=(25.76,84.15),bharatpur=(27.22,77.49),kanpurdehat=(26.45,79.85),sravasti=(27.52,82.05),taulihawanepal=(27.57,83.05),taulihawa=(27.57,83.05),nalanda=(25.14,85.44),yamunanagar=(30.13,77.28),uttarkashi=(30.73,78.44),tehri=(30.38,78.48),dehradun=(30.32,78.03),lowersubansiri=(27.55,93.8),uppersubansiri=(28.0,94.0),tuensang=(26.27,94.82),madhubani=(26.35,86.07),rajgarh=(24.0,76.72),gadhchiroli=(20.18,80.0),baramula=(34.2,74.35),bulandshahar=(28.4,77.85),sundargarh=(22.12,84.03))
bad=collections.Counter()
for x in rows:
    x['site']=x.get('site') or 'not named'; num=lambda v:float(v) if isinstance(v,(int,float)) else None; la,lo=num(x.get('lat')),num(x.get('lon')); x['place_from']=None
    if la and lo and 15<la<36 and 67<lo<97: x['place_from']='report'
    d=norm(re.split(r'[,/&(]| and ',x.get('district') or '')[0]); g=HAND.get(d) or G.get(ALIAS.get(d,d)); s=G.get(norm(x['site'].split('(')[0]))
    if g and x['place_from'] and math.hypot(g[0]-la,(g[1]-lo)*.9)>2: x['place_from']=None; bad['printed point far from district']+=1
    if not x['place_from']:
        if g: x['lat'],x['lon'],x['place_from']=g[0],g[1],'district town'
        elif s and s[2]>20000: x['lat'],x['lon'],x['place_from']=s[0],s[1],'site town'
        else: x['lat']=x['lon']=None; bad[(x.get('district') or '?')+' / '+x['site'][:20]]+=1
rows=[x for x in rows if norm(x.get('district') or '') not in ('mysore','medak','periyar','pondicherry','kannur','raichur','dharmapuri','dharampuri','dakshinakannada','tiruvallur')]
# Places. Where the report prints no point, a known place (from memory and from directions in the reports, good to about 10-20 km), else the district town
KN='''adkot 22.01 71.1;amra 22.28 69.95;bagasra 23.05 70.62;bhagatrav 21.48 72.73;broach 21.71 72.99;datrana 23.77 71.12;desalpur 23.62 69.13;dhatva 21.27 72.97;dholavira 23.89 70.21;dwarka 22.24 68.97;jokha 21.29 73.0;kanewal 22.46 72.5;kuntasi 22.89 70.54;lakhabaval 22.4 70.0;lothal 22.52 72.25;malvan 21.1 72.7;mehgam 21.67 72.75;motidharai 21.9 71.9;nagal 21.63 72.93;nagara 22.35 72.63;nageshwar 22.33 69.09;nagwada 23.33 71.68;pabumath 23.62 70.52;padri 21.37 72.09;pithadia 21.73 70.7;prabhaspatan 20.9 70.4;somnath 20.9 70.4;rangpur 22.43 71.92;rapar 23.57 70.64;rojdi 21.86 70.92;shikarpur 23.24 70.68;surkotada 23.62 70.84;taraghda 21.9 70.45;valabhi 21.88 71.88;zekhada 23.85 71.47;warthan 21.33 72.85;
bharatpur/burdwan 23.4 87.45;chandraketugarh 22.69 88.69;dihar 23.12 87.35;jhimjhimia 25.05 87.83;kotasur 23.97 87.77;mahisdal 23.72 87.7;mangalkot 23.54 87.9;nanur 23.7 87.85;pakhanna 23.42 87.42;pandurajar 23.58 87.65;tamluk 22.3 87.92;
awra 24.22 75.4;manoti 24.35 75.45;besnagar 23.53 77.8;bhimbetka 22.94 77.61;dangwada 23.1 75.5;dhanora 20.8 81.3;ekalbara 22.24 75.08;eran 24.09 78.17;gilaulikhera 26.62 78.08;jaderua 26.25 78.2;kalyanpura 22.2 75.2;kayatha 23.23 76.02;kotra 23.1 76.35;kutwar 26.42 78.17;maheswar 22.18 75.58;maheshwar 22.18 75.58;navdatoli 22.17 75.58;malhar/bilaspur 21.9 82.28;nadner 22.78 77.75;nagda 23.45 75.41;nandur 23.0 77.45;pipilya 23.17 77.73;runija 23.17 75.22;sanchi 23.48 77.74;satdhara 23.48 77.65;sarangpur 23.57 76.47;sodanga 23.28 75.67;tripuri 23.13 79.85;tumain 24.5 77.7;utawad 22.07 75.0;
adam 21.0 79.45;apegaon 19.43 75.45;arni 20.1 77.93;bahal 20.6 75.1;tekwada 20.6 75.1;bahurupa 21.5 74.33;sawalda 21.5 74.37;prakash 21.51 74.34;chandoli 19.0 73.97;daimabad 19.52 74.7;nevasa 19.55 74.93;hallur 14.35 75.62;tadakanahalli 14.45 75.4;hunur 16.15 74.65;vadagaon 15.83 74.51;kaundan 20.93 78.13;inamgaon 18.58 74.53;junapani 21.18 79.0;kausan 19.48 75.38;khairwada 20.95 78.3;mahurjhari 21.23 79.0;mahurzari 21.23 79.0;mandhal 20.95 79.45;naikund 21.35 79.2;paunar 20.79 78.68;pauni 20.79 79.63;raipur/nagpur 21.07 78.97;sastevadi 18.52 74.05;theur 18.52 74.05;shirkanda 21.45 79.45;sonegaon 18.07 74.5;songaon 18.07 74.5;takalghat 20.95 78.95;ter 18.32 76.14;tharsa 21.22 79.38;walki 18.57 74.47;
khuntitoli 23.07 85.28;burzahom 34.17 74.87;gufkral 33.9 75.05;kanispur 34.22 74.42;semthan 33.8 75.1;manda 32.9 74.8;
apsad 25.07 85.63;ayodhya 26.8 82.2;balirajgarh 26.46 86.27;banimilia 24.95 82.95;baniya 25.99 85.13;vaisali 25.99 85.13;virpur 25.99 85.13;marpasauna 25.99 85.13;kolhua 26.01 85.07;bharadvaja 25.45 81.86;bhardvaja 25.45 81.86;bhita 25.31 81.78;buxar 25.56 83.98;champa 25.24 86.93;chandahadih 26.24 85.6;katragarh 26.21 85.64;chechar 25.63 85.33;chirand 25.75 84.82;ganwaria 27.44 83.13;piprahwa 27.44 83.13;hathinia 24.95 83.2;kakoria 24.95 83.2;hulaskhera 26.69 81.0;imlidih 26.5 83.2;indari 24.75 82.2;jajmau 26.43 80.42;jhusi 25.43 81.9;karnachaura 25.38 86.47;kausambi 25.34 81.39;khairadih 26.17 83.85;kheradih 26.17 83.85;khajuri 24.85 82.1;koldihawa 24.9 82.03;mahagara 24.91 82.05;kotia 24.9 82.0;magha 24.8 82.3;kumrahar 25.6 85.19;mahet 27.51 82.05;sravasti 27.51 82.05;malhar/chandauli 24.98 83.27;maner 25.65 84.88;manjhi 25.84 84.58;manwan 27.32 80.95;masaon 25.53 83.2;musanagar 26.17 79.97;narhan 26.33 83.4;oriup 25.32 87.25;pariar 26.62 80.28;prahaladpur 25.42 83.35;rajghat 25.33 83.04;rajgir 25.03 85.42;ramchaura 25.69 85.2;saraimohana 25.35 83.05;sarnath 25.38 83.02;siswania 26.75 82.77;sohagaura 26.57 83.52;sonepur 25.05 84.9;sonpur 25.05 84.9;sringaver 25.59 81.64;takiaper 25.11 83.15;taradih 24.7 84.99;tilaura 27.58 83.08;bhagwas 24.7 82.9;naidih 24.7 82.9;rajanala 24.77 83.3;amahata 24.62 82.23;
agroha 29.33 75.62;ahichchhatra 28.37 79.13;alamgirpur 29.0 77.48;atranjikhera 27.7 78.73;autha 28.0 77.0;balu 29.67 76.37;banawali 29.6 75.4;bhagwanpura 30.05 76.95;bharatmandir 30.11 78.3;bhorgarh 28.83 77.09;chhat 30.6 76.77;daulatpur/karnal 29.95 76.98;daulatpur/kurukshetra 29.95 76.98;dhalewan 29.85 75.4;fatehpursikri 27.09 77.66;harnol 27.87 77.02;muhammadnagar 27.91 77.03;harshkatila 29.98 76.83;hulas 29.7 77.37;jakhera 27.83 78.67;kampil 27.61 79.28;kanauj 27.05 79.92;kaseri 28.69 77.39;khokhrakot 28.9 76.58;kunal 29.5 75.68;lalqila 28.25 78.05;mathura 27.5 77.68;mirzapurmound 29.95 76.83;moradhwaj 29.67 78.45;noh 27.22 77.44;puranaqila 28.61 77.24;rajakarna 29.95 76.83;rakhigarhi 29.29 76.11;rohira 30.6 75.87;rupar 30.97 76.53;bara 30.9 76.52;salaura 30.9 76.52;sanghol 30.78 76.39;sankisa 27.33 79.27;sonkh 27.5 77.5;sugh 30.15 77.33;sunet 30.88 75.8;thanesar 29.98 76.83;kathpalon 31.08 75.87;
asurgarh 20.08 83.35;golbai 20.02 85.55;jaugada 19.52 84.83;manamunda 20.85 83.98;udayagiri 20.26 85.79;ahar 24.59 73.72;bagor 25.35 74.37;bairat 27.42 76.16;balathal 24.72 73.98;ganeshwar 27.67 75.82;gilund 25.03 74.26;jodhpura 27.6 76.1;kalibangan 29.47 74.13;lachhura 25.62 74.19;ojiyana 25.88 74.35;jainalnaula 29.78 79.25;ladyura 29.65 79.6;purola 30.88 78.08;ranihat 30.21 78.78;thapli 30.2 78.78;madarpur 29.21 78.8;babarkot 22.27 71.57;banavasi 14.53 75.02;loteswar 23.6 71.84;mitathal 28.89 76.17;nangal/broach 21.63 72.93;pithad 22.68 70.58;bhokardan 20.26 75.77;paithan 19.48 75.38;tekiapar 25.11 83.15;sohgaura 26.57 83.52;mansar 21.4 79.28;kuchai 21.97 86.75;daojali 25.55 93.05;ami/yavatmal 20.1 77.93;maghahabitation 24.8 82.3;hatikira 23.82 87.59'''
KN=[(a.split('/'),float(b),float(c)) for a,b,c in (q.split() for q in KN.replace('\n','').split(';') if q.strip())]; far={}
for x in rows:
    k=re.sub(r'[^a-z]','',x['site'].split('(')[0].lower()); c=[v for v in KN if (k==v[0][0] or len(v[0][0])>5 and k.startswith(v[0][0])) and (len(v[0])<2 or v[0][1] in norm(x.get('district') or ''))]
    if c:
        v=max(c,key=lambda v:(len(v[0][0]),len(v[0]))); km=math.hypot(x['lat']-v[1],(x['lon']-v[2])*.9)*111 if x['lat'] else 999
        if x['place_from']!='report' or km>25:
            if x['place_from']=='report': far[x['site']]=(x['lat'],x['lon'],v[1:],round(km))
            x['lat'],x['lon'],x['place_from']=v[1],v[2],'known place'
BIG=r'(?i)leh|mikir|dibrugarh|bastar' # districts so large that the town says little
rows=[x for x in rows if x['place_from']=='report' or x['place_from']=='known place' or not re.search(BIG,x.get('district') or '')]
print('printed points overruled (misprint or misreading)',far); print('left at the district town',sorted({(x['site'],x['district']) for x in rows if x['place_from'] in('district town','site town')}))
print(len(rows),'phases',len({(norm(x['site']),norm(x['district'])) for x in rows}),'sites',collections.Counter(x['place_from'] for x in rows)); print(bad.most_common(90)); json.dump(rows,open(DIR+'v3/merged.json','w'))
