"""Third round (stage 4): the classifier trained on both banks of history_wide.py (rounds 2 and 3), on how alike each pair of languages is. Shapes are compared on histories left out of the training.
history_final.py try      compares shapes      history_final.py train SHAPE  -> data/final_net.pt and data/final_held.csv"""
import sys,os,glob; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
SH={'as before':dict(h=128,p=.4,wd=3e-3,cols='all'),'stronger brakes':dict(h=128,p=.6,wd=3e-2,cols='all'),'lines only':dict(h=128,p=.5,wd=1e-2,cols='lines'),'small':dict(h=48,p=.5,wd=3e-2,cols='all')}
def bank():
    from history_wide import NP; X=[];Y=[]
    for r,p in ((2,'data/wide_[0-9]*.npz'),(3,'data/w3_[0-9]*.npz'),(4,'data/w4_[0-9]*.npz')):
        for f in sorted(glob.glob(p),key=lambda f:int(f.split('_')[-1][:-4])): z=np.load(f); X.append(z['X'][:,:NP]); y=z['y'][:,:5]; Y.append(np.c_[y,np.full(len(y),r),z['y'][:,5]])
    X,Y=np.concatenate(X),np.concatenate(Y); return X,Y,(Y[:,0]//2%20<2)
def inputs(X,cols):
    from history_classifier import feats; f=feats(X); return f if cols=='all' else f[:,X.shape[1]:]
def fit(a):
    import torch; torch.set_num_threads(1); from history_classifier import net; sh,seed,tmp=a; z=np.load(tmp); c=SH[sh]; X,y=torch.tensor(z['Q']),torch.tensor(z['y'],dtype=torch.float32); torch.manual_seed(seed); k=torch.randperm(len(X)); v,t=k[:len(X)//10],k[len(X)//10:]; m=net(X.shape[1],c['h'],c['p']); o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=c['wd']); L=torch.nn.BCEWithLogitsLoss(); best=(9,None); bad=0
    for e in range(60):
        m.train()
        for i in torch.randperm(len(t)).split(128): o.zero_grad(); L(m(X[t[i]])[:,0],y[t[i]]).backward(); o.step()
        m.eval()
        with torch.no_grad(): l=float(L(m(X[v])[:,0],y[v]))
        if l<best[0]: best=(l,{a:b.clone().numpy() for a,b in m.state_dict().items()}); bad=0
        else: bad+=1
        if bad>=10: break
    return best[1]
def score(s,X):
    import torch; from history_classifier import net; Q=torch.tensor((inputs(X,SH[s['shape']]['cols'])-s['mu'])/s['sd'],dtype=torch.float32); o=[]
    for w in s['w']:
        m=net(Q.shape[1],SH[s['shape']]['h'],SH[s['shape']]['p']); m.load_state_dict({k:torch.tensor(v) for k,v in w.items()}); m.eval()
        with torch.no_grad(): o.append(m(Q)[:,0].numpy())
    return np.mean(o,0)
def learn(sh,X,y,pool,nets=5):
    Q=inputs(X,SH[sh]['cols']); mu,sd=Q.mean(0),Q.std(0)+1e-6; tmp=f'data/tmp_{sh.replace(" ","_")}_{os.getpid()}.npz'; np.savez(tmp,Q=((Q-mu)/sd).astype(np.float32),y=y); w=pool.map(fit,[(sh,s,tmp) for s in range(nets)],chunksize=1); os.remove(tmp); return dict(w=w,mu=mu,sd=sd,shape=sh)
def tell(nm,s,two,th):
    c=np.quantile(s[two==0],.95); ll=np.log1p(np.exp(np.where(two==1,-s,s))); g=lambda a,b:(s[(two==1)&(th>=a)&(th<b)]>c).mean(); print(f'{nm:16s} right {((s>0)==(two==1)).mean():.1%}, surprise {ll.mean():.3f} (+-{1.6*ll.std()/len(ll)**.5:.3f}); at 5% finds .1-.3 {g(.1,.3):.0%}, .3-.5 {g(.3,.5):.0%}, .5-.7 {g(.5,.7):.0%}, .7-.9 {g(.7,.91):.0%} | over 20:1 one {(s[two==0]>3).mean():.1%} two {(s[two==1]>3).mean():.0%} | under 1:20 one {(s[two==0]<-3).mean():.0%} two {(s[two==1]<-3).mean():.1%}',flush=True)
if __name__=='__main__':
    import pickle; X,Y,h=bank(); r3=h&(Y[:,5]==3); print(len(X),'histories;',(~h).sum(),'to learn from; judged on',r3.sum(),'of round 3 and',(h&~r3).sum(),'of round 2')
    with mp.Pool(5) as p:
        for sh in (SH if sys.argv[1]=='try' else [sys.argv[2]]):
            s=learn(sh,X[~h],Y[~h,1],p,5 if sys.argv[1]=='try' else 15); [tell(f'{sh}, r{r}',score(s,X[q]),Y[q,1],Y[q,2]) for r,q in ((3,r3),(2,h&~r3))]
            if sys.argv[1]=='train': pickle.dump(s,open('data/final_net.pkl','wb')); d=pd.DataFrame(Y[h],columns='seed two th L tries round slow'.split()); d['score']=score(s,X[h]); d.to_csv('data/final_held.csv',index=False)
