"""Regular sound swaps vs random typos. Rules fixed first (2026-12-23): split words into sounds (kh, ch, ai... = one sound). A non-standard word that differs from a common
standard word (>=50 web docs) by ONE sound gives a swap (standard>spoken). Keep a swap for a district if seen in >=4 different words and >=8 speakers there,
at >=3x the rate of the language's other districts, permutation p (speakers shuffled over districts) with BH q<.05."""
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
V=pd.concat([pd.read_json(f'data/ext/vashantor/{x}.jsonl',lines=True) for x in ('train','validation','test')]); std,I=index('Bengali'); T=lambda t:[NN(w) for w in clean_and_translit(t)[0].split()]
print('Known Bengali dialects: what the one-letter rule was discarding')
for g,x in V.groupby('region'):
    w=pd.Series([a for t in x.dialect_bangla for a in T(t)]); u=w[~w.isin(std)]; m={a:swap(a,I) for a in u.unique()}; z=u.map(m).dropna(); k=pd.DataFrame(dict(s=z,w=u[z.index])) if False else pd.DataFrame({'s':z.values,'w':u.loc[u.map(m).notna()].values}); q=k.groupby('s').w.agg(['size','nunique']).query('nunique>=4').sort_values('size',ascending=False)
    print(f' {g:11s} non-standard words one sound from standard: {len(z)/len(u):.0%} | most regular swaps:',', '.join(f'{i} ({r["nunique"]} words)' for i,r in q.head(6).iterrows()))
D=pd.read_parquet('data/clean.parquet',columns=['language','district','iso','speakerID'])
for L in ['Gujarati','Marathi','Bengali','Odia']:
    std,I=index(L); x=D[D.language==L]; n=x.groupby('district').speakerID.nunique(); x=x[x.district.isin(n[n>=18].index)]; w=x.assign(w=x.iso.str.split()).explode('w').dropna(subset=['w']); w['w']=w.w.map(NN)
    m={a:(None if a in std else swap(a,I)) for a in w.w.unique()}; w['s']=w.w.map(m); N=w.groupby('speakerID').size(); ds=w.groupby('speakerID').district.first(); S=w.dropna(subset=['s'])
    t=S.groupby('s').agg(sp=('speakerID','nunique'),wd=('w','nunique')).query('sp>=8 and wd>=4').index; S=S[S.s.isin(t)]; M=S.groupby(['speakerID','s']).size().unstack(fill_value=0).reindex(N.index,fill_value=0); X=M.div(N,axis=0).values*1000; dc,names=pd.factorize(ds.loc[M.index]); out=[]
    def rate(c): H=np.eye(len(names))[c]; a=H.T@X/H.sum(0)[:,None]; b=(X.sum(0)-H.T@X)/(len(X)-H.sum(0))[:,None]; return a,b
    a,b=rate(dc); P=np.ones_like(a)
    for _ in range(1500): p,q=rate(R.permutation(dc)); P+=(p-q)>=(a-b)
    P/=1501
    for i,Dn in enumerate(names):
        for j,s in enumerate(M.columns):
            y=S[(S.s==s)&(S.district==Dn)]
            if y.speakerID.nunique()>=8 and y.w.nunique()>=4 and a[i,j]>=3*b[i,j]: out.append((Dn,s,y.w.nunique(),y.speakerID.nunique(),a[i,j],b[i,j],P[i,j],' '.join(y.w.value_counts().head(4).index)))
    o=pd.DataFrame(out,columns=['district','swap','words','speakers','here','else','p','examples'])
    if len(o): tot=len(names)*len(M.columns); o=o.sort_values('p'); o['q']=(o.p*tot/np.arange(1,len(o)+1)).clip(upper=1); o=o[o.q<.05].sort_values('here',ascending=False)
    print(f'\n{L}: {len(names)} districts, {len(M.columns)} swaps tested, regular local swaps found {len(o)}'); print(o.drop(columns=['p','q']).head(14).round(2).to_string(index=False) if len(o) else '')
    o.assign(language=L).to_csv(f'results/sound_swaps_{L}.csv',index=False)
