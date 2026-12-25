"""Rule S10: does List A show a shared line more strongly than the late loans? Random sets of List A forms, each given the gaps of the loans. Usage: centre_matched.py SET (all|grierson|surveyed) FIRST LAST"""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,numpy as np,pandas as pd
def loans(which):
    t=pd.read_csv('results/late_words.csv'); x=t[C.NM].values.astype(int); X,M=(x==1).astype(int),(x>=0).astype(int)
    if which=='grierson': X,M=X[:12],M[:12]
    if which=='surveyed': d=pd.read_pickle('data/listc/raw_all.pkl'); sv=set(d[d.kind=='survey'].v); i=np.array([n in sv for n in C.NM]).astype(int); X,M=X[12:]*i,M[12:]*i; k=(X.sum(1)>=3)&((M-X).sum(1)>=3); X,M=X[k],M[k]
    return X,M
def draw(X,M,G,seed):
    R=np.random.default_rng(seed); out=[];used=set()
    for g in R.permutation(len(G)):
        for f in R.permutation(len(X)):
            m=M[f]*G[g]; x=X[f]*m
            if f not in used and x.sum()>=3 and (m-x).sum()>=3: used.add(f); out.append((x,m)); break
    return np.array([o[0] for o in out]),np.array([o[1] for o in out])
if __name__=='__main__':
    which=sys.argv[1]; X,M,_=T.data('A'); LX,LM=loans(which)
    for s in range(int(sys.argv[2]),int(sys.argv[3])):
        x,m=(LX,LM) if s<0 else draw(X,M,LM,s); t=C.Test(x,m); u=C.Test(x,m,off=True); print(which,s,len(x),'%.3f %.3f %.3f'%(t.run(seed=s+50),t.run(J=np.ones(75),seed=s+50),u.run(seed=s+50)),flush=True)
