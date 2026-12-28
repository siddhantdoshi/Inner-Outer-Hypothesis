"""The same word histories as history_wide.step, one event at a time and compiled. Exact: no time steps.
A word in language i changes at rate speed*v_i*(1+r_i): a new word with chance 1/(1+r_i), otherwise a copy of neighbour j in proportion to C_ij.
history_fast.py  compares it with the older stepped version"""
import sys,time; sys.path.insert(0,'code'); import numpy as np; from numba import njit
@njit(cache=True)
def go(seed,cumI,cumJ,q,lam,X,new):
    np.random.seed(seed); V=X.shape[1]
    for w in range(X.shape[0]):
        for _ in range(np.random.poisson(lam[w])):
            i=min(np.searchsorted(cumI,np.random.random()),V-1)
            if np.random.random()<q[i]: X[w,i]=new; new+=1
            else: X[w,i]=X[w,min(np.searchsorted(cumJ[i],np.random.random()),V-1)]
    return new
def step(R,C,v,L,sp,X,new):
    r=C.sum(1); tot=(1+r)*v; X=X.copy(); new=go(int(R.integers(2**31-1)),np.cumsum(tot)/tot.sum(),np.cumsum(C/np.maximum(r,1e-12)[:,None],1),1/(1+r),L*sp*tot.sum(),X,int(new)); return X,new
if __name__=='__main__':
    import history_wide as W,history_worlds as H; from trace_model import V,EA,NM; R=np.random.default_rng(5); n=6000; u=np.triu_indices(V,1)
    for d,k,L in ((.3,1.,.35),(1.,8.,.35),(.3,1.,.8)):
        C=H.rates(R.normal(np.log(1.5),.8,len(EA)),d,k,NM.index('Braj')); v=np.exp(.3*R.standard_normal(V)); sp=np.exp(R.normal(-.125,.5,n)); z=H.Z[40]; X0=np.zeros((n,V),int); X0[np.ix_(np.arange(n)<n//2,z)]=1; A=[];T=[]
        for f in (W.slow_step,step,step): t=time.time(); X,_=f(R,C,v,L,sp,X0,10); T.append(time.time()-t); A.append((X[:,:,None]==X[:,None]).mean(0)[u])
        print(f'density {d} centre {k} time {L}: stepped against exact, average gap {np.abs(A[0]-A[1]).mean():.4f} (two exact runs {np.abs(A[1]-A[2]).mean():.4f}), mean difference {(A[0]-A[1]).mean():+.4f}; seconds {T[0]:.2f} against {T[2]:.3f}')
