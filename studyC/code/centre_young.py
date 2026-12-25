"""Which line do the ten young forms share, is it the line of the late loans, and does it hang on one form? Usage: centre_young.py line|leave"""
import sys; sys.path.insert(0,'code'); import centre_model as C,centre_matched as Q,real_test as T,bayes_masked as K,numpy as np,pandas as pd
X,M,_=T.data('A'); D=pd.read_csv('results/old_stage_words.csv'); st=D.stage.values; y=np.flatnonzero(st=='later'); o=np.flatnonzero(np.isin(st,['Sanskrit','Prakrit'])); JC=K.ordinary(*T.data('C')[:2])[1]; JA=K.ordinary(X,M)[1]
def line(t,J): d=t.run(J=J,seed=1,final=(3000,80),detail=True); z=d[1]['z']; return d[0],np.where(z[:,[C.HI]]==1,z,1-z).mean(0),d[1]
if sys.argv[1]=='line':
    a,z1,d1=line(C.Test(X[y],M[y]),JC); b,z2,_=line(C.Test(X[o],M[o]),JC); LX,LM=Q.loans('all'); c,z3,_=line(C.Test(LX,LM),JA); from old_change import MID; mid=np.isin(C.NM,MID)
    print('young x%.3g, old x%.3g, loans x%.3g'%(10**a,10**b,10**c)); print(pd.DataFrame(dict(young=z1,old=z2,loans=z3,middle=mid.astype(int)),index=C.NM).sort_values('young',ascending=False).round(2).to_string()); print('agreement (correlation): young-loans %.2f, young-old %.2f, old-loans %.2f, young-middle %.2f, loans-middle %.2f'%tuple(np.corrcoef(p,q)[0,1] for p,q in ((z1,z3),(z1,z2),(z2,z3),(z1,mid),(z3,mid))))
    print('chance each young form follows the line:',', '.join(f'{D.meaning[i]} {v:.2f}' for i,v in zip(y,d1['mig'])))
else:
    for i in y: k=[j for j in y if j!=i]; t=C.Test(X[k],M[k]); print('without',D.meaning[i],'x%.3g (other list), x%.3g (equal)'%(10**t.run(J=JC,seed=2),10**t.run(J=np.ones(75),seed=2)),flush=True)
