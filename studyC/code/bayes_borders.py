"""ONE migration, strengthened: every border has its own difficulty, shared by all forms and learnt from the data (MAP). Exact partition function by variable elimination in torch.
Fitting it to the same forms it is judged on favours ONE, so any verdict for TWO is conservative.
b=0 (scattered form, neighbours need not agree) added 2026-12-24: without it, scrambled data favoured TWO by 10^17. Old grid: BGRID=.3,.6,.9,1.2,1.6"""
import numpy as np,torch,bayes_model as B
torch.set_num_threads(1); V,EA=B.V,B.EA; b=torch.tensor([float(x) for x in __import__('os').environ.get('BGRID','0,.3,.6,.9,1.2,1.6').split(',')]); hh=torch.tensor([-1.5,-.75,0,.75,1.5]); BB,HH=[t.reshape(-1).double() for t in torch.meshgrid(b,hh,indexing='ij')]; G=len(BB)
def plan():
    F=[(i,) for i in range(V)]+[tuple(e) for e in EA.tolist()]; ids=list(range(len(F))); left=set(range(V)); P=[]; n=len(F); live=dict(zip(ids,F))
    while left:
        nb={v:set().union(*[set(s) for s in live.values() if v in s]) for v in left}; v=min(left,key=lambda u:len(nb[u])); s=sorted(nb[v]); use=[(k,q) for k,q in live.items() if v in q]
        for k,_ in use: del live[k]
        out=tuple(u for u in s if u!=v); P.append((s.index(v),[(k,[2 if u in q else 1 for u in s]) for k,q in use],n)); live[n]=out; n+=1; left.remove(v)
    return P,list(live)
PL,LAST=plan()
def logZ(J):
    T={i:torch.stack([torch.zeros(G,dtype=torch.double),HH],1) for i in range(V)}; W=-BB[:,None]*J[None]; o=torch.zeros_like(W)
    for k in range(len(EA)): T[V+k]=torch.stack([o[:,k],W[:,k],W[:,k],o[:,k]],1).reshape(G,2,2)
    for ax,use,n in PL:
        S=0
        for k,sh in use: S=S+T.pop(k).reshape(G,*sh)
        T[n]=torch.logsumexp(S,ax+1)
    z=sum(T[k].reshape(G) for k in LAST); return z+torch.log1p(-torch.exp(torch.logaddexp(torch.zeros_like(z),HH*V)-z))
def ordinary_borders(X,steps=45,sd=.8):
    D=torch.tensor((X[:,EA[:,0]]!=X[:,EA[:,1]]).astype(float)); S=torch.tensor(X.sum(1).astype(float)); a=torch.zeros(len(EA),dtype=torch.double,requires_grad=True); opt=torch.optim.Adam([a],lr=.12)
    def ll(): J=torch.exp(a); return torch.logsumexp(-BB[:,None]*(D@J)[None]+HH[:,None]*S[None]-logZ(J)[:,None],0)-np.log(G)
    for _ in range(steps): opt.zero_grad(); loss=-ll().sum()+(a**2).sum()/(2*sd**2); loss.backward(); opt.step()
    with torch.no_grad(): return ll().numpy(),torch.exp(a).numpy()
def fit(X,seed=0,**k):
    O,J=ordinary_borders(X); old=B.ordinary; B.ordinary=lambda _:O
    try: r=B.fit(X,seed=seed,**k)
    finally: B.ordinary=old
    return (*r,J)
