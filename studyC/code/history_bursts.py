"""What odds from the frozen network are worth if a later burst of new words over the middle is thought possible with some chance.   -> results/burst_chance.csv
Uses the histories made with WAVES=1 (history_real.py): half have a burst that replaced .1-.9 of the words, equally often in both stories."""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch,history_words as H,history_frozen as F
V,z=H.load(1_900_000,2_000_000,keys='Xy',kind='w5v'); w=z[:,-3]>0; two=z[:,1]==1; o=[]; g=np.random.default_rng(0)
for nm,S in (('frozen',torch.load(F.OUT,weights_only=False)),('taught on 13,000 (waves.csv)',torch.load('data/waves_net.pt',weights_only=False)['never shown waves'])):
    s=F.score(S,V)
    for lab,q in (('over 20',s>np.log(20)),('3 to 20',(s>np.log(3))&(s<=np.log(20)))):
        r={(a,b):q[(two==a)&(w==b)] for a in (True,False) for b in (True,False)}; f=lambda r,c:((1-c)*r[True,False].mean()+c*r[True,True].mean())/((1-c)*r[False,False].mean()+c*r[False,True].mean())
        B=[{k:g.choice(v,len(v)) for k,v in r.items()} for _ in range(1000)]
        for c in (0,.01,.05,.1,.25,.5): o.append(dict(network=nm,reading=lab,chance_of_burst=c,odds_for_two=f(r,c),low=np.quantile([f(b,c) for b in B],.05),high=np.quantile([f(b,c) for b in B],.95),one_no_burst=r[False,False].mean(),one_burst=r[False,True].mean(),two_no_burst=r[True,False].mean(),two_burst=r[True,True].mean()))
o=pd.DataFrame(o).round(3); o.to_csv('results/burst_chance.csv',index=False); print(o.to_string(index=False))
