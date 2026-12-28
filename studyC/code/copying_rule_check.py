"""Invented 7x7 grid, no real words. (1) How long does an old line round the middle last if languages copy ONE neighbour
(Kauhanen) or follow the MAJORITY (our rule, Burridge)? (2) Does a densely populated middle make a shared border by itself?"""
import numpy as np
N=7; n=N*N; rng=np.random.default_rng(3)
xy=np.array([(i,j) for i in range(N) for j in range(N)])
A=(np.abs(xy[:,None]-xy[None]).sum(2)==1).astype(float); nb=[np.flatnonzero(a) for a in A]
mid=((xy>=2)&(xy<=4)).all(1); zeta=np.where(mid,1,-1)
E=[(i,j) for i in range(n) for j in nb[i] if i<j]; cross=np.array([mid[i]!=mid[j] for i,j in E]); inn=np.array([mid[i] and mid[j] for i,j in E]); E=np.array(E)
def run(s,T,rule,par,w=A,rec=False):
    W=len(s); s=s.copy(); out=[]; fl=0.
    for t in range(T):
        if rec: out.append((s[:,mid].mean()-s[:,~mid].mean())/2)
        for i in rng.integers(0,n,n):
            if rule=='maj': new=np.where(rng.random(W)<1/(1+np.exp(-par*(s@w[i]))),1,-1)
            else: new=np.where(rng.random(W)<par,rng.choice([-1,1],W),s[np.arange(W),rng.choice(nb[i],W)])
            fl+=(new!=s[:,i]).mean(); s[:,i]=new
    return s,np.array(out),fl/T/n
dens=lambda s:(s[:,E[:,0]]!=s[:,E[:,1]])
R=lambda W:rng.choice([-1,1],(W,n)).astype(float)
print('PART 1: changes per language until the old contrast is halved / down to a tenth')
for K in(.6,.9):
    s,_,f=run(R(1500),80,'maj',K); d=dens(s).mean()
    lo,hi=.001,.9
    for _ in range(8):
        m=(lo*hi)**.5; v,_,_=run(R(800),70,'one',m); lo,hi=(m,hi) if dens(v).mean()<d else (lo,m)
    m=(lo*hi)**.5; v,_,fv=run(R(1500),80,'one',m)
    st=np.tile(zeta,(2500,1)).astype(float); res=[]
    for rule,p,ff in(('maj',K,f),('one',m,fv)):
        c=run(st,90,rule,p,rec=True)[1]; h=[np.argmax(c<x) if (c<x).any() else np.inf for x in(.5,.1)]; res.append([round(x*ff,2) for x in h]+[ [int(q) for q in h]])
    print('K',K,'disagreement',round(d,3),'matched',round(dens(v).mean(),3),'| majority',res[0],'| one neighbour',res[1],flush=True)
print('PART 2: how often neighbours differ: across the edge of the middle / inside the middle / elsewhere')
for K in(.6,.9):
  for D in(1,3,10):
    rho=np.where(mid,D,1.); w=A*rho; w=w/w.sum(1,keepdims=True)*A.sum(1,keepdims=True)
    s,_,_=run(R(4000),120,'maj',K,w); d=dens(s).mean(0)
    print('K',K,'middle',D,'x denser:',round(d[cross].mean(),3),round(d[inn].mean(),3),round(d[~cross&~inn].mean(),3),'| middle agrees within itself (8+ of 9):',round((np.abs(s[:,mid].sum(1))>=7).mean(),2),flush=True)
