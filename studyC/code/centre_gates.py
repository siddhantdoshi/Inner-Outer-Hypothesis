"""Gates 2 and 3: summary of results/centre_worlds.txt"""
import numpy as np,pandas as pd
d=pd.read_csv('results/centre_worlds.txt',sep=' ',header=None,names='kind seed centre none share'.split()); c=np.log10(20)
for k,g in d.groupby('kind'):
    for n in ('centre','none'): v=g[n]; print(k,len(g),'model with centre' if n=='centre' else 'model without  ','median x%.2g, 5%% x%.2g, 95%% x%.2g | above x20: %d, below 1/20: %d, below x1: %d'%(*(10**v.quantile(q) for q in (.5,.05,.95)),(v>c).sum(),(v<-c).sum(),(v<0).sum()))
