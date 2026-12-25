"""Fairness check: the two-migration story learns its borders from several starting points, not only from the one-migration answer. Usage: centre_starts.py LIST"""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,bayes_masked as K,numpy as np
w=sys.argv[1]; X,M,_=T.data(w); s=C.Test(X,M); other=K.ordinary(*T.data('C' if w!='C' else 'A')[:2])[1]; wt=st=None
for _ in range(4): O,J,pr,st=s.ord.fit(wt,st); e,*_,wt=s.one(O,J)
v1=O.sum()+pr+e; print(w,'one migration: total %.2f'%v1)
for n,J0 in (('from one-migration borders',J),('from the other list',other),('from equal borders',np.ones(75))):
    O2,_,_,_=s.ord.fit(J=J0); _,bf,d=s.pair(O2,J0,1000,40,1); w2=d['ordi']; st2=None; b=-1e9
    for i in range(7):
        O2,J2,p2,st2=s.ord.fit(w2,st2,steps=40); e2,bf,d=s.pair(O2,J2,1000,40,i+2); w2=d['ordi']; b=max(b,O2.sum()+p2+e2+bf)
    print(f'  two migrations, {n}: x{10**((b-v1)/np.log(10)):.3g}, carried share {d["share"].mean():.3f}',flush=True)
