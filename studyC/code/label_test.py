"""Do published labels predict how our words behave? For each meaning: share of neighbouring languages that give different words (fast change shows up as many differences). Labels: replacement rate, borrowing score, grammar or vocabulary.
Test: predict the meanings left out (10 parts), compared with the same labels shuffled 2,000 times. No side of any line is looked at."""
import sys; sys.argv=['x','lib']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,outer_catalogue as O; from outer_catalogue import C,A,NM,EDGES
def differ():
    import list_a_load; q=list_a_load.load(); D=[('A',m,A.cells(q,m)) for m in A.ITEMS]; c=C.cells(pd.read_pickle('data/listc/raw_all.pkl')); D+=[('C',m,c[m]) for m in c]; o=[]
    for l,m,d in D:
        k=n=0; w=set()
        for i,j in EDGES:
            a,b=d.get(NM[i],(set(),))[0],d.get(NM[j],(set(),))[0]
            if a and b: n+=1; k+=not(a&b)
        for v in d.values(): w|={g for g in v[0] if not g.startswith('alone')}
        if n>=25: o.append((l,m,k/n,n,len(w)))
    return pd.DataFrame(o,columns='list meaning differ pairs words'.split())
def cv(X,y,g):
    f=g.permutation(len(y))%10; p=np.zeros(len(y))
    for k in range(10): t=f!=k; b=np.linalg.lstsq(np.c_[np.ones(t.sum()),X[t]],y[t],rcond=None)[0]; p[~t]=np.c_[np.ones((~t).sum()),X[~t]]@b
    return 1-((y-p)**2).sum()/((y-y.mean())**2).sum()
if __name__=='__main__':
    d=differ().merge(pd.read_csv('results/meaning_labels.csv'),on=['list','meaning'],how='left'); d['grammar']=(d.type=='grammar')*1.; d.to_csv('results/label_test.csv',index=False); g=np.random.default_rng(0); print(d.groupby('list').differ.describe().round(2).to_string())
    for nm,cols in (('replacement rate',['replacement_rate']),('borrowing score',['borrowed_score']),('grammar or not',['grammar']),('rate and borrowing',['replacement_rate','borrowed_score']),('all three',['replacement_rate','borrowed_score','grammar'])):
        for l in ('AC','A','C'):
            z=d[d.list.isin(list(l))].dropna(subset=cols); 
            if len(z)<20: continue
            X=z[cols].values; y=z.differ.values-(z.groupby('list').differ.transform('mean').values); r=np.mean([cv(X,y,g) for _ in range(20)]); s=[cv(X[g.permutation(len(X))],y,g) for _ in range(2000)]; rk=z[cols[0]].corr(z.differ,method='spearman'); print(f'{nm:20s} list {l:2s} {len(z):3d} meanings: explains {r:+.1%} of held-out differences; shuffled labels do as well in {np.mean(np.array(s)>=r):.1%}; rank correlation of the first label {rk:+.2f}')
    print(d.groupby(['list','type']).differ.agg(['mean','size']).round(2))
