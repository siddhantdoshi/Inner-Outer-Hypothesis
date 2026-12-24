"""Simulated histories with a known answer. Forms spread, are lost, or are repeated step by step along borders (percolation), which is NOT how the model describes them."""
import sys,time,numpy as np; sys.path.insert(0,'code'); from multiprocessing import Pool
import bayes_model as B,bayes_borders as BR; V,E,L=B.V,B.EA,B.L; XY=L[['lon','lat']].values
BORD=len(sys.argv)>2 and sys.argv[2]=='borders'
def comp(R,p,o,s):
    op=R.random(len(E))<p*s; x=np.zeros(V,int); x[o]=1
    while True:
        a=x[E[:,0]]|x[E[:,1]]; y=x.copy(); np.maximum.at(y,E[op,0],a[op]); np.maximum.at(y,E[op,1],a[op])
        if (y==x).all(): return x
        x=y
def plain(R,s):
    while True:
        k=R.random(); o=R.integers(V); x=comp(R,R.uniform(.25,.85),o,s)
        if .45<=k<.8: x=1-x
        if k>=.8: x=x|comp(R,R.uniform(.2,.6),R.integers(V),s)
        if 3<=x.sum()<=V-3: return x
def barriers(R,n):
    s=np.ones(len(E))
    for _ in range(n):
        a=R.uniform(0,np.pi); c=XY.mean(0)+R.normal(0,2.5,2); g=(XY-c)@np.array([np.cos(a),np.sin(a)])>0; s[g[E[:,0]]!=g[E[:,1]]]=.2
    return s
def ring(R):
    while True:
        c=np.array([79.5,26.8])+R.normal(0,1,2); d=np.hypot((XY[:,0]-c[0])/1.4,XY[:,1]-c[1]); z=(d>np.quantile(d,R.uniform(.35,.55))).astype(int)
        return z
def carried(R,z):
    while True:
        x=np.where(z==1,R.random(V)<.85,0).astype(int); a=R.random(len(E))<.1; y=x.copy(); np.maximum.at(y,E[a,0],x[E[a,1]]); np.maximum.at(y,E[a,1],x[E[a,0]])
        if R.random()<.5: y=1-y
        if 3<=y.sum()<=V-3: return y
def world(a):
    name,F,th,nb,pick,seed=a; R=np.random.default_rng(seed); z=ring(R); s=np.where(z[E[:,0]]!=z[E[:,1]],.2,1.) if nb==9 else barriers(R,nb) if nb else np.ones(len(E))
    if pick:
        X=np.array([plain(R,s) for _ in range(pick)]); sc=np.array([np.abs(np.corrcoef(x,z)[0,1]) for x in X]); X=X[np.argsort(-sc)[:F]]
    else: X=np.array([carried(R,z) if R.random()<th else plain(R,s) for _ in range(F)])
    if name.startswith('ONE + gaps'): miss=R.uniform(0,.5,V); X=X*(R.random(X.shape)>miss); X=X[(X.sum(1)>=3)&(X.sum(1)<=V-3)]
    bf,t,m=(BR.fit(X,seed=seed)[:3] if BORD else B.fit(X,seed=seed)); p,q=m[z==1],m[z==0]; auc=((p[:,None]>q).mean()+.5*(p[:,None]==q).mean()); return name,bf,t,max(auc,1-auc)
SC=[('ONE, 20 forms',20,0,0,0),('ONE, 100 forms',100,0,0,0),('ONE + shared barriers, 100',100,0,2,0),('ONE + barrier round middle, 100',100,0,9,0),('ONE, best-looking 20 of 300',20,0,0,300),('ONE, best-looking 60 of 300',60,0,0,300),('ONE + gaps in dictionaries, 100',100,0,0,0),
('TWO, 15% carried, 20 forms',20,.15,0,0),('TWO, 30% carried, 20 forms',20,.3,0,0),('TWO, 15% carried, 50 forms',50,.15,0,0),('TWO, 30% carried, 50 forms',50,.3,0,0),('TWO, 5% carried, 100 forms',100,.05,0,0),('TWO, 15% carried, 100 forms',100,.15,0,0),('TWO, 30% carried, 100 forms',100,.3,0,0)]
if __name__=='__main__':
    n=int(sys.argv[1]); t0=time.time(); J=[(*s,1000*i+k) for k in range(n) for i,s in enumerate(SC)]
    with Pool(7) as p: r=p.map(world,J,chunksize=2)
    print(f'{len(J)} worlds in {time.time()-t0:.0f}s'); print(f"{'true history':32s} median BF(two:one)   10-90% range          >10   >100  <1/3  | carried share est. | split recovered (AUC)")
    for s in SC:
        q=[x for x in r if x[0]==s[0]]; b=np.array([x[1] for x in q]); print(f"{s[0]:32s} 10^{np.median(b):6.1f}   10^{np.quantile(b,.1):6.1f} .. 10^{np.quantile(b,.9):6.1f}   {(b>1).mean():4.0%}  {(b>2).mean():4.0%}  {(b<-.477).mean():4.0%} |  {np.mean([x[2] for x in q]):.2f}  |  {np.mean([x[3] for x in q]):.2f}")
