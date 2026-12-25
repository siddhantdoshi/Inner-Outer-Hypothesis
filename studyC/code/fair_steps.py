"""One correction at a time, and together (F1, F2, F4). Usage: fair_steps.py LIST SEED"""
import sys; sys.path.insert(0,'code'); import fair_model as F,centre_model as C,real_test as T,bayes_masked as K,numpy as np
w,s=sys.argv[1],int(sys.argv[2]); X,M,_=T.data(w); JC=K.ordinary(*T.data('C' if w!='C' else 'A')[:2])[1]; JO=K.ordinary(X,M)[1]; one=np.ones(75); g=lambda x:'x%.3g'%10**x
for sel in (False,True):
    F.switch(sel); t=C.Test(X,M); r,a,b,al=F.fair(t,[JO,JC,one],seed=s,tune=False); v=lambda x:x[0]+x[1]; rl=(max(v(x[1]) for x in al)-max(v(x[0]) for x in al))/np.log(10)
    print(w,s,'F1' if sel else 'as before','F4 | own borders',g(r),'| with F2',g(rl),'| other list',g(t.run(J=JC,seed=s,final=(2500,70))),'| equal',g(t.run(J=one,seed=s,final=(2500,70))),'| share carried %.2f'%b[5]['share'].mean(),'| per start, untuned:',' '.join(g((x[1][0]-max(y[0][0] for y in al))/np.log(10)) for x in al),flush=True)
