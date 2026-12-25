"""One migration or two, with hard borders AND a strong centre in both stories, each story learning its own borders. Rules S1-S9 of note 17.
Per form, relative to an ordinary history: term = (1-share)*[(1-kappa) + kappa*C(centre)] + share*R(line).  ONE has share = 0.
C(centre): the word spread out from the centre; its reach (1..30 languages) differs from word to word. R(line): the word follows the one line of the second migration.
Evidence for TWO against ONE at given borders: annealed particles (exact start), checked against split_total.py with the centre switched off."""
import os,sys; os.environ['GRAPH']='areas'; os.environ.setdefault('NODES','results/list_nodes.csv'); sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch,heapq,numba as nb; from scipy.special import logsumexp
import bayes_model as B,bayes_masked as K; from bayes_borders import BB,HH,logZ; from bayes_model import L,V,EA
NM=list(L.Name); TH=B.TH; _p=4*(1-TH)**3*np.gradient(TH); LW=np.log(_p/_p.sum()); BZ=.3; HI=NM.index('Hindi-Urdu'); NBH=(len(torch.unique(BB)),len(torch.unique(HH))); KM=pd.read_csv('results/border_late_scores.csv').distance_km.values.astype(float)
ADJ=[[j if i==a else i for i,j in EA.tolist() if a in (i,j)] for a in range(V)]; AD=np.full((V,max(map(len,ADJ))),-1); 
for a,x in enumerate(ADJ): AD[a,:len(x)]=x
class Ordinary:
    """ordinary history: borders (J), patchiness and frequency; forms can be weighted by how likely they are ordinary"""
    def __init__(s,X,M): s.fill=K.direct(X*M,M)
    def fit(s,w=None,init=None,sd=.8,steps=25,J=None):
        a=torch.zeros(len(EA),dtype=torch.double); wb=torch.zeros(NBH[0],dtype=torch.double); wh=torch.zeros(NBH[1],dtype=torch.double)
        if init is not None: a,wb,wh=[t.clone() for t in init]
        fix=None if J is None else torch.tensor(J).double(); P=[wb,wh]+([] if fix is not None else [a]); [t.requires_grad_(True) for t in P]; w=None if w is None else torch.tensor(w).double(); base=None if fix is None else s.fill(fix)-logZ(fix)[None]
        lw=lambda:(torch.log_softmax(wb,0)[:,None]+torch.log_softmax(wh,0)[None]).reshape(-1)[None]; ll=lambda:torch.logsumexp((base if base is not None else s.fill(torch.exp(a))-logZ(torch.exp(a))[None])+lw(),1); pr=lambda:-(a**2).sum()/(2*sd**2)*(fix is None)+torch.log_softmax(wb,0).sum()+torch.log_softmax(wh,0).sum()
        opt=torch.optim.LBFGS(P,lr=1,max_iter=steps,line_search_fn='strong_wolfe',tolerance_change=1e-4)
        def f(): opt.zero_grad(); l=-((ll()*w).sum() if w is not None else ll().sum())-pr(); l.backward(); return l
        opt.step(f)
        with torch.no_grad(): return ll().numpy().copy(),(torch.exp(a) if fix is None else fix).numpy().copy(),float(pr()),(a.detach(),wb.detach(),wh.detach())
def carried(X,M):
    """log chance of a form's map if it follows a line: [form, languages on side 1 that are known, of these with the word], for each choice of which side has the word"""
    X=X*M; F=len(X); S=X.sum(1); n=M.sum(1); a,b=np.meshgrid(np.arange(V+1),np.arange(V+1),indexing='ij'); A=np.full((F,V+1,V+1),-np.inf); C=A.copy()
    for f in range(F): ok=(b<=a)&(a<=n[f])&(S[f]-b>=0)&(S[f]-b<=n[f]-a); p,k=a[ok],b[ok]; A[f,p,k]=B.T1[p,k]+B.T0[n[f]-p,S[f]-k]-np.log(2); C[f,p,k]=B.T1[p,p-k]+B.T0[n[f]-p,n[f]-p-S[f]+k]-np.log(2)
    return A,C
def order(c,cost):
    d=np.full(V,np.inf); d[c]=0; q=[(0.,c)]; nb_=[[] for _ in range(V)]
    for (i,j),w in zip(EA.tolist(),cost): nb_[i].append((j,w)); nb_[j].append((i,w))
    while q:
        x,i=heapq.heappop(q)
        if x>d[i]: continue
        for j,w in nb_[i]:
            if x+w<d[j]: d[j]=x+w; heapq.heappush(q,(d[j],j))
    return np.argsort(d,kind='stable')
