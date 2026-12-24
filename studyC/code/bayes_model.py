"""One migration vs two, from presence/absence maps of many forms.
ONE:  every form has an ordinary history (kept, lost, spread, repeated). Its map is patchy but neighbours tend to agree: Ising model on the neighbour graph, strength and frequency unknown.
TWO:  a share theta of forms came with one of two groups. Those forms all follow the SAME hidden split of the languages (z), imperfectly: kept with probability ~0.8, leaked across with ~0.2. The split is not given; it is inferred.
Output: Bayes factor two:one, and for each language the probability that it belongs to the outer group."""
import numpy as np
from scipy.special import betaln,logsumexp
from bayes_graph import load
L,E=load(); V=len(L); EA=np.array(E); HI=list(L.Name).index('Hindi-Urdu')
TH=np.array([0,.01,.02,.04,.07,.11,.16,.22,.3,.4,.5,.62,.75,.9])
def logZ(b,h):
    F=[((i,),np.array([0.,h])) for i in range(V)]+[((i,j),np.array([[0,-b],[-b,0.]])) for i,j in E]; left=set(range(V))
    while left:
        nb={v:set().union(*[set(s) for s,_ in F if v in s]) for v in left}; v=min(left,key=lambda u:len(nb[u])); s=sorted(nb[v]); T=np.zeros((2,)*len(s)); keep=[]
        for q,t in F:
            if v in q: T=T+np.transpose(t,np.argsort(q)).reshape([2 if u in q else 1 for u in s])
            else: keep.append((q,t))
        F=keep+[(tuple(u for u in s if u!=v),logsumexp(T,axis=s.index(v)))]; left.remove(v)
    return float(sum(t for _,t in F))
BH=[(b,h) for b in (0,.3,.6,.9,1.2,1.5) for h in (-1.5,-1,-.5,0,.5,1,1.5)]
ZZ=[]
for b,h in BH: z=logZ(b,h); ZZ.append(z+np.log1p(-np.exp(np.logaddexp(0,h*V)-z)))
ZZ=np.array(ZZ)
def ordinary(X):
    cut=(X[:,EA[:,0]]!=X[:,EA[:,1]]).sum(1); S=X.sum(1); return logsumexp(np.array([-b*cut+h*S-z for (b,h),z in zip(BH,ZZ)]),axis=0)-np.log(len(BH))
def tab(a,b):
    T=np.full((V+1,V+1),-np.inf)
    for n in range(V+1): k=np.arange(n+1); T[n,:n+1]=betaln(a+k,b+n-k)-betaln(a,b)
    return T
T1,T0=tab(8,2),tab(2,8)
def group(k1,n1,S):
    n1=n1[:,None]; n0=V-n1; k0=S-k1; return np.logaddexp(T1[n1,k1]+T0[n0,k0],T1[n1,n1-k1]+T0[n0,n0-k0])-np.log(2)
def fit(X,N=250,sweeps=2,seed=0,bz=.3):
    R=np.random.default_rng(seed); X=X.astype(int); S=X.sum(1); O=ordinary(X); A=np.zeros((V,V)); 
    for i,j in E: A[i,j]=A[j,i]=1
    z=(R.random((N,V))<.5).astype(int); w=np.zeros(N); lev=[0.]; mem=[]
    def ll(k1,n1,t): return np.logaddexp(np.log1p(-t)+O,np.log(t)+group(k1,n1,S)).sum(1) if t>0 else np.full(len(n1),O.sum())
    def move(z,t,m):
        k1=z@X.T; n1=z.sum(1); cur=ll(k1,n1,t)
        for _ in range(m):
            for i in R.permutation(V):
                d=1-2*z[:,i]; k2=k1+d[:,None]*X[:,i]; n2=n1+d; new=ll(k2,n2,t); f=(2*z-1)@A[i]; dp=bz*d*f; a=np.log(R.random(N))<new-cur+dp; z[a,i]+=d[a]; k1[a]=k2[a]; n1[a]=n2[a]; cur[a]=new[a]
        return z,k1,n1
    z,k1,n1=move(z,0,6); tot=0.
    for t0,t in zip(TH[:-1],TH[1:]):
        inc=ll(k1,n1,t)-ll(k1,n1,t0); tot+=logsumexp(inc)-np.log(N); lev.append(tot); p=np.exp(inc-logsumexp(inc)); idx=np.searchsorted(np.cumsum(p),(R.random()+np.arange(N))/N).clip(max=N-1); z=z[idx].copy(); z,k1,n1=move(z,t,sweeps); y=np.where(z[:,[HI]]==1,1-z,z); mem.append(y.mean(0))
    lev=np.array(lev); pr=4*(1-TH)**3; d=np.gradient(TH); lw=lev+np.log(pr*d); lw-=np.log((pr*d).sum()); post=np.exp(lw-logsumexp(lw)); m=(post[1:,None]*np.array(mem)).sum(0)/post[1:].sum(); return logsumexp(lw)/np.log(10),(post*TH).sum(),m
