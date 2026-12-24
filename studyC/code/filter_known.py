"""Listener-free test of the standard-speech filters. RULES FIXED BEFORE RESULTS (2026-12-23):
score = share of words that are neither standard (>=5 web docs) nor within one letter of a common standard word ('odd words').
A. Bengali, truth known by construction (Vashantor: same sentences, standard vs 5 dialects): pool sentences into 'speakers' of 30/60/120/250 words; AUC and detection at 5% false alarms.
B. Vaani speech labelled as another variety and never used to build anything: compare with the main language's speakers in the SAME district and elsewhere, same scorer, same word counts."""
import io,contextlib,sys,json,re,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()): import standard_filter_all as O; from prep import clean_and_translit
from sklearn.metrics import roc_auc_score as AUC
R=np.random.default_rng(4)
def mk(L):
    s=pd.read_parquet(f'data/std/{O.C[L][0]}.parquet'); s['w']=s.w.map(O.N); s=s.groupby('w').docs.sum(); F=set(s[s>=5].index); c={}
    def odd(ws):
        new={w for w in ws if w not in c}; nr=O.near({w for w in new if w not in F},s)
        for w in new: c[w]=(w not in F) and (w not in nr)
        return np.array([c[w] for w in ws],float)
    return odd
B=mk('Bengali'); V=pd.concat([pd.read_json(f'data/ext/vashantor/{x}.jsonl',lines=True) for x in ('train','validation','test')]); print('Vashantor rows',len(V),V.region.value_counts().to_dict())
T=lambda t:[O.N(w) for w in clean_and_translit(t)[0].split()]
V['S']=V.standard_bangla.map(T); V['D']=V.dialect_bangla.map(T)
def pools(lists,n,k=400):
    f=np.concatenate([B(x) for x in lists if x]); ln=[len(x) for x in lists if x]; st=np.cumsum([0]+ln); out=[]
    for _ in range(k):
        o=R.permutation(len(ln)); t=[]; 
        for i in o:
            t+=list(f[st[i]:st[i+1]]); 
            if len(t)>=n: break
        out.append(np.mean(t[:n]))
    return np.array(out)
print('\nA. detection rate of dialect at 5% false alarms on standard (AUC)')
for g,x in V.groupby('region'):
    r=[]
    for n in (30,60,120,250): a,b=pools(list(x.S),n),pools(list(x.D),n); th=np.quantile(a,.95); r.append(f'{n}w: {(b>th).mean():.0%} ({AUC([0]*len(a)+[1]*len(b),np.r_[a,b]):.2f})')
    print(f' {g:11s}',' | '.join(r),f'| odd words standard {np.mean(np.concatenate([B(i) for i in x.S if i])):.1%} dialect {np.mean(np.concatenate([B(i) for i in x.D if i])):.1%}')
print('\nB. Vaani, independently labelled varieties')
def vaani(lang,L,raw=False):
    f=O.C[L] if L in O.C else None
    if raw:
        import glob; d=pd.concat([pd.read_parquet(p) for p in glob.glob(f'data/raw/{lang}/*.parquet')]); d=d[d.isTranscriptionAvailable=='Yes']; d['iso']=d.transcript.map(lambda t:clean_and_translit(t)[0]); d['speakerID']=d.pincode.astype(str)+'|'+d.gender.astype(str)+'|'+d['stay(years)'].astype(str)
    else: d=O.d[O.d.language==lang]
    return d[['district','speakerID','iso']]
def sp(d,odd):
    w=d.assign(w=d.iso.str.split()).explode('w').dropna(subset=['w']); w['o']=odd([O.N(x) for x in w.w]); g=w.groupby('speakerID').agg(o=('o','mean'),n=('o','size'),district=('district','first')); return g[g.n>=25]
for L,tests in {'Odia':[('Sambalpuri',True),('Halbi',False)],'Bengali':[('Sylheti',True),('Rajbanshi',True)],'Marathi':[('Malvani',False),('Konkani',False)],'Gujarati':[('Bhili',False)]}.items():
    odd=mk(L); m=sp(vaani(L,L),odd); print(f' {L}: main-language speakers {len(m)}, odd words median {m.o.median():.1%}')
    for t,raw in tests:
        x=sp(vaani(t,L,raw),odd); 
        if not len(x): print('  ',t,'no speaker with 25+ words'); continue
        D=x.district.mode()[0]; same=m[m.district==D]; oth=m[m.district!=D]; th=oth.o.quantile(.95)
        print(f'   {t} ({D}) {len(x)} speakers: odd words {x.o.median():.1%} | detected at 5% false alarms {(x.o>th).mean():.0%}, AUC vs other districts {AUC([0]*len(oth)+[1]*len(x),np.r_[oth.o,x.o]):.2f}'+(f' | {L}-labelled in {D}: {(same.o>th).mean():.0%} flagged (n={len(same)})' if len(same)>=10 else ''))
    q=m.o.quantile(.95); f=m.groupby('district').o.agg([lambda s:(s>q).mean(),'size']); f.columns=['flagged','n']; print('   districts most flagged (5% expected):',{i:f'{r.flagged:.0%} (n={int(r.n)})' for i,r in f[f.n>=20].sort_values('flagged',ascending=False).head(6).iterrows()})
