"""Is it unusual to find a few forms that fit a published map well? Best form and number of forms at 3x or better, real list A+S against 100 matched one-migration worlds."""
import sys; sys.path.insert(0,'code'); import real_test as T,numpy as np; from real_test import K,B,NM,OUT,OPEN; from multiprocessing import Pool; from scipy.special import logsumexp
def ratios(a):
    X,M=a; O=K.ordinary(X,M)[0]; X=X*M; S=X.sum(1); n=M.sum(1); out=[]
    for nm in OUT:
        op=[NM.index(v) for v in OPEN[nm]]; g=[]
        for r in range(2**len(op)):
            z=np.array([v in OUT[nm] for v in NM],int); z[op]=[r>>c&1 for c in range(len(op))]; k1,n1=X@z,M@z; n0=n-n1; k0=S-k1; g.append(np.logaddexp(B.T1[n1,k1]+B.T0[n0,k0],B.T1[n1,n1-k1]+B.T0[n0,n0-k0])-np.log(2))
        R=(logsumexp(g,0)-np.log(len(g))-O)/np.log(10); out.append((R.max(),(R>=.477).sum()))
    return out
if __name__=='__main__':
    with Pool(3) as p: W=T.pworlds('AS',100,0,p); w=np.array(p.map(ratios,W,chunksize=4))
    r=ratios(T.data('AS')[:2])
    for i,nm in enumerate(OUT): print(f'{nm}: best form x{10**r[i][0]:.0f} (a one-migration world does as well {(w[:,i,0]>=r[i][0]).sum()} times in 100); forms at 3x or better {r[i][1]} (as many or more {(w[:,i,1]>=r[i][1]).sum()} times in 100)')
