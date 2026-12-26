"""F3 of note 18: a carried word starts from the two groups and then has the same later history as any other word (neighbours, hard borders).
P(map | line z) ~ exp(-b * cut borders + sum over languages of (h + g*side)*has). b, h: as learnt for ordinary words. g = .7, 1.4, 2.2 (survival about 67, 80, 90% before neighbours act), equally likely.
Exact normalisation for every line by variable elimination; conditional on the selection rule (F1)."""
import sys; sys.path.insert(0,'code'); import numpy as np,numba as nb,torch,fair_model as F,centre_model as C
V=C.V; EA=C.EA; GG=np.array([.7,1.4,2.2]); KEEP=.98
def plan():
    adj=[set() for _ in range(V)]
    for i,j in EA.tolist(): adj[i].add(j); adj[j].add(i)
    left=set(range(V)); P=[]
    while left: v=min(left,key=lambda u:len(adj[u])); s=sorted(adj[v]); P.append((v,s)); left.remove(v); [adj[a].update(set(s)-{a}) or adj[a].discard(v) for a in s]; adj[v]=set()
    return P
PL=plan(); W=max(len(s) for _,s in PL); pos={v:i for i,(v,_) in enumerate(PL)}
VAR=np.array([v for v,_ in PL]); NS=np.array([len(s) for _,s in PL]); PAR=np.array([min((pos[u] for u in s),default=-1) for _,s in PL]); MAP=np.zeros((V,2**(W+1)),np.int64)
for i,(v,s) in enumerate(PL): # clique bits of parent: bit0 = its variable, then its separator
    p=PAR[i]
    if p>=0:
        cl=[PL[p][0]]+PL[p][1]
        for a in range(2**len(cl)): MAP[i,a]=sum(((a>>cl.index(u))&1)<<k for k,u in enumerate(s))
def edges(bJ):
    E=np.ones((V,2**(W+1)))
    for i,(v,s) in enumerate(PL):
        cl=[v]+s
        for k,(x,y) in enumerate(EA.tolist()):
            if v in (x,y) and pos[x if y==v else y]>i: q=cl.index(x if y==v else y); a=np.arange(2**len(cl)); E[i,a]*=np.where(((a&1)!=((a>>q)&1)),np.exp(-bJ[k]),1)
    return E
@nb.njit(cache=True,fastmath=True)
def zsel(E,ef,VAR,NS,PAR,MAP,R1,R2,R0,buf):
    n=len(VAR); buf[:]=1.
    for i in range(n):
        m=1<<NS[i]; w=ef[VAR[i]]; p=PAR[i]
        for a in range(m): t=E[i,2*a]*buf[i,2*a]+E[i,2*a+1]*buf[i,2*a+1]*w; buf[n+1,a]=t
        if p>=0:
            for a in range(1<<(NS[p]+1)): buf[p,a]*=buf[n+1,MAP[i,a]]
        else: Z=buf[n+1,0]
    P=1.
    for i in range(n): P*=ef[i]
    r=1.+P
    for i in range(n):
        r+=R1[i]*(ef[i]+P/ef[i])
        for j in range(i): x=ef[i]*ef[j]; r+=R2[i,j]*(x+P/x)
    return max(Z-r,1e-12*Z)
@nb.njit(cache=True,fastmath=True)
def carry(z,E,cb,ch,L0,q,un,kq,S,GG,VAR,NS,PAR,MAP,R1,R2,out,buf,ef):
    """out[f] = chance of map f if it follows line z, over its chance as an ordinary word"""
    F,n=S.shape[0],len(z); out[:]=0.
    for c in range(len(ch)):
        for g in GG:
            for o in (1.,-1.):
                up=np.exp(ch[c]+g*o); dn=np.exp(ch[c]-g*o)
                for i in range(n): ef[i]=up if z[i]==1 else dn
                lZ=np.log(zsel(E[c],ef,VAR,NS,PAR,MAP,R1[c],R2[c],0.,buf)); a1=np.exp(g*o)-1; a0=np.exp(-g*o)-1
                for f in range(F):
                    x=np.exp(L0[f,c]+g*o*(2*kq[f]-S[f])-lZ)
                    for r in range(un.shape[1]):
                        i=un[f,r]
                        if i<0: break
                        x*=1+q[f,r,c]*(a1 if z[i]==1 else a0)
                    out[f]+=x/(2*len(GG))
