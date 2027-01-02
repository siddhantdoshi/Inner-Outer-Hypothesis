"""One classifier for all three layers (note 29, L13). It sees a history as a set of maps: one per custom, one per male line, the ancestry maps and the words.
Customs carry no names in the model, so their order means nothing to it.
Two answers, one path (cases 0, 1, 2) or two (3, 4); the networks learn all five cases and the answer adds them up.
joint_learn.py perfect [layers=wgc,g,..] [n=ALL] [nets=3] [mix=0]   -> results/joint_scores2.csv (adds a row), data/joint_LAYERS_N.npz
layers: w words, g genes, c customs.  mix=1 is the control of R5: each history gets another history's genes and customs."""
import sys,os,glob,time; A_=sys.argv[:]; import numpy as np,torch,torch.nn as nn; torch.set_num_threads(3)
DEV='mps' if torch.backends.mps.is_available() else 'cpu'; V=31
def read(tag,lo,hi):
    """perfect data of every file, kept at half precision to spare memory -> maps, and what happened"""
    M,I=[],[]
    for f in sorted(glob.glob(f'data/jl_{tag}_*.npz')):
        if lo<=int(f.split('_')[-1][:-4])<hi: D=dict(np.load(f)); M.append(maps(D)); I.append({k:D[k] for k in('y','z','words')})
    c=lambda L:{k:np.concatenate([q[k] for q in L]) for k in L[0]}; return c(M),c(I)
def maps(D):
    """perfect data: the exact truth of every area, class and period"""
    n=len(D['y']); a=D['X'].astype(np.float32); t=D['T'].astype(np.float32); ok=a[...,0]>1; t=np.where(ok,t,0.); y=np.sqrt(np.maximum(D['Y'].astype(np.float32),0)/100)
    g=np.stack([np.sqrt(np.maximum(a[...,0],0)/100),a[...,1]/100,t/10],1).reshape(n,3,-1); h=np.float16; return dict(w=D['W'].astype(np.float32),g=g.astype(h),y=y.transpose(0,3,1,2).reshape(n,11,-1).astype(h),c=D['C'].transpose(0,3,1,2).reshape(n,24,-1))
class Net(nn.Module):
    def __init__(s,use,d=160,deep=4,drop=.15):
        super().__init__(); s.use=use; m=lambda i,o=d:nn.Sequential(nn.Linear(i,o),nn.GELU(),nn.Dropout(drop),nn.Linear(o,o)); s.w=m(36); s.g=nn.ModuleList([m(93) for _ in range(3)]); s.y=m(93); s.ya=nn.Parameter(torch.zeros(2,d)); s.c=m(186); s.ca=nn.Parameter(torch.zeros(2,d)); s.first=nn.Parameter(torch.randn(1,1,d)*.02)
        s.body=nn.TransformerEncoder(nn.TransformerEncoderLayer(d,8,2*d,drop,'gelu',batch_first=True,norm_first=True),deep,enable_nested_tensor=False); s.out=nn.Sequential(nn.LayerNorm(d),nn.Linear(d,5)); s.side=nn.Linear(d,V); s.d=d
    def forward(s,x):
        n=len(next(iter(x.values()))); T=[s.first.expand(n,1,s.d)]
        if 'w' in s.use: T.append(s.w(x['w'])[:,None])
        if 'g' in s.use: T+=[torch.stack([s.g[i](x['g'][:,i]) for i in range(3)],1),s.y(x['y'])+s.ya[YK]]
        if 'c' in s.use: T.append(s.c(x['c'])+s.ca[CK])
        h=s.body(torch.cat(T,1))[:,0]; return s.out(h),s.side(h)
YK=torch.tensor([0]*3+[1]*8,device=DEV); CK=torch.tensor([0]*8+[1]*16,device=DEV)
def scale(X,tr):
    o={}
    for k,v in X.items(): q=v[np.sort(tr[:6000])].astype(np.float32); ax=(0,1) if k in 'yc' else 0; o[k]=[torch.tensor(t).to(DEV) for t in(q.mean(ax),q.std(ax)+.02)]
    return o
