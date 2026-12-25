"""The odds for TWO, computed more reliably than in real_test.py (2026-12-25). There, 400 random splits were moved step by step; single runs could miss narrow peaks or overweigh one.
Here the splits are divided in two: those the forms support strongly (score above CUT) are searched for and added up exactly; the rest are averaged over random splits drawn from the starting belief.
Usage: split_total.py lists | worlds KIND FIRST LAST
KIND (which borders are true in the invented one-migration worlds, and which the test is given):
  own    borders of the list itself, learnt from the invented list itself        (as published)
  shared both lists have the same true borders; the test learns them from the OTHER invented list
  apart  each list keeps its own true borders; the test still learns them from the OTHER invented list"""
import sys; sys.path.insert(0,'code'); import numpy as np,real_test as T,bayes_model as B,bayes_masked as K,split_peaks as S; from real_test import NM,EA,V; from scipy.special import logsumexp; from multiprocessing import Pool
def given(X,M,J,steps=60):
    """ordinary history with border difficulty given from outside; only how patchy and how common forms are is learnt"""
    import torch; from bayes_borders import BB,HH,logZ; J=torch.tensor(J).double(); base=K.direct(X,M)(J)-logZ(J)[None]; nb,nh=len(torch.unique(BB)),len(torch.unique(HH)); wb=torch.zeros(nb,dtype=torch.double,requires_grad=True); wh=torch.zeros(nh,dtype=torch.double,requires_grad=True); opt=torch.optim.Adam([wb,wh],lr=.16)
    lw=lambda:(torch.log_softmax(wb,0)[:,None]+torch.log_softmax(wh,0)[None]).reshape(-1); ll=lambda:torch.logsumexp(base+lw()[None],1)
    for _ in range(steps): opt.zero_grad(); l=-ll().sum()-torch.log_softmax(wb,0).sum()-torch.log_softmax(wh,0).sum(); l.backward(); opt.step()
    with torch.no_grad(): return ll().numpy(),J.numpy()
CUT=np.log(300.); HI=NM.index('Hindi-Urdu')
def prior(n,seed,N=4000,burn=60,gap=3):
    R=np.random.default_rng(seed); A=np.zeros((V,V)); A[EA[:,0],EA[:,1]]=A[EA[:,1],EA[:,0]]=1; z=(R.random((N,V))<.5).astype(int); out=[]
    for t in range(burn+gap*(n//N)):
        for i in range(V): z[:,i]=R.random(N)<1/(1+np.exp(-S.BZ*(2*z-1)@A[i]))
        if t>=burn and (t-burn)%gap==0: out.append(z.copy())
    return np.concatenate(out)
PZ=None
def total(X,M,O,seed=0,sweeps=30,N=120,starts=2,detail=False):
    """odds for TWO; part from peaks; chance of being on the other side from Hindi"""
    global PZ
    if PZ is None: PZ=prior(80000,12345)
    X_,G,FT=S.tables(X,M,O); sc=S.scorer(X_,M,FT); cut=lambda z:(z[:,EA[:,0]]!=z[:,EA[:,1]]).sum(1); Z0=B.logZ(S.BZ,0.); seen={}
    for s in range(starts): seen.update(S.search((X,M,O,1000*seed+s,sweeps,N)))
    low=np.concatenate([(lambda v,z:v+S.BZ*cut(z)+Z0)(sc(z)[0],z) for z in np.array_split(PZ,20)]); smooth=np.where(low<CUT,np.exp(low),0).mean()
    ks=list(seen); v=np.array([seen[k] for k in ks]) if ks else np.zeros(0); Z=np.array([np.frombuffer(k,int) for k in ks]) if ks else np.zeros((0,V),int); L=v+S.BZ*cut(Z)+Z0 if len(v) else v; hi=L>=CUT; peak=2*np.exp(v[hi]).sum()
    if not detail: return smooth+peak,peak
    Z=np.where(Z[:,[HI]]==1,1-Z,Z); w=np.exp(v[hi]); p=w@Z[hi]/w.sum() if hi.any() else np.full(V,np.nan); return smooth+peak,peak,p,Z[hi],v[hi]
def world(X,M,J,Q,seed,steps=6000):
    """one invented one-migration list with the same counts, gaps and given borders"""
    f=T.K.ordinary; T.K.ordinary=lambda *a,**k:(None,J,Q); d=T.data; T.data=lambda r:(X,M,None)
    try: return T.worlds('',1,seed=seed,anneal=steps//2,steps=steps)[0]
    finally: T.K.ordinary=f; T.data=d
def setup(kind):
    XA,MA,_=T.data('A'); XC,MC,_=T.data('C')
    if kind=='shared': JA=JC=K.ordinary(np.vstack([XA,XC]),np.vstack([MA,MC]))[1]
    else: JA,JC=K.ordinary(XA,MA)[1],K.ordinary(XC,MC)[1]
    return (XA,MA,JA,how(XA,MA,JA)),(XC,MC,JC,how(XC,MC,JC))
def how(X,M,J):
    """per form, how patchy and how common, given the borders"""
    import torch; from bayes_borders import BB,HH,logZ; b=(K.direct(X,M)(torch.tensor(J).double())-logZ(torch.tensor(J).double())[None]); lw=torch.zeros(1,len(BB),dtype=torch.double)
    for _ in range(60): q=torch.softmax(b+lw,1); lw=torch.log((q.sum(0)+1)/(len(b)+len(BB)))[None]
    return torch.softmax(b+lw,1).numpy()
def one(a):
    kind,s,P=a; (XA,MA,JA,QA),(XC,MC,JC,QC)=P; a,c=world(XA,MA,JA,QA,s),world(XC,MC,JC,QC,s+50000)
    if kind=='own': return s,total(*a,K.ordinary(*a)[0],s)[0],total(*c,K.ordinary(*c)[0],s)[0]
    return s,total(*a,given(*a,K.ordinary(*c)[1])[0],s)[0],total(*c,given(*c,K.ordinary(*a)[1])[0],s)[0]
def real(a):
    k,b,s=a; X,M,_=T.data(k); O=K.ordinary(X,M)[0] if b=='own' else given(X,M,np.ones(len(EA)) if b=='equal' else K.ordinary(*T.data(b)[:2])[1])[0]; return total(X,M,O,s,sweeps=60,N=150,starts=2,detail=True)
if __name__=='__main__':
    P=Pool(int(__import__('os').environ.get('PROCS',6)))
    if sys.argv[1]=='lists':
        j=[(k,b,s) for k,b in (('A','own'),('AS','own'),('C','own'),('A','C'),('AS','C'),('C','A'),('A','equal'),('C','equal'),('A21','own'),('C21','own')) for s in range(3)]; r=P.map(real,j,chunksize=1)
        for i in range(0,len(j),3):
            x=r[i:i+3]; t=[y[0] for y in x]; p=np.mean([y[2] for y in x],0); print(f'{j[i][0]}, borders {j[i][1]}: x{np.mean(t):.3g} ({min(t):.3g} to {max(t):.3g}), of it from peaks {np.mean([y[1] for y in x]):.3g}; other side from Hindi in the peaks:',', '.join(f'{NM[q]} {p[q]:.2f}' for q in np.argsort(-p) if p[q]>=.5),flush=True)
    else:
        kind,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); D=setup(kind)
        for s,x,y in P.imap_unordered(one,[(kind,s,D) for s in range(a,b)]): print(f'{kind} {s} {x:.4g} {y:.4g}',flush=True)
