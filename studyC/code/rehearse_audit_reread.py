"""better summaries from the pair tables only. Several readers, held-out calibration."""
import sys,os,glob,time; sys.path.insert(0,'code'); ARG=sys.argv[1:]; sys.argv=['x','none']
import numpy as np,pandas as pd,torch; from torch import nn
import history_worlds as H,history_frozen as F,history_real as Q,rehearse_more as RM; from history_real import V,iu; from sklearn.linear_model import LogisticRegression as LR
t0=time.time(); D=[np.load(f) for f in sorted(glob.glob('data/v5_*.npz'))]; X,y,Z=(np.concatenate([d[k] for d in D]) for k in 'XyZ'); Z=Z.astype(bool)
strict=y[:,0]>=7_500_000; tr,te=np.flatnonzero(~strict),np.flatnonzero(strict); two=y[:,1]==1; I,J=iu; d=Q.D2[iu]/1000; KINDS=('measured','kind','hoped')
B=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-B@np.linalg.pinv(B)
part={n:X[:,465*i:465*i+465] for i,n in enumerate(('borders','slow',*KINDS))}
# (1) how much less alike than the border words predict: regress slow on border pair by pair, learnt on one-migration training histories
def resid(n,ref=('borders',)):
    one=tr[~two[tr]]; o=[]
    b=part['borders']; g=lambda q:np.stack([np.ones_like(b[q]),b[q],b[q]**2,np.repeat(d[None],len(q),0),np.repeat(np.exp(-d/.3)[None],len(q),0)],2)
    al=np.arange(len(X)); G=g(one[:4000]).reshape(-1,5); c,*_=np.linalg.lstsq(G,part[n][one[:4000]].reshape(-1),rcond=None)
    return (part[n]-(g(al)@c)).astype(np.float32)
RES={n:resid(n) for n in ('slow',*KINDS)}
S=(H.Z[:,I]==H.Z[:,J]).astype(float); k=(S.sum(1)>2)&((1-S).sum(1)>2); S=S[k]; w=S/S.sum(1,keepdims=True)-(1-S)/(1-S).sum(1,keepdims=True); con=lambda A:((A@P)@w.T).astype(np.float32)*3
frozen=F.score(torch.load('data/a2_main.pt',weights_only=False)['frozen'],X[:,:930])[:,None].astype(np.float32)
NEAR=Q.G[iu]; BANDS=[NEAR,~NEAR&(d<.6),(d>=.6)&(d<.9)&~NEAR,(d>=.9)&(d<1.2)&~NEAR,(d>=1.2)&~NEAR]
def linefeat(L,ks):
    s=(L[:,I]==L[:,J]).astype(np.float32); o=[L.sum(1)[:,None]/31.]
    in1=(L[:,I]&L[:,J]).astype(np.float32); in0=s-in1; x=1-s; m=lambda A,q:(A*q).sum(1)/np.maximum(q.sum(1),1)
    for n in ks:
        for A in ([part[n]@P.astype(np.float32)]+([RES[n]] if n in RES else [])):
            o+=[(m(A,s)-m(A,x))[:,None]*10,(m(A,in1)-m(A,x))[:,None]*10,(m(A,in0)-m(A,x))[:,None]*10]
            o+=[((m(A,s*b)-m(A,x*b))*((s*b).sum(1)>0)*((x*b).sum(1)>0))[:,None]*10 for b in BANDS]
        A=part[n]; o+=[m(A,s)[:,None]*3,m(A,x)[:,None]*3]
    return np.concatenate(o,1).astype(np.float32)
DEV='mps'
def fit(A,n=5,ep=12,h=256,drop=.4,wd=3e-2,aux=False,lr=2e-3):
    mu,sd=A[tr].mean(0),A[tr].std(0)+1e-6; T=torch.tensor(((A-mu)/sd).astype(np.float32)).to(DEV); Y=torch.tensor(two.astype(np.float32)).to(DEV); o=[]
    for s in range(n):
        torch.manual_seed(s); m=nn.Sequential(nn.Linear(A.shape[1],h),nn.GELU(),nn.Dropout(drop),nn.Linear(h,h//2),nn.GELU(),nn.Dropout(drop),nn.Linear(h//2,1)).to(DEV); g=np.random.default_rng(s).permutation(tr); v,u=torch.tensor(g[:len(g)//12]).to(DEV),torch.tensor(g[len(g)//12:]).to(DEV); op=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=wd); sch=torch.optim.lr_scheduler.OneCycleLR(op,lr,total_steps=ep*(len(u)//256+1),pct_start=.15); L=nn.functional.binary_cross_entropy_with_logits; best=(9,)
        for e in range(ep):
            m.train()
            for i in u[torch.randperm(len(u)).to(DEV)].split(256): op.zero_grad(); L(m(T[i])[:,0],Y[i]).backward(); op.step(); sch.step()
            m.eval()
            with torch.no_grad():
                l=float(L(m(T[v])[:,0],Y[v]))
                if l<best[0]: best=(l,m(T[torch.tensor(te).to(DEV)])[:,0].cpu().numpy())
        o.append(best[1])
    return np.mean(o,0)
t=two[te]
def tell(nm,line,s,reps=10):
    L20=np.log(20); o=[]
    for r in range(reps):
        f=np.random.default_rng(r).permutation(len(t))%5; c=np.zeros(len(t))
        for q in range(5): h=f!=q; c[f==q]=LR(C=10).fit(s[h,None],t[h]).decision_function(s[~h,None])-np.log(t[h].mean()/(1-t[h].mean()))
        o.append([(c[t]>L20).mean(),(c[~t]>L20).mean()])
    r=pd.Series(s).rank().values; n=t.sum(); a=(r[t].sum()-n*(n+1)/2)/n/(~t).sum(); o=np.mean(o,0); print(f'{nm:42s} {line:8s} auc {a:.3f} clear yes {o[0]:.3f} false {o[1]:.4f} | raw {(s[t]>L20).mean():.3f} false {(s[~t]>L20).mean():.4f} | at 1% {(s[t]>np.quantile(s[~t],.99)).mean():.3f}',round(time.time()-t0),'s',flush=True); return o
if __name__=='__main__':
    L=RM.lines(y,Z,5,[tr,te]); base=[frozen,part['borders'],con(part['borders']),part['slow'],con(part['slow']),con(RES['slow'])]
    for ln,kk in (('none',None),('true',0),('4 wrong',4)):
        Ls=None if kk is None else RM.smudge(L,kk,6)
        for g in (None,*KINDS):
            e=[part[g],con(part[g]),con(RES[g])] if g else []; ks=['borders','slow']+([g] if g else [])
            tell('today'+(f' + {g}' if g else ''),ln,fit(np.concatenate([*base,*e,*([linefeat(Ls,ks)] if Ls is not None else [])],1)))
            if Ls is not None and g!='kind': tell('   line numbers and frozen score only',ln,fit(np.concatenate([frozen,linefeat(Ls,ks)],1),h=128,drop=.2))
