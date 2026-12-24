"""What could the test have seen? One-migration worlds matched to the real list, with a known share of the forms replaced by forms carried by Grierson's two groups (kept 80%, leaked 20%). Same unknown cells as the real list."""
import sys; sys.path.insert(0,'code'); import real_test as T,numpy as np; from real_test import K,NM,OUT,OPEN,V; from multiprocessing import Pool
def world(a):
    run,th,x,M,s=a; R=np.random.default_rng(s); x=x.copy(); z=np.array([v in OUT['Grierson'] for v in NM],int); op=[NM.index(v) for v in OPEN['Grierson']]; z[op]=R.integers(0,2,len(op))
    for i in R.permutation(len(x))[:round(th*len(x))]:
        while True:
            y=z if R.random()<.5 else 1-z; c=(R.random(V)<np.where(y==1,.8,.2)).astype(int); k=(c*M[i]).sum()
            if 3<=k<=M[i].sum()-3: break
        x[i]=c
    O=K.ordinary(x,M); r=K.fit(x,M,N=T.N,seed=s,OJ=O); return run,th,r[0],T.fixed(x,M,'Grierson',O)[0]
if __name__=='__main__':
    n=20; J=[]
    for run in ('A','AS'):
        W=T.worlds(run,2*n,seed=77); J+=[(run,th,*W[n*(th>.2)+i],i) for th in (.15,.3) for i in range(n)]
    with Pool(3) as p: r=p.map(world,J,chunksize=1)
    for run in ('A','AS'):
        for th in (.15,.3):
            q=np.array([x[2:] for x in r if x[:2]==(run,th)]); print(f'{run}, {th:.0%} carried, {n} worlds: split searched for: median {np.median(q[:,0]):.2f}, passed 100: {(q[:,0]>=2).sum()}, below 1/3: {(q[:,0]<-.477).sum()}, at or below -0.5: {(q[:,0]<=-.5).sum()} | Grierson map given: median {np.median(q[:,1]):.2f}, passed 100: {(q[:,1]>=2).sum()}, below 1/3: {(q[:,1]<-.477).sum()}, at or below -0.95: {(q[:,1]<=-.95).sum()}')
