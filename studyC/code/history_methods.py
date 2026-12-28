"""Our equation against the frozen network, on the same held-back histories (strict match with the real border words, loans in at most 30% of the words).   history_methods.py [HOW_MANY]"""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch,multiprocessing as mp,history_words as H,history_frozen as F,history_where as Q
if __name__=='__main__':
    t=time.time(); n=int(sys.argv[1]) if len(sys.argv)>1 else 1500; X,W,y=H.load(2_002_000,3_000_000,n,'XWy','w5'); q=y[:,15]<=.3; X,W,y=X[q],W[q],y[q]
    with mp.Pool(int(os.environ.get('CORES','4'))) as p: e=np.array([r[0] for r in p.imap(Q._e,list(W),chunksize=4)])
    s=F.score(torch.load(F.OUT,weights_only=False),X); two=y[:,1]==1; g=np.random.default_rng(0); o=[]; b=g.integers(0,5,len(y)); both=np.zeros(len(y)); z=np.c_[np.ones(len(y)),(s-s.mean())/s.std(),(np.clip(e,-20,60)-np.clip(e,-20,60).mean())/np.clip(e,-20,60).std()]
    for f in range(5): # equation and network together, weights learnt without the history judged
        w=np.zeros(3); a,c=z[b!=f],two[b!=f]
        for _ in range(30): p=1/(1+np.exp(-a@w)); w+=np.linalg.solve((a*(p*(1-p))[:,None]).T@a+np.eye(3),a.T@(c-p)-w)
        both[b==f]=z[b==f]@w
    for nm,v in (('equation',e),('network',s),('both',both)):
        c=np.quantile(v[~two],.95); r=dict(method=nm,one=(~two).sum(),two=two.sum(),rank=((v[two][:,None]>v[~two][None])).mean())
        for a,d in ((.1,.3),(.3,.5),(.5,.7),(.7,.91)): m=two&(y[:,2]>=a)&(y[:,2]<d); r[f'finds {a}-{min(d,.9)}']=(v[m]>c).mean()
        r['said over 20 to 1, one']=(v[~two]>np.log(20)).mean() if nm!='both' else np.nan; o.append(r)
    o=pd.DataFrame(o).round(3); o.to_csv('results/history_methods.csv',index=False); print(o.to_string(index=False)); print(round(time.time()-t),'s')
