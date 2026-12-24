"""Same comparison, with a third state: unknown. Unknown cells are summed over in ONE and skipped in TWO, so they carry no evidence either way."""
import numpy as np,torch,bayes_model as B
from bayes_borders import PL,LAST,BB,HH,G,V,EA,logZ
from scipy.special import logsumexp
def clamped(J,X,M):
    F=len(X); big=1e6; x=torch.tensor(X).double(); m=torch.tensor(M).double(); T={}
    for i in range(V): T[i]=torch.stack([-(big*m[:,i]*x[:,i])[:,None].expand(F,G),HH[None]-(big*m[:,i]*(1-x[:,i]))[:,None]],2)
    W=-BB[:,None]*J[None]; o=torch.zeros_like(W)
    for k in range(len(EA)): T[V+k]=torch.stack([o[:,k],W[:,k],W[:,k],o[:,k]],1).reshape(1,G,2,2)
    for ax,use,n in PL:
        S=0
        for k,sh in use: t=T.pop(k); S=S+t.reshape(t.shape[0],G,*sh)
        T[n]=torch.logsumexp(S,ax+2)
    return sum(T[k].reshape(-1,G) for k in LAST)
def direct(X,M,most=11):
    """Same numbers as clamped(), much faster: with few unknown cells, list every way to fill them and add up. Forms with more unknowns still use clamped()."""
    u=V-M.sum(1); ea=torch.tensor(EA); parts=[]; slow=np.flatnonzero(u>most)
    for k in sorted(set(u[u<=most].tolist())):
        f=np.flatnonzero(u==k); c=(np.arange(2**k)[:,None]>>np.arange(k))&1; Y=np.repeat((X[f]*M[f])[:,None,:],2**k,1)
        for r,i in enumerate(f): Y[r][:,np.flatnonzero(M[i]==0)]=c
        Y=torch.tensor(Y); parts.append((f,(Y[...,ea[:,0]]!=Y[...,ea[:,1]]).double().reshape(-1,len(EA)),Y.sum(-1).double().reshape(-1),2**k))
    o=np.argsort(np.concatenate([p[0] for p in parts]+[slow]))
    def go(J):
        r=[torch.logsumexp(((D@J)[:,None]*-BB[None]+S[:,None]*HH[None]).reshape(len(f),n,G),1) for f,D,S,n in parts]
        if len(slow): r.append(clamped(J,X[slow],M[slow]))
        return torch.cat(r)[torch.tensor(o)]
    return go
def ordinary(X,M,steps=30,sd=.8,full=False):
    """Learnt from the forms themselves: border difficulty, how strongly forms follow neighbours (0 = scattered), and how common forms are. Before 2026-12-24 the last two were fixed and even, which made scattered data look like TWO."""
    a=torch.zeros(len(EA),dtype=torch.double,requires_grad=True); nb,nh=len(torch.unique(BB)),len(torch.unique(HH)); wb=torch.zeros(nb,dtype=torch.double,requires_grad=True); wh=torch.zeros(nh,dtype=torch.double,requires_grad=True); opt=torch.optim.Adam([a,wb,wh],lr=.16)
    fill=direct(X,M); lw=lambda:(torch.log_softmax(wb,0)[:,None]+torch.log_softmax(wh,0)[None]).reshape(-1)
    def ll(): J=torch.exp(a); return torch.logsumexp(fill(J)-logZ(J)[None]+lw()[None],1)
    for _ in range(steps): opt.zero_grad(); l=-ll().sum()+(a**2).sum()/(2*sd**2)-torch.log_softmax(wb,0).sum()-torch.log_softmax(wh,0).sum(); l.backward(); opt.step()
    with torch.no_grad():
        if full: J=torch.exp(a); return ll().numpy(),J.numpy(),torch.softmax(fill(J)-logZ(J)[None]+lw()[None],1).numpy() # last: per form, probability of each (b,h)
        return ll().numpy(),torch.exp(a).numpy()
def fit(X,M,N=250,sweeps=2,seed=0,bz=.3,sd=.8,even=False,OJ=None):
    """X: forms x varieties (1 has it, 0 uses something else); M: 1 known, 0 unknown. Returns log10 BF two:one, share carried, outer probability per variety, border difficulty, per-form log10 ratio."""
    R=np.random.default_rng(seed); M=M.astype(int); X=X.astype(int)*M; O,J=OJ or ordinary(X,M,sd=sd); S=X.sum(1); n=M.sum(1); TH=B.TH; A=np.zeros((V,V))
    for i,j in B.E: A[i,j]=A[j,i]=1
    def grp(k1,n1): n0=n-n1; k0=S-k1; return np.logaddexp(B.T1[n1,k1]+B.T0[n0,k0],B.T1[n1,n1-k1]+B.T0[n0,n0-k0])-np.log(2)
    F=len(X); a1,b1=np.meshgrid(np.arange(V+1),np.arange(V+1),indexing='ij'); GT=np.zeros((F,V+1,V+1)); W=V+1; off=np.arange(F)*W*W # look-up table [form, group size n1, count k1]: same numbers as computing them each time, faster
    for f in range(F): ok=(b1<=a1)&(a1<=n[f])&(S[f]-b1>=0)&(S[f]-b1<=n[f]-a1); p,k=a1[ok],b1[ok]; GT[f,p,k]=np.logaddexp(B.T1[p,k]+B.T0[n[f]-p,S[f]-k],B.T1[p,p-k]+B.T0[n[f]-p,n[f]-p-S[f]+k])-np.log(2)
    LT={}
    def ll(k1,n1,t):
        if t<=0: return np.full(len(k1),O.sum())
        if t not in LT: LT[t]=np.logaddexp(np.log1p(-t)+O[:,None,None],np.log(t)+GT).reshape(-1)
        return LT[t].take(off+n1*W+k1).sum(1)
    def move(z,t,m):
        k1=z@X.T; n1=z@M.T; cur=ll(k1,n1,t)
        for _ in range(m):
            for i in R.permutation(V):
                d=1-2*z[:,i]; k2=k1+d[:,None]*X[:,i]; n2=n1+d[:,None]*M[:,i]; new=ll(k2,n2,t); a=np.log(R.random(N))<new-cur+bz*d*((2*z-1)@A[i]); z[a,i]+=d[a]; k1[a]=k2[a]; n1[a]=n2[a]; cur[a]=new[a]
        return z,k1,n1
    z,k1,n1=move((R.random((N,V))<.5).astype(int),0,6); tot=0.; lev=[0.]; mem=[]; rf=[]
    for t0,t in zip(TH[:-1],TH[1:]):
        inc=ll(k1,n1,t)-ll(k1,n1,t0); tot+=logsumexp(inc)-np.log(N); lev.append(tot); p=np.exp(inc-logsumexp(inc)); z=z[np.searchsorted(np.cumsum(p),(R.random()+np.arange(N))/N).clip(max=N-1)].copy(); z,k1,n1=move(z,t,sweeps); mem.append(np.where(z[:,[B.HI]]==1,1-z,z).mean(0)); rf.append((logsumexp(grp(k1,n1),axis=0)-np.log(N)-O)/np.log(10))
    lev=np.array(lev); pr=np.ones(len(TH)) if even else 4*(1-TH)**3; d=np.gradient(TH); lw=lev+np.log(pr*d)-np.log((pr*d).sum()); q=np.exp(lw-logsumexp(lw)); u=q[1:,None]/q[1:].sum(); return logsumexp(lw)/np.log(10),(q*TH).sum(),(u*np.array(mem)).sum(0),J,(u*np.array(rf)).sum(0)
