# direct network: pair tables of words, cultures and ancestry, no library of lines as such; taught and judged on one guess
import sys,time; sys.path.insert(0,'code'); sys.argv=['x','none']
import numpy as np,torch,pandas as pd,combine_test as C; from torch import nn
X,T,V,DEV=C.X,C.T,C.V,C.DEV; I,J=C.iu; W,y,Z,K=C.load(); Z,K=Z.astype(bool),K.astype(bool); two=y[:,1]==1; strict=y[:,0]>=7_500_000; te=np.flatnonzero(strict); tr=np.flatnonzero(~strict); R=np.random.default_rng(2)
import history_v2 as N
small=[]
while len(small)<4000: small.append(N.grow(R,int(R.integers(2,16))))
src=Z[tr][two[tr]]; pool=np.concatenate([src[R.integers(len(src),size=1500)],np.array(small)]); fz=T(C.F.score(torch.load('data/a2_main.pt',weights_only=False)['frozen'],W)); S_=src[R.integers(len(src),size=800)]; ss=(S_[:,I]==S_[:,J]).astype(float); con=T((ss/ss.sum(1,keepdims=True)-(1-ss)/(1-ss).sum(1,keepdims=True)).T)
A,c=C.tables(W[tr][~two[tr]][:3000]); A,_=C.tables(W,c); w2=torch.cat([a@con*3 for a in A[:3]],1); sL=T(S_*2-1.)
def outp(G): 
    s2=np.zeros(len(G['r'])); 
    for i in G['cls']: s2[i]=(G['r'][i]**2).mean()
    a=S_[:,G['side']].astype(float); d=G['d']; far=X.J.km(d.lat,d.lon,34.8,72.4).values/1000; B=np.c_[pd.get_dummies(d.cls).values.astype(float),far,far**2]; Q=np.diag(1/s2); P=Q-Q@B@np.linalg.inv(B.T@Q@B)@B.T@Q; z=a@P; return T(z/np.sqrt((z*a).sum(1,keepdims=True)+.5)).T
GZ,DZ=outp(X.GEN),outp(X.DAT)
def ins(ix,E):
    Cu,g,t=[T(q) for q in E]; i=torch.tensor(ix).to(DEV); n=(Cu!=0).sum(2).clamp(min=1); cz=torch.cat([((Cu[a:a+1000]@sL.T).abs()/n[a:a+1000,:,None]**.5).max(1)[0] for a in range(0,len(ix),1000)]); gz,tz=(g@GZ)**2,(t@DZ)**2; wc=w2[i][:,1600:2400]
    return torch.cat([fz[i][:,None],w2[i],cz,gz,tz,wc*gz,wc*cz,gz*cz],1).cpu()
Y=T(two[tr]); t=two[te]
def teach(E4,ep=8,nn_=3):
    F=torch.cat(E4); mu,sd=F.mean(0),F.std(0)+1e-6; ms=[]; YY=Y.cpu().repeat(len(E4))
    for s in range(nn_):
        torch.manual_seed(s); m=nn.Sequential(nn.Dropout(.3),nn.Linear(F.shape[1],192),nn.GELU(),nn.Dropout(.4),nn.Linear(192,64),nn.GELU(),nn.Dropout(.3),nn.Linear(64,1)).to(DEV); op=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=5e-2); n=len(F)//512; sch=torch.optim.lr_scheduler.OneCycleLR(op,1.5e-3,total_steps=ep*(n+1))
        for e in range(ep):
            for i in torch.randperm(len(F)).split(512): op.zero_grad(); nn.functional.binary_cross_entropy_with_logits(m(((F[i]-mu)/sd).to(DEV))[:,0],YY[i].to(DEV)).backward(); op.step(); sch.step()
        m.eval(); ms.append(m)
    return lambda x:sum(m(((x-mu)/sd).to(DEV))[:,0] for m in ms).detach().cpu().numpy()/nn_
L=np.log(20)
for g in('fair','hopeful'):
    m=teach([ins(tr,C.invent(tr,y,Z,K,pool,g,None,s)) for s in(1,2)])
    for l in(1.,2.):
        o=[]
        for s in range(5): q=m(ins(te,C.invent(te,y,Z,K,pool,g,l,100+s))); r=pd.Series(q).rank().values; n=t.sum(); o.append([(r[t].sum()-n*(n+1)/2)/n/(~t).sum(),(q[t]>L).mean(),(q[~t]>L).mean(),(q[t]>np.quantile(q[~t],.99)).mean()])
        print('direct network',g,l,np.mean(o,0).round(4),flush=True)
