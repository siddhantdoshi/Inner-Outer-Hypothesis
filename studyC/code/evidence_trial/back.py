"""The same histories, traced backwards from today. Forward: every word change everywhere is played out. Backward: only changes that today's (or a text's) words descend from are followed; lines of descent merge, so there is less and less to do.
It is the same random process read in the other direction, not an approximation."""
import numpy as np,history_v2 as N; from history_real import V,XY,D2,copies; from numba import njit
SL=35
@njit(cache=True)
def trace(seed,lam,q,cumJ,k,sp,X0,ask,asked,wave,when,hit,mvq,mvj,new):
    """ask: n x A x V, whose word at date asked[A] is wanted (35 = today). -> forms, same shape (-1 where not asked)"""
    np.random.seed(seed); n,A,V=ask.shape; out=np.full((n,A,V),-1,np.int64); site=np.empty(V,np.int64); occ=np.empty(V,np.int64); pos=np.empty(V,np.int64); par=np.empty(A*V,np.int64); form=np.empty(A*V,np.int64); own=np.empty((A,V),np.int64)
    for w in range(n):
        m=0; nn=0; site[:]=-1; own[:]=-1; f0=sp[w]*k
        for s in range(SL,-1,-1):
            if s<SL and m: # one century
                left=1.; R=0.
                for x in range(m): R+=lam[s,occ[x]]
                while m:
                    left-=np.random.standard_exponential()/(R*f0)
                    if left<0: break
                    u=np.random.random()*R; x=0; u-=lam[s,occ[0]]
                    while u>0 and x<m-1: x+=1; u-=lam[s,occ[x]]
                    i=occ[x]; nd=site[i]; site[i]=-1; R-=lam[s,i]
                    if np.random.random()<q[s,i]: j=-1; form[nd]=new; new+=1
                    else:
                        j=min(np.searchsorted(cumJ[s,i],np.random.random()),V-1)
                        if site[j]>=0: par[nd]=site[j]; j=-1
                    if j>=0: site[j]=nd; occ[x]=j; pos[j]=x; R+=lam[s,j]
                    else: m-=1; occ[x]=occ[m]; pos[occ[x]]=x
            if wave and s==when:
                x=0; b=-1
                while x<m:
                    i=occ[x]
                    if hit[w,i]:
                        if b<0: b=new; new+=1
                        form[site[i]]=b; site[i]=-1; m-=1; occ[x]=occ[m]; pos[occ[x]]=x
                    else: x+=1
            for late in (1,0): # 24: words wanted after the moves (kept old forms), then the moves themselves; then texts
                for a in range(A):
                    d=asked[a]
                    if (late and d==-24 and s==24) or (not late and d==s):
                        for v in range(V):
                            if ask[w,a,v]:
                                if site[v]<0: site[v]=nn; par[nn]=-1; form[nn]=-1; nn+=1; occ[m]=v; pos[v]=m; m+=1
                                own[a,v]=site[v]
                if late and s==24:
                    for g in range(len(mvq)-1,-1,-1):
                        i,j=mvq[g],mvj[g]
                        if i!=j and site[i]>=0:
                            x=pos[i]; nd=site[i]; site[i]=-1
                            if site[j]>=0: par[nd]=site[j]; m-=1; occ[x]=occ[m]; pos[occ[x]]=x
                            else: site[j]=nd; occ[x]=j; pos[j]=x
        for x in range(m): form[site[occ[x]]]=X0[w,occ[x]]
        for a in range(A):
            for v in range(V):
                if own[a,v]>=0:
                    r=own[a,v]
                    while par[r]>=0: r=par[r]
                    out[w,a,v]=form[r]
    return out,new
def pace(c,a):
    C=c['C']; r=C.sum(2); return (a+r)*c['v'][None],a/(a+r),np.cumsum(C/np.maximum(r,1e-12)[:,:,None],2)
def run(R,c,n,s,t,reads=(),a_new=1.,tidy=1.):
    """a drop-in for history_v2.run: same inputs, same kind of output"""
    if a_new==1.:
        if 'bk' not in c: c['bk']=pace(c,1.)
        pg=c['bk']
    else: pg=pace(c,a_new)
    X=np.zeros((n,V),np.int64); new=10; carry=R.random(n)<t; X[np.ix_(carry,c['z'])]=1; ms=c['ms']
    if c['dial']: q=R.random((n,c['groups']))<c['dial']; b=np.arange(new,new+n*c['groups']).reshape(n,-1); X=np.where(q[:,c['gr']],b[:,c['gr']],X); new+=n*c['groups']
    if c['patchy']: q=(R.random(n)<c['patchy'])[:,None]&(D2[R.integers(0,V,n)]<R.uniform(200,900,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n
    sp=np.exp(R.normal(-c['spread']**2/2,c['spread'],n)); k=c['L']*s/SL; hit=np.zeros((n,V),bool)
    if c['wave']: w=c['warea'][None] if not c['wsd'] else c['wd'][None]<np.exp(c['wsd']*R.standard_normal(n))[:,None]; hit=(R.random(n)<c['wave'])[:,None]&w
    fz=np.minimum(R.gamma(c['fuzzy'],1/c['fuzzy'],n),6)[:,None]; two=R.random((n,V))<c['syn']*fz; cp=R.random((n,V))<.67 # which cells have a second word, and where it comes from
    ask=np.zeros((n,2+len(reads),V),bool); ask[:,0]=True; ask[:,1]=two&~cp; ask[:,2:]=True
    o,new=trace(int(R.integers(2**31-1)),pg[0],pg[1],pg[2],k,sp,X,ask,np.array([SL,-24,*reads],np.int64),bool(c['wave']),c.get('when',-1) if c['wave'] else -1,hit,np.array([m[0] for m in c['mv']],np.int64),np.array([m[1] for m in c['mv']],np.int64),new)
    X,old=o[:,0],o[:,1]; snap={d:o[:,2+i] for i,d in enumerate(reads)}
    q=(R.random(n)<c['late'])[:,None]&(D2[ms[2]][None]<R.uniform(250,1300,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n; own=lambda m:new+m*n*V+np.arange(n*V).reshape(n,V); X=np.where(R.random((n,V))<c['slip']*tidy*fz,own(0),X)
    Y=np.where(cp,copies(R,c['Cs'][2],X,n),old); Y=np.where(R.random((n,V))<c['own']*tidy,own(1),Y); Y=np.where(two,Y,X); return np.stack([X,Y],2),snap,carry,sp
