"""Tests of the four transferred filters without a listener.
T1 chance: shuffle speakers across districts; how many still come out 'local'?  T2 spelling: drop local words within one letter of a common standard word; do verdicts change?
T3 consistency: build local words on half the speakers, judge the other half; and split each speaker's words in two, do both halves agree?
T4 known varieties: score speakers LABELLED as another variety (never used in building the filter) by share of non-standard words, vs the main language."""
import io,contextlib,sys,numpy as np,pandas as pd; sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()): import standard_filter_all as O
R=np.random.default_rng(3); D=O.d
def std(L):
    s=pd.read_parquet(f'data/std/{O.C[L][0]}.parquet'); s['w']=s.w.map(O.N); s=s.groupby('w').docs.sum(); return s
def near(ws,S):
    F=set(S[S>=50].index); al='abcdeghijklmnoprstuvyāīūēōṭḍṇśṣṁṅñḷṛ'; out=set()
    for w in ws:
        n=len(w)
        if any(w[:i]+w[i+1:] in F for i in range(n)) or any(w[:i]+c+w[i+1:] in F for i in range(n) for c in al) or any(w[:i]+c+w[i:] in F for i in range(n+1) for c in al): out.add(w)
    return out
def build(t,dist,ns):
    x=t.assign(D=t.speakerID.map(dist)); N_=x.groupby('D').speakerID.nunique(); u=x[ns]; n=u.groupby(['D','w']).speakerID.nunique().rename('n').reset_index(); T=u.groupby('w').speakerID.nunique()
    a=n.n/n.D.map(N_); b=(n.w.map(T)-n.n)/(N_.sum()-n.D.map(N_)).clip(lower=1); k=n[(n.n>=5)&(a>=2*b)]; return set(zip(k.D,k.w))
def judge(t,dist,loc,drop=()):
    l=np.array([(a,b) in loc and b not in drop for a,b in zip(t.speakerID.map(dist),t.w)]); g=pd.DataFrame(dict(s=t.speakerID.values,w=t.w.values,l=l)); r=g.groupby('s').l.agg(['size','mean']); r['ty']=g[g.l].groupby('s').w.nunique().reindex(r.index).fillna(0)
    return pd.Series(np.where(r['size']>=60,np.where(r['mean']>O.cut,'local','standard'),np.where(r.ty>=3,'local','undecided')),index=r.index)
sh=lambda v:round(100*(v=='local').sum()/max(1,(v!='undecided').sum()),1)
for L in ['Gujarati','Bengali','Marathi','Odia']:
    t=O.TOK[L].reset_index(drop=True); S=std(L); ns=~t.w.isin(set(S[S>=5].index)); dist=t.groupby('speakerID').district.first(); loc=build(t,dist,ns); v=judge(t,dist,loc)
    ch=[]
    for _ in range(5): p=pd.Series(R.permutation(dist.values),index=dist.index); ch.append(sh(judge(t,p,build(t,p,ns))))
    nr=near({w for _,w in loc},S); v2=judge(t,dist,loc,nr)
    h=pd.Series(R.random(len(dist))<.5,index=dist.index); a=t.speakerID.map(h).values; v3=judge(t[~a],dist,build(t[a].reset_index(drop=True),dist,ns[a].reset_index(drop=True)))
    k=t[t.groupby('speakerID').w.transform('size')>=120]; o=R.random(len(k))<.5; A,B=judge(k[o],dist,loc),judge(k[~o],dist,loc); j=pd.concat([A,B],axis=1).dropna(); both=(j[0]!='undecided')&(j[1]!='undecided'); j=j[both]; e=(j[0]=='local').mean()*(j[1]=='local').mean()+(j[0]!='local').mean()*(j[1]!='local').mean(); ag=(j[0]==j[1]).mean()
    print(f'\n== {L}: local {sh(v)}% of decided | T1 chance {min(ch)}-{max(ch)}% | T2 local words that look like spelling variants {len(nr)/len({w for _,w in loc}):.0%}; local without them {sh(v2)}% | T3 unseen speakers {sh(v3)}%; split-half agreement {ag:.0%}, kappa {(ag-e)/(1-e) if e<1 else float("nan"):.2f} (n={len(j)})')
    q=pd.DataFrame(dict(D=dist,v=v,v2=v2)); print('  by district, before -> after removing spelling variants:',{x:(sh(g.v),sh(g.v2)) for x,g in q.groupby('D') if (g.v!='undecided').sum()>=25})
def nsr(x,S,b=60):
    w=x.assign(w=x.iso.str.split()).explode('w').dropna(subset=['w']); w['w']=w.w.map(O.N); F=set(S[S>=5].index); g=w.assign(z=~w.w.isin(F)).groupby('speakerID').z.agg(['mean','size']); return g[g['size']>=b]['mean']
print('\nT4 share of non-standard words (speaker median)')
for L,o in [('Marathi',['Khandeshi','Malvani','Konkani']),('Odia',['Desia','Bhatri','Halbi']),('Gujarati',['Bhili','Wagdi']),('Bengali',['Sylheti','Rajbanshi'])]:
    S=std(L); b=nsr(D[D.language==L],S); print(' ',L,round(b.median(),3),f'(n={len(b)}, 95th pct {b.quantile(.95):.3f})',{x:(round(y.median(),3),len(y),f'{(y>b.quantile(.95)).mean():.0%} above') for x in o for y in [nsr(D[D.language==x],S,30)] if len(y)})
