"""Regular sound swaps vs random typos. Rules fixed first (2026-12-23): split words into sounds (kh, ch, ai... = one sound). A non-standard word that differs from a common
standard word (>=50 web docs) by ONE sound gives a swap (standard>spoken). Keep a swap for a district if seen in >=4 different words and >=8 speakers there,
at >=3x the rate of the language's other districts, permutation p (speakers shuffled over districts) with BH q<.05.
v2 same day: permutations could not reach significance for many tests; replaced by an exact-style stratified test (speaker uses the swap yes/no, compared within 8 bands of how much they said)."""
import io,contextlib,sys,re,collections,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()): import standard_filter_all as O; from prep import clean_and_translit
R=np.random.default_rng(6); SG=re.compile(r'[kgcjṭḍtdpb]h|ai|au|.',re.S); seg=lambda w:tuple(SG.findall(w)); NN=lambda x:x.replace('̃','̐').replace('m̐','ṁ')
def index(L):
    s=pd.read_parquet(f'data/std/{O.C[L][0]}.parquet'); s['w']=s.w.map(NN); d=s.groupby('w').docs.sum(); std=set(d[d>=5].index); I=collections.defaultdict(list)
    for w in d[d>=50].index:
        g=seg(w)
        if len(g)>=3:
            for i in range(len(g)): I[g[:i]+('*',)+g[i+1:]].append((d[w],g[i]))
    return std,I
def swap(w,I):
    g=seg(w)
    if len(g)<3: return None
    c=[(n,a,g[i]) for i in range(len(g)) for n,a in I.get(g[:i]+('*',)+g[i+1:],[]) if a!=g[i]]
    return f'{max(c)[1]}>{max(c)[2]}' if c else None
from scipy.stats import norm
L=sys.argv[1]; D=pd.read_parquet('data/clean.parquet',columns=['language','district','iso','speakerID']); std,I=index(L); x=D[D.language==L]; n=x.groupby('district').speakerID.nunique(); x=x[x.district.isin(n[n>=18].index)]
w=x.assign(w=x.iso.str.split()).explode('w').dropna(subset=['w']); w['w']=w.w.map(NN); m={a:(None if a in std else swap(a,I)) for a in w.w.unique()}; w['s']=w.w.map(m); N=w.groupby('speakerID').size(); ds=w.groupby('speakerID').district.first(); S=w.dropna(subset=['s'])
t=S.groupby('s').agg(sp=('speakerID','nunique'),wd=('w','nunique')).query('sp>=8 and wd>=4').index; S=S[S.s.isin(t)]
B=(S.groupby(['speakerID','s']).size().unstack(fill_value=0).reindex(N.index,fill_value=0)>0).values.astype(float); C=S.groupby('s').size().index; C=S.groupby(['speakerID','s']).size().unstack(fill_value=0).columns
rk=pd.qcut(N.rank(method='first'),8,labels=False).values; dc,names=pd.factorize(ds.loc[N.index]); info=S.groupby(['district','s']).agg(words=('w','nunique'),speakers=('speakerID','nunique'),ex=('w',lambda q:' '.join(q.value_counts().head(5).index)))
tok=S.groupby(['district','s']).size(); W=w.groupby('district').size(); tt=S.groupby('s').size(); out=[]
for k,Dn in enumerate(names):
    o=np.zeros(B.shape[1]); e=o.copy(); v=o.copy()
    for r in range(8):
        q=rk==r; n_=q.sum(); a=(q&(dc==k)).sum(); K=B[q].sum(0)
        if a==0 or a==n_: continue
        o+=B[q&(dc==k)].sum(0); e+=a*K/n_; v+=a*(n_-a)*K*(n_-K)/(n_**2*(n_-1))
    p=norm.sf((o-e-.5)/np.sqrt(np.maximum(v,1e-9)))
    for c,s in enumerate(C):
        i=info.loc[(Dn,s)] if (Dn,s) in info.index else None; here=tok.get((Dn,s),0)/W[Dn]*1000; el=(tt[s]-tok.get((Dn,s),0))/(W.sum()-W[Dn])*1000
        out.append((Dn,s,i.words if i is not None else 0,i.speakers if i is not None else 0,here,el,p[c],i.ex if i is not None else ''))
o=pd.DataFrame(out,columns=['district','swap','words','speakers','here','else','p','examples']).sort_values('p').reset_index(drop=True); o['q']=(o.p*len(o)/(o.index+1))[::-1].cummin()[::-1]
g=o[(o.q<.05)&(o.words>=4)&(o.speakers>=8)&(o.here>=3*o['else'])]; g.assign(language=L).to_csv(f'results/sound_swaps_{L}.csv',index=False)
print(f'\n== {L}: {len(names)} districts, {len(C)} swaps, {len(o)} tests | found {len(g)} | by district {g.district.value_counts().to_dict()}'); print(g.sort_values(['speakers'],ascending=False).drop(columns=['p','q']).head(26 if L in('Marathi','Bengali') else 8).round(2).to_string(index=False))
