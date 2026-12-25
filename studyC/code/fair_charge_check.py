"""F6: the differentiable normaliser against the fast one; then timing of whole() on List A"""
import sys,time; sys.path.insert(0,'code'); import fair_spread as S,fair_model as F,centre_model as C,real_test as T,numpy as np,torch
F.switch(True); S.ring(True); X,M,_=T.data('A'); t=C.Test(X,M); O,J,pr,st=t.ord.fit(); R=np.random.default_rng(0); f=R.normal(size=(5,S.V)); b=R.uniform(.2,2,5)
new=S.lognorm(torch.tensor(J).double(),torch.tensor(b),torch.tensor(f)).numpy(); old=[np.log(S.zsel(S.edges(b[i]*J),np.exp(f[i]),S.VAR,S.NS,S.PAR,S.MAP,np.zeros(S.V),np.zeros((S.V,S.V)),0.,np.ones((S.V+2,2**(S.W+1))))+1+np.exp(f[i].sum())) for i in range(5)]
print('normalisers differ by at most',abs(new-np.array(old)).max(),'| settings kept',len(S.prepare(t,O,J,st)['ch'])); a=time.time(); r=S.whole(t,J,1); print('List A, own borders, log10 odds: full charge %.2f, none %.2f, old charge %.2f, share %.2f'%(*r[:3],r[3]['share'].mean()),'| %.0f s'%(time.time()-a))
