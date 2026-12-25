"""Both gates for the corrected model. Usage: fair_worlds.py KIND FIRST LAST ; prints odds with the one story's own borders (corrected) and the published method's reading of the same world.
one     hard borders + centre, no second migration (as in note 17)          oneS  same, and centre words spread afterwards
two15/two30  15/30% of forms follow the line round the middle, about 80% survival      spread15/spread30  same, and carried words spread afterwards (g=1.4)"""
import sys; sys.path.insert(0,'code'); import fair_spread as S,fair_model as F,centre_model as C,centre_worlds as W,split_total as SP,real_test as T,bayes_masked as K,numpy as np
X,M,_=T.data('A'); J=K.ordinary(X,M)[1]; Q=SP.how(X,M,J); V=C.V; A=np.zeros((V,V)); A[C.EA[:,0],C.EA[:,1]]=J; A=A+A.T; BBn,HHn=F.BB.numpy(),F.HH.numpy(); kind=sys.argv[1]; JC=K.ordinary(*T.data('C')[:2])[1]; share={'15':.15,'30':.3}.get(kind[-2:],0); spread='S' in kind or 'spread' in kind
def field(z,m,q,R):
    while True:
        c=R.choice(len(q),p=q/q.sum()); b,h=BBn[c],HHn[c]; g=1.4*(1 if R.random()<.5 else -1); f=h+g*(2*z-1); x=(R.random(V)<1/(1+np.exp(-f)))*1.
        for _ in range(300):
            for i in range(V): x[i]=R.random()<1/(1+np.exp(-(f[i]+b*((2*x-1)@A[i]))))
        y=(x*m).astype(int)
        if y.sum()>=3 and (m-y).sum()>=3: return y
for s in range(int(sys.argv[2]),int(sys.argv[3])):
    if not spread: Y=W.world(X,M,J,Q,{'one':'one','two15':'two15','two30':'two30'}[kind],s)
    else:
        R=np.random.default_rng(s+90000); Y=SP.world(X,M,J,Q,s)[0]*M; o=[C.order(R.choice(np.flatnonzero(W.mid)),w) for w in (C.KM,C.KM/J)]
        for f in range(len(X)):
            if R.random()<share: Y[f]=field(W.mid,M[f],Q[f],R)
            elif R.random()<.3: z=np.zeros(V,int); z[o[R.integers(2)][:R.integers(1,V)]]=1; Y[f]=field(z,M[f],Q[f],R)
    F.switch(True); S.ring(True); t=C.Test(Y,M); O,JJ,_,st=t.ord.fit(); O,JJ,_,st=t.ord.fit(J=JJ); b,d=S.odds(t,O,JJ,st,250,22,s); O,_,_,st=t.ord.fit(J=JC); b2,_=S.odds(t,O,JC,st,250,22,s)
    F.switch(False); C.centres=S.CENTRES; r=C.Test(Y,M).run(seed=s); print(kind,s,'%.3f %.3f %.3f %.3f'%(b/np.log(10),b2/np.log(10),r,d['share'].mean()),flush=True)
