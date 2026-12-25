"""Gate 1 of note 17: late loans, which no early migration carried, must stay below x20 for two. Usage: centre_gate1.py SET (all|grierson|surveyed)"""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,bayes_masked as K,numpy as np,pandas as pd
which=sys.argv[1]; t=pd.read_csv('results/late_words.csv'); x=t[C.NM].values.astype(int); X,M=(x==1).astype(int),(x>=0).astype(int)
if which=='grierson': X,M=X[:12],M[:12]
if which=='surveyed': d=pd.read_pickle('data/listc/raw_all.pkl'); sv=set(d[d.kind=='survey'].v); i=np.array([n in sv for n in C.NM]).astype(int); X,M=X[12:]*i,M[12:]*i; k=(X.sum(1)>=3)&((M-X).sum(1)>=3); X,M=X[k],M[k]
JA=K.ordinary(*T.data('A')[:2])[1]; one=np.ones(75)
for off in (True,False):
    s=C.Test(X,M,off=off); n='no centre' if off else 'with centre'
    for b,J in (('each story learns its own',None),('from List A',JA),('all equal',one)):
        r=[s.run(J=J,seed=q,detail=True) for q in (1,2)]; d=r[0][1]; c=pd.Series([C.NM[a[0]] for a in d['centre']]).value_counts(normalize=True).head(3)
        print(f"{which} ({len(X)} words), {n}, borders {b}: "+' '.join('x%.3g'%10**a[0] for a in r)+('' if off else f" | centre share {np.mean([a[2] for a in d['centre']]):.2f}, place "+', '.join(f'{k} {v:.2f}' for k,v in c.items())),flush=True)
