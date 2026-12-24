"""How faint a second migration would the direct test of a published map still see? Matched one-migration worlds with a share of forms carried by that map's two groups, kept by 80% (or, more eroded, 65%) of the group and leaked to 20% (35%). List A + S."""
import sys; sys.path.insert(0,'code'); import real_test as T,numpy as np; from real_test import K,NM,OUT,OPEN,V; from multiprocessing import Pool
def world(a):
    nm,th,kp,x,M,s=a; R=np.random.default_rng(s+int(1000*th)+int(100*kp)); x=x.copy(); z=np.array([v in OUT[nm] for v in NM],int); op=[NM.index(v) for v in OPEN[nm]]; z[op]=R.integers(0,2,len(op))
    for i in R.permutation(len(x))[:round(th*len(x))]:
        while True:
            y=z if R.random()<.5 else 1-z; c=(R.random(V)<np.where(y==1,kp,1-kp)).astype(int); k=(c*M[i]).sum()
            if 3<=k<=M[i].sum()-3: break
        x[i]=c
    return nm,th,kp,T.fixed(x,M,nm)[0]
if __name__=='__main__':
    n=30; W=T.worlds('AS',n,seed=78); S=[(nm,th,kp) for nm in ('Grierson','Southworth') for kp in (.8,.65) for th in (.05,.1,.15)]; real={nm:T.fixed(*T.data('AS')[:2],nm)[0] for nm in ('Grierson','Southworth')}
    with Pool(3) as p: r=p.map(world,[(*s,*W[i],i) for s in S for i in range(n)],chunksize=2)
    for s in S: b=np.array([x[3] for x in r if x[:3]==s]); print(f'{s[0]}, {s[1]:.0%} carried ({round(s[1]*77)} of 77 forms), kept {s[2]:.0%}: median {np.median(b):.2f}, passed 100: {(b>=2).sum()} of {n}, as low as the real value ({real[s[0]]:.2f}): {(b<=real[s[0]]).sum()} of {n}')
