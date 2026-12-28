"""Can an old split be told from a later wave of new words? Histories where waves are equally common in both stories (history_real.py with WAVES=1). An old line should have faded more in fast words than in slow ones; a late one should look alike in both.
Compares a network never shown waves with one taught on them.   history_waves.py [NETS]"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch,history_words as H,history_frozen as F
n=int(sys.argv[1]) if len(sys.argv)>1 else 4; X,y=H.load(1_100_000,1_800_000,keys='Xy',kind='w5v'); V,z=H.load(1_900_000,2_000_000,keys='Xy',kind='w5v'); q=y[:,-3]==0; k=q.sum(); g=np.random.default_rng(0); m=g.choice(len(X),k,False) # same number of histories, same kinds of lines; the only difference is whether waves occur among them
S={'never shown waves':[F.teach(X[q],y[q,1],s) for s in range(n)],'taught on waves':[F.teach(X[m],y[m,1],s) for s in range(n)]}; torch.save(S,'data/waves_net.pt'); w,when,sd=z[:,-3],z[:,-2],z[:,-1]; two=z[:,1]==1; o=[]; print(k,'histories to learn from each;',len(V),'to judge')
for nm,q in S.items():
    s=F.score(q,V); H.tell(nm,s,z); c=np.quantile(s[~two&(w==0)],.95)
    for k,m in (('no wave',w==0),('wave a third of the way',(w>0)&(when==0)),('wave two thirds of the way',(w>0)&(when==1)),('wave at the end',(w>0)&(when==2)),('strong wave (over half the words), same area for all',(w>.5)&(sd==0))):
        g=lambda x:(s[m&x]>c).mean(); big=two&(z[:,2]>.5); o.append(dict(network=nm,case=k,one=(m&~two).sum(),two=(m&two).sum(),one_past_5pct_bar=g(~two),two_past_5pct_bar=g(two),two_strong_line=g(big),one_over_20=(s[m&~two]>np.log(20)).mean(),two_over_20=(s[m&two]>np.log(20)).mean(),rank=((s[m&two][:,None]>s[m&~two][None])).mean()))
o=pd.DataFrame(o).round(3); o.to_csv('results/waves.csv',index=False); print(o.to_string(index=False))
