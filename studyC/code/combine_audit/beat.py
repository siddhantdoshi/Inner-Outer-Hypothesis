"""independent, stronger combined test. beat.py M DRAWS"""
import sys,os,time; sys.path.insert(0,'code'); M_,DR=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['x','none']
import numpy as np,pandas as pd,torch,combine_test as C; from torch import nn
X,T,V,DEV=C.X,C.T,C.V,C.DEV; t0=time.time(); say=lambda *a:print(*a,round(time.time()-t0),'s',flush=True)
W,y,Z,K=C.load(); Z,K=Z.astype(bool),K.astype(bool); two=y[:,1]==1; strict=y[:,0]>=7_500_000; te=np.flatnonzero(strict); al=np.random.default_rng(1).permutation(np.flatnonzero(~strict)); NF=3; fold=np.full(len(y),-1); fold[al]=np.arange(len(al))%NF
R=np.random.default_rng(2)
import history_v2 as N
small=[]
while len(small)<4000: small.append(N.grow(R,int(R.integers(2,16))))
src=Z[al][two[al]]; Lb=src[R.integers(len(src),size=M_)]; pool=np.concatenate([src[R.integers(len(src),size=1500)],np.array(small)])
fz=T(C.F.score(torch.load('data/a2_main.pt',weights_only=False)['frozen'],W)); wl=[C.weights(Lb[a:a+300]) for a in range(0,M_,300)]
# direct reader of pair tables
I,J=C.iu; Pn=C.P; S_=src[R.integers(len(src),size=600)]; ss=(S_[:,I]==S_[:,J]).astype(float); cw=ss/ss.sum(1,keepdims=True)-(1-ss)/(1-ss).sum(1,keepdims=True)
def direct(tr):
    one=tr[~two[tr]][:3000]; A,c=C.tables(W[one]); o=[fz[:,None].cpu().numpy()]; 
    A,_=C.tables(W,c); con=T(cw.T); F=torch.cat([fz[:,None]]+[A[0],A[2]]+[a@con*3 for a in A[:3]],1)
    m=C.teach(F[tr],T(two[tr]),torch.ones(len(tr),device=DEV),n=3,ep=10,h=192,drop=.4); return torch.cat([m(F[a:a+4000]) for a in range(0,len(F),4000)])
ds=torch.zeros(len(y),device=DEV); w=np.zeros((len(y),M_),np.float32); models=[]
for f in range(NF):
    tr=al[fold[al]!=f]; h_=al[fold[al]==f]; ix=np.r_[h_,te]; q=direct(tr); ds[h_]=q[h_]; ds[te]+=q[te]/NF
    A,c=C.tables(W[tr][:3000][~two[tr][:3000]]); A,_=C.tables(W,c); s2=Z[tr][two[tr]]; p=tr[two[tr]]; n=np.repeat(tr[~two[tr]],6); h=np.r_[p,n]; L=np.r_[Z[p],s2[R.integers(len(s2),size=len(n))]]; F=[]
    for a in range(0,len(h),2000): i=torch.tensor(h[a:a+2000]).to(DEV); ww,k=C.weights(L[a:a+2000]); F.append(C.feats([x[i] for x in A],fz[i],ww,k,False))
    word=C.teach(torch.cat(F),T(two[h]),T(np.where(two[h],1,1/6)*1.)); models.append((word,c))
    for a in range(0,len(ix),100):
        i=torch.tensor(ix[a:a+100]).to(DEV); r=torch.cat([word(C.feats([x[i] for x in A],fz[i],ww,k,True)) for ww,k in wl],1).cpu().numpy(); b=ix[a:a+100]; w[b]+=np.where(strict[b][:,None],r/NF,r)
    say('fold',f)
def atline(ix,G):
    o=torch.zeros(len(ix),device=DEV)
    for f,(word,c) in enumerate(models):
        u=np.flatnonzero((fold[ix]==f)|strict[ix]); 
        for a in range(0,len(u),2000):
            v=u[a:a+2000]; A,_=C.tables(W[ix[v]],c); ww,k=C.weights(G[v]); r=word(C.feats(A,fz[torch.tensor(ix[v]).to(DEV)],ww,k,False)); o[torch.tensor(v).to(DEV)]+=r*T(np.where(strict[ix[v]],1/NF,1.))
    return o
