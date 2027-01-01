"""reads every item on its own, with or without a line"""
import sys,os,glob,time; sys.path.insert(0,'code'); ARG=sys.argv[1:]; sys.argv=['x','none']
import numpy as np,pandas as pd,torch; from torch import nn
import history_worlds as H,history_frozen as F,history_real as Q,history_gains as G,rehearse_more as RM; from history_real import V,iu; from sklearn.linear_model import LogisticRegression as LR
A_='data'; t0=time.time(); D=[np.load(f) for f in sorted(glob.glob(A_+'/w_*.npz'))]; W,y,Z=(np.concatenate([d[k] for d in D]) for k in 'WyZ'); Z=Z.astype(bool); DEV='mps'
names=['measured','kind','hoped','inn','innrare','fair15','good','fastmark','dream']; M=G.masks(); K=np.r_[M['b'],M['t']]; keep=['hoped','innrare','good','inn','measured']; W=W[:,np.r_[np.arange(152),np.concatenate([np.arange(152+32*names.index(n),184+32*names.index(n)) for n in keep])]]; names=keep; I,J=iu; d=Q.D2[iu]/1000; NE=Q.G[iu]
strict=y[:,0]>=7_500_000; tr,te=np.flatnonzero(~strict),np.flatnonzero(strict); two=y[:,1]==1; print(len(tr),len(te),two[te].sum(),flush=True)
B=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=(np.eye(465)-B@np.linalg.pinv(B)).astype(np.float32); S=(H.Z[:,I]==H.Z[:,J]).astype(float); k=(S.sum(1)>2)&((1-S).sum(1)>2); S=S[k]; w=S/S.sum(1,keepdims=True)-(1-S)/(1-S).sum(1,keepdims=True); con=lambda X:((X@P)@w.T.astype(np.float32)).astype(np.float32)*3
It,Jt=torch.tensor(I).to(DEV),torch.tensor(J).to(DEV); Kn=torch.tensor(np.r_[K,np.ones((32*len(names),V),bool)]).to(DEV); kp=(Kn[:,It]&Kn[:,Jt]).float()
bands=torch.tensor(np.array([NE,~NE&(d<.9),~NE&(d>=.9)]).astype(np.float32)).to(DEV)
L=RM.lines(y,Z,5,[tr,te]); LS={'none':None,'true':L,'4 wrong':RM.smudge(L,4,6)}
def agree(i): x=torch.tensor(W[i].astype(np.int16)).to(DEV); a,b=x[...,It],x[...,Jt]; return ((a[:,:,0]==b[:,:,0])|(a[:,:,0]==b[:,:,1])|(a[:,:,1]==b[:,:,0])|(a[:,:,1]==b[:,:,1])).float()*kp
def stats(Ls):
    """history x item x numbers"""
    o=[]; R=[]
    for i in np.array_split(np.arange(len(W)),len(W)//200+1):
        e=agree(i); R.append(np.stack([(e[:,a:b].sum(1)/kp[a:b].sum(0).clamp(min=1)).cpu().numpy() for a,b in sl.values()],1)) if Ls is None else None
        f=[(e*b).sum(2)/(kp*b).sum(1).clamp(min=1) for b in bands]
        if Ls is not None:
            l=torch.tensor(Ls[i]).to(DEV); s=l[:,It]==l[:,Jt]; in1=(l[:,It]&l[:,Jt]).float(); in0=s.float()-in1; x=1-s.float()
            for m in(in1,in0,x):
                for b in(bands[0],1-bands[0]): q=m*b; f.append(torch.einsum('nwp,np->nw',e,q)/torch.einsum('wp,np->nw',kp,q).clamp(min=1))
        o.append(torch.stack(f,2).cpu().numpy())
    return np.concatenate(o).astype(np.float32),(np.concatenate(R) if R else None)
sl={'borders':(0,93),'slow':(93,152),**{n:(152+32*i,184+32*i) for i,n in enumerate(names)}}; sl.update({n+':'+str(q):(sl[n][0],sl[n][0]+q) for n in names for q in(16,10)}); S0,E=stats(None); part={n:E[:,i] for i,n in enumerate(sl)}
print('mean agreement',{n:round(float(v.mean()),3) for n,v in part.items() if ':' not in n}); frozen=F.score(torch.load('data/a2_main.pt',weights_only=False)['frozen'],np.c_[part['borders'],part['slow']])[:,None].astype(np.float32)
NEAR=NE; BANDS=[NE,~NE&(d<.6),(d>=.6)&(d<.9)&~NE,(d>=.9)&(d<1.2)&~NE,(d>=1.2)&~NE]
def linefeat(L,ks):
    s=(L[:,I]==L[:,J]).astype(np.float32); o=[L.sum(1)[:,None]/31.]; in1=(L[:,I]&L[:,J]).astype(np.float32); in0=s-in1; x=1-s; m=lambda A,q:(A*q).sum(1)/np.maximum(q.sum(1),1)
    for n in ks:
        a=part[n]; A=a@P; o+=[(m(A,q)-m(A,x))[:,None]*10 for q in(s,in1,in0)]+[((m(a,s*b)-m(a,x*b))*((s*b).sum(1)>0)*((x*b).sum(1)>0))[:,None]*10 for b in BANDS]+[m(a,s)[:,None]*3,m(a,x)[:,None]*3]
    return np.concatenate(o,1).astype(np.float32)
class Item(nn.Module):
    def __init__(s,nc,nf,ng,h=64,p=.3):
        super().__init__(); s.ctx=nn.Sequential(nn.Linear(nc,256),nn.GELU(),nn.Dropout(.4),nn.Linear(256,64),nn.GELU(),nn.Dropout(.3)); s.e=nn.Embedding(ng,16); s.phi=nn.Sequential(nn.Linear(nf+16+64,h),nn.GELU(),nn.Dropout(.1),nn.Linear(h,h),nn.GELU()); s.out=nn.Sequential(nn.Linear(64+2*h*ng,128),nn.GELU(),nn.Dropout(p),nn.Linear(128,1)); s.ng=ng
    def forward(s,c,f,g):
        q=s.ctx(c); z=s.phi(torch.cat([f,s.e(g)[None].expand(len(f),-1,-1),q[:,None].expand(-1,f.shape[1],-1)],2)); return s.out(torch.cat([q]+[v for k in range(s.ng) for v in(z[:,g==k].mean(1),z[:,g==k].amax(1))],1))[:,0]
def fit(C,f=None,g=None,n=3,ep=12):
    st=lambda A,ax:((A-A[tr].mean(ax))/(A[tr].std(ax)+1e-6)).astype(np.float32); T=torch.tensor(st(C,0)).to(DEV); Fi=torch.tensor(st(f,(0,1))).to(DEV) if f is not None else None; gg=torch.tensor(g).to(DEV) if g is not None else None; Y=torch.tensor(two.astype(np.float32)).to(DEV); o=[]
    for s in range(n):
        torch.manual_seed(s); m=(Item(C.shape[1],f.shape[2],g.max()+1) if f is not None else nn.Sequential(nn.Linear(C.shape[1],256),nn.GELU(),nn.Dropout(.4),nn.Linear(256,128),nn.GELU(),nn.Dropout(.4),nn.Linear(128,1),nn.Flatten(0))).to(DEV); run=(lambda i:m(T[i],Fi[i],gg)) if f is not None else (lambda i:m(T[i]))
        p=np.random.default_rng(s).permutation(tr); v,u=torch.tensor(p[:len(p)//12]).to(DEV),torch.tensor(p[len(p)//12:]).to(DEV); op=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=3e-2); sch=torch.optim.lr_scheduler.OneCycleLR(op,2e-3,total_steps=ep*(len(u)//128+1),pct_start=.15); Ls=nn.functional.binary_cross_entropy_with_logits; best=(9,); q=torch.tensor(te).to(DEV)
        for e in range(ep):
            m.train()
            for i in u[torch.randperm(len(u)).to(DEV)].split(128): op.zero_grad(); Ls(run(i),Y[i]).backward(); op.step(); sch.step()
            m.eval()
            with torch.no_grad():
                l=float(Ls(run(v),Y[v]))
                if l<best[0]: best=(l,run(q).cpu().numpy())
        o.append(best[1])
    return np.mean(o,0)
t=two[te]; OUT={}
def tell(nm,line,s,reps=10):
    L20=np.log(20); o=[]; s=np.asarray(s).reshape(len(t),-1)
    for r in range(reps):
        f=np.random.default_rng(r).permutation(len(t))%5; c=np.zeros(len(t))
        for q in range(5): h=f!=q; c[f==q]=LR(C=10).fit(s[h],t[h]).decision_function(s[~h])-np.log(t[h].mean()/(1-t[h].mean()))
        o.append([(c[t]>L20).mean(),(c[~t]>L20).mean()])
    u=s.mean(1); r=pd.Series(u).rank().values; n=t.sum(); a=(r[t].sum()-n*(n+1)/2)/n/(~t).sum(); o=np.mean(o,0); print(f'{nm:34s} {line:8s} auc {a:.3f} clear yes {o[0]:.3f} false {o[1]:.4f} | raw {(u[t]>L20).mean():.3f} false {(u[~t]>L20).mean():.4f} | at 1% {(u[t]>np.quantile(u[~t],.99)).mean():.3f}',round(time.time()-t0),'s',flush=True)
ITEMS=(ARG[2].split(',') if len(ARG)>2 else [])
if __name__=='__main__':
    want=ARG[0].split(',') if ARG else [None,*names]
    for ln in (ARG[1].split(',') if len(ARG)>1 else LS):
        Ls=LS[ln]; St=S0 if Ls is None else stats(Ls)[0]
        for g in want:
            g=None if g in(None,'today') else g; ks=['borders','slow']+([g] if g else []); C=np.concatenate([frozen]+[z for n in ks for z in(part[n],con(part[n]))]+([linefeat(Ls,ks)] if Ls is not None else []),1); ix=np.concatenate([np.arange(*sl[n]) for n in ks]); gr=np.concatenate([np.full(sl[n][1]-sl[n][0],i) for i,n in enumerate(ks)])
            a=fit(C); tell('pairs: '+(g or 'today'),ln,a)
            if Ls is not None and g in ITEMS: b=fit(C,St[:,ix],gr); tell('each item: '+(g or 'today'),ln,b); tell('average of both: '+(g or 'today'),ln,(a+b)/2)
