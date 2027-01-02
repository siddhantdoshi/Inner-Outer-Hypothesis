"""One row per site, period and trait: P present, A looked for and not reported. Version 3: reads v3/dated.json, writes results/digs_table_v3.csv. Run from studyC/ after digs_merge3.py and digs_date3.py."""
import json,re,csv,collections,pickle,sys; import numpy as np
S='data/archaeology/'; r=json.load(open(S+'v3/dated.json')); x,y,g,nm,o=pickle.load(open('data/cliopatria/india.pkl','rb')); x,y,g=map(np.asarray,(x,y,g)); ok=g>=0
sw=x.max()<50 # which is latitude
la,lo=(x,y) if sw else (y,x)
def area(a,b):
    d=np.hypot((la-a),(lo-b)*.9); d=np.where(ok,d,99); i=d.argmin(); n=nm[g[i]]
    if n=='Bundeli' and b>80.9: n='Awadhi' if a>25 else 'Bagheli' # the word maps' outline carries Bundeli over Allahabad; the language there is Awadhi, and Bagheli on the Belan
    if n=='Dhundari' and b>77 and 26.5<a<27.7: n='Braj' # and Dhundari over Bharatpur and Dholpur, which speak Braj
    return (n,float(d[i]*111))
KIND=dict(pottery='P1 P2 P3 P4 P5 P6 P7 P8',graves='B1 B2 B3 B4 B5',metal='M1 M2 M9',bones='A1 A3',plants='C1 C2 C3',houses='H1 H2 H3'); K={c:k for k,v in KIND.items() for c in v.split()}; TR=list(K)+['A2']
nz=lambda s:re.sub(r'[^a-z]','',s.lower()); site=collections.defaultdict(list)
AL=dict(maheswar='maheshwar',kausambipalace='kausambi',sonepur='sonpur',damderkhera='donderkhera',checharkutubpur='chechar',kakoriahabitation='kakoria',kheradih='khairadih',maghahabitation='magha',junapaniandothersites='junapani',kaundanpur='kaundaniyapur',sonegaon='songaon',mahurjhari='mahurzari',sohgaura='sohagaura',allahpur='allahapur',bhagimahari='bhagimohari',hatikira='hatikera',nangal='nagal',ami='arni',tekiapar='takiaper',marpasauna='vaisali',virpur='vaisali',baniya='vaisali',dakbungalowpatna='pataliputra',kankarbaghpatna='pataliputra',kumrahar='pataliputra',harshkatilathanesar='thanesar',mahet='sravasti',somnath='prabhaspatan',rajgirnewfort='rajgir',rajgirstupamound='rajgir',datranaii='datrana',datranaiv='datrana',datranav='datrana',hallurvicinity='hallur') # AUDIT: spellings
for q in r:
    if q.get('survey') or q['named']=='no place' or not q.get('T'): continue
    k=nz(q['site'].split('(')[0]); k=AL.get(k,k)[:9]; near=[s for s in site if s[0]==k and np.hypot(s[1]-q['lat'],(s[2]-q['lon'])*.9)*111<150]; site[near[0] if near else (k,q['lat'],q['lon'])].append(q) # AUDIT: same name within 150 km is one site
rows=[]; A={}
for k,L in site.items():
    B=[q for q in L if q['place_from']=='report'] or L; a,b=np.median([q['lat'] for q in B]),np.median([q['lon'] for q in B]); ar,d=area(a,b)
    if d>60: ar='outside'
    A[k]=ar
    for t in('T1','T2','T3','T4','T5','T6'):
        M=[q for q in L if t in q['T']]
        if not M: continue
        seen={s for q in M for s in q['seen'] if not q.get('lab') or s in('plants','bones')}; P={c for q in M for c in q['present']}; Q={c for q in M for c in q['doubtful']}-P; w=min(1.,max(1/len(q['T']) for q in M)); gr=min(q['grade'] for q in M)
        M_later=all(q.get('chosen')=='later' for q in M)
        for c in TR:
            s='P' if c in P else 'U' if c in Q or c not in K or K[c] not in seen or (c=='P4' and t not in('T5','T6')) else 'A'
            if M_later and c=='P4': s='U' # these digs were chosen because they name this ware
            if s!='U': rows.append(dict(site=L[0]['site'],lat=round(float(a),2),lon=round(float(b),2),area=ar,period=t,trait=c,status=s,seasons=len({q['entry'] for q in M}),periods_spanned=round(1/w),date_grade=gr,entries=' '.join(sorted({q['entry'] for q in M}))))
for q in csv.DictReader(open(S+'east_traits.csv')): # the one Nepalese dig read at its source (Coningham et al. 2013)
    if q['site']=='Lumbini' and q['how']=='read' and q['status'] in 'PA': rows.append(dict(site='Lumbini',lat=27.47,lon=83.28,area='Nepali',period=q['period'],trait=q['trait'],status=q['status'],seasons=1,periods_spanned=1,date_grade='B',entries='Coningham 2013'))
json.dump(rows,open(S+'v3/table.json','w')); w=csv.DictWriter(open('results/digs_table_v3.csv','w'),rows[0].keys()); w.writeheader(); w.writerows(rows)
print(len(site),'dug sites;',len({(q['site'],q['period']) for q in rows}),'site-periods;',collections.Counter(q['status'] for q in rows)); c=collections.defaultdict(lambda:collections.defaultdict(set))
for q in rows: c[q['area']][q['period']].add((q['site'],q['lat']))
print('area'.ljust(16),*('T1 T2 T3 T4 T5 T6'.split()))
for n in list(nm)+['outside']: print(n.ljust(16),*[str(len(c[n][t])).rjust(2) for t in('T1','T2','T3','T4','T5','T6')])
n=collections.Counter((q['trait'],q['status']) for q in rows); print({t:(n[t,'P'],n[t,'A']) for t in TR})
# how often a second season reports what the first did, by kind; pottery that names a phase is left out
NAMES=dict(NBPW='P4',PGW='P2',Harappan='P5',OCP='P1'); m=collections.defaultdict(lambda:[0,0])
for k,L in site.items():
    by=collections.defaultdict(list)
    for q in L: by[q['named']].append(q)
    for nme,M in by.items():
        E={}
        for q in M: E.setdefault(q['entry'],(set(),set())); E[q['entry']][0].update(q['present']); E[q['entry']][1].update(q['seen'])
        E=list(E.values())
        for i in range(len(E)):
            for j in range(len(E)):
                if i!=j:
                    for t in E[i][0]:
                        if K.get(t) in E[j][1] and not any(v==t and n in nme for n,v in NAMES.items()): m[K[t]][t in E[j][0]]+=1
print('reported again in another season:',{k:(round(b/(a+b),2),a+b) for k,(a,b) in m.items()}, 'all',round(sum(b for a,b in m.values())/sum(a+b for a,b in m.values()),2))
