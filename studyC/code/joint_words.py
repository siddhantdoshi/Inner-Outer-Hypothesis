"""Word histories for note 29: did two distinct groups settle India by different paths, or one?
One path:   0 one people spreads step by step   1 several waves come by the same path and blend   2 a region switches to Indo-Aryan later
Two paths:  3 two groups or cousins by different routes, together or up to 1,750 years apart   4 one people parts, stays apart for 300 years or more, then takes different routes
Left out of the scoring:  5 one people parted 0-200 years before
In all of them regions drift apart, and kingdoms, mountains, a strong centre and bursts of new words come and go.
How many words differ between two groups follows from how long they had been apart, at rates between the published ones and those of our own dated texts.
The engine is history_back.py with three additions: areas are settled one after another, groups arrive gradually, and their words keep their identity while they spread.
joint_words.py FIRST LAST  -> data/k_FIRST.npz     seeds from 1,000,000 teach, 2,000,000 judge (closer match to the real overall figures), 3,000,000 are story 5
joint_words.py check       -> must agree with the older engine when half the meanings differ from the start"""
import sys,os,time; A_=sys.argv[:]; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,multiprocessing as mp; from numba import njit
import history_back as B0,history_v2 as N,slow_words as S,history_gains as G,history_real as Q; from history_real import V,XY,D2,EA,copies; from history_back import pace; import genes_jump as GJ; from combine_data import LA,LO
SL=35; K_MAX=6; NWD=np.array(GJ.km(LA,LO,33.,72.)).astype(float); ORDER=np.argsort(-NWD)
@njit(cache=True)
def trace(seed,lam,q,cumJ,k,sp,X0,ask,asked,when,grp,hit,settle,parent,order,mvq,mvj,new):
    """ask: n x A x V, whose word at date asked[A] is wanted (35 = today). -> forms, same shape (-1 where not asked)"""
    np.random.seed(seed); n,A,V=ask.shape; out=np.full((n,A,V),-1,np.int64); site=np.empty(V,np.int64); occ=np.empty(V,np.int64); pos=np.empty(V,np.int64); par=np.empty(A*V,np.int64); form=np.empty(A*V,np.int64); own=np.empty((A,V),np.int64)
    for w in range(n):
        m=0; nn=0; site[:]=-1; own[:]=-1; gid=np.full(8,-1,np.int64); f0=sp[w]*k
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
            for e in range(len(when)):
                if when[e]!=s: continue
                x=0; b=gid[grp[e]]
                while x<m:
                    i=occ[x]
                    if hit[e,w,i]:
                        if b<0: b=new; new+=1; gid[grp[e]]=b
                        form[site[i]]=b; site[i]=-1; m-=1; occ[x]=occ[m]; pos[occ[x]]=x
                    else: x+=1
            for o_ in range(V): # areas not settled yet: the word goes back to where the settlers came from, furthest areas first
                i=order[o_]
                if settle[i]>=s and settle[i]>0 and site[i]>=0:
                    j=parent[i]; x=pos[i]; nd=site[i]; site[i]=-1
                    if site[j]>=0: par[nd]=site[j]; m-=1; occ[x]=occ[m]; pos[occ[x]]=x
                    else: site[j]=nd; occ[x]=j; pos[j]=x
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
def run(R,c,n,s,t,reads=(),a_new=1.,tidy=1.):
    """a drop-in for history_v2.run: same inputs, same kind of output"""
    if a_new==1.:
        if 'bk' not in c: c['bk']=pace(c,1.)
        pg=c['bk']
    else: pg=pace(c,a_new)
    X=np.zeros((n,V),np.int64); new=10; ms=c['ms']; sp=np.exp(R.normal(-c['spread']**2/2,c['spread'],n)); carry=R.random(n)<(1-np.exp(-2*c['rate'][int(s!=1.)]*c['T']*sp) if t is None or t==1 else t); when,grp,hits=[],[],[]
    for g,sl,z in c['ev']: # words that a group brings: its own word in the meanings where it had come to differ
        q=carry if g==0 else R.random(n)<c['sub'] if g==1 else None; when.append(sl); grp.append(g); hits.append(q[:,None]&z[None])
    if c['story']==1: # waves along one path: each new word gets some way and no further
        reach=R.uniform(200,3000,n)[:,None]*np.exp(.25*R.standard_normal((n,V)))
        for sl,z in c['waves']: when.append(sl); grp.append(0); hits.append(carry[:,None]&z[None]&(NWD[None]<reach))
    if c['dial']: q=R.random((n,c['groups']))<c['dial']; b=np.arange(new,new+n*c['groups']).reshape(n,-1); X=np.where(q[:,c['gr']],b[:,c['gr']],X); new+=n*c['groups']
    if c['patchy']: q=(R.random(n)<c['patchy'])[:,None]&(D2[R.integers(0,V,n)]<R.uniform(200,900,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n
    k=c['L']*s/SL; 
    if c['wave']: w=c['warea'][None] if not c['wsd'] else c['wd'][None]<np.exp(c['wsd']*R.standard_normal(n))[:,None]; when.append(c['when']); grp.append(2); hits.append((R.random(n)<c['wave'])[:,None]&w)
    if not when: when,grp,hits=[-9],[0],[np.zeros((n,V),bool)]
    fz=np.minimum(R.gamma(c['fuzzy'],1/c['fuzzy'],n),6)[:,None]; two=R.random((n,V))<c['syn']*fz; cp=R.random((n,V))<.67 # which cells have a second word, and where it comes from
    ask=np.zeros((n,2+len(reads),V),bool); ask[:,0]=True; ask[:,1]=two&~cp; ask[:,2:]=True
    o,new=trace(int(R.integers(2**31-1)),pg[0],pg[1],pg[2],k,sp,X,ask,np.array([SL,-24,*reads],np.int64),np.array(when,np.int64),np.array(grp,np.int64),np.stack(hits),c['settle'],c['parent'],ORDER,np.array([m[0] for m in c['mv']],np.int64),np.array([m[1] for m in c['mv']],np.int64),new)
    X,old=o[:,0],o[:,1]; snap={d:o[:,2+i] for i,d in enumerate(reads)}
    q=(R.random(n)<c['late'])[:,None]&(D2[ms[2]][None]<R.uniform(250,1300,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n; own=lambda m:new+m*n*V+np.arange(n*V).reshape(n,V); X=np.where(R.random((n,V))<c['slip']*tidy*fz,own(0),X)
    Y=np.where(cp,copies(R,c['Cs'][2],X,n),old); Y=np.where(R.random((n,V))<c['own']*tidy,own(1),Y); Y=np.where(two,Y,X); return np.stack([X,Y],2),snap,carry,sp

N.run=run; N.pace=lambda c,a:None; _cfg=N.config
slot=lambda yr:np.clip(np.floor((np.asarray(yr)+1500)/100),0,SL-1).astype(np.int64)
def spreading(R,c,at,cap): return c+np.minimum(at/np.exp(R.uniform(np.log(.5),np.log(5))),cap)
def config(R,story=0,**kw):
    """the word engine's conditions, plus who settled where and when"""
    c=_cfg(R,**kw); c['story']=story; r=np.exp(R.uniform(np.log(.08),np.log(.4))); c['rate']=(r*R.uniform(2,3),r); a=R.uniform(-2000,-1500); b=R.uniform(a+(300 if story==4 else 0),-250); z=c['z']
    if story==2 and NWD[z].mean()<NWD[~z].mean(): z=~z # the region that switches later is the one further from where the language came in
    c['z']=z; t=spreading(R,a,NWD,1500); parent=np.arange(V)
    for i in range(V):
        q=np.flatnonzero(NWD<NWD[i]); parent[i]=q[np.argmin(D2[i,q])] if len(q) else i
    c['T']=0.; c['ev']=[]; c['waves']=[]; c['sub']=0.; when2=np.full(V,np.nan)
    if story==1: when2=spreading(R,b,NWD,1500); c['waves']=[(int(k),slot(when2)==k) for k in np.unique(slot(when2))]
    if story in(3,4,5): # the second group starts from its region's nearest edge, or from a core inside it, and takes up to 500 years to fill it
        d=np.where(z,NWD-NWD[z].min(),0) if R.random()<.5 else D2[R.choice(np.flatnonzero(z))]; when2=np.where(z,spreading(R,b,d,500),np.nan); k2=slot(np.nan_to_num(when2,nan=0)); c['ev']=[(0,int(k),z&(k2==k)) for k in np.unique(k2[z])]
    if story==2: b=R.uniform(-1200,1000); when2=np.where(z,spreading(R,b,np.where(z,NWD-NWD[z].min(),0),500),np.nan); t=np.where(z,when2,t); k2=slot(np.nan_to_num(when2,nan=0)); c['sub']=R.uniform(.0,.25); c['ev']=[(1,int(k),z&(k2==k)) for k in np.unique(k2[z])]
    c['T']=0. if story in(0,2) else R.uniform(0,.2) if story==5 else (b-R.uniform(a,b-300))/1000 if story==4 else (b-R.uniform(-2300,min(a,b-300)))/1000 # cousins share an ancestor no older than 2300 BCE
    c['settle']=slot(t); c['parent']=parent; c['years']=t; c['when2']=when2; c['t1'],c['t2']=a,(b if story else np.nan); c['split']=int(slot(b)) if story else 0; return c
N.config=config
def likeness(c,t,k=7):
    """expected share of words two languages have in common, at k moments (every 500 years from 1500 BCE): the drift apart of the languages, needed for the wall to marriage"""
    A=np.ones((V,V)); story=c['story']; h=c['L']/SL; o=[]; z=c['z']; off=~np.eye(V,dtype=bool); C=c['C']; v=c['v']
    for s in range(SL):
        if story==2 and s<c['split']: A=np.where(z[:,None]!=z[None],np.minimum(A,.05),A) # another language until the switch
        if story==2 and s==c['split']: A=np.where(z[:,None]!=z[None],.9,A)
        if story in(3,4,5) and t and s==c['split']: A=np.where(z[:,None]!=z[None],A*(1-t),A)
        if s%5==0: o.append(A.copy())
        M=C[s]*v[:,None]; tot=(1+C[s].sum(1))*v; n=int(np.ceil(h*tot.max()/.25)); e=h/n; d=np.exp(-e*(tot[:,None]+tot[None])); g=(1-d)/(tot[:,None]+tot[None])
        for _ in range(min(n,400)): P=M@A; A=np.where(off,A*d+g*(P+P.T),1.)
    return np.array(o)
def mark(R): q=R.bit_generator.state; m=(1<<64)-1; a,b=q['state']['state'],q['state']['inc']; return np.array([a>>64,a&m,b>>64,b&m,q['has_uint32'],q['uinteger']],np.uint64)
def back(m): R=np.random.default_rng(0); q=R.bit_generator.state; v=[int(x) for x in m]; q['state']=dict(state=v[0]<<64|v[1],inc=v[2]<<64|v[3]); q['has_uint32'],q['uinteger']=v[4],v[5]; R.bit_generator.state=q; return R
def find(R,lim,most=20000,**kw):
    """as history_v2.find, but it notes where the random numbers stood when the accepted conditions were drawn, so that they can be rebuilt without the search"""
    Kb=G.masks()['b']; T=Q.real()
    for tries in range(most):
        at=mark(R); c=config(R,**kw); R.uniform(1,1); f=N.figures(N.same(run(R,c,40,1.,1)[0]),N.known(Kb)[N.HALF],(0,0))
        if (np.abs(f-T)[:5]>3*N.TOL[:5]).any(): continue
        x=run(R,c,len(Kb),1.,1); E,ok=N.fits(x[0],lim)
        if ok: return c,x,E,1,at
def slow(R,c,lim,tries=40):
    for _ in range(tries):
        at=mark(R); d=S.draw(R); y=run(R,c,59,d['s'],1,(),d['a'],d['tidy']); E,f=S.figs(y[0])
        if (np.abs(f-S.target())[S.USE]<=lim[S.USE]).all(): return y,E,d,at
def rebuild(marks,story,bur):
    """conditions and words of a saved history, in milliseconds. Change c between the two steps to apply a new rule to the same draws"""
    R=back(marks[0]); c=config(R,story=story,p_king=.75,p_wave=float(bur)); R.uniform(1,1); run(R,c,40,1.,1); x=run(R,c,93,1.,1); R=back(marks[1]); d=S.draw(R); y=run(R,c,59,d['s'],1,(),d['a'],d['tidy']); return c,d,np.concatenate([x[0],y[0]])
def world(seed):
    story=5 if seed>=3_000_000 else (0,0,1,1,2,2,3,3,3,4,4,4)[seed%12]; bur=seed//12%2; R=np.random.default_rng([seed,2929]); M=G.masks(); m=1. if seed>=2_000_000 else 1.6
    for _ in range(60):
        r=find(R,N.TOL*m,story=story,p_king=.75,p_wave=float(bur))
        if r is None: return None
        c,x,E,t,m1=r; q=slow(R,c,S.TOLS*m)
        if q is not None: break
    else: return None
    y,Et,d,m2=q; rate=lambda E,K:((E&Q.known(K)).sum(0)/np.maximum(Q.known(K).sum(0),1)).astype(np.float32)
    W=np.concatenate([x[0],y[0]]).transpose(0,2,1); o=np.empty(W.shape,np.uint8)
    for i in range(len(W)): o[i]=np.unique(W[i],return_inverse=True)[1].reshape(W[i].shape)
    C=c['C'].mean(0); u=np.log(C[EA[:,0],EA[:,1]]+1e-9)+np.log(C[EA[:,1],EA[:,0]]+1e-9); u=(u-u.mean())/max(u.std(),1e-6)
    kz=np.zeros((K_MAX,V),bool); kn=np.zeros((K_MAX,4),np.float32)
    for i,k in enumerate(c['kings'][:K_MAX]): kz[i]=k['z']; kn[i]=k['start'],k['long'],np.log(k['wall']),1
    w=c['wave']; iu=Q.iu
    return dict(marks=np.stack([m1,m2]),X=np.r_[rate(E,M['b']),rate(Et,M['t'])],y=np.array([seed,story,bur,c['late'],w,c['when'] if w else -1,c['t1'],c['t2'],c['split'],c['ms'][0],c['T'],*c['rate']],np.float32),W=o,when1=c['years'].astype(np.float32),when2=c['when2'].astype(np.float32),z=c['z'],wz=c['warea'] if w else np.zeros(V,bool),kz=kz,kn=kn,u=u.astype(np.float32),A=(likeness(c,1-np.exp(-2*c['rate'][0]*c['T']))[:,iu[0],iu[1]]*255).round().clip(0,255).astype(np.uint8))
def _same(s):
    import copy; R=np.random.default_rng(s); c=_cfg(R,p_king=.75,p_wave=s%2); c.update(split=0,story=9,ev=[(0,0,c['z'])],settle=np.zeros(V,np.int64),parent=np.arange(V),T=0,rate=(0,0),sub=0); iu=np.triu_indices(V,1); f=lambda o:(o[0][:,:,0][:,:,None]==o[0][:,:,0][:,None]).mean(0)[iu]; a,b,d=f(B0.run(R,c,1500,1.,.5)),f(B0.run(R,c,1500,1.,.5)),f(run(R,c,1500,1.,.5)); return np.abs(a-b).mean(),np.abs(a-d).mean(),(a-d).mean()
if __name__=='__main__':
    t0=time.time(); P=int(os.environ.get('CORES','6'))
    if A_[1]=='check':
        with mp.Pool(P) as p: a=np.array(p.map(_same,range(48)))
        print('two runs of the old engine',a[:,0].mean().round(4),'| old against new',a[:,1].mean().round(4),'| mean difference',a[:,2].mean().round(4),round(time.time()-t0),'s')
    else:
        a,b=int(A_[1]),int(A_[2])
        with mp.Pool(P) as p: F=[x for x in p.imap_unordered(world,range(a,b),chunksize=4) if x is not None]
        F.sort(key=lambda f:f['y'][0]); np.savez_compressed(f'data/k_{a}.npz',**{k:np.stack([f[k] for f in F]) for k in F[0]}); y=np.array([f['y'] for f in F]); print(a,b-a,'asked,',len(F),'made; by story',[int((y[:,1]==i).sum()) for i in range(6)],round(time.time()-t0),'s',flush=True)
