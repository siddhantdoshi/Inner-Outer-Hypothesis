# Toy: 32 invented languages on a 4x8 strip, J known (=1). Can (mu, omega) of ln K be learnt from maps?
import numpy as np
rng=np.random.default_rng(7)
W,LN=4,8
st=np.array([[(s>>k)&1 for k in range(W)] for s in range(2**W)])
cutin=(st[:,1:]!=st[:,:-1]).sum(1); n1=st.sum(1); cutx=(st[:,None]!=st[None]).sum(2)
Kg=np.exp(np.linspace(np.log(.03),np.log(4),25)); hg=np.linspace(-1.5,1.5,13)
def fwd(K,h):
    a=np.exp(-K*cutin+h*n1); T=np.exp(-K*cutx); m=[a.copy()]; lz=0
    for _ in range(LN-1):
        v=(m[-1]@T)*a; c=v.sum(); lz+=np.log(c); m.append(v/c)
    return m,T,lz+np.log(m[-1].sum())
def sample(K,h):
    m,T,_=fwd(K,h)
    while True:
        s=[rng.choice(16,p=m[-1]/m[-1].sum())]
        for i in range(LN-2,-1,-1):
            p=m[i]*T[:,s[-1]]; s.append(rng.choice(16,p=p/p.sum()))
        if n1[s].sum()>0: return s
lZ=np.array([[np.logaddexp(0,0)*0+fwd(K,h)[2] for h in hg] for K in Kg])
lZ=np.log(np.exp(lZ)-1)  # at least one language has it
ph=np.exp(-hg**2/2/.5**2); ph/=ph.sum()
def Lk(s):
    c=cutin[s].sum()+sum(cutx[s[i],s[i+1]] for i in range(LN-1)); n=n1[s].sum()
    l=-Kg[:,None]*c+hg[None]*n-lZ
    return np.exp(l)@ph
mug=np.linspace(np.log(.05),np.log(3),60); omg=np.linspace(.05,1.6,32)
pr=np.exp(-(mug-np.log(.5))**2/2/.8**2)[:,None]*np.exp(-omg**2/2/.5**2)[None]
WT=np.exp(-(np.log(Kg)[None,None]-mug[:,None,None])**2/2/omg[None,:,None]**2); WT/=WT.sum(2,keepdims=True)
def post(ss):
    lp=np.log(pr)
    for s in ss: lp=lp+np.log(WT@Lk(s))
    p=np.exp(lp-lp.max()); return p/p.sum()
def q(p,g,a): c=p.cumsum(); return g[np.searchsorted(c,a)]
for mu0,om0 in((np.log(.6),.4),(np.log(.3),.4)):
  for n in(1,15,50,200):
    R=[]
    for rep in range(12):
        ss=[sample(np.exp(rng.normal(mu0,om0)),rng.normal(0,.5)) for _ in range(n)]
        p=post(ss); a=p.sum(1); b=p.sum(0)
        R.append([np.exp(q(a,mug,.025)),np.exp(q(a,mug,.5)),np.exp(q(a,mug,.975)),q(b,omg,.025),q(b,omg,.5),q(b,omg,.975)])
    R=np.array(R); print('true K %.2f omega %.2f n %d | K median(range) %s | omega %s | covered K %d/12 om %d/12'%(np.exp(mu0),om0,n,np.round(np.median(R[:,:3],0),2),np.round(np.median(R[:,3:],0),2),((R[:,0]<=np.exp(mu0)*1.0001)&(R[:,2]>=np.exp(mu0)*.9999)).sum(),((R[:,3]<=om0)&(R[:,5]>=om0)).sum()),flush=True)
# theta vs fading
print('contrast: share different at arrival x share of mark left; rate per 1000 y')
for Ts in(.3,.5,1.):
  for T in (3.4,):
    print('apart',Ts, [(r,round(1-np.exp(-2*r*Ts),3),round(np.exp(-r*T),3),round((1-np.exp(-2*r*Ts))*np.exp(-r*T),3)) for r in(.05,.1,.2,.3,.5,1.,1.5)],'peak r',round(np.log(1+2*Ts/T)/(2*Ts),2))
