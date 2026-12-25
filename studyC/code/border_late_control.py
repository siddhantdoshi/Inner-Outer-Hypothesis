"""Control, added after the results of rules L1-L9: late loans cannot come from an early second migration, so the odds for two should stay low for them. If not, the odds react to something else.
Usage: border_late_control.py real | source (modern words, surveyed languages only) | twelve FIRST LAST (random twelves from list A: is 12 enough to raise the alarm?) | world FIRST LAST (one-migration worlds of the late words, spread between neighbours over List A's borders)"""
import sys,os; os.environ['GRAPH']='areas'; os.environ.setdefault('NODES','results/list_nodes.csv'); a=sys.argv[1:]; sys.argv=['x','null']; sys.path.insert(0,'code'); import numpy as np,border_late as B,split_total as SP,real_test as T,bayes_masked as K
X,M,_=B.words(); X=X*M; g=lambda r:r[0] if isinstance(r,tuple) else r; J={k:K.ordinary(*T.data(k)[:2])[1] for k in 'AC'}; J['equal']=np.ones(len(B.EA)); S={'34 late words':np.arange(34),'12 Grierson late words':np.arange(12)}
if a[0]=='real':
    for n,s in S.items():
        for b in ('own','A','C','equal'):
            O=K.ordinary(X[s],M[s])[0] if b=='own' else SP.given(X[s],M[s],J[b])[0]; r=[SP.total(X[s],M[s],O,q,sweeps=60,N=150,starts=2,detail=True) for q in range(2)]; p=np.mean([q[2] for q in r],0); print(f'{n}, borders {b}: x{np.mean([q[0] for q in r]):.3g} | other side from Hindi:',', '.join(f'{B.NM[i]} {p[i]:.2f}' for i in np.argsort(-p) if p[i]>=.5),flush=True)
elif a[0]=='source':
    import pandas as pd; d=pd.read_pickle('data/listc/raw_all.pkl'); sv=set(d[d.kind=='survey'].v); i=np.array([n in sv for n in B.NM]); s=np.arange(12,34)
    for n,N in (('22 modern late words, all languages',M[s]),('22 modern late words, 21 surveyed languages',M[s]*i)):
        k=((X[s]*N).sum(1)>=3)&(((1-X[s])*N).sum(1)>=3); Y,N=(X[s]*N)[k],N[k]
        for b in ('own','A','equal'): O=K.ordinary(Y,N)[0] if b=='own' else SP.given(Y,N,J[b])[0]; print(f'{n} ({len(Y)} words), borders {b}: x{g(SP.total(Y,N,O,0)):.3g}',flush=True)
elif a[0]=='twelve':
    x,m,_=T.data('A')
    for q in range(int(a[1]),int(a[2])): r=np.random.default_rng(q).choice(len(x),12,replace=False); print('twelve',q,'%.4g'%g(SP.total(x[r],m[r],SP.given(x[r],m[r],J['C'])[0],q)),flush=True)
else:
    import pandas as pd; d=pd.read_pickle('data/listc/raw_all.pkl'); sv=set(d[d.kind=='survey'].v); i=np.array([n in sv for n in B.NM]).astype(int); Z=[(X,M),(X[:12],M[:12])]; Y,N=X[12:]*i,M[12:]*i; k=(Y.sum(1)>=3)&((N-Y).sum(1)>=3); Z.append((Y[k],N[k])); D=[SP.how(x,m,J['A']) for x,m in Z]
    for q in range(int(a[1]),int(a[2])): print('late',q,*['%.4g'%g(SP.total(*w,SP.given(*w,J['A'])[0],q)) for (x,m),Q in zip(Z,D) for w in [SP.world(x,m,J['A'],Q,q)]],flush=True) # 34 words | 12 Grierson | modern, surveyed languages