@nb.njit(cache=True,parallel=True,fastmath=True)
def anneal(X,E,cb,ch,L0,qu,un,S,GG,VAR,NS,PAR,MAP,R1,R2,Bq,lq,cq,rec,LR,AD,TH,LW,BZ,N,T,seed,W2):
    F,n=X.shape; Q=len(lq); z=np.zeros((N,n),np.int64); th=np.zeros(N,np.int64); q=np.zeros(N,np.int64); ll=np.zeros(N); R=np.zeros((N,F)); cw=np.cumsum(np.exp(LW)); lB=np.zeros(Q); tot=0.; b0=0.
    for a in range(Q): lB[a]=np.log(Bq[a]).sum()
    def_=0
    for t in range(0,T+1):
        b=(t/T)**2
        if t>0:
            w=(b-b0)*ll; mx=w.max(); w=np.exp(w-mx); tot+=mx+np.log(w.mean()); w/=w.sum(); np.random.seed(seed*1000+t); u=np.random.random(); idx=np.zeros(N,np.int64); j=0; c=w[0]
            for a in range(N):
                while (a+u)/N>c and j<N-1: j+=1; c+=w[j]
                idx[a]=j
            z=z[idx].copy(); th=th[idx].copy(); q=q[idx].copy(); ll=ll[idx].copy(); R=R[idx].copy()
        b0=b
        for a in nb.prange(N):
            np.random.seed(seed*1000003+t*10007+a); buf=np.ones((n+2,W2)); ef=np.ones(n); o=np.zeros(F); kq=np.zeros(F); zz=z[a].copy()
            if t==0:
                q[a]=min(np.searchsorted(cq,np.random.random()),Q-1); th[a]=min(np.searchsorted(cw,np.random.random()*cw[-1]),len(TH)-1)
                for i in range(n): zz[i]=np.random.random()<.5
                for _ in range(40):
                    for i in range(n):
                        s=0
                        for j in AD[i]:
                            if j<0: break
                            s+=2*zz[j]-1
                        zz[i]=np.random.random()<1/(1+np.exp(-BZ*s))
            for i in range(n):
                if zz[i]:
                    for f in range(F): kq[f]+=X[f,i]
            if t==0: carry(zz,E,cb,ch,L0,qu,un,kq,S,GG,VAR,NS,PAR,MAP,R1,R2,o,buf,ef); R[a]=o; ll[a]=np.log((1-TH[th[a]])+TH[th[a]]*R[a]/Bq[q[a]]).sum()
            else:
                for i0 in range(n):
                    i=np.random.randint(n); d=1-2*zz[i]; s=0
                    for j in AD[i]:
                        if j<0: break
                        s+=2*zz[j]-1
                    zz[i]+=d
                    for f in range(F): kq[f]+=d*X[f,i]
                    carry(zz,E,cb,ch,L0,qu,un,kq,S,GG,VAR,NS,PAR,MAP,R1,R2,o,buf,ef); l=np.log((1-TH[th[a]])+TH[th[a]]*o/Bq[q[a]]).sum()
                    if np.log(np.random.random())<b*(l-ll[a])+BZ*d*s: ll[a]=l; R[a]=o
                    else:
                        zz[i]-=d
                        for f in range(F): kq[f]-=d*X[f,i]
                    d=th[a]+(1 if np.random.random()<.5 else -1)
                    if 0<=d<len(TH):
                        l=np.log((1-TH[d])+TH[d]*R[a]/Bq[q[a]]).sum()
                        if np.log(np.random.random())<b*(l-ll[a])+LW[d]-LW[th[a]]: th[a]=d; ll[a]=l
                    if Q>1:
                        d=np.random.randint(Q); l=np.log((1-TH[th[a]])+TH[th[a]]*R[a]/Bq[d]).sum()
                        if np.log(np.random.random())<b*(l-ll[a])+lB[d]-lB[q[a]]+lq[d]-lq[q[a]]: q[a]=d; ll[a]=l
            z[a]=zz
    return tot,z,th,q,R
