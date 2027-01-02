"""One classifier for all three layers (note 29, L13). It sees a history as a set of maps: one per custom, one per male line, the ancestry maps and the words.
Customs carry no names in the model, so their order means nothing to it.
joint_learn.py perfect [layers=wgc,g,..] [n=ALL] [nets=3] [mix=0]   -> results/joint_scores.csv (adds a row), data/joint_LAYERS_N.npz
layers: w words, g genes, c customs.  mix=1 is the control of R5: each history gets another history's genes and customs."""
import sys,os,glob,time; A_=sys.argv[:]; import numpy as np,torch,torch.nn as nn; torch.set_num_threads(3)
DEV='mps' if torch.backends.mps.is_available() else 'cpu'; V=31
def read(tag,lo,hi):
    F=[f for f in sorted(glob.glob(f'data/jl_{tag}_*.npz')) if lo<=int(f.split('_')[-1][:-4])<hi]; Z=[np.load(f) for f in F]; return {k:np.concatenate([z[k] for z in Z]) for k in Z[0].files}
def maps(D):
    """perfect data: the exact truth of every area, class and period"""
    n=len(D['y']); a=D['X'].astype(np.float32); t=D['T'].astype(np.float32); ok=a[...,0]>1; t=np.where(ok,t,0.); y=np.sqrt(np.maximum(D['Y'].astype(np.float32),0)/100)
    g=np.stack([np.sqrt(np.maximum(a[...,0],0)/100),a[...,1]/100,t/10],1).reshape(n,3,-1); return dict(w=D['W'].astype(np.float32),g=g,y=y.transpose(0,3,1,2).reshape(n,11,-1),c=D['C'].astype(np.float32).transpose(0,3,1,2).reshape(n,24,-1))
class Net(nn.Module):
    def __init__(s,use,d=160,deep=4,drop=.15):
        super().__init__(); s.use=use; m=lambda i,o=d:nn.Sequential(nn.Linear(i,o),nn.GELU(),nn.Dropout(drop),nn.Linear(o,o)); s.w=m(34); s.g=nn.ModuleList([m(93) for _ in range(3)]); s.y=m(93); s.ya=nn.Parameter(torch.zeros(2,d)); s.c=m(186); s.ca=nn.Parameter(torch.zeros(2,d)); s.first=nn.Parameter(torch.randn(1,1,d)*.02)
        s.body=nn.TransformerEncoder(nn.TransformerEncoderLayer(d,8,2*d,drop,'gelu',batch_first=True,norm_first=True),deep,enable_nested_tensor=False); s.out=nn.Sequential(nn.LayerNorm(d),nn.Linear(d,3)); s.side=nn.Linear(d,V); s.d=d
    def forward(s,x):
        n=len(x['w']); T=[s.first.expand(n,1,s.d)]
        if 'w' in s.use: T.append(s.w(x['w'])[:,None])
        if 'g' in s.use: T+=[torch.stack([s.g[i](x['g'][:,i]) for i in range(3)],1),s.y(x['y'])+s.ya[YK]]
        if 'c' in s.use: T.append(s.c(x['c'])+s.ca[CK])
        h=s.body(torch.cat(T,1))[:,0]; return s.out(h),s.side(h)
