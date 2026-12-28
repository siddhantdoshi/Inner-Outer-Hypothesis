"""Invented word histories with known answers, for stage 4. Each language invents words, copies neighbours, and follows power centres that move with time.
Unknown to the methods being tested: centres change three times, borders shift a little each time, and every meaning has its own speed.
kinds: one | dense (one migration, dense and very powerful middle) | loans (one, a quarter of the words hit late) | two (a region of 5 to 20 languages starts with other words for a share th of the meanings)"""
import sys; sys.path.insert(0,'code'); import numpy as np; import trace_model as T; from trace_model import V,EA,NM,D2,NEAR,LP
CM=[NM.index(x) for x in ('Magahi','Kannauji','Hindi-Urdu','Braj','Awadhi','Malvi')]; Z=T.regions(most=160)
def rates(lj,d,k,m): M=np.zeros((V,V)); e=np.exp(lj); M[EA[:,0],EA[:,1]]=e; M[EA[:,1],EA[:,0]]=e; return M*(np.exp(d*LP)*(1+k*NEAR[m]))[None]
def run(R,Cs,L,sp,z,th,late,ms):
    """Cs: copying rates per era; L: new words per language over the whole time; sp: speed of each meaning -> word numbers"""
    W=len(sp); X=np.zeros((W,V),int); new=2
    if z is not None: X[np.ix_(R.random(W)<th,z)]=1
    hit=R.random(W)<late
    for e,C in enumerate(Cs):
        r=C.sum(1); tot=1+r; n=int(np.ceil(L/len(Cs)*tot.max()*np.quantile(sp,.95)/.15))+1; h=L/len(Cs)/n; cum=np.cumsum(C/np.maximum(r,1e-12)[:,None],1); pe=1-np.exp(-np.outer(sp,tot)*h)
        if e==len(Cs)-1 and late: s=D2[ms[e]][None]<R.uniform(250,1300,W)[:,None]; X=np.where(hit[:,None]&s,(new+np.arange(W))[:,None],X); new+=W
        for _ in range(n):
            ev=R.random((W,V))<pe; inn=ev&(R.random((W,V))<1/tot); w,i=np.nonzero(ev&~inn); j=(R.random(len(i))[:,None]>cum[i]).sum(1).clip(0,V-1); Y=X.copy(); Y[w,i]=X[w,j]; c=inn.sum(); Y[inn]=np.arange(new,new+c); new+=c; X=Y
    return X
def agree(X,K,P):
    a=(X[:,P[:,0]]==X[:,P[:,1]]); k=K[:,P[:,0]]&K[:,P[:,1]]; return (a&k).sum()/k.sum()
FAR=np.argwhere(np.triu(D2>1200,1))
def world(kind,seed,Kb,Kt,th=None,target=None,slow=.55):
    """-> border words, test words (word numbers), truth. target: (agreement of neighbours, of pairs over 1200 km) of the real BORDER words; histories more than .06 away are drawn again"""
    R=np.random.default_rng(seed*7919+{'one':0,'dense':1,'loans':2,'two':3}[kind])
    while True:
        L=np.exp(R.normal(np.log(.35),.45)); lj=R.normal(np.log(1.5),.6)+R.uniform(.4,1.1)*R.standard_normal(len(EA)); d,k=(R.uniform(.8,1.5),R.uniform(3,8)) if kind=='dense' else (R.uniform(0,.8),R.uniform(0,3)); ms=[int(R.choice(CM)) for _ in range(3)]; Cs=[rates(lj+.4*R.standard_normal(len(EA)),d,k,m) for m in ms]
        late=.25 if kind=='loans' else R.uniform(0,.08); z=Z[R.integers(len(Z))] if kind=='two' else None; t=(R.beta(1,4) if th is None else th) if kind=='two' else 0; f=lambda W,s:run(R,Cs,L*s,np.exp(R.normal(-.125,.5,W)),z,t,late,ms); Xb=f(len(Kb),1.)
        if target is None or max(abs(agree(Xb,Kb,EA)-target[0]),abs(agree(Xb,Kb,FAR)-target[1]))<.06: return Xb,f(len(Kt),slow),dict(z=z,th=t,lj=lj,L=L,d=d,k=k)