# outside evidence: generalised least squares with class scatter, closeness and look-alikes in the noise
ps=pool*1.; ks=K[al][K[al].any(2)]*1.; Euu=lambda a:(a.T@a)/len(a)
PAR=dict(poor=(1/3,2.,1.,6.,4.,.25,.25),fair=(2/3,3.3,1.3,12.,6.,.5,.15),hopeful=(1.,6.,1.5,20.,6.,1.,.05),broad=(.6,4.,2.2,13.,7.5,.55,.16))
def prep(G,lu,lk):
    d=G['d']; far=X.J.km(d.lat,d.lon,34.8,72.4).values/1000; B=np.c_[pd.get_dummies(d.cls).values.astype(float),far,far**2]; s2=np.zeros(len(d))
    for i in G['cls']: s2[i]=(G['r'][i]**2).mean()
    Kc=G['chol']@G['chol'].T; sd=G['side']; Sg=.85*np.diag(s2)+.15*G['sd']**2*Kc+lu*Euu(ps)[np.ix_(sd,sd)]+lk*Euu(ks)[np.ix_(sd,sd)]; Q=np.linalg.inv(Sg); return Q-Q@B@np.linalg.inv(B.T@Q@B)@B.T@Q
PG=prep(X.GEN,.3*(3.3**2+1.3**2)+.5*9,1.85/3*4); PD=prep(X.DAT,.3*100,1.85/3*64); print('class sd',{c:round(float((X.GEN['r'][X.GEN['d'].cls.values==c]**2).mean()**.5),2) for c in X.GEN['d'].cls.unique()})
PT=T(pool[np.random.default_rng(3).permutation(len(pool))[:2000]]*2-1.)
class Ext:
    def __init__(s,L):
        L=L.astype(float); s.S=T(L*2-1); s.p=PT; s.n=len(L); s.g=[]
        for G,Pm in((X.GEN,PG),(X.DAT,PD)): a=L[:,G['side']]; s.g.append((T(a@Pm),T(((a@Pm)*a).sum(1))))
    def jump(s,yy,k,m,tau,pair):
        aP,Inf=s.g[k]; sc=(yy*aP).sum(1) if pair else yy@aP.T; o=[]
        for sg in(-1,1): o.append(-.5*torch.log(1+Inf*tau**2)+.5*(sc+sg*m/tau**2)**2/(Inf+1/tau**2)-.5*m*m/tau**2)
        return torch.logaddexp(*o)-np.log(2)
    def culture(s,Cu,e,pair,base=[None]):
        n=(Cu!=0).sum(2,keepdim=True); f=lambda r,n,e:torch.logaddexp(r*np.log(1-e)+(n-r)*np.log(e),(n-r)*np.log(1-e)+r*np.log(e))-np.log(2); nul=s.null(Cu,f) if True else 0
        a=torch.einsum('hcv,hv->hc',Cu,s.S)[...,None] if pair else Cu@s.S.T; l=f((n+a)/2,n,e)-nul[...,None]; l=torch.logsumexp(l,1)-np.log(X.NC); return l[:,0] if pair else l
    def null(s,Cu,f):
        if s.nl is None: n=(Cu!=0).sum(2,keepdim=True); r=(n+Cu@s.p.T)/2; s.nl=torch.logsumexp(f(r,n,.05),2)-np.log(s.p.shape[0])
        return s.nl
    def all(s,E,pair=False):
        s.nl=None; Cu,g,t=E; o={}; la=lambda p,l:torch.logaddexp(torch.full_like(l,np.log(max(1-p,1e-4))),l+np.log(p))
        for k,(pj,mj,sj,md,sd,pc,e) in PAR.items():
            jg,jt=s.jump(g,0,mj,sj,pair),s.jump(t,1,md,sd,pair); o[k]=(la(pj,jg+jt),la(pc,s.culture(Cu,e,pair)))
        return o
ex=Ext(Lb); lse=C.lse
def feats(ix,E):
    o=[]
    for a in range(0,len(ix),250):
        s=ix[a:a+250]; ww=T(w[s]); e=ex.all([T(q[a:a+250]) for q in E]); f=[fz[s],ds[s],lse(ww),ww.max(1)[0]]
        for k,(G_,c_) in e.items(): f+=[lse(ww+G_+c_),lse(ww+G_)]+([lse(ww+c_),lse(G_+c_),lse(G_),lse(c_),(ww+G_+c_).max(1)[0]])
        o.append(torch.stack(f,1))
    return torch.cat(o)
src_te=src
def given(ix,seed): r=np.random.default_rng(seed); G=Z[ix].copy(); n=np.flatnonzero(~two[ix]); G[n]=src[r.integers(len(src),size=len(n))]; return G
def told(ix,E,G,at):
    o=[]
    for a in range(0,len(ix),500):
        s=slice(a,a+500); e=Ext(G[s]).all([T(q[s]) for q in E],True); f=[fz[ix[s]],ds[ix[s]],at[s]]
        for k,(G_,c_) in e.items(): f+=[G_,c_]
        o.append(torch.stack(f,1))
    return torch.cat(o)
