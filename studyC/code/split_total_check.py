"""Is split_total.py right? The line between 'added up exactly' and 'sampled' (CUT) is arbitrary, so moving it must not change the total."""
import sys; sys.path.insert(0,'code'); import numpy as np,real_test as T,split_total as Q; from real_test import K
from split_total import given
for k,b in (('A','own'),('A','C'),('C','own')):
    X,M,_=T.data(k); O=K.ordinary(X,M)[0] if b=='own' else given(X,M,K.ordinary(*T.data(b)[:2])[1])[0]
    for c in (100,300,1000,3000): Q.CUT=np.log(c); t,p=Q.total(X,M,O,0,sweeps=50,N=120,starts=2); print(f'{k}, borders {b}, line at {c}: x{t:.3g} (exact part {p:.3g}, sampled part {t-p:.3g})',flush=True)
