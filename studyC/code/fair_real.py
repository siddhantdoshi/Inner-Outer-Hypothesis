"""Real lists through exactly the same steps as fair_worlds.py. Usage: fair_real.py LIST SEED [START]; START: own (default), other, equal"""
import sys; sys.path.insert(0,'code'); a=sys.argv[1:]; sys.argv=['x','lib']; import fair_spread as S,fair_model as F,centre_model as C,fair_run as U,real_test as T,bayes_masked as K,numpy as np
w,s=a[0],int(a[1]); how=a[2] if len(a)>2 else 'own'; X,M=U.lists(w); JC=K.ordinary(*T.data('A' if w=='C' or w.startswith('loan') else 'C')[:2])[1]; F.switch(True); S.ring(True); t=C.Test(X,M)
J0={'own':lambda:t.ord.fit()[1],'other':lambda:JC,'equal':lambda:np.ones(75)}[how](); full,none,old,d=S.whole(t,J0,s); O,_,_,st=t.ord.fit(J=JC); b2,_=S.odds(t,O,JC,st,250,22,s); O,_,_,st=t.ord.fit(J=np.ones(75)); b3,_=S.odds(t,O,np.ones(75),st,250,22,s)
print(w,len(X),s,how,'%.3f %.3f %.3f %.3f %.3f %.3f'%(full,none,old,b2/np.log(10),b3/np.log(10),d['share'].mean()),'|',U.side(d),flush=True)
np.savez(f'/private/tmp/claude-501/s/796253058848/scratchpad/real_{w}_{s}_{how}.npz',**{k:d[k] for k in ('z','share','mig','J')})
