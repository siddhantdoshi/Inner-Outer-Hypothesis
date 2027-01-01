"""rich.py's figures, compiled; same definitions"""
import numpy as np; from numba import njit; from history_real import iu; I,J=iu
@njit(cache=True)
def _f(seed,x,s12,K,pd,pf,LW,I,J,kn):
    np.random.seed(seed); n,V,_=x.shape; P=len(I); k=np.zeros(P); c=np.zeros((3,P)); old=np.zeros((n,V,2),np.bool_); lab=np.zeros((n,V,2),np.uint8); nl=LW.shape[0]; lk=np.zeros((nl,V)); lc=np.zeros((nl,V)); fs=np.empty(2*V,np.int64); mk=np.empty(2*V,np.bool_)
    for w in range(n):
        m=0
        for v in range(V):
            for e in range(2):
                g=x[w,v,e]; a=0
                while a<m and fs[a]!=g: a+=1
                if a==m:
                    was=False
                    for u in range(V):
                        if s12[w,u]==g: was=True; break
                    fs[m]=g; mk[m]=np.random.random()<(pd if was else pf); m+=1
                lab[w,v,e]=a; old[w,v,e]=mk[a]
        for p in range(P):
            i,j=I[p],J[p]
            if K[w,i] and K[w,j]:
                k[p]+=1; a,b,d,e=lab[w,i,0],lab[w,i,1],lab[w,j,0],lab[w,j,1]; h0=(a==d) or (a==e); h1=(b==d) or (b==e)
                if h0 or h1:
                    c[0,p]+=1
                    if (h0 and old[w,i,0]) or (h1 and old[w,i,1]): c[1,p]+=1
                elif (old[w,i,0] or old[w,i,1]) and (old[w,j,0] or old[w,j,1]): c[2,p]+=1
        for l in range(nl):
            if kn[l,w]:
                for v in range(V):
                    if K[w,v]: lk[l,v]+=1; lc[l,v]+=(LW[l,w]==x[w,v,0]) or (LW[l,w]==x[w,v,1])
    return c/np.maximum(k,1),lc/np.maximum(lk,1),lab,old
def feats(R,x,snap,K,who,pd,pf,keep=None):
    n=len(x); LW=np.stack([np.where(R.random(n)>p,-1,snap[d][:,h]) for h,d,p in who]); c,l,lab,old=_f(int(R.integers(2**31-1)),x,snap[12],K,pd,pf,LW,I,J,R.random((len(who),n))<.85)
    if keep is not None: keep.append((lab,old,K))
    return [c.ravel().astype(np.float32),l.ravel().astype(np.float32)]
