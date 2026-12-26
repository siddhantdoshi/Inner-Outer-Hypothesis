"""Do the old words and the late loans follow the same line? Usage: fair_line.py SEED (random halves of List A)"""
import sys; sys.path.insert(0,'code'); seed=int(sys.argv[1]); sys.argv=['x','lib']; import fair_spread as S,fair_model as F,centre_model as C,fair_run as U,numpy as np; from scipy.special import logsumexp
T='/private/tmp/claude-501/s/796253058848/scratchpad/'; F.switch(True); S.ring(True); R=np.random.default_rng(seed); g=lambda x:x/np.log(10)
def noisy(z,n=600,p=.1): z=z[R.integers(len(z),size=n)]; return (z^(R.random(z.shape)<p)).astype(np.int64)
def score(t,O,J,st,Z):
    """natural-log odds against ONE if the line is drawn from Z"""
    e,w,Tq,P,cf,_=t.one(O,J); k=np.argsort(-w)[:300]; p=S.prepare(t,O,J,st); r=S.many(Z,t.X.astype(float),p['E'],p['cb'],p['ch'],p['L0'],p['qu'],p['un'],p['S'],S.GG,S.VAR,S.NS,S.PAR,S.MAP,p['R1'],p['R2'],2**(S.W+1))
    pt=np.exp(C.LW-logsumexp(C.LW)); l=np.array([[np.log((1-th)+th*r[:,None,:]/Tq[k][None]).sum(2)+np.log(a) for th,a in zip(C.TH,pt)]])[0]; return logsumexp(l+np.log(w[k]/w[k].sum())[None,None])-np.log(len(Z))
X,M=U.lists('A'); dA=np.load(T+'real_A_1_own.npz'); L={w:np.load(T+f'real_{w}_1_own.npz')['z'] for w in ('loans','loansurveyed')}; J=dA['J']; o=R.permutation(len(X)); h=[o[:len(o)//2],o[len(o)//2:]]
for a,b in ((0,1),(1,0)):
    t=C.Test(X[h[a]],M[h[a]]); O,_,_,st=t.ord.fit(J=J); free,d=S.odds(t,O,J,st,250,22,seed); u=C.Test(X[h[b]],M[h[b]]); O2,_,_,s2=u.ord.fit(J=J); z=S.odds(u,O2,J,s2,250,22,seed)[1]['z']
    print('half',seed,a,'| own line %.2f | other half\'s line %.2f | loans\' line %.2f | surveyed loans\' line %.2f'%(g(free),*(g(score(t,O,J,st,noisy(q))) for q in (z,L['loans'],L['loansurveyed']))),flush=True)
