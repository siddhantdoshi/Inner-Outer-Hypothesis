"""Known answers for fair_spread.py: (1) no pull towards the groups -> ratio 1 for every form; (2) no neighbours -> normaliser equals the product formula; (3) averaged over maps drawn from ordinary history, the ratio is 1"""
import sys; sys.path.insert(0,'code'); import fair_spread as S,fair_model as F,centre_model as C,real_test as TT,numpy as np,torch
F.switch(True); X,M,_=TT.data('A'); t=C.Test(X,M); O,J,pr,st=t.ord.fit(); R=np.random.default_rng(1); W2=2**(S.W+1); V=S.V
def ratio(t,O,z,G,st,J): p=S.prepare(t,O,J,st); o=np.zeros(t.F); S.carry(z,p['E'],p['cb'],p['ch'],p['L0'],p['qu'],p['un'],(t.X@z).astype(float),p['S'],G,S.VAR,S.NS,S.PAR,S.MAP,p['R1'],p['R2'],o,np.ones((V+2,W2)),np.ones(V)); return o
z=(R.random(V)<.5).astype(np.int64); r=ratio(t,O,z,np.array([1e-9]*3),st,J); print('(1) ratio with no pull: %.3f to %.3f (cells kept hold 95%% of the weight)'%(r.min(),r.max()))
f=np.where(z==1,1.3,-.4); q=1/(1+np.exp(-f)); from math import prod; d=np.ones(1); 
for x in q: d=np.convolve(d,[1-x,x])
exact=np.log(d[3:V-2].sum())+np.log1p(np.exp(f)).sum(); print('(2) normaliser %.6f, formula %.6f'%(np.log(S.zsel(S.edges(0*J),np.exp(f),S.VAR,S.NS,S.PAR,S.MAP,np.ones(V),np.ones((V,V)),0.,np.ones((V+2,W2)))),exact))
# (3) maps drawn by Gibbs from ordinary history, cells b,h by weight, selection applied
n=6000; w=(torch.log_softmax(st[1],0)[:,None]+torch.log_softmax(st[2],0)[None]).reshape(-1).exp().numpy(); c=R.choice(len(w),n,p=w/w.sum()); b,h=F.BB.numpy()[c],F.HH.numpy()[c]; A=np.zeros((V,V)); A[S.EA[:,0],S.EA[:,1]]=J; A=A+A.T; x=(R.random((n,V))<.5)*1.
for it in range(600):
    for i in range(V):
        new=(R.random(n)<1/(1+np.exp(-(h+b*((2*x-1)@A[i])))))*1.; y=x.sum(1)-x[:,i]+new; ok=(y>=3)&(y<=V-3); x[ok,i]=new[ok]
ok=(x.sum(1)>=3)&(x.sum(1)<=V-3); x=x[ok].astype(int); t2=C.Test(x,np.ones_like(x)); O2=np.logaddexp.reduce(t2.ord.fill(torch.tensor(J).double()).numpy()-F.logZsel(torch.tensor(J).double()).numpy()[None]+np.log(w)[None],axis=1)
MID=np.isin(C.NM,['Braj','Kannauji','Bundeli','Awadhi','Bagheli','Bhojpuri','Magahi','Maithili','Sadri','Malvi','Nimadi','Marwari','Dhundari','Hindi-Urdu','Haryanvi','Chhattisgarhi']).astype(np.int64)
import os
for keep in (.95,.98,.995):
    S.KEEP=keep
    for n_,zz in (('middle',MID),('random',z)):
        for g in ([.35],[.7],[2.2]): r=ratio(t2,O2,zz,np.array(g),st,J); print('(3) kept',keep,n_,'line, pull',g[0],': average %.3f +- %.3f, biggest single map supplies %.0f%%'%(r.mean(),r.std()/len(r)**.5,100*r.max()/r.sum()),flush=True)
