"""Two ways to ask 'one migration or two' of a set of word maps. Both learn borders, density and centre from the BORDER words only, and give one score from the TEST words.
trace(): follows words back in time (trace_model.py).   neighbour(): the older formula, adapted: a language's word depends on its neighbours' words today, plus a pull towards its side of a line.
A score is not odds. It becomes odds by asking how often invented histories of each kind give such a score (stage4.py).
Kept as it was run in the trial. An audit (28 December) found that the 12-step solution used below overstates sharing by 6 to 16 points; an accurate one did not find lines more often, and the method was not chosen (note 23)."""
import sys; sys.path.insert(0,'code'); import numpy as np,torch; torch.set_num_threads(1); import trace_model as T; from trace_model import V,EA; from history_worlds import CM,Z
U=np.triu_indices(V,1); ZR=Z[np.linspace(0,len(Z)-1,80).astype(int)]; B0=(ZR[:,:,None]!=ZR[:,None,:]).astype(float); TH=np.array([.1,.25,.45,.7]); sp=torch.nn.functional.softplus; D=torch.float64
def counts(X,K):
    k=K.astype(float); n=k.T@k; H=(X[:,:,None]==X[:,None,:])&K[:,:,None]&K[:,None,:]; return torch.tensor(n),torch.tensor(H.sum(0).astype(float))
def ll(P,n,s): P=P[...,U[0],U[1]].clamp(1e-4,1-1e-4); return (s[U]*torch.log(P)+(n-s)[U]*torch.log(1-P)).sum(-1)
def fit(loss,q,b,it):
    o=torch.optim.Adam([q,b],.12)
    for _ in range(it): o.zero_grad(); f=loss(q,b)+.5*(q**2).sum()+.5*(b**2).sum(); f.backward(); o.step()
    return q.detach(),b.detach()
NEARS=T.NEAR[CM].mean(0); LPt=torch.tensor(T.LP); Nt=torch.tensor(NEARS)
def pull(b): return torch.exp(sp(b[1]-.5)*.7*LPt)*(1+2*sp(b[2])*Nt)
def Crates(q,b): M=torch.zeros(V,V,dtype=D); e=torch.exp(.4+.7*b[0]+.75*q); M=M.index_put((T.I,T.JX),e).index_put((T.JX,T.I),e); return M*pull(b)[None]
def trace(Xb,Kb,Xt,Kt,c=25.,it=45,oracle=None):
    n,s=counts(Xb,Kb); q=torch.zeros(len(EA),dtype=D,requires_grad=True); b=torch.zeros(4,dtype=D,requires_grad=True); q,b=fit(lambda q,b:-ll(T.grow(Crates(q,b),torch.exp(-1.05+.45*b[3]),n=12)[0],n,s)/8,q,b,it)
    if oracle: q=torch.tensor((oracle['lj']-oracle['lj'].mean())/.75); b[0]=(oracle['lj'].mean()-.4)/.7 # the true borders: how much is lost by having to learn them?
    n,s=counts(Xt,Kt); C=Crates(q,b); L=float(torch.exp(-1.05+.45*b[3])); one=[];two=[]
    for r in (.25,.4,.6,.9): A,B=T.grow(C,L*r,B0,n=12); one.append(ll(A,n,s)); two.append(ll(A[None,None]-torch.tensor(TH)[:,None,None,None]*B[None],n,s))
    one,two=torch.stack(one),torch.stack(two); i=np.unravel_index(int(two.argmax()),two.shape); g=(torch.logsumexp(two.flatten()/c,0)-np.log(two.numel()))-(torch.logsumexp(one/c,0)-np.log(len(one))); return float(g),ZR[i[2]],q.numpy()
def onehot(X,K):
    """words used by two or more known languages, padded; a word nobody else uses counts as 'another'"""
    H=[]
    for x,k in zip(X,K): w,c=np.unique(x[k],return_counts=True); H.append([(x==a)&k for a in w[c>=2]])
    m=max(1,max(map(len,H))); O=np.zeros((len(X),V,m)); [O.__setitem__((i,slice(None),j),h) for i,a in enumerate(H) for j,h in enumerate(a)]; return torch.tensor(O),torch.tensor(np.array([[j<len(a) for j in range(m)] for a in H]))
def pseudo(F,h,O,ok,K):
    """log chance of every answer given the others: F = field for each word"""
    F=F.masked_fill(~ok[:,None],-1e9); a=torch.logsumexp(torch.cat([F,h.expand(*F.shape[:-1],1)],-1),-1); own=(F*O).sum(-1).masked_fill(~(O.sum(-1)>0),0)+h*(O.sum(-1)==0); return ((own-a)*K).sum((-1,-2))
def neighbour(Xb,Kb,Xt,Kt,c=1.,it=60):
    O,ok=onehot(Xb,Kb); K=torch.tensor(Kb.astype(float)); q=torch.zeros(len(EA),dtype=D,requires_grad=True); b=torch.zeros(4,dtype=D,requires_grad=True)
    f=lambda q,b,O:torch.einsum('ij,mjw->miw',Crates(q,b)*.6,O); q,b=fit(lambda q,b:-pseudo(f(q,b,O),b[3],O,ok,K),q,b,it)
    O,ok=onehot(Xt,Kt); K=torch.tensor(Kt.astype(float)); F=f(q,b,O); z=torch.tensor(ZR.astype(float)); same=z[:,:,None]*z[:,None]+(1-z[:,:,None])*(1-z[:,None]); same=same*(1-torch.eye(V,dtype=D)); opp=1-same-torch.eye(V,dtype=D); k=K; av=lambda S:torch.einsum('rij,mjw->rmiw',S,O)/torch.einsum('rij,mj->rmi',S,k).clamp(min=1)[...,None]; G=av(same)-av(opp)
    one=[];two=[]
    for s in (.5,.8,1.2):
        for h in (-1.5,0.,1.5): t=torch.tensor(h,dtype=D); one.append(pseudo(F*s,t,O,ok,K)); two.append(torch.stack([torch.stack([pseudo(F*s+g*G[r],t,O,ok,K) for r in range(len(ZR))]) for g in (.5,1.5,3.)]))
    one,two=torch.stack(one),torch.stack(two); i=np.unravel_index(int(two.argmax()),two.shape); g=(torch.logsumexp(two.flatten()/c,0)-np.log(two.numel()))-(torch.logsumexp(one/c,0)-np.log(len(one))); return float(g),ZR[i[2]],q.numpy()
