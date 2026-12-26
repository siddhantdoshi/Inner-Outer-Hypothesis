"""Why does list C show nothing? Puts C's weaknesses into List A. Usage: fair_whyc.py gaps|hindi|both|nogrammar|random14|C SEED"""
import sys; sys.path.insert(0,'code'); k,s=sys.argv[1],int(sys.argv[2]); sys.argv=['x','lib']; import fair_spread as S,fair_model as F,centre_model as C,fair_run as U,real_test as T,numpy as np
R=np.random.default_rng(s+500); XC,MC,_=T.data('C'); X,M=U.lists('Ahindi' if k in('hindi','both') else 'C' if k=='C' else 'A'); X=X.copy(); M=M.copy()
if k in('hindi','both'):
    OFF=np.isin(C.NM,['Braj','Kannauji','Bundeli','Awadhi','Bagheli','Bhojpuri','Magahi','Maithili','Sadri','Malvi','Nimadi','Marwari','Dhundari','Haryanvi','Chhattisgarhi','Kumaoni','Garhwali']); h=X[:,[C.HI]]; ok=(M[:,[C.HI]]>0)&(M>0); r=np.where(X==h,.09,np.where(OFF,.56,.22)); r[:,C.HI]=0; X=np.where(ok&(R.random(X.shape)<r),1-X,X)
if k in('gaps','both'): M=M*MC[R.choice(len(MC),len(M),replace=False)]
if k in('nogrammar','random14'):
    n=list(T.data('A')[2]); w=[i for i,a in enumerate(n) if any(q in a for q in ('A: I (','A: my','A: our','A: you','A: he (','of a father','from a father','plural of','A: is (','A: was','present:','agent marker','A: past','A: future'))]; assert len(w)==14; w=w if k=='nogrammar' else R.choice(len(X),14,replace=False); keep=np.setdiff1d(np.arange(len(X)),w); X,M=X[keep],M[keep]
X=X*M; q=(X.sum(1)>=3)&((M-X).sum(1)>=3); X,M=X[q],M[q]; F.switch(True); S.ring(True); t=C.Test(X,M); full,none,old,d=S.whole(t,t.ord.fit()[1],s); print(k,s,len(X),'%.2f %.2f %.2f'%(full,none,d['share'].mean()),flush=True)
