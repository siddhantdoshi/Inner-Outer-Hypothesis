"""How much do such maps know at all? A classifier trained on the bank of invented histories (history_bank.py) to tell one migration from two, tested on histories it has not seen.
Inputs per history: how alike each pair of languages is, in border and test words, and for 160 possible lines the likeness within sides minus across, after removing distance. If it does no better than trace(), the limit is in the maps, not in the method."""
import sys,glob; sys.path.insert(0,'code'); import numpy as np,torch; torch.set_num_threads(3); import history_worlds as H; from trace_model import D2,V
U=np.triu_indices(V,1); S=(H.Z[:,:,None]==H.Z[:,None,:])[:,U[0],U[1]].astype(np.float32); d=D2[U]/1000; B=np.c_[np.ones(len(d)),d,d**2,np.exp(-d/.3)]; PJ=np.eye(len(d))-B@np.linalg.pinv(B)
def feats(X):
    n=len(d); b,t=X[:,:n],X[:,n:]; w=S/S.sum(1,keepdims=True)-(1-S)/(1-S).sum(1,keepdims=True); f=lambda A:(A@PJ)@w.T; fb,ft=f(b),f(t); return np.c_[b,t,fb*3,ft*3,(ft-fb)*3,np.sort(ft,1)[:,-5:]*3,np.sort(ft-fb,1)[:,-5:]*3]
def net(n,h=128,p=.4): return torch.nn.Sequential(torch.nn.Linear(n,h),torch.nn.ReLU(),torch.nn.Dropout(p),torch.nn.Linear(h,32),torch.nn.ReLU(),torch.nn.Dropout(p),torch.nn.Linear(32,1))
def train(X,y,seed,ep=60,wd=3e-3):
    torch.manual_seed(seed); X,y=torch.tensor(X,dtype=torch.float32),torch.tensor(y,dtype=torch.float32); k=torch.randperm(len(X)); v,t=k[:len(X)//8],k[len(X)//8:]; m=net(X.shape[1]); o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=wd); best=(9,None); L=torch.nn.BCEWithLogitsLoss()
    for e in range(ep):
        m.train()
        for i in torch.randperm(len(t)).split(64): o.zero_grad(); L(m(X[t[i]])[:,0],y[t[i]]).backward(); o.step()
        m.eval(); 
        with torch.no_grad(): l=float(L(m(X[v])[:,0],y[v]))
        if l<best[0]: best=(l,{a:b.clone() for a,b in m.state_dict().items()})
    m.load_state_dict(best[1]); m.eval(); return m
if __name__=='__main__':
    F=[np.load(f) for f in sorted(glob.glob('data/bank_*.npz'))]; X=np.concatenate([f['X'] for f in F]); Y=np.concatenate([f['y'] for f in F]); g=np.random.default_rng(0); k=g.permutation(len(X)); X,Y=X[k],Y[k]; Q=feats(X); n=int(len(X)*.75); mu,sd=Q[:n].mean(0),Q[:n].std(0)+1e-6; Q=(Q-mu)/sd
    ms=[train(Q[:n],Y[:n,0],s) for s in range(5)]
    with torch.no_grad(): s=torch.stack([m(torch.tensor(Q[n:],dtype=torch.float32))[:,0] for m in ms]).mean(0).numpy()
    T=Y[n:]; one=T[:,2]==0; cut=np.quantile(s[one],.95); print(len(X),'histories,',len(T),'held out; right side of even:',((s>0)==(T[:,0]==1)).mean().round(3)); 
    for nm,q in (('ordinary',one),('dense',T[:,2]==1),('late loans',T[:,2]==2),*[(f'two, share {a}-{b}',(T[:,2]==3)&(T[:,1]>=a)&(T[:,1]<b)) for a,b in ((.1,.3),(.3,.5),(.5,.7),(.7,.9))]): print(f'  {nm:18s} n {q.sum():4d}  passes the 5% cut {(s[q]>cut).mean():.0%}; median log-odds {np.median(s[q]):+.2f}; odds above 20 to 1 {(s[q]>3).mean():.0%}, below 1 to 20 {(s[q]<-3).mean():.0%}')
