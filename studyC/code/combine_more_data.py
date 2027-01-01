"""What if the genetic data were better? The rehearsal of combine_test.py again, with invented groups spread evenly over all 31 language areas: the same scatter, more groups.
combine_more_data.py GROUPS_PER_AREA"""
import sys; K=int(sys.argv[1]); sys.argv=['x','1500']; sys.path.insert(0,'code'); import numpy as np,combine_test as C; X=C.X; V=X.V; R=np.random.default_rng(0)
def dense(G,k):
    side=np.repeat(np.arange(V),k); n=len(side); cls=R.integers(0,4,n); far=X.J.km(X.LA[side],X.LO[side],34.8,72.4)/1000; B=np.c_[np.eye(4)[cls],far,far**2]; M=np.eye(n)-B@np.linalg.pinv(B); D=np.array([X.J.km(X.LA[side],X.LO[side],a,o) for a,o in zip(X.LA[side],X.LO[side])]); r=M@R.normal(0,G['sd'],n); return dict(side=side,M=M,r=r*G['sd']/r.std(),sd=G['sd'],chol=np.linalg.cholesky(np.exp(-D/250)+1e-5*np.eye(n)),cls=[np.flatnonzero(cls==c) for c in range(4)])
X.GEN,X.DAT=dense(X.GEN,K),dense(X.DAT,max(K//2,1)); X.GUESS={k:X.GUESS[k] for k in('fair','hopeful')}; save=C.pd.DataFrame.to_csv; C.pd.DataFrame.to_csv=lambda s,f,**k:save(s.assign(groups=K*V),f'results/combined_more_data_{K}.csv',**k); C.main(1500)