t=two[te]; L20=np.log(20); rows=[]
from sklearn.linear_model import LogisticRegression as LR
Yt=T(two[al]); kw=dict(n=4,ep=8,h=64,drop=.1)
def tell(nm,guess,look,S,cal=None):
    o=[]
    for s in S:
        r=pd.Series(s).rank().values; n=t.sum(); o.append([(r[t].sum()-n*(n+1)/2)/n/(~t).sum(),(s[t]>L20).mean(),(s[~t]>L20).mean(),(s[t]>np.quantile(s[~t],.99)).mean(),(s[~t]<-L20).mean(),(s[t]<-L20).mean()])
    al_=np.concatenate(S); tt=np.tile(t,len(S)); hid=np.tile(np.arange(len(t))%5,len(S)); c=np.zeros(len(al_))
    for q in range(5): h=hid!=q; c[~h]=LR(C=10).fit(al_[h,None],tt[h]).decision_function(al_[~h,None])
    o=np.mean(o,0); rows.append((nm,guess,look,*o.round(4),round((c[tt]>L20).mean(),4),round((c[~tt]>L20).mean(),4))); print(*rows[-1],flush=True)
if __name__=='__main__':
    # words only
    b=torch.stack([fz,ds],1); 
    def wf(ix): return torch.cat([torch.cat([b[ix[a:a+500]],torch.stack([lse(T(w[ix[a:a+500]])),T(w[ix[a:a+500]]).max(1)[0]],1)],1) for a in range(0,len(ix),500)])
    print('name guess look auc yes false yes@1%false clearno falseno | recalibrated yes false'); m=C.teach(wf(al),Yt,torch.ones(len(al),device=DEV),**kw); tell('words','-',1,[m(wf(te)).cpu().numpy()]); tell('frozen','-',1,[fz[te].cpu().numpy()]); tell('direct','-',1,[ds[te].cpu().numpy()])
    inv=lambda ix,g,l,s:C.invent(ix,y,Z,K,pool,g,l,s); gt=given(te,22); at_te=atline(te,gt); TE={}
    for g in X.GUESS:
        for l in(1.,2.):
            TE[g,l]=[inv(te,g,l,100+s) for s in range(5)]
    FE={k:[feats(te,e) for e in v] for k,v in TE.items()}; CE={k:[told(te,e,gt,at_te) for e in v] for k,v in TE.items()}; say('judging material')
    ga=[given(al,21+s) for s in range(DR)]; at=[atline(al,g) for g in ga]
    for teachon in('mix','fair','hopeful'):
        look=None; E=[inv(al,teachon,look,11+s) for s in range(DR)]; f=torch.cat([feats(al,e) for e in E]); Y=Yt.repeat(DR); m=C.teach(f,Y,torch.ones(len(Y),device=DEV),**kw); say('taught on',teachon)
        for (g,l),v in FE.items():
            if teachon in('mix',g): tell('ALL taught on '+teachon,g,l,[m(x).cpu().numpy() for x in v])
        if teachon!='mix':
            c=torch.cat([told(al,e,g,a) for e,g,a in zip(E,ga,at)]); m=C.teach(c,Y,torch.ones(len(Y),device=DEV),**kw)
            for l in(1.,2.): tell('CEILING exact line, looks mixed',teachon,l,[m(x).cpu().numpy() for x in CE[teachon,l]])
        E=[inv(al,teachon,1.,31+s) for s in range(DR)]
        if teachon!='mix':
            c=torch.cat([told(al,e,g,a) for e,g,a in zip(E,ga,at)]); m=C.teach(c,Y,torch.ones(len(Y),device=DEV),**kw); tell('CEILING exact line, looks x1',teachon,1.,[m(x).cpu().numpy() for x in CE[teachon,1.]])
            f=torch.cat([feats(al,e) for e in E]); m=C.teach(f,Y,torch.ones(len(Y),device=DEV),**kw); tell('ALL, looks x1',teachon,1.,[m(x).cpu().numpy() for x in FE[teachon,1.]])
    c=torch.stack([torch.cat([fz[al]]*DR),torch.cat([ds[al]]*DR),torch.cat(at)],1); m=C.teach(c,Yt.repeat(DR),torch.ones(len(c),device=DEV),**kw); tell('words, exact line','-',1,[m(torch.stack([fz[te],ds[te],at_te],1)).cpu().numpy()])
    say('done')