YK=torch.tensor([0]*3+[1]*8,device=DEV); CK=torch.tensor([0]*8+[1]*16,device=DEV)
def teach(use,X,y,z,val,ep=40,bs=256,lr=6e-4,seed=0,show=False):
    torch.manual_seed(seed); G=lambda D:{k:torch.tensor(v) for k,v in D.items()}; mu={k:(v.mean((0,1) if v.ndim==3 and k!='g' else 0),v.std((0,1) if v.ndim==3 and k!='g' else 0)+.02) for k,v in X.items()}; nz=lambda D:{k:((v-mu[k][0])/mu[k][1]).astype(np.float32) for k,v in D.items()}
    X=G(nz(X)); y=torch.tensor(y); z=torch.tensor(z.astype(np.float32)); net=Net(use).to(DEV); o=torch.optim.AdamW(net.parameters(),lr,weight_decay=.03); n=len(y); steps=ep*(n//bs); sch=torch.optim.lr_scheduler.OneCycleLR(o,lr,steps,pct_start=.1); ce=nn.CrossEntropyLoss(label_smoothing=0.)
    best=(9,None); Xv,yv=G(nz(val[0])),torch.tensor(val[1])
    for e in range(ep):
        net.train(); pe=torch.randperm(n)
        for b in range(n//bs):
            i=pe[b*bs:b*bs+bs]; x={k:v[i].to(DEV) for k,v in X.items()}; p,q=net(x); yy=y[i].to(DEV); zz=z[i].to(DEV); l=ce(p,yy); bce=nn.functional.binary_cross_entropy_with_logits; m=(yy>0).float(); a=bce(q,zz,reduction='none').mean(1); c=bce(q,1-zz,reduction='none').mean(1); l=l+.3*(torch.minimum(a,c)*m).mean() # where the line runs, whichever side is called inside
            o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(net.parameters(),1.); o.step(); sch.step()
        v=nn.functional.cross_entropy(torch.tensor(run(net,Xv)),yv).item()
        if v<best[0]: best=(v,{k:t.detach().cpu().clone() for k,t in net.state_dict().items()},e)
        if show: print(e,round(v,4),flush=True)
    net.load_state_dict(best[1]); return net,nz,best[0],best[2]
def run(net,X,bs=1000):
    net.eval()
    with torch.no_grad(): return np.concatenate([net({k:torch.as_tensor(v[i:i+bs]).to(DEV) for k,v in X.items()})[0].cpu().numpy() for i in range(0,len(X['w']),bs)])
class Words(nn.Module):
    """words first go through a small network of their own, fed with the contrast across each of 160 possible lines. It says how likely each story is and where the line runs"""
    def __init__(s,n): super().__init__(); s.m=nn.Sequential(nn.Linear(n,256),nn.GELU(),nn.Dropout(.4),nn.Linear(256,128),nn.GELU(),nn.Dropout(.4)); s.a=nn.Linear(128,3); s.b=nn.Linear(128,V)
    def forward(s,x): h=s.m(x); return s.a(h),s.b(h)
def word_net(F,y,z,Fv,yv,seed,ep=14,bs=256):
    torch.manual_seed(seed); net=Words(F.shape[1]).to(DEV); o=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=.05); F,y,z,Fv,yv=[torch.as_tensor(q).to(DEV) for q in(F,y,z,Fv,yv)]; best=(9,None); bce=nn.functional.binary_cross_entropy_with_logits
    for e in range(ep):
        net.train()
        for i in torch.randperm(len(y)).to(DEV).split(bs): p,q=net(F[i]); m=(y[i]>0).float(); l=nn.functional.cross_entropy(p,y[i])+.3*(torch.minimum(bce(q,z[i],reduction='none').mean(1),bce(q,1-z[i],reduction='none').mean(1))*m).mean(); o.zero_grad(); l.backward(); o.step()
        net.eval()
        with torch.no_grad(): v=nn.functional.cross_entropy(net(Fv)[0],yv).item()
        if v<best[0]: best=(v,{k:t.detach().clone() for k,t in net.state_dict().items()})
    net.load_state_dict(best[1]); net.eval(); return net
def word_summary(W,y,z,tr,folds=5):
    """what the words say about every history, always from networks that did not learn from that history"""
    from history_classifier import feats; F=np.concatenate([feats(W[i:i+5000]) for i in range(0,len(W),5000)]).astype(np.float32); mu,sd=F[tr].mean(0),F[tr].std(0)+1e-6; F=(F-mu)/sd; z=z.astype(np.float32); out=np.zeros((len(W),34),np.float32); rest=np.setdiff1d(np.arange(len(W)),tr); part=np.arange(len(tr))%folds
    for k in range(folds):
        a,b=tr[part!=k],tr[part==k]
        net=word_net(F[a],y[a],z[a],F[b],y[b],k)
        with torch.no_grad():
            g=lambda i:torch.cat(net(torch.tensor(F[i]).to(DEV)),1).cpu().numpy(); out[b]=g(b); o=g(rest); s=np.sign((o[:,3:]*out[rest][:,3:]).sum(1,keepdims=True)); s[s==0]=1; o[:,3:]*=s; out[rest]+=o/folds # the two sides have no names, so their signs are lined up before averaging
    return out
def odds(L): m=L.max(1,keepdims=True); p=np.exp(L-m); return np.log(p[:,2]+1e-30)-np.log(p[:,0]+p[:,1]+1e-30) # C against A and B together; half the histories are C, so the odds start even
def marks(s,y,bar=np.log(20)): return dict(found=(s[y==2]>bar).mean(),false_A=(s[y==0]>bar).mean(),false_B=(s[y==1]>bar).mean(),right=((s>0)==(y==2)).mean())
def other(D,R):
    """R5: genes and customs of another history"""
    i=R.permutation(len(D['w'])); return dict(D,g=D['g'][i],y=D['y'][i],c=D['c'][i])
def cool(L,y):
    """one number that corrects over-confidence, learnt on histories used for nothing else"""
    T=np.linspace(.6,3,49); f=lambda t:-(lambda q:q-np.log(np.exp(q).sum(1,keepdims=True)))(L/t-(L/t).max(1,keepdims=True))[np.arange(len(y)),y].mean(); return T[np.argmin([f(t) for t in T])]
if __name__=='__main__':
    sys.path.insert(0,'code'); K=dict(a.split('=') for a in A_[2:]); uses=K.get('layers','wgc').split(','); N=int(K.get('n',10**9)); nets=int(K.get('nets',3)); mix=int(K.get('mix',0)); t0=time.time(); D=read('p',1_000_000,2_000_000); y=D['y'][:,1].astype(np.int64); X=maps(D); R=np.random.default_rng(5); n=len(y); pe=R.permutation(n); te,va,tr=pe[:n//5],pe[n//5:n//5+n//12],pe[n//5+n//12:][:N]
    if mix: X=other(X,np.random.default_rng(9))
    keep=np.r_[te,va,tr]; W=np.zeros((n,34),np.float32); W[keep]=word_summary(X['w'][keep],y[keep],D['z'][keep],np.arange(len(te)+len(va),len(keep))); X['w']=W; print('words read',round(time.time()-t0),'s',flush=True); P=lambda i:{k:v[i] for k,v in X.items()}
    for use in uses:
        S=[]; Sv=[]
        for sd in range(nets): net,nz,vl,ep=teach(use,P(tr),y[tr],D['z'][tr],(P(va),y[va]),ep=int(K.get('ep',14)),seed=sd); lp=lambda L:L-np.log(np.exp(L-L.max(1,keepdims=True)).sum(1,keepdims=True))-L.max(1,keepdims=True); S.append(lp(run(net,nz(P(te))))); Sv.append(lp(run(net,nz(P(va)))))
        L,Lv=np.mean(S,0),np.mean(Sv,0); T=cool(Lv,y[va]); L=L/T; s=odds(L); m=marks(s,y[te]); q=L-L.max(1,keepdims=True); e=-(q-np.log(np.exp(q).sum(1,keepdims=True)))[np.arange(len(te)),y[te]].mean()
        # the same share found, if the bar is moved until at most 1% of A and of B raise a false alarm
        bar=max(np.quantile(s[y[te]==k],.99) for k in(0,1)); fair=(s[y[te]==2]>max(bar,np.log(20))).mean()
        print(use,'mixed' if mix else '','taught on',len(tr),'judged on',len(te),{k:round(float(v),4) for k,v in m.items()},'found at 1% false',round(float(fair),3),'loss',round(float(e),4),'cooling',round(float(T),2),'last best round',ep,round(time.time()-t0),'s',flush=True); np.savez(f"data/joint_{use}_{len(tr)}{'_mix' if mix else ''}.npz",L=L,y=y[te],info=D['y'][te],rows=te)
        import csv; f='results/joint_scores.csv'; new=not os.path.exists(f)
        with open(f,'a') as h:
            c=csv.writer(h)
            if new: c.writerow('data layers swapped taught judged found false_A false_B right found_at_1pct_false loss networks'.split())
            c.writerow([A_[1],use,mix,len(tr),len(te),*[round(float(m[k]),4) for k in('found','false_A','false_B','right')],round(float(fair),4),round(float(e),4),nets])