def prepare(t,O,J,st):
    """tables for carry(): cells (b,h) that matter for ordinary words, with their weights"""
    w=(torch.log_softmax(st[1],0)[:,None]+torch.log_softmax(st[2],0)[None]).reshape(-1).numpy(); fill=t.ord.fill(torch.tensor(J).double()).numpy(); use=np.argsort(-w); m=np.exp(w[use]).cumsum(); use=use[:int(np.searchsorted(m,KEEP))+1]; lw=w[use]-np.log(np.exp(w[use]).sum()); bb,hh=F.BB.numpy()[use],F.HH.numpy()[use]
    X,M=t.X,t.M; u=[np.flatnonzero(M[f]==0) for f in range(t.F)]; un=np.full((t.F,max(1,max(map(len,u)))+1),-1); q=np.zeros((*un.shape,len(use))); JJ=np.zeros((V,V)); JJ[EA[:,0],EA[:,1]]=J; JJ=JJ+JJ.T
    for f in range(t.F):
        for r,i in enumerate(u[f]): un[f,r]=i; q[f,r]=1/(1+np.exp(-(hh+bb*(JJ[i]*(2*X[f]-1)*M[f]).sum())))
    cut=JJ.sum(1); R1=np.exp(-bb[:,None]*cut[None]); R2=np.exp(-bb[:,None,None]*(cut[:,None]+cut[None]-2*JJ)[None]); return dict(E=np.array([edges(b*J) for b in bb]),cb=bb,ch=hh,L0=fill[:,use]+lw[None]-O[:,None],qu=q,un=un,S=(X*M).sum(1).astype(float),R1=R1,R2=R2)
def odds(t,O,J,st,N=300,T=25,seed=0):
    """log odds TWO:ONE at these borders, with carried words free to spread"""
    e,w,Tq,P,cf,_=t.one(O,J); keep=np.sort(np.argsort(-w)[:4000]); p=prepare(t,O,J,st); bf,z,th,q,R=anneal(t.X.astype(float),p['E'],p['cb'],p['ch'],p['L0'],p['qu'],p['un'],p['S'],GG,VAR,NS,PAR,MAP,p['R1'],p['R2'],Tq[keep],P[keep],np.cumsum(w[keep]/w[keep].sum()),t.rec,t.LR,C.AD,C.TH,C.LW,C.BZ,N,T,seed+1,2**(W+1))
    s=C.TH[th][:,None]; B=Tq[keep][q]; mix=(1-s)*B+s*R; kp=np.array([c[2] for c in cf])[keep][q][:,None]; return bf,dict(share=C.TH[th],z=z,mig=(s*R/mix).mean(0),ordi=((1-s)*(1-kp)/mix).mean(0))
# F5: centre words start from a ring and then spread like any other word
@nb.njit(cache=True,parallel=True,fastmath=True)
def many(Zs,X,E,cb,ch,L0,qu,un,S,GG,VAR,NS,PAR,MAP,R1,R2,W2):
    n=X.shape[1]; out=np.zeros((len(Zs),X.shape[0]))
    for r in nb.prange(len(Zs)):
        o=np.zeros(X.shape[0]); carry(Zs[r],E,cb,ch,L0,qu,un,X@Zs[r].astype(np.float64),S,GG,VAR,NS,PAR,MAP,R1,R2,o,np.ones((n+2,W2)),np.ones(n)); out[r]=o
    return out
NOW={}
def centres(X,M,tab,J):
    """replaces centre_model.centres: log chance per form and centre, averaged over reach and the two distances"""
    t,O,st=NOW['t'],NOW['O'],NOW['st']; p=prepare(t,O,J,st); Zs=np.zeros((V*2*(V-1),V),np.int64); r=0
    for c in range(V):
        for cost in (C.KM,C.KM/J):
            o=C.order(c,cost)
            for k in range(1,V): Zs[r,o[:k]]=1; r+=1
    R=many(Zs,t.X.astype(float),p['E'],p['cb'],p['ch'],p['L0'],p['qu'],p['un'],p['S'],GG,VAR,NS,PAR,MAP,p['R1'],p['R2'],2**(W+1)).reshape(V,2*(V-1),-1).mean(1); return np.log(np.maximum(R.T,1e-300))+O[:,None]
_one=C.Test.one; _fit=C.Ordinary.fit
def fit(s,*a,**k): r=_fit(s,*a,**k); s.last=(r[0],r[3]); return r
def one(s,O,J): NOW.update(t=s,O=O,st=s.ord.last[1]); return _one(s,O,J)
def ring(on=True): C.centres=centres if on else CENTRES; C.Test.one=one; C.Ordinary.fit=fit
CENTRES=C.centres
# F6: charge for tuning the borders, with carried words counted by their own formula
_M=[torch.tensor(np.array([[((a&1)!=((a>>([v]+q).index(EA[k][0] if EA[k][1]==v else EA[k][1]))&1)) if (v in EA[k] and pos[EA[k][0] if EA[k][1]==v else EA[k][1]]>i) else False for k in range(len(EA))] for a in range(2**(len(q)+1))]).astype(float)) for i,(v,q) in enumerate(PL)]
def lognorm(J,b,f):
    """log normaliser, differentiable in J. b: [batch], f: field [batch, languages]"""
    buf=[torch.zeros(len(b),2**(len(q)+1),dtype=torch.double) for _,q in PL]
    for i,(v,q) in enumerate(PL):
        e=buf[i]-b[:,None]*(_M[i]@J)[None]; r=torch.logaddexp(e[:,0::2],e[:,1::2]+f[:,v][:,None])
        if PAR[i]>=0: buf[PAR[i]]=buf[PAR[i]]+r[:,torch.tensor(MAP[i,:2**(NS[PAR[i]]+1)])]
        else: out=r[:,0]
    return out
