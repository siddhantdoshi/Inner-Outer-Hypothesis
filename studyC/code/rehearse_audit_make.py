import sys,os,time; sys.path.insert(0,'code'); ARG=sys.argv[1:]; sys.argv=['x','none']
import numpy as np,slow_words as SW,history_v2 as N,history_gains as G,history_real as Q; from history_real import V,iu
A='data'; NG=32
# speed, mark : besides the author's three kinds
EXTRA=dict(inn=('f',1.,'k'),innrare=('f',1/3,'k'),fair15=(1.5,1.5,'k'),good=(1.5,.5,1.5),fastmark=('f','f',1.5),dream=(1/3,1/3,1.5)) # new words, copying (both against slow words), mark
def small(x):
    W=x.transpose(0,2,1); o=np.empty(W.shape,np.uint8)
    for i in range(len(W)): o[i]=np.unique(W[i],return_inverse=True)[1].reshape(W[i].shape)
    return o
def world(a):
    seed,strict=a; R=np.random.default_rng([seed,2026]); two=seed%2; m=1. if strict else 1.6
    for _ in range(60):
        r=N.find(R,two,N.TOL*m,p_king=.75,p_wave=0.)
        if r is None: return None
        c,x,E,t,_=r; q=SW.slow(R,c,t,SW.TOLS*m)
        if q is not None: break
    else: return None
    if c['late']>.3: return None
    y,Et,d=q; f,k=np.exp(R.uniform(np.log(2),np.log(4))),R.uniform(.8,1.4); o=[x[0],y[0]]
    for sp,mk in((f,k),(1.,1.5),(1/3,1.)): o.append(N.run(R,c,NG,d['s']*sp,min(t*mk,.97),(),d['a'],d['tidy'])[0])
    for im,cm,mk in EXTRA.values(): im,cm,mk=f if im=='f' else im,f if cm=='f' else cm,k if mk=='k' else mk; o.append(N.run(R,c,NG,d['s']*cm,min(t*mk,.97),(),d['a']*im/cm,d['tidy'])[0])
    return np.concatenate([small(z) for z in o]),[seed,two,t,c['late'],d['s'],f,k],c['z']
if __name__=='__main__':
    import multiprocessing as mp; a,n,strict=map(int,ARG); t0=time.time()
    with mp.Pool(4) as p: F=[r for r in p.imap_unordered(world,[(s,strict) for s in range(a,a+n)],chunksize=4) if r is not None]
    F.sort(key=lambda f:f[1][0]); np.savez(f'{A}/w_{a}.npz',W=np.stack([f[0] for f in F]),y=np.array([f[1] for f in F]),Z=np.stack([f[2] for f in F])); print(a,len(F),round(time.time()-t0),'s',flush=True)