def centres(X,M,tab,J):
    """log C[form, centre]: average over reach (1..V-1) and over the two ways of measuring distance"""
    X=X*M; A,C=tab; F=len(X); f=np.arange(F)[:,None]; out=np.zeros((F,V))
    for c in range(V):
        r=[]
        for cost in (KM,KM/J): o=order(c,cost); n=np.cumsum(M[:,o],1)[:,:-1]; k=np.cumsum(X[:,o],1)[:,:-1]; r.append(np.logaddexp(A[f,n,k],C[f,n,k]))
        out[:,c]=logsumexp(np.concatenate(r,1),axis=1)-np.log(2*(V-1))
    return out
def configs(C,O,two=False,off=False):
    """every (centre, kappa): per-form factor relative to ordinary, and log prior. Two centres: the word comes from either, half each."""
    R=np.exp(C-O[:,None]); cs=[(c,c) for c in range(V)]+([(c,d) for c in range(V) for d in range(c)] if two else [])
    if off: return np.ones((1,len(O))),np.zeros(1),[(0,0,0.)]
    T=[];P=[];N=[]
    for c,d in cs:
        lp=(0 if not two else (np.log(.5) if c==d else np.log(.5)))-np.log(V if c==d else V*(V-1)/2)
        for i,k in enumerate(TH): T.append((1-k)+k*(R[:,c]+R[:,d])/2); P.append(lp+LW[i]); N.append((c,d,k))
    return np.array(T),np.array(P),N
@nb.njit(cache=True,fastmath=True)
def terms(nq,kq,t,b,Ra,Rb,can,rec,LR,z,F):
    s=0.;p=1.
    for f in range(F):
        if not can[f]: continue
        x=Ra[f,nq[f],kq[f]]; y=Rb[f,nq[f],kq[f]]
        for r in range(rec.shape[1]):
            i=rec[f,r]
            if i<0: break
            x*=LR[f,r,1] if z[i]==1 else LR[f,r,0]; y*=LR[f,r,0] if z[i]==1 else LR[f,r,1]
        p*=(1-t)+t*(x+y)/b[f]
        if f%6==5: s+=np.log(p); p=1.
    return s+np.log(p)
@nb.njit(cache=True,fastmath=True)
def anneal(X,M,Ra,Rb,Bq,lq,cq,can,rec,LR,AD,TH,LW,BZ,N,T,seed,sweeps):
    """returns log odds of TWO against ONE at these borders, and the final particles"""
    np.random.seed(seed); F,V=X.shape; Q=len(lq); z=np.zeros((N,V),np.int64); th=np.zeros(N,np.int64); q=np.zeros(N,np.int64); nq=np.zeros((N,F),np.int64); kq=np.zeros((N,F),np.int64); ll=np.zeros(N); cw=np.cumsum(np.exp(LW)); lB=np.zeros(Q)
    for a in range(Q):
        for f in range(F): lB[a]+=np.log(Bq[a,f])
    for a in range(N):
        u=(a+np.random.random())/N; q[a]=min(np.searchsorted(cq,u),Q-1); th[a]=min(np.searchsorted(cw,np.random.random()*cw[-1]),len(TH)-1)
        for i in range(V): z[a,i]=np.random.random()<.5
        for _ in range(40):
            for i in range(V):
                s=0
                for j in AD[i]:
                    if j<0: break
                    s+=2*z[a,j]-1
                z[a,i]=np.random.random()<1/(1+np.exp(-BZ*s))
        for f in range(F):
            for i in range(V):
                if z[a,i]: nq[a,f]+=M[f,i]; kq[a,f]+=X[f,i]
        ll[a]=terms(nq[a],kq[a],TH[th[a]],Bq[q[a]],Ra,Rb,can,rec,LR,z[a],F)
    tot=0.; b0=0.; n2=np.zeros(F,np.int64); k2=np.zeros(F,np.int64)
    for t in range(1,T+1):
        b=(t/T)**2; w=(b-b0)*ll; mx=w.max(); W=np.exp(w-mx); tot+=mx+np.log(W.mean()); W/=W.sum(); b0=b
        u=np.random.random(); c=0.; j=0; idx=np.zeros(N,np.int64); c=W[0]
        for a in range(N):
            v=(a+u)/N
            while v>c and j<N-1: j+=1; c+=W[j]
            idx[a]=j
        z=z[idx].copy(); th=th[idx].copy(); q=q[idx].copy(); nq=nq[idx].copy(); kq=kq[idx].copy(); ll=ll[idx].copy()
        for a in range(N):
            for _ in range(sweeps if t<T else 2*sweeps):
                for g in range(3): # share, centre
                    if g==0:
                        d=th[a]+(1 if np.random.random()<.5 else -1)
                        if 0<=d<len(TH):
                            l=terms(nq[a],kq[a],TH[d],Bq[q[a]],Ra,Rb,can,rec,LR,z[a],F)
                            if np.log(np.random.random())<b*(l-ll[a])+LW[d]-LW[th[a]]: th[a]=d; ll[a]=l
                    elif Q>1:
                        d=np.random.randint(Q) if g==1 else q[a]+(1 if np.random.random()<.5 else -1)
                        if 0<=d<Q:
                            l=terms(nq[a],kq[a],TH[th[a]],Bq[d],Ra,Rb,can,rec,LR,z[a],F)
                            if np.log(np.random.random())<b*(l-ll[a])+lB[d]-lB[q[a]]+lq[d]-lq[q[a]]: q[a]=d; ll[a]=l
                for i0 in range(V):
                    i=np.random.randint(V); d=1-2*z[a,i]; s=0
                    for f in range(F): n2[f]=nq[a,f]+d*M[f,i]; k2[f]=kq[a,f]+d*X[f,i]
                    for j in AD[i]:
                        if j<0: break
                        s+=2*z[a,j]-1
                    z[a,i]+=d; l=terms(n2,k2,TH[th[a]],Bq[q[a]],Ra,Rb,can,rec,LR,z[a],F)
                    if np.log(np.random.random())<b*(l-ll[a])+BZ*d*s: ll[a]=l; nq[a]=n2; kq[a]=k2
                    else: z[a,i]-=d
    return tot,z,th,q,nq,kq
