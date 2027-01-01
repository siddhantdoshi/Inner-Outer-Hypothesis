import sys,glob,time; C='TRIAL/code'; sys.path.insert(0,C); argv=sys.argv[:]; sys.argv=['x','none']
import numpy as np,torch; from torch import nn
import history_worlds as H; from history_real import V,D2,iu; sys.argv=argv
I,J=iu; DEV='mps'; L20=np.log(20); t0=time.time(); FN=sorted(glob.glob(C+'/../out/rich_*.npz')); F=[np.load(f) for f in FN]
Y=np.concatenate([f['y'] for f in F]); Z=np.concatenate([f['z'] for f in F])
def setup(nob):
    global q,y,z,N,two,bur,oldb,none
    q=(Y[:,3]<=.35)&((Y[:,4]==0)|(not nob)); y,z=Y[q],Z[q]; N=len(y); two=y[:,1]==1; bur=y[:,4]>0; oldb=bur&(y[:,5]<12); none=~two&~bur
get=lambda k:np.concatenate([f[k] for f in F])[q]
d=D2[I,J]/1000; Bd=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-Bd@np.linalg.pinv(Bd)
S_=(H.Z[:,I]==H.Z[:,J]).astype(float); k_=(S_.sum(1)>2)&((1-S_).sum(1)>2); S_=S_[k_]; WC=S_/S_.sum(1,keepdims=True)-(1-S_)/(1-S_).sum(1,keepdims=True)
def con(A): f=((A@P)@WC.T).astype(np.float32); return np.c_[f*3,np.sort(f,1)[:,-5:]*3]
def rate(k,part=(0,)): a=get(k).astype(np.float32).reshape(N,3,465); return np.concatenate([np.c_[a[:,i],con(a[:,i])] for i in part],1)
def leave(k):
    a=get(k).astype(np.float32).reshape(N,3,31); w=H.Z/np.maximum(H.Z.sum(1,keepdims=True),1)-(~H.Z.astype(bool))/np.maximum((1-H.Z).sum(1,keepdims=True),1); return np.concatenate([np.c_[a[:,i],a[:,i]@w.T] for i in range(3)],1).astype(np.float32)
class Pairs(nn.Module):
    def __init__(s,n,h=256,p=.4): super().__init__(); s.m=nn.Sequential(nn.Linear(n,h),nn.GELU(),nn.Dropout(p),nn.Linear(h,h//2),nn.GELU(),nn.Dropout(p),nn.Linear(h//2,1))
    def forward(s,x): return s.m(x)[:,0]
def fit(X,t,tr,n=4,seed=0,w=None,ep=12,bs=256,lr=2e-3,wd=3e-2):
    """returns a scorer for any matrix with the same columns; same recipe as compare.teach"""
    mu,sd=X[tr].mean(0),X[tr].std(0)+1e-6; Q=torch.tensor(((X-mu)/sd).astype(np.float32)).to(DEV); T=torch.tensor(t.astype(np.float32)).to(DEV); W=torch.tensor((np.ones(len(t)) if w is None else w).astype(np.float32)).to(DEV); ms=[]
    for s in range(seed,seed+n):
        torch.manual_seed(s); m=Pairs(X.shape[1]).to(DEV); g=np.random.default_rng(s+50).permutation(tr); nv=len(g)//12; v,u=torch.tensor(g[:nv]).to(DEV),torch.tensor(g[nv:]).to(DEV); o=torch.optim.AdamW(m.parameters(),lr/2,weight_decay=wd); sch=torch.optim.lr_scheduler.OneCycleLR(o,lr,total_steps=ep*(len(u)//bs+1),pct_start=.15); L=lambda a,i:(nn.functional.binary_cross_entropy_with_logits(a,T[i],reduction='none')*W[i]).sum()/W[i].sum(); best=(9,)
        for e in range(ep):
            m.train()
            for i in u[torch.randperm(len(u)).to(DEV)].split(bs): o.zero_grad(); L(m(Q[i]),i).backward(); nn.utils.clip_grad_norm_(m.parameters(),1.); o.step(); sch.step()
            m.eval()
            with torch.no_grad():
                l=float(L(m(Q[v]),v))
                if l<best[0]: best=(l,{k:a.clone() for k,a in m.state_dict().items()})
        m.load_state_dict(best[1]); ms.append(m)
    def score(X2):
        o=[]; 
        with torch.no_grad():
            for i in range(0,len(X2),4000): x=torch.tensor(((X2[i:i+4000]-mu)/sd).astype(np.float32)).to(DEV); o.append(sum(m(x) for m in ms).cpu().numpy()/len(ms))
        return np.concatenate(o)
    return score
from sklearn.linear_model import LogisticRegression as LR
def cal(s,t,w=None):
    c=np.zeros(len(t)); g=np.arange(len(t))%5; w=np.ones(len(t)) if w is None else w
    for k in range(5): m=LR(C=10).fit(s[g!=k,None],t[g!=k],sample_weight=w[g!=k]); c[g==k]=m.decision_function(s[g==k,None])
    p=(w*t).sum()/w.sum(); return c-np.log(p/(1-p))
def auc(s,t): r=s.argsort().argsort()+1.; return (r[t].sum()-t.sum()*(t.sum()+1)/2)/t.sum()/(~t).sum()
def split(k): te=np.arange(int(N*k/5),int(N*(k+1)/5)); return np.setdiff1d(np.arange(N),te),te
def mk_told(mode,tr,seed=0):
    R=np.random.default_rng(seed); L=z[tr][two[tr]][:,0]
    if mode=='theirs': L=np.unique(L,axis=0); L=L[(L.sum(1)>3)&(L.sum(1)<V-3)]
    return np.where(two[:,None],z[:,0],L[R.integers(len(L),size=N)]),L
def given(told,k,sd,parts):
    r=np.random.default_rng(sd); g=told^(np.argsort(np.argsort(r.random((len(told),V)),1),1)<k); s=np.where(g[:,I]==g[:,J],1.,-1.); s=s-s.mean(1,keepdims=True); o=[g*2.-1]
    for nm,ch in parts:
        a=get(nm).astype(np.float32).reshape(N,3,465)
        for c in ch: u=(a[:,c]@P)*s/465**.5; o.append(u.sum(1)[:,None]*10); o.append(np.stack([(u*(d<t_)).sum(1) for t_ in(.3,.6,1.)],1)*10)
    return np.concatenate(o,1).astype(np.float32)
def show(nm,c,t,extra=''): print(f'{nm:58s} auc {auc(c,t):.3f} clear yes {(c[t]>L20).mean():.3f} false yes {(c[~t]>L20).mean():.4f} clear no {(c[~t]<-L20).mean():.3f} {extra} {time.time()-t0:.0f}s',flush=True)