def give(X,i,mu,use): i=np.asarray(i); need=dict(w='w',g='gy',c='c'); return {k:((torch.from_numpy(X[k][i]).to(DEV).float()-mu[k][0])/mu[k][1]) for u in use for k in need[u]}
def teach(use,X,y,z,tr,va,ep=40,bs=256,lr=6e-4,seed=0,show=False):
    torch.manual_seed(seed); mu=scale(X,tr); y=torch.tensor(y); z=torch.tensor(z.astype(np.float32)); net=Net(use).to(DEV); o=torch.optim.AdamW(net.parameters(),lr,weight_decay=.03); n=len(tr); steps=ep*(n//bs); sch=torch.optim.lr_scheduler.OneCycleLR(o,lr,steps,pct_start=.1); ce=nn.CrossEntropyLoss(); best=(9,None)
    for e in range(ep):
        net.train(); pe=np.random.default_rng([seed,e]).permutation(tr)
        for b in range(n//bs):
            i=pe[b*bs:b*bs+bs]; x=give(X,i,mu,use); p,q=net(x); yy=y[i].to(DEV); zz=z[i].to(DEV); l=ce(p,yy); bce=nn.functional.binary_cross_entropy_with_logits; m=(yy>1).float(); a=bce(q,zz,reduction='none').mean(1); c=bce(q,1-zz,reduction='none').mean(1); l=l+.3*(torch.minimum(a,c)*m).mean() # where the line runs, whichever side is called inside
            o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(net.parameters(),1.); o.step(); sch.step()
        v=nn.functional.cross_entropy(torch.tensor(run(net,X,va,mu)),y[va]).item()
        if v<best[0]: best=(v,{k:t.detach().cpu().clone() for k,t in net.state_dict().items()},e)
        if show: print(use,e,round(v,4),flush=True)
    net.load_state_dict(best[1]); return net,mu,best[0],best[2]
def run(net,X,ix,mu,bs=1000):
    net.eval()
    with torch.no_grad(): return np.concatenate([net(give(X,ix[i:i+bs],mu,net.use))[0].cpu().numpy() for i in range(0,len(ix),bs)])
PA,PB=(torch.tensor(q,device=DEV) for q in np.triu_indices(V,1)); NB=93
class Words(nn.Module):
    """words first go through a network of their own. It reads every word separately (which languages share it), next to the contrast across each of 160 possible lines, and says how likely each case is and where the line runs"""
    def __init__(s,n,h=160,c=64):
        super().__init__(); s.ctx=nn.Sequential(nn.Linear(n,256),nn.GELU(),nn.Dropout(.4),nn.Linear(256,c),nn.GELU(),nn.Dropout(.3)); s.w=nn.Linear(465,h); s.c=nn.Linear(c,h); s.t=nn.Embedding(2,h); s.e=nn.Sequential(nn.GELU(),nn.LayerNorm(h),nn.Linear(h,h),nn.GELU(),nn.LayerNorm(h),nn.Dropout(.1)); s.m=nn.Sequential(nn.Linear(4*h+c,192),nn.GELU(),nn.Dropout(.3)); s.a=nn.Linear(192,5); s.b=nn.Linear(192,V)
    def forward(s,F,W):
        x=(W[:,:,PA]==W[:,:,PB]).float()*2-1; c=s.ctx(F); z=s.e(s.w(x)/12+s.c(c)[:,None]+s.t((torch.arange(W.shape[1],device=DEV)>=NB).long())[None]); q=[]
        for y in(z[:,:NB],z[:,NB:]): q+=[y.mean(1),torch.logsumexp(2*y,1)/2-np.log(y.shape[1])/2]
        h=s.m(torch.cat(q+[c],1)); return s.a(h),s.b(h)
def ask(net,F,W,i,bs=500):
    net.eval()
    with torch.no_grad(): return np.concatenate([torch.cat(net(torch.tensor(F[k]).to(DEV),torch.tensor(W[k]).to(DEV)),1).cpu().numpy() for k in np.array_split(i,max(len(i)//bs,1))])
def word_net(F,W,y,z,a,v,seed,ep,bs=256):
    torch.manual_seed(seed); net=Words(F.shape[1]).to(DEV); n=len(a)//bs; o=torch.optim.AdamW(net.parameters(),8e-4,weight_decay=.05); sch=torch.optim.lr_scheduler.OneCycleLR(o,8e-4,ep*n,pct_start=.1); best=(9,None); bce=nn.functional.binary_cross_entropy_with_logits; T=lambda q:torch.as_tensor(q).to(DEV)
    for e in range(ep):
        net.train(); pe=np.random.default_rng([seed,e]).permutation(a)
        for b in range(n): i=pe[b*bs:b*bs+bs]; Y,Z=T(y[i]),T(z[i]); p,q=net(T(F[i]),T(W[i])); m=(Y>1).float(); l=nn.functional.cross_entropy(p,Y)+.3*(torch.minimum(bce(q,Z,reduction='none').mean(1),bce(q,1-Z,reduction='none').mean(1))*m).mean(); o.zero_grad(); l.backward(); o.step(); sch.step()
        u=nn.functional.cross_entropy(torch.tensor(ask(net,F,W,v)[:,:5]),torch.tensor(y[v])).item()
        if u<best[0]: best=(u,{k:t.detach().clone() for k,t in net.state_dict().items()},e)
    net.load_state_dict(best[1]); print('   word network',seed,'loss',round(best[0],4),'round',best[2],flush=True); return net
def word_summary(X,W,y,z,tr,folds=3,ep=8):
    """what the words say about every history, always from networks that did not learn from that history"""
    from history_classifier import feats; F=np.concatenate([feats(X[i:i+5000]) for i in range(0,len(X),5000)]).astype(np.float32); mu,sd=F[tr].mean(0),F[tr].std(0)+1e-6; F=(F-mu)/sd; z=z.astype(np.float32); out=np.zeros((len(X),36),np.float32); rest=np.setdiff1d(np.arange(len(X)),tr); part=np.arange(len(tr))%folds
    for k in range(folds):
        a,b=tr[part!=k],tr[part==k]; net=word_net(F,W,y,z,a,b[:2500],k,ep); out[b]=ask(net,F,W,b); o=ask(net,F,W,rest); s=np.sign((o[:,5:]*out[rest][:,5:]).sum(1,keepdims=True)); s[s==0]=1; o[:,5:]*=s; out[rest]+=o/folds # the two sides have no names, so their signs are lined up before averaging
    return out
def odds(L): m=L.max(1,keepdims=True); p=np.exp(L-m); return np.log(p[:,3:].sum(1)+1e-30)-np.log(p[:,:3].sum(1)+1e-30) # two paths against one; half the histories are of each kind, so the odds start even
def marks(s,y,bar=np.log(20)): f=lambda q:(s[q]>bar).mean(); return dict(found=f(y>2),found_3=f(y==3),found_4=f(y==4),false_0=f(y==0),false_1=f(y==1),false_2=f(y==2),right=((s>0)==(y>2)).mean())
def other(D,R):
    """R5: genes and customs of another history"""
    i=R.permutation(len(D['w'])); return dict(D,g=D['g'][i],y=D['y'][i],c=D['c'][i])
def cool(L,y):
    """one number that corrects over-confidence, learnt on histories used for nothing else"""
    T=np.linspace(.6,3,49); f=lambda t:-(lambda q:q-np.log(np.exp(q).sum(1,keepdims=True)))(L/t-(L/t).max(1,keepdims=True))[np.arange(len(y)),y].mean(); return T[np.argmin([f(t) for t in T])]
def pool(A,y):
    """how much weight each classifier gets, learnt on the histories set aside for that. A layer that adds nothing gets none, so adding one should not lower the score"""
    A=torch.tensor(np.stack(A)).float(); w=torch.full((len(A),),1/len(A),requires_grad=True); o=torch.optim.LBFGS([w],max_iter=200); t=torch.tensor(y)
    def f(): o.zero_grad(); l=nn.functional.cross_entropy((w.clamp(min=0)[:,None,None]*A).sum(0),t); l.backward(); return l
    o.step(f); return w.detach().clamp(min=0).numpy()
def tell(use,L,Lv,y,te,va,tr,D,mix,nets,t0):
    T=cool(Lv,y[va]); L=L/T; s=odds(L); m=marks(s,y[te]); q=L-L.max(1,keepdims=True); e=-(q-np.log(np.exp(q).sum(1,keepdims=True)))[np.arange(len(te)),y[te]].mean()
    # the same share found, if the bar is moved until at most 1% of each one-path case raise a false alarm
    bar=max(np.quantile(s[y[te]==k],.99) for k in(0,1,2)); fair=(s[y[te]>2]>max(bar,np.log(20))).mean()
    print(use,'mixed' if mix else '','taught on',len(tr),'judged on',len(te),{k:round(float(v),4) for k,v in m.items()},'found at 1% false',round(float(fair),3),'loss',round(float(e),4),'cooling',round(float(T),2),round(time.time()-t0),'s',flush=True); np.savez(f"data/joint2_{use}_{len(tr)}{'_mix' if mix else ''}.npz",L=L,y=y[te],info=D['y'][te],rows=te)
    import csv; f='results/joint_scores2.csv'; new=not os.path.exists(f)
    with open(f,'a') as h:
        c=csv.writer(h)
        if new: c.writerow('data layers swapped taught judged found found_3 found_4 false_0 false_1 false_2 right found_at_1pct_false loss networks'.split())
        c.writerow([A_[1],use,mix,len(tr),len(te),*[round(float(m[k]),4) for k in m],round(float(fair),4),round(float(e),4),nets])
if __name__=='__main__':
    sys.path.insert(0,'code'); K=dict(a.split('=') for a in A_[2:]); uses=K.get('layers','wgc').split(','); N=int(K.get('n',10**9)); nets=int(K.get('nets',3)); mix=int(K.get('mix',0)); t0=time.time(); X,D=read('q',1_000_000,2_000_000); y=D['y'][:,1].astype(np.int64); R=np.random.default_rng(5); n=len(y); pe=R.permutation(n); te,va,tr=pe[:n//5],pe[n//5:n//5+n//12],pe[n//5+n//12:][:N]
    if mix: X=other(X,np.random.default_rng(9))
    keep=np.r_[te,va,tr]; AL,AV=[],[]; W=np.zeros((n,36),np.float32); W[keep]=word_summary(X['w'][keep],D['words'][keep],y[keep],D['z'][keep],np.arange(len(te)+len(va),len(keep)),ep=int(K.get('wep',8))); X['w']=W; print('words read',round(time.time()-t0),'s',flush=True)
    for use in uses:
        S=[]; Sv=[]
        for sd in range(nets): net,mu,vl,ep=teach(use,X,y,D['z'],tr,va,ep=int(K.get('ep',14)),seed=sd,show=True); lp=lambda L:L-np.log(np.exp(L-L.max(1,keepdims=True)).sum(1,keepdims=True))-L.max(1,keepdims=True); S.append(lp(run(net,X,te,mu))); Sv.append(lp(run(net,X,va,mu)))
        L,Lv=np.mean(S,0),np.mean(Sv,0); AL.append(L); AV.append(Lv); tell(use,L,Lv,y,te,va,tr,D,mix,nets,t0)
    if len(uses)>1: w=pool(AV,y[va]); print('weights',dict(zip(uses,w.round(2)))); tell('+'.join(uses),sum(a*b for a,b in zip(w,AL)),sum(a*b for a,b in zip(w,AV)),y,te,va,tr,D,mix,nets,t0)
