"""Round 4: two kinds of network on the same histories. 'pairs' sees how often each pair of languages shares a word; 'words' also sees every single word.
Seeds from 1,000,000 are for learning, seeds from 2,000,000 for judging, so nothing is judged on what it learnt from.
history_words.py train pairs|words HOW_MANY SEED  -> data/r4_KIND_N_SEED.pt
history_words.py judge FILE [FILE..]               one line per file, and one for their average"""
import sys,os,glob,time; sys.path.insert(0,'code'); import numpy as np,torch; from torch import nn
from history_bank import U
DEV='mps' if torch.backends.mps.is_available() else 'cpu'; NB=93; A,B=(torch.tensor(np.asarray(x)) for x in U)
def load(lo,hi,most=10**9,keys='XWy',kind='w4w'):
    o={k:[] for k in keys}; n=0
    for f in sorted(glob.glob(f'data/{kind}_[0-9]*.npz'),key=lambda f:int(f.split('_')[-1][:-4])):
        if not lo<=int(f.split('_')[-1][:-4])<hi or n>=most: continue
        z=np.load(f)
        for k in keys: o[k].append(z[k][:most-n])
        n+=len(o[keys[0]][-1])
    return [np.concatenate(o[k]) for k in keys]
def mlp(*n,p=.1):
    l=[]
    for a,b in zip(n[:-1],n[1:]): l+=[nn.Linear(a,b),nn.GELU(),nn.LayerNorm(b),nn.Dropout(p)]
    return nn.Sequential(*l)
class Pairs(nn.Module):
    """averages over words only, with the 160 line contrasts as extra inputs"""
    def __init__(s,n,h=256,p=.4): super().__init__(); s.m=nn.Sequential(nn.Linear(n,h),nn.GELU(),nn.Dropout(p),nn.Linear(h,h//2),nn.GELU(),nn.Dropout(p),nn.Linear(h//2,1))
    def forward(s,F,W=None): return s.m(F)[:,0]
class Words(nn.Module):
    """every word is read on its own, next to what the averages say about that history; the readings are then pooled"""
    def __init__(s,n,h=192,c=64,p=.1): super().__init__(); s.ctx=mlp(n,256,c,p=.3); s.w=nn.Linear(465,h); s.c=nn.Linear(c,h); s.t=nn.Embedding(2,h); s.e=mlp(h,h,h,p=p); s.g=nn.Linear(h,8); s.out=nn.Sequential(nn.Linear(4*h+c,256),nn.GELU(),nn.Dropout(.3),nn.Linear(256,1))
    def forward(s,F,W):
        a,b=W[:,:,A.to(W.device)],W[:,:,B.to(W.device)]; x=torch.where((a==255)|(b==255),0.,torch.where(a==b,1.,-1.)); c=s.ctx(F); z=s.w(x)/12+s.c(c)[:,None]+s.t((torch.arange(W.shape[1],device=W.device)>=NB).long())[None]; z=s.e(z); q=[]
        for y in (z[:,:NB],z[:,NB:]): q+=[y.mean(1),torch.logsumexp(y*2,1)/2-np.log(y.shape[1])/2]
        return s.out(torch.cat(q+[c],1))[:,0]
def feats(X): from history_classifier import feats as f; return np.concatenate([f(X[i:i+5000]) for i in range(0,len(X),5000)]).astype(np.float32)
def apply(st,X,W,bs=1000):
    m=(Pairs if st['kind']=='pairs' else Words)(len(st['mu'])).to(DEV); m.load_state_dict(st['w']); m.eval(); Q=(feats(X)-st['mu'])/st['sd']; o=[]
    with torch.no_grad():
        for i in range(0,len(Q),bs): o.append(m(torch.tensor(Q[i:i+bs]).to(DEV),torch.tensor(W[i:i+bs]).to(DEV) if st['kind']=='words' else None).float().cpu().numpy())
    return np.concatenate(o)
def tell(nm,s,y):
    two,th=y[:,1]==1,y[:,2]; c=np.quantile(s[~two],.95); ll=np.log1p(np.exp(np.where(two,-s,s))); f=lambda a,b,c:(s[two&(th>=a)&(th<b)]>c).mean(); R=((.1,.3),(.3,.5),(.5,.7),(.7,.91)); print(f'{nm:26s} right {((s>0)==two).mean():.1%}, surprise {ll.mean():.4f} (+-{1.6*ll.std()/len(ll)**.5:.3f}); at 5% finds '+' '.join(f'{f(a,b,c):.0%}' for a,b in R)+f' | over 20:1 one {(s[~two]>np.log(20)).mean():.2%}, two '+' '.join(f'{f(a,b,np.log(20)):.0%}' for a,b in R)+f' | under 1:20 one {(s[~two]<-np.log(20)).mean():.0%} two {(s[two]<-np.log(20)).mean():.2%}',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='train':
        kind,most,seed=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); minutes=float(os.environ.get('MINUTES','8')); torch.manual_seed(seed); t0=time.time(); X,W,y=load(1_000_000,2_000_000,most); Q=feats(X); mu,sd=Q.mean(0),Q.std(0)+1e-6; Q=torch.tensor((Q-mu)/sd).to(DEV); W=torch.tensor(W).to(DEV) if kind=='words' else None; Y=torch.tensor(y[:,1],dtype=torch.float32).to(DEV); n=len(Q); k=torch.randperm(n); v,t=k[:n//25].to(DEV),k[n//25:].to(DEV); m=(Pairs if kind=='pairs' else Words)(Q.shape[1]).to(DEV); bs=256; ep=int(os.environ.get('EPOCHS','20')); steps=ep*(len(t)//bs+1); o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=3e-2); sch=torch.optim.lr_scheduler.OneCycleLR(o,2e-3,total_steps=steps,pct_start=.15); L=nn.BCEWithLogitsLoss(); best=(9,None)
        for e in range(ep):
            m.train(); tr=0.
            for i in t[torch.randperm(len(t)).to(DEV)].split(bs): o.zero_grad(); l=L(m(Q[i],W[i] if W is not None else None),Y[i]); l.backward(); nn.utils.clip_grad_norm_(m.parameters(),1.); o.step(); sch.step(); tr+=l.detach()*len(i)
            m.eval()
            with torch.no_grad(): a=float(sum(L(m(Q[i],W[i] if W is not None else None),Y[i])*len(i) for i in v.split(1000))/len(v))
            if a<best[0]: best=(a,{q:w.detach().cpu().clone() for q,w in m.state_dict().items()},e)
            print(f'{kind} {n} pass {e}: learnt {float(tr)/len(t):.4f}, check {a:.4f}, {time.time()-t0:.0f} s',flush=True)
            if (time.time()-t0)/60>minutes: break
        torch.save(dict(w=best[1],mu=mu,sd=sd,kind=kind,n=n),f'data/r4_{kind}_{n}_{seed}.pt')
    if sys.argv[1]=='judge':
        X,W,y=load(2_000_000,3_000_000); S=[]
        for f in sys.argv[2:]: S.append(apply(torch.load(f,weights_only=False),X,W)); tell(os.path.basename(f)[3:-3],S[-1],y)
        if len(S)>1: tell('average of these',np.mean(S,0),y)
        import pickle,history_final as HF; tell('round 3 network',HF.score(pickle.load(open('data/final_net.pkl','rb')),X),y)
