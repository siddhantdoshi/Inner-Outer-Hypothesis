"""Rule L9 of note 16: the odds of note 14 with borders learnt from the late words only, and how high such odds go by accident.
Usage: border_late_odds.py real | world shared|different FIRST LAST  (one-migration worlds; the 34 late words are invented with the list's own borders, or with unrelated ones)"""
import sys,os; os.environ['GRAPH']='areas'; os.environ.setdefault('NODES','results/list_nodes.csv'); a=sys.argv[1:]; sys.argv=['x','null']; sys.path.insert(0,'code'); import numpy as np,border_late as B,split_total as SP,real_test as T,bayes_masked as K
X,M,_=B.words(); g=lambda r:r[0] if isinstance(r,tuple) else r
if a[0]=='real':
    for n,s in (('all 34 late words',X[:,0]>=0),('12 Grierson late words',np.arange(len(X))<12)):
        J=K.ordinary(X[s],M[s])[1]
        for k in ('A','AS','C'): x,m,_=T.data(k); O=SP.given(x,m,J)[0]; v=[SP.total(x,m,O,q,sweeps=60,N=150,starts=2,detail=True)[0] for q in range(3)]; print(f'{k}, borders from {n}: x{np.mean(v):.3g} ({min(v):.3g} to {max(v):.3g})',flush=True)
else:
    f=B.Fit(X,M); f.run(); D={}
    for k in 'AC': x,m,_=T.data(k); J=K.ordinary(x,m)[1]; D[k]=(x,m,J,SP.how(x,m,J))
    for s in range(int(a[2]),int(a[3])):
        o=[]
        for k in 'AC': x,m,J,Q=D[k]; w=SP.world(x,m,J,Q,s+(0 if k=='A' else 50000)); Y=B.invent(X,M,f.Q,J if a[1]=='shared' else B.borders('random',s),s); o.append(g(SP.total(*w,SP.given(*w,K.ordinary(Y*M,M)[1])[0],s)))
        print('world',a[1],s,*[f'{v:.4g}' for v in o],flush=True)