def charge(t,st,d=None,K=4,sd=.8):
    """minus half the log determinant of the information on the 75 log borders; d: the two story's result, or None for one"""
    a0,wb,wh=[x.clone().detach() for x in st]; lw=(torch.log_softmax(wb,0)[:,None]+torch.log_softmax(wh,0)[None]).reshape(-1); mig=np.zeros(t.F) if d is None else d['mig']; wo=torch.tensor(1-mig).double(); wm=torch.tensor(mig).double(); use=torch.argsort(-lw); use=use[:int(np.searchsorted(torch.exp(lw[use]).cumsum(0).numpy(),.98))+1]; parts=[]
    if d is not None:
        X=torch.tensor(t.X).double(); S=X.sum(1); go=torch.tensor([g*o for g in GG for o in (1,-1)]).double(); nc=len(use); bb=F.BB[use].repeat_interleave(len(go)); hh=F.HH[use].repeat_interleave(len(go)); gg=go.repeat(nc)
        for r in np.linspace(0,len(d['z'])-1,K).astype(int): z=torch.tensor(d['z'][r]).double(); parts.append((hh[:,None]+gg[:,None]*(2*z-1)[None],gg[None]*(2*(X@z)-S)[:,None]))
    def f(a):
        J=torch.exp(a); fl=t.ord.fill(J); l=(torch.logsumexp(fl-C.logZ(J)[None]+lw[None],1)*wo).sum()
        for fld,tilt in parts: l=l+(torch.logsumexp((fl[:,use]+lw[use][None]).repeat_interleave(2*len(GG),1)+tilt-lognorm(J,bb,fld)[None],1)*wm).sum()/K
        return -l+(a**2).sum()/(2*sd**2)
    H=torch.autograd.functional.hessian(f,a0); e=torch.linalg.eigvalsh((H+H.T)/2); return float(-.5*torch.log(torch.clamp(e*sd**2,min=1e-3)).sum())
def whole(t,J0,seed=0,its=3,N=120,T_=16,final=(250,22)):
    """each story learns its own borders from J0. log10 odds for TWO: with the full charge, with no charge, with the old F2 charge"""
    o,_=F.basin(t,J0,its=its+1,two=False); O,J,_,st=t.ord.fit(J=J0); st=(torch.log(torch.tensor(J).double()),st[1],st[2])
    for i in range(its): bf,d=odds(t,O,J,st,N,T_,seed+i); O,J,pr,st=t.ord.fit(1-d['mig'],st,steps=40)
    e,*_=t.one(O,J); bf,d=odds(t,O,J,st,*final,seed+9); raw=O.sum()+pr+e+bf-o[0]; d['J']=J; return (raw+charge(t,st,d)-charge(t,o[3]))/np.log(10),raw/np.log(10),(raw+F.laplace(t,d['ordi'],st)-o[1])/np.log(10),d
if __name__=='__main__': # exactness check by brute force on small numbers: the normaliser against direct sampling of the g=0 case and of one field case
    import time,real_test as TT,bayes_masked as K; print('width',W,'steps',V); F.switch(True); X,M,_=TT.data('A'); t=C.Test(X,M); O,J,pr,st=t.ord.fit(); p=prepare(t,O,J,st); print('cells',len(p['ch']),'weights kept')
    buf=np.ones((V+2,2**(W+1))); lz=F.logZsel(torch.tensor(J).double()).numpy(); BBn,HHn=F.BB.numpy(),F.HH.numpy()
    print('normaliser agrees with the old code at zero field:',max(abs(np.log(zsel(p['E'][c],np.full(V,np.exp(p['ch'][c])),VAR,NS,PAR,MAP,p['R1'][c],p['R2'][c],0.,buf))-lz[np.flatnonzero((BBn==p['cb'][c])&(HHn==p['ch'][c]))[0]]) for c in range(len(p['ch']))))
    a=time.time(); r=odds(t,O,J,st,N=60,T=3); print('compile',round(time.time()-a)); a=time.time(); r=odds(t,O,J,st,N=60,T=10); a=time.time()-a; print('60 x 10:',round(a,1),'s'); print('x%.3g'%np.exp(r[0]),r[1]['share'].mean())
