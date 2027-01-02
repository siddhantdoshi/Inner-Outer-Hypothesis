"""Join what the readers wrote about each dig, settle double readings, and place each site. Run from studyC/."""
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
# AUDIT 1: the start of four early volumes was read twice, by 'old' and by a second reader, and counted as two seasons
import difflib; z=lambda s:re.sub(r'[^a-z]','',(s or '').lower().split('(')[0]); OLD=collections.defaultdict(set)
for x in rows:
    if x['part']=='old': OLD[x['entry'][:4]].add(z(x['site']))
n0=len(rows); rows=[x for x in rows if not(x['entry'] in('1953-2-16','1954-2-13','1955-2-12','1956-2-9') and any(difflib.SequenceMatcher(None,z(x['site']),o).ratio()>.85 for o in OLD[x['entry'][:4]]))]; print('double readings removed',n0-len(rows))
# AUDIT 2: cattle known only from figurines or painted pots, and 'bones seen' where the entry names no animal
TX={}
for f in glob.glob(DIR+'parts/[pm]*.txt'):
    for e in open(f).read().split('##### ')[1:]: k=e.split()[0]; TX[k]=TX.get(k,'')+e
SP=r'(?i)\b(cattle|sheep|goats?|buffalo|deer|pigs?|horses?|dogs?|bos|ovis|capra|sus|antelope|fish|nilgai|sambh?ar|chital|boar|oxen|ox|cows?|elephant|camel|equus)\b'; nf=nb=0
for x in rows:
    P,D=set(x['present']),set(x['doubtful'])
    if 'A3' in P and ('bones' not in (x.get('seen') or []) or re.search(r'(?i)(A3|bulls?)[^;]*(figur|terracotta|painted|toy)|(figur|terracotta|painted)[^;]*bull',x.get('note') or '')): P.discard('A3'); D.add('A3'); nf+=1
    if 'bones' in (x.get('seen') or []) and x['entry'] in TX and not re.search(SP,TX[x['entry']]): x['seen']=[s for s in x['seen'] if s!='bones']; nb+=1
    x['present'],x['doubtful']=sorted(P),sorted(D-P)
# one rule for P7: present only if the entry names one of the cultures; finds of a whole site, copied under each phase, are doubtful
CU=r'(?i)kayatha|malwa|jorwe|\bahar\b|banas|savalda|navdatoli|prakash'; np=nr=0
COPIED={('1957','ujjain'):'M2',('2000','dadupur'):'M2',('1965','sugh'):'M2',('1986','khokhra'):'M2 A2',('1992','pachkheri'):'M2',('1968','inamgaon'):'C2 C3'}
HAND5={('1957','motidharai','I'):('present','P8',1),('1978','hulaskhera','II'):('present','M9',0),('1997','amilkoni','NBPW'):('seen','graves',0),('1971','theur',None):('seen','*',0),('1995','damderkhera',None):('seen','*',0)} # five corrections from the audit
for x in rows:
    for (y,s,ph),(f,c,add) in HAND5.items():
        if x['entry'].startswith(y) and z(x['site']).startswith(s) and ph in(None,x['phase']):
            x[f]=sorted(set(x[f])|{c}) if add else [] if c=='*' else [q for q in x[f] if q!=c]; print('hand correction',x['entry'],x['site'],x['phase'])
for x in rows:
    P,X=set(x['present']),set(x['doubtful'])
    if 'P7' in P and x['entry'] in TX and not re.search(CU,TX[x['entry']]): P.discard('P7'); X.add('P7'); np+=1
    for (y,s),cs in COPIED.items():
        if x['entry'].startswith(y) and z(x['site']).startswith(s):
            for q in cs.split():
                if q in P: P.discard(q); X.add(q); nr+=1
    if z(x['site']).startswith('gufkral') and 'C2' in P: P.discard('C2'); X.add('C2'); nr+=1
    x['present'],x['doubtful']=sorted(P),sorted(X-P); x['chosen']='later' if KIND.get(x['entry'])=='later' else 'early'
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
for x in rows: # AUDIT 3: places. Jhalawar of 1953-54 is Jhalawad in Saurashtra; Rupar lay in Ambala district; misprinted latitudes
    k=norm(x['site'].split('(')[0])
    if k=='rangpur': x['lat'],x['lon']=22.43,71.92
    if k=='bara' or k=='rupar': x['lat'],x['lon']=30.97,76.53
    if k=='manda': x['lat'],x['lon']=32.9,74.8
    if k=='kathpalon': x['lat']=31.08
print(len(rows),'phases',len({(norm(x['site']),norm(x['district'])) for x in rows}),'sites',collections.Counter(x['place_from'] for x in rows)); print(bad.most_common(90)); json.dump(rows,open(DIR+'merged.json','w'))
