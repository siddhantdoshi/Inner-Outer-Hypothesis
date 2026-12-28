"""Check of the design in 20-dynamic-model.tex on 7 invented languages: how much of a migration mark is left, exact against equation (8) and the first-order form."""
from scipy.linalg import expm; from scipy.optimize import fsolve
import numpy as np
from scipy.linalg import expm
n=7; E=[(0,1),(1,2),(0,2),(2,3),(3,4),(4,5),(5,6),(4,6)]; J=np.array([1,1.3,.8,.4,1,1.2,.9,1.1]); sg=np.array([1,1,1,1,-1,-1,-1.]); isl=np.array([1,1,1,-1,-1,1,-1.])
S=((np.arange(2**n)[:,None]>>np.arange(n))&1).astype(float)
def run(K,g0,z,T,h=0.):
    A=np.zeros((n,n)); 
    for (i,j),w in zip(E,J): A[i,j]=A[j,i]=w
    p=np.array([1/(1+np.exp(-(h+K*A@(2*x-1)))) for x in S]); cut=sum(w*(S[:,i]!=S[:,j]) for (i,j),w in zip(E,J)); Pe=np.exp(-K*cut+h*S.sum(1)); Pe/=Pe.sum()
    L=np.zeros((2**n,2**n))
    for a in range(2**n):
        for i in range(n): b=a^(1<<i); r=p[a,i] if S[a,i]==0 else 1-p[a,i]; L[b,a]+=r; L[a,a]-=r
    fam=lambda y:(lambda q:q/q.sum())(Pe*np.exp(S@y)); m=Pe@S; C=(S*Pe[:,None]).T@S-np.outer(m,m); D=np.diag(Pe@(p*(1-p)))
    P0=fam(g0*z); Pt=expm(L*T)@P0; inv=lambda mm,y0:fsolve(lambda y:fam(y)@S-mm,y0); lin=expm(-T*np.linalg.inv(C)@D)@(g0*z)
    y=g0*z.copy(); N=140; dt=T/N   # closure: dm/dt = E_gamma[p]-m ; dgamma = Cov_gamma^-1 dm
    def rhs(y): q=fam(y); mq=q@S; Cq=(S*q[:,None]).T@S-np.outer(mq,mq); return np.linalg.solve(Cq,q@p-mq)
    for _ in range(N): k1=rhs(y); k2=rhs(y+dt/2*k1); y=y+dt*k2
    ex=inv(Pt@S,lin); tv=lambda g:.5*abs(Pt-fam(g)).sum(); return (ex*z).mean()/g0,(lin*z).mean()/g0,(y*z).mean()/g0,tv(lin),tv(y),tv(ex),(z*z*0+z*(Pt@S-m)).mean()/(z*(P0@S-m)).mean()
for K in (0,.3,.6,1.2):
    for g0 in (.1,1.4,2.2):
        for nm,z in (('broad',sg),('island',isl)):
            e,a,c,t1,t2,t3,mm=run(K,g0,z,.7); print(f'K {K} g0 {g0} {nm:7s} exact {e:.3f} linear {a:.3f} closure {c:.3f} | gap linear {t1:.3f} closure {t2:.3f} best possible {t3:.3f}')
for r in ((.6,1.4,sg,.7,-1.),(.6,1.4,sg,2.,0.),(1.2,2.2,sg,2.,0.)): print(r[0],r[1],r[3],r[4],np.round(run(*r),3))
