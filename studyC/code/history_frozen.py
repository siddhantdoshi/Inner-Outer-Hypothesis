"""The frozen version (data/frozen_net.pt, SHA-256 begins 7b206450a14c55ac): 'pairs' networks (history_words.py) taught on the realistic histories of history_real.py, seeds 1,000,000-1,999,999, judged on seeds from 2,000,000.
history_frozen.py train NETS [HOW_MANY]  -> data/frozen_net.pt     judge     stress  -> results/stress_table.csv     curve"""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch; from torch import nn; import history_words as H
OUT='data/frozen_net.pt'
def teach(X,y,seed,ep=12,bs=256):
    torch.manual_seed(seed); Q=H.feats(X); mu,sd=Q.mean(0),Q.std(0)+1e-6; Q=torch.tensor((Q-mu)/sd).to(H.DEV); Y=torch.tensor(y,dtype=torch.float32).to(H.DEV); k=torch.randperm(len(Q)); v,t=k[:len(Q)//25].to(H.DEV),k[len(Q)//25:].to(H.DEV); m=H.Pairs(Q.shape[1]).to(H.DEV); o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=3e-2); sch=torch.optim.lr_scheduler.OneCycleLR(o,2e-3,total_steps=ep*(len(t)//bs+1),pct_start=.15); L=nn.BCEWithLogitsLoss(); best=(9,)
    for e in range(ep):
        m.train()
        for i in t[torch.randperm(len(t)).to(H.DEV)].split(bs): o.zero_grad(); L(m(Q[i]),Y[i]).backward(); o.step(); sch.step()
        m.eval()
        with torch.no_grad(): a=float(L(m(Q[v]),Y[v]))
        if a<best[0]: best=(a,{q:w.detach().cpu().clone() for q,w in m.state_dict().items()},e)
    return dict(w=best[1],mu=mu,sd=sd,kind='pairs',n=len(X),check=best[0],best=best[2])
def score(S,X,each=False): o=np.array([H.apply(s,X,None) for s in S]); return o if each else o.mean(0)
def honest(s,two):
    b=pd.cut(s,[-20,-np.log(20),-np.log(3),0,np.log(3),np.log(20),40],labels=['under 1:20','1:20 to 1:3','1:3 to even','even to 3','3 to 20','over 20']); return pd.DataFrame(dict(b=b,two=two,p=1/(1+np.exp(-s)))).groupby('b',observed=True).agg(histories=('two','size'),really_two=('two','mean'),said=('p','mean')).round(3)
if __name__=='__main__':
    mode=sys.argv[1]; t=time.time()
    if mode in('train','curve'):
        X,y=H.load(1_000_000,2_000_000,int(sys.argv[3]) if len(sys.argv)>3 else 10**9,'Xy','w5'); V,z=H.load(2_000_000,3_000_000,keys='Xy',kind='w5'); q=y[:,15]<=.3; X,y=X[q],y[q]; q=z[:,15]<=.3; V,z=V[q],z[q] # undetected loans in at most 30% of words
        if mode=='curve':
            g=np.random.default_rng(0).permutation(len(X))
            for n in [len(X)//8,len(X)//4,len(X)//2,len(X)]: S=[teach(X[g[:n]],y[g[:n],1],s) for s in range(3)]; H.tell(f'{n} histories',score(S,V),z)
        else: S=[teach(X,y[:,1],s) for s in range(int(sys.argv[2]))]; torch.save(S,OUT); print(len(X),'histories,',len(S),'networks,',round(time.time()-t),'s; best pass',[s['best'] for s in S]); H.tell('on histories they learnt',score(S,X[:5000]),y[:5000]); H.tell('held back',score(S,V),z)
    if mode=='judge':
        S=torch.load(OUT,weights_only=False); V,z=H.load(2_000_000,3_000_000,keys='Xy',kind='w5'); q=z[:,15]<=.3; V,z=V[q],z[q]; s=score(S,V); H.tell('held back',s,z); print(honest(s,z[:,1])); honest(s,z[:,1]).to_csv('results/frozen_calibration.csv'); pd.DataFrame(dict(two=z[:,1],share=z[:,2],score=s)).to_csv('data/frozen_held.csv',index=False)
        for nm,a,b in (('one',-1,.05),('two .1-.3',.05,.3),('two .3-.5',.3,.5),('two .5-.7',.5,.7),('two .7-.9',.7,.91)): q=s[(z[:,2]>=a)&(z[:,2]<b)]; print(f'{nm} ({len(q)}): over 20 {(q>np.log(20)).mean():.1%}, 3-20 {((q>np.log(3))&(q<=np.log(20))).mean():.0%}, between {(np.abs(q)<=np.log(3)).mean():.0%}, under a third {(q<-np.log(3)).mean():.0%}, under a twentieth {(q<-np.log(20)).mean():.0%}')
    if mode=='stress':
        import history_real as R; S=torch.load(OUT,weights_only=False); X,z=H.load(0,10**9,keys='Xy',kind='w5s'); s=score(S,X); o=[]
        for i,c in enumerate(R.CASES):
            q=z[:,5]==i; a,b=s[q&(z[:,1]==0)],s[q&(z[:,1]==1)]
            if len(a)+len(b): o.append(dict(case=c,one=len(a),two=len(b),one_over_20=(a>np.log(20)).mean(),one_over_3=(a>np.log(3)).mean(),one_under_third=(a<-np.log(3)).mean(),two_over_20=(b>np.log(20)).mean(),two_over_3=(b>np.log(3)).mean(),two_under_third=(b<-np.log(3)).mean(),draws_one=np.median(z[q&(z[:,1]==0),4])+1 if len(a) else np.nan,draws_two=np.median(z[q&(z[:,1]==1),4])+1 if len(b) else np.nan))
        o=pd.DataFrame(o).round(3); o.to_csv('results/stress_table.csv',index=False); print(o.to_string(index=False))