class Test:
    def __init__(s,X,M,two=False,off=False,can=None,rec=None,LR=None):
        s.X,s.M=(X*M).astype(np.int64),M.astype(np.int64); s.F=len(X); s.ord=Ordinary(X,M); s.tab=carried(s.X,s.M); s.two,s.off=two,off; s.can=np.ones(s.F,bool) if can is None else can; s.rec=np.full((s.F,1),-1) if rec is None else rec; s.LR=np.ones((s.F,1,2)) if LR is None else LR
    def one(s,O,J):
        """evidence for ONE relative to all forms ordinary; chance of each centre setting"""
        C=centres(s.X,s.M,s.tab,J) if not s.off else np.zeros((s.F,V)); T,P,N=configs(C,O,s.two,s.off); l=np.log(T).sum(1)+P; e=logsumexp(l); w=np.exp(l-e); k=np.array([n[2] for n in N]); return e,w,T,P,N,((w*(1-k))@(1/T))
    def pair(s,O,J,N=600,T=30,seed=0,sweeps=1):
        e,w,Tq,P,cf,_=s.one(O,J); keep=np.argsort(-w)[:4000]; keep=np.sort(keep); g=lambda a:np.exp(np.clip(a-O[:,None,None],-700,60)); bf,z,th,q,n,k=anneal(s.X,s.M,g(s.tab[0]),g(s.tab[1]),Tq[keep],P[keep],np.cumsum(w[keep]/w[keep].sum()),s.can,s.rec,s.LR,AD,TH,LW,BZ,N,T,seed,sweeps)
        f=np.arange(s.F); Rl=g(s.tab[0])[f,n,k]+g(s.tab[1])[f,n,k]; B_=Tq[keep][q]; t=TH[th][:,None]*s.can[None]; mix=(1-t)*B_+t*Rl; mig=t*Rl/mix; kp=np.array([c[2] for c in cf])[keep][q][:,None]; return e,bf,dict(z=z,share=TH[th],mig=mig.mean(0),ordi=((1-t)*(1-kp)/mix).mean(0),centre=[cf[i] for i in keep[q]])
    def run(s,J=None,seed=0,its=4,N=600,T=30,final=(1500,60),detail=False):
        """J given: borders fixed from outside. Otherwise each story learns its own. Returns log10 odds for TWO"""
        if J is not None: O,J,_,_=s.ord.fit(J=J); e,bf,d=s.pair(O,J,*final,seed=seed); return (bf/np.log(10),d) if detail else bf/np.log(10)
        w=None; st=None
        for _ in range(1 if s.off else its): O,J,pr,st=s.ord.fit(w,st); e,_,_,_,_,w=s.one(O,J)
        v1=O.sum()+pr+e; w2=w; st2=st; best=None
        for i in range(its):
            O2,J2,pr2,st2=(O,J,pr,st) if i==0 else s.ord.fit(w2,st2); e2,bf,d=s.pair(O2,J2,N,T,seed+100*i); w2=d['ordi']; v=O2.sum()+pr2+e2+bf
            if best is None or v>best[0]: best=(v,O2,J2,pr2)
        _,O2,J2,pr2=best; e2,bf,d=s.pair(O2,J2,*final,seed=seed+999); v2=O2.sum()+pr2+e2+bf; d.update(J1=J,J2=J2); r=(v2-v1)/np.log(10); return (r,d) if detail else r
