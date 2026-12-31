"""Applies the origin check of note 24 to the 59 test meanings: loans and book-Sanskrit words become unknown where they are a language's only evidence for a word group.
results/word_origins.csv holds the check itself, made without knowing its purpose. clean() -> like word_sets.sets(), with the test meanings cleaned. Run directly -> results/origins_applied.csv (every change)"""
import sys,re; sys.path.insert(0,'code'); import numpy as np,pandas as pd,word_sets as S; from outer_catalogue import NM
OUT=('outside_loan','learned_sanskrit')
def forms():
    """(list, meaning, language) -> {form: word group} as the pipeline assigns them"""
    import list_a_load,list_fixes as X; o={}; q=list_a_load.load(); r=pd.read_pickle('data/listc/raw_all.pkl'); r=r[r.kind.isin(['survey','kogan','wikt'])&~r.form.isin(['?','','-'])]
    for m,(it,_) in S.A.ITEMS.items():
        for v,f in q[q.k.isin(it)][['v','form']].itertuples(index=False): o.setdefault(('A',m,v),{})[f]=S.A.assign(m,f)[0]
    for m,v,f,c in r[['meaning','v','form','cog']].itertuples(index=False):
        try: g=X.root(m,v,f,c)[0]
        except KeyError: continue
        o.setdefault(('C',m,v),{})[f]=g
    return o
def changes():
    t,_,D=S.sets(); F=forms(); o=pd.read_csv('results/word_origins.csv'); k=set(t[t.set=='test'].meaning); rows=[]
    for x in o.itertuples():
        if x.origin in OUT and x.confidence in('high','medium'):
            for v in [v for v in D[x.list,x.meaning] if x.word_group in D[x.list,x.meaning][v]]: rows.append((x.list,x.meaning,v,x.word_group,'whole group',x.origin))
        if isinstance(x.exceptions,str):
            for e in x.exceptions.split('; '):
                g=re.match(r'([^:]+): (.*?) = (\w+)',e)
                if not g or g[3] not in OUT: continue
                v,fs=g[1],[f.strip() for f in g[2].split(',')]; f=F.get((x.list,x.meaning,v),{}); grp={f[a] for a in fs if a in f}
                if not grp: rows.append((x.list,x.meaning,v,'?',g[2],'form not found')); continue
                for h in grp:
                    same=[a for a,b in f.items() if b==h]; left=[a for a in same if a not in fs]
                    if h in D[x.list,x.meaning].get(v,()): rows.append((x.list,x.meaning,v,h,g[2],g[3]) if not left else (x.list,x.meaning,v,h,g[2],'kept: also '+', '.join(left[:3])))
    return t,D,pd.DataFrame(rows,columns='list meaning language group forms verdict'.split()).drop_duplicates(['list','meaning','language','group','verdict'])
def clean():
    t,D,c=changes(); D={k:{v:set(w) for v,w in d.items()} for k,d in D.items()}; c=c[c.verdict.isin(OUT)]; kept=changes.__dict__.get('x')
    for x in c.itertuples():
        d=D[x.list,x.meaning]
        if x.language in d: d[x.language].discard(x.group)
        if x.language in d and not d[x.language]: del d[x.language]
    return t,D,c
if __name__=='__main__':
    t,D,c=changes(); c.to_csv('results/origins_applied.csv',index=False); print(c.verdict.where(c.verdict.isin(OUT+('form not found',)),'kept').value_counts().to_dict()); print(c[c.verdict.isin(OUT)].groupby(['meaning','group','verdict']).language.apply(', '.join).to_string()); print(c[~c.verdict.isin(OUT)].to_string())
    T,E,_=clean(); k=t[t.set=='test']; a=sum(len(D[l,m]) for l,m in zip(k.list,k.meaning)); b=sum(len(E[l,m]) for l,m in zip(k.list,k.meaning)); print('cells known before',a,'after',b)
