"""The second version (step 7): separate questions, asked of the same words.
C: is there a line of any kind, from an old split or from a later burst, beyond ordinary spread, strong centres and kingdoms?
A: was there an old split (a line already there at the start, about 1500 BCE)?   B: did a burst of new words spread over an area later?   Both can be true. It also marks, for each language, on which side of the old line it lies.
history_two.py train NETS [today|USE]  -> data/two_net_TAG.pt   (USE: texts to add, names as in history_texts.V0)
history_two.py judge TAG               -> results/two_judge_TAG.csv, results/two_calibration_TAG.csv
The odds start from even belief on both questions, whatever the mix of histories."""
import sys,os,glob,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch; from torch import nn; import history_words as W, history_texts as T; from history_real import V
L20=np.log(20)
class Net(nn.Module):
    def __init__(s,n,h=256,p=.4): super().__init__(); s.m=nn.Sequential(nn.Linear(n,h),nn.GELU(),nn.Dropout(p),nn.Linear(h,h//2),nn.GELU(),nn.Dropout(p)); s.o=nn.Linear(h//2,3); s.z=nn.Linear(h//2,V)
    def forward(s,x): h=s.m(x); return s.o(h),s.z(h)
def lineloss(z,Z):
    """which side a language lies on, but not which side is called 1: the better of the two namings"""
    f=nn.functional.binary_cross_entropy_with_logits; a=f(z,Z,reduction='none').mean(1); b=f(-z,Z,reduction='none').mean(1); return -torch.logaddexp(-a*V,-b*V)/V
def teach(Q,y,Z,seed,ep=12,bs=256):
    torch.manual_seed(seed); mu,sd=Q.mean(0),Q.std(0)+1e-6; D=W.DEV; X=torch.tensor(((Q-mu)/sd).astype(np.float32)).to(D); Y=torch.tensor(np.c_[y[:,1]==1,y[:,4]>0,(y[:,1]==1)|(y[:,4]>0)].astype(np.float32)).to(D); Z=torch.tensor(Z.astype(np.float32)).to(D); sets=np.unique(y[:,0]); g=np.random.default_rng(seed); held=np.isin(y[:,0],g.permutation(sets)[:len(sets)//20]); v,t=(torch.tensor(np.flatnonzero(q)).to(D) for q in (held,~held)) # whole sets of conditions are held back
    m=Net(X.shape[1]).to(D); o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=3e-2); sch=torch.optim.lr_scheduler.OneCycleLR(o,2e-3,total_steps=ep*(len(t)//bs+1),pct_start=.15); f=nn.functional.binary_cross_entropy_with_logits; best=(9,)
    def loss(i): a,z=m(X[i]); w=Y[i][:,0]; return f(a,Y[i]),(lineloss(z,Z[i])*w).sum()/w.sum().clamp(min=1)
    for e in range(ep):
        m.train()
        for i in t[torch.randperm(len(t)).to(D)].split(bs): o.zero_grad(); a,b=loss(i); (a+.3*b).backward(); o.step(); sch.step()
        m.eval()
        with torch.no_grad(): a=float(loss(v)[0])
        if a<best[0]: best=(a,{k:w.detach().cpu().clone() for k,w in m.state_dict().items()},e)
    p=Y[t].mean(0).cpu().numpy(); return dict(w=best[1],mu=mu,sd=sd,check=best[0],best=best[2],prior=np.log(p/(1-p)))
def score(S,Q):
    """-> log-odds for A and B (average of the networks), and the chance of each language to lie on side 1, sides matched between networks"""
    o,zs=[],[]
    for s in S:
        m=Net(len(s['mu'])).to(W.DEV); m.load_state_dict(s['w']); m.eval()
        with torch.no_grad(): r=[m(torch.tensor(((Q[i:i+2000]-s['mu'])/s['sd']).astype(np.float32)).to(W.DEV)) for i in range(0,len(Q),2000)]
        o.append(torch.cat([a for a,_ in r]).cpu().numpy()-s['prior']); z=torch.cat([b for _,b in r]).cpu().numpy()
        if zs: z=z*np.where((z*zs[0]).sum(1)<0,-1,1)[:,None]
        zs.append(z)
    return np.mean(o,0),1/(1+np.exp(-np.mean(zs,0)))
def bank(lo,hi):
    """histories that each found their own conditions (history_layers.py solo); late loans in at most 30% of the words"""
    F=[np.load(f) for f in sorted(glob.glob('data/v3_[0-9]*.npz')) if lo<=int(f.split('_')[-1][:-4])<hi]; X,WW,y,Z=(np.concatenate([f[k] for f in F]) for k in 'XWyZ'); q=y[:,3]<=.3; return X[q],WW[q],y[q],Z[q]
def inputs(X,WW,use,R):
    a=W.feats(X)
    if use: u,p=T.V0[use]; a=np.c_[a,T.extra(WW,T.read(WW,R,T.cover(phrases=p=='phrases'),worst=p=='worst'),u)]
    return a
def spread(hit,sd,n=1000):
    """share of histories and its 95% range, drawing whole sets of conditions"""
    u,i=np.unique(sd,return_inverse=True); a,b=np.bincount(i,hit,len(u)),np.bincount(i,minlength=len(u)); g=np.random.default_rng(0).integers(len(u),size=(n,len(u))); r=a[g].sum(1)/np.maximum(b[g].sum(1),1); return a.sum()/max(b.sum(),1),*np.quantile(r,[.025,.975])
if __name__=='__main__':
    t0=time.time(); mode=sys.argv[1]
    if mode=='train':
        use=sys.argv[3] if len(sys.argv)>3 and sys.argv[3]!='today' else None; tag='texts' if use else 'today'; X,WW,y,Z=bank(1_000_000,2_000_000); Q=inputs(X,WW,use,np.random.default_rng(5)); S=[teach(Q,y,Z[:,0],i) for i in range(int(sys.argv[2]))]; torch.save(dict(nets=S,use=use),f'data/two_net_{tag}.pt'); print(len(X),'histories,',len(S),'networks, best pass',[s['best'] for s in S],'check',[round(s['check'],4) for s in S],round(time.time()-t0),'s')
    if mode=='stress': # kingdoms, centres and odd shapes, without bursts; C against the frozen classifier
        import history_frozen as Fz,history_v2 as H; M=torch.load('data/two_net_today.pt',weights_only=False); D=[np.load(f) for f in sorted(glob.glob('data/v2s_[0-9]*.npz'))]; X=np.concatenate([d['X'] for d in D]); y=np.concatenate([d['y'] for d in D]); s=score(M['nets'],W.feats(X))[0][:,2]; f=Fz.score(torch.load(Fz.OUT,weights_only=False),X); o=[]
        for k,nm in enumerate(H.CASES):
            for w in (0,1): g=(y[:,3]==k)&(y[:,1]==w); o.append(dict(case=nm,line='yes' if w else 'no',n=int(g.sum()),second_over_20=(s[g]>L20).mean(),second_over_3=(s[g]>np.log(3)).mean(),frozen_over_20=(f[g]>L20).mean(),frozen_over_3=(f[g]>np.log(3)).mean()))
        o=pd.DataFrame(o).round(3); o.to_csv('results/two_stress.csv',index=False); print(o.to_string(index=False)); g=lambda x,w:pd.Series(x).rank().values; n=(y[:,1]==0)&(y[:,3]<8); p=(y[:,1]==1)&(y[:,3]<8); auc=lambda x:(g(x[n|p],0)[p[n|p]].sum()-p.sum()*(p.sum()+1)/2)/(p.sum()*n.sum()); print('telling line from no line, cases 1-8: second',auc(s).round(3),'frozen',auc(f).round(3))
    if mode=='judge':
        tag=sys.argv[2]; M=torch.load(f'data/two_net_{tag}.pt',weights_only=False); X,WW,y,Z=bank(2_000_000,3_000_000); s,z=score(M['nets'],inputs(X,WW,M['use'],np.random.default_rng(6))); o=[]; two,bur,sd,th,wv=y[:,1]==1,y[:,4]>0,y[:,0],y[:,2],y[:,4]; print(len(y),'histories,',len(np.unique(sd)),'sets of conditions')
        for q,(k,truth,size) in enumerate((('A old split',two,th),('B later burst',bur,wv),('C any line',two|bur,np.maximum(th,wv)))):
            G={'neither':~two&~bur,'burst only':~two&bur,'split only':two&~bur,'both':two&bur,**{f'true, share {a}-{b}':truth&(size>=a)&(size<b) for a,b in ((.1,.3),(.3,.5),(.5,.7),(.7,.91))}}
            for nm,g in G.items():
                r=dict(question=k,histories=nm,n=int(g.sum()))
                for l,h in (('yes at 20 to 1',s[:,q]>L20),('yes at 3 to 1',s[:,q]>np.log(3)),('no at 3 to 1',s[:,q]<-np.log(3)),('no at 20 to 1',s[:,q]<-L20)): m,a,b=spread(h[g],sd[g]); r[l]=round(m,4); r[l+' range']=f'{a:.1%}-{b:.1%}'
                o.append(r)
        o=pd.DataFrame(o); o.to_csv(f'results/two_judge_{tag}.csv',index=False); print(o.drop(columns=[c for c in o if 'range' in c and '20' not in c]).to_string(index=False)); c=[]
        for q,(k,truth) in enumerate((('A',two),('B',bur),('C',two|bur))): b=pd.cut(s[:,q],[-40,-L20,-np.log(3),0,np.log(3),L20,40],labels=['under 1:20','1:20 to 1:3','1:3 to even','even to 3','3 to 20','over 20']); c.append(pd.DataFrame(dict(b=b,true=truth,said=1/(1+np.exp(-s[:,q]-np.log(truth.mean()/(1-truth.mean())))))).groupby('b',observed=True).agg(n=('true','size'),true=('true','mean'),said=('said','mean')).round(3).assign(question=k))
        c=pd.concat(c); c.to_csv(f'results/two_calibration_{tag}.csv'); print(c.to_string()); hit=np.maximum(((z>.5)==Z[:,0]).mean(1),((z<=.5)==Z[:,0]).mean(1)); print('languages on the right side of a true old line: all',hit[two].mean().round(3),'; when C passes 20 to 1',hit[two&(s[:,2]>L20)].mean().round(3) if (two&(s[:,2]>L20)).any() else None)
