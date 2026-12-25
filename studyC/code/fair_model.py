"""Corrected comparison (note 18). Imports centre_model and replaces what was unequal.
F1: ordinary, centre and carried are all conditional on the same selection (at least 3 with, 3 without).
F2: laplace() charges both stories for tuning the borders. F4: both stories try the same starting borders."""
import sys; sys.path.insert(0,'code'); import numpy as np,torch,itertools,centre_model as C,bayes_borders as BO,bayes_model as B; from scipy.special import gammaln,logsumexp
V=C.V; EA=C.EA; BB,HH=C.BB,C.HH
_s=[()]+[(i,) for i in range(V)]+list(itertools.combinations(range(V),2)); LOW=np.zeros((len(_s),V)); 
for r,q in enumerate(_s): LOW[r,list(q)]=1
RARE=np.vstack([LOW,1-LOW]); _D=torch.tensor((RARE[:,EA[:,0]]!=RARE[:,EA[:,1]]).astype(float)); _S=torch.tensor(RARE.sum(1))
def logZfull(J): z=BO.logZ(J); c=torch.logaddexp(torch.zeros_like(HH),HH*V); return torch.logaddexp(z,c)
def logZsel(J):
    z=logZfull(J); r=torch.logsumexp(-BB[:,None]*(_D@J)[None]+HH[:,None]*_S[None],1); return z+torch.log1p(-torch.exp(torch.clamp(r-z,max=-1e-9)))
def lb(n): k=np.arange(n+1); return gammaln(n+1)-gammaln(k+1)-gammaln(n-k+1)
def selected():
    """log chance that a map following a line passes the selection: [languages known, of these on side 1]"""
    T=np.zeros((V+1,V+1))
    for n in range(6,V+1):
        for p in range(n+1):
            a=np.exp(B.T1[p,:p+1]+lb(p)); b=np.exp(B.T0[n-p,:n-p+1]+lb(n-p)); d=np.convolve(a,b); T[n,p]=np.log(max(d[3:n-2].sum(),1e-300))
    return T
SEL=selected(); _old=C.carried
def carried(X,M):
    A,Cc=_old(X,M); n=(M>0).sum(1); 
    for f in range(len(X)): A[f]-=SEL[n[f]][:,None]; Cc[f]-=SEL[n[f]][::1][[max(n[f]-p,0) for p in range(V+1)]][:,None]*0+np.array([SEL[n[f]][max(n[f]-p,0)] for p in range(V+1)])[:,None]
    return A,Cc
def switch(on=True): C.logZ=logZsel if on else BO.logZ; C.carried=carried if on else _old
def laplace(t,w,st,sd=.8):
    """minus half the log determinant of the information about the 75 log borders, prior included"""
    a,wb,wh=[x.clone() for x in st]; lw=(torch.log_softmax(wb,0)[:,None]+torch.log_softmax(wh,0)[None]).reshape(-1)[None]; w=torch.tensor(w).double()
    f=lambda a:-(torch.logsumexp(t.ord.fill(torch.exp(a))-C.logZ(torch.exp(a))[None]+lw,1)*w).sum()+(a**2).sum()/(2*sd**2)
    H=torch.autograd.functional.hessian(f,a); e=torch.linalg.eigvalsh((H+H.T)/2); return float(-.5*torch.log(torch.clamp(e*sd**2,min=1e-3)).sum())
def basin(t,J0,its=6,N=600,T=30,seed=0,final=(1500,50),two=True):
    """learn borders from the starting point J0; returns every attempt's (value for ONE, borders..) and best for TWO"""
    O,J,pr,st=t.ord.fit(J=J0); st=(torch.log(torch.tensor(J).double()),st[1],st[2]); pr=None; w=None; S2=st; one=[]
    for i in range(its):
        e,*_,w=t.one(O,J); O,J,pr,st=t.ord.fit(w,st,steps=40)
    e,*_,w=t.one(O,J); one=(O.sum()+pr+e,laplace(t,w,st),J,st,O)
    if not two: return one,None
    O,J,_,_=t.ord.fit(J=J0); st=S2; best=None
    for i in range(its):
        e,bf,d=t.pair(O,J,N,T,seed+i); O,J,pr,st=t.ord.fit(d['ordi'],st,steps=40)
    e,bf,d=t.pair(O,J,*final,seed=seed+77); return one,(O.sum()+pr+e+bf,laplace(t,d['ordi'],st),J,st,O,d)
def fair(t,starts,seed=0,tune=True,**k):
    """log10 odds for TWO, both stories learning their own borders from the same starts"""
    r=[basin(t,J,seed=seed+100*i,**k) for i,J in enumerate(starts)]; v=lambda x:x[0]+(x[1] if tune else 0); a=max((x[0] for x in r),key=v); b=max((x[1] for x in r),key=v); return (v(b)-v(a))/np.log(10),a,b,r
