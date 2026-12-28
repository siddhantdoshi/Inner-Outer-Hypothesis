"""Round 5 generator: invented histories that look like the real BORDER words in more than the two ways used before (history_realism.py showed the older ones did not).
Everything drawn in draw() is drawn in the same way for one and for two migrations. The two stories differ in one line only, marked THE LINE.
New here: borders may be easier near a centre; languages further apart may also copy each other; some languages are cut off; meanings and languages differ more in speed; some answers hold two words.
history_real.py bank FIRST LAST [CASES|every]   -> data/w5_FIRST.npz or data/w5s_FIRST.npz      history_real.py rate   how often a draw is kept
A draw is kept if its border words agree with the real ones on all the figures in TOL (no test word is used)."""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp; from numba import njit
import history_worlds as H; from trace_model import V,EA,NM,D2,NEAR,LP,XY; from history_fast import go
G=np.zeros((V,V),bool); G[EA[:,0],EA[:,1]]=1; G|=G.T; UP=np.triu(np.ones((V,V),bool),1); iu=np.triu_indices(V,1)
BINS=[G&UP]+[~G&UP&(D2>=a)&(D2<b) for a,b in ((0,600),(600,900),(900,1200),(1200,9e9))]; BI=np.full((V,V),-1); [BI.__setitem__(m,i) for i,m in enumerate(BINS)]; BU=BI[iu]; GU=(G&UP)[iu]
_r=np.sqrt(((XY-XY.mean(0))**2).sum(1)); _m=((_r[:,None]+_r[None])/2)[iu]; MID=GU&(_m<np.median(_m[GU])); EDG=GU&~MID
WHAT='neighbours|not neighbours, under 600 km|600-900 km|900-1200 km|over 1200 km|spread between meanings|spread between languages|spread between borders|central borders minus edge borders|least connected language|different words per meaning|words found in one language only, per meaning'.split('|'); TOL=np.array([.05,.06,.06,.06,.05,.04,.03,.04,.08,.10,1.5,1.2])
EDGE=[NM.index(x) for x in ('Sindhi','Gujarati','Bengali','Kashmiri','Marathi','Punjabi')]; COAST=[NM.index(x) for x in ('Sindhi','Kutchi','Gujarati','Marathi','Konkani','Odia','Bengali')]; W0=H.Z[(H.Z.sum(1)>=5)&(H.Z.sum(1)<=16)]
WAVES=bool(os.environ.get('WAVES')); LOOSE=1.6; HALF=np.arange(0,80,2) # learning histories may be up to 1.6 times further from the real figures than those used for judging
def same(X):
    """X: words x languages x 2 (two words, equal if there is only one) -> do two languages share any word"""
    return _same(X,iu[0],iu[1])
@njit(cache=True)
def _same(X,I,J):
    o=np.empty((X.shape[0],len(I)),np.bool_)
    for w in range(X.shape[0]):
        for p in range(len(I)): a0,a1,b0,b1=X[w,I[p],0],X[w,I[p],1],X[w,J[p],0],X[w,J[p],1]; o[w,p]=a0==b0 or a0==b1 or a1==b0 or a1==b1
    return o
_K={}
def known(K):
    q=id(K)
    if q not in _K: _K[q]=K[:,iu[0]]&K[:,iu[1]]
    return _K[q]
@njit(cache=True)
def _count(X,K):
    a=0; b=0
    for w in range(X.shape[0]):
        v=[X[w,i,0] for i in range(X.shape[1]) if K[w,i]]+[X[w,i,1] for i in range(X.shape[1]) if K[w,i] and X[w,i,1]!=X[w,i,0]]; v.sort(); n=len(v); i=0
        while i<n:
            j=i
            while j<n and v[j]==v[i]: j+=1
            a+=1; b+=(j-i==1); i=j
    return a/X.shape[0],b/X.shape[0]
def figures(E,k,n):
    e=E&k; P=e.sum(0)/np.maximum(k.sum(0),1); o=[e[:,BU==i].sum()/k[:,BU==i].sum() for i in range(5)]; w=e.sum(1)/np.maximum(k.sum(1),1); l=(np.bincount(iu[0],P,V)+np.bincount(iu[1],P,V))/(V-1); return np.array(o+[w.std(),l.std(),P[GU].std(),P[MID].mean()-P[EDG].mean(),l.min(),*n])
_T=None
def real():
    global _T
    if _T is None: _T=pd.read_csv('results/real_border_figures.csv').real.values
    return _T
def draw(R):
    u,p=R.uniform,lambda q:R.random()<q; c=draw0(R)
    if WAVES: # later waves of new words, equally often in both stories; old lines run round the middle as often as waves do, so shape gives nothing away
        c['wave'],c['when'],c['wsd'],c['wround'],c['middle']=u(.1,.9) if p(.5) else 0.,int(R.integers(3)),u(0,.4) if p(.4) else 0.,p(.5),p(.5)
    return c
def draw0(R):
    u,p=R.uniform,lambda q:R.random()<q
    return dict(L=float(np.exp(R.normal(np.log(.6),.5))),base=R.normal(np.log(1.9),.7),bsd=u(.3,1.2),shift=u(.1,1.),slow=float(np.exp(u(np.log(.25),np.log(1.2)))),spread=u(.6,2.4),vsd=u(0,.8),centre=int(R.choice(EDGE if p(.25) else H.CM)),ease=u(0,3.) if p(.8) else 0.,wide=u(250,650),far=u(0,.6) if p(.6) else 0.,reach=u(150,500),cut=u(0,.25),cutby=u(.02,.6),d=u(0,1.4),k=u(5,15) if p(.2) else u(0,6),moving=p(.5),slowedge=u(.25,1.) if p(.35) else 1.,late=u(.1,.3) if p(.15) else u(0,.1),wall=u(1.5,6) if p(.2) else 1.,moved=int(R.integers(1,3)) if p(.2) else 0,dial=u(.05,.45) if p(.5) else 0.,groups=int(R.integers(4,11)),patchy=u(.1,.6) if p(.35) else 0.,syn=u(.05,.35),own=u(0,1.),slip=u(0,.12),fuzzy=u(.3,3.),odd=p(.15),far_kashmiri=u(.02,.4) if p(.6) else 1.,wave=0.,sea=0.,middle=False,fastedge=1.)
STRESS={'typical':{},'much faster test words':dict(slow=1.8),'much slower test words':dict(slow=.15),'very many late loans':dict(late=.75),'very strong dialects':dict(dial=.65,groups=6),'very patchy start':dict(patchy=.8),'very slow edges':dict(slowedge=.12),'fast edges':dict(fastedge=2.5),'very hard wall':dict(wall=12.),'very strong centre':dict(k=25.,d=1.8),'four languages moved':dict(moved=4),'sea trade':dict(sea=.8),'line round the middle':dict(middle=True),'odd line':dict(odd=True),'most answers two words':dict(syn=.7),'later wave over the middle':dict(wave=.4)}; CASES=list(STRESS); CK='L slow spread vsd ease far cut k slowedge late dial patchy syn'.split()+(['wave','when','wsd'] if WAVES else [])
def copies(R,C,X,n):
    r=C/np.maximum(C.sum(1),1e-12)[:,None]; c=r.cumsum(1); j=np.minimum((R.random((n,V))[:,:,None]>c[None]).sum(2),V-1); return np.take_along_axis(X,j,1)
def world(seed,two,th=None,ch=None,most=20000,raw=False,force={}):
    M=pd.read_pickle('data/word_masks.pkl') if not _K else world.M; world.M=M; Kb,Kt=M['borders'],M['test']; R=np.random.default_rng([seed,int(two),91,CASES.index(ch) if ch else 99]); T=real()
    for tries in range(most):
        c=draw(R); c.update(STRESS.get(ch,{})); c.update(force); near=np.exp(-D2[c['centre']]**2/2/c['wide']**2); mid=np.sqrt(near[EA[:,0]]*near[EA[:,1]]); lj=c['base']+c['bsd']*R.standard_normal(len(EA))+c['ease']*(mid-mid.mean())
        if c['wall']>1: w=W0[R.integers(len(W0))]; lj=lj-np.log(c['wall'])*(w[EA[:,0]]!=w[EA[:,1]])
        off=np.where(R.random(V)<c['cut'],c['cutby'],1.); off[NM.index('Kashmiri')]*=c['far_kashmiri']; F=np.where(G|(D2>1000),0,np.exp(c['base'])*c['far']*np.exp(-D2/c['reach'])); np.fill_diagonal(F,0)
        if c['sea']: F[np.ix_(COAST,COAST)]+=c['sea']; np.fill_diagonal(F,0)
        ms=[int(R.choice(H.CM)) if c['moving'] else c['centre'] for _ in range(3)]; a=lambda m:(np.exp(c['d']*LP)*(1+c['k']*NEAR[m]))[None]; Cs=[(H.rates(lj+c['shift']*.6*R.standard_normal(len(EA)),c['d'],c['k'],m)+F*a(m))*off[:,None]*off[None] for m in ms]
        v=np.exp(c['vsd']*R.standard_normal(V)-c['vsd']**2/2); n0=NEAR[c['centre']]/NEAR[c['centre']].max(); v=v*(c['slowedge']+(1-c['slowedge'])*n0)*(c['fastedge']+(1-c['fastedge'])*n0)
        z=H.Z[R.integers(len(H.Z))]; t=(R.uniform(.1,.9) if th is None else R.uniform(*th)) if two else 0.
        if c['middle']: z=np.isin(np.arange(V),np.argsort(D2[R.choice(H.CM)])[:R.integers(8,19)])
        elif c['odd']: # two separate patches, far apart
            while True:
                q,b=R.choice(V,2,False); z=np.isin(np.arange(V),np.r_[np.argsort(D2[q])[:R.integers(3,8)],np.argsort(D2[b])[:R.integers(3,8)]])
                if D2[q,b]>900: break
        mv=[(int(q),int(R.choice(np.flatnonzero(D2[q]>700)))) for q in R.choice(V,c['moved'],False)]; gr=np.argmin(D2[R.choice(V,c['groups'],False)],0)
        if WAVES: # the wave's area: near enough the same for every word (wsd = 0) or varying from word to word
            m0=int(R.choice(H.CM)); r0=float(np.sort(D2[m0])[R.integers(8,19)]); z1=H.Z[R.integers(len(H.Z))]; ci=XY[z1].mean(0); dz=np.sqrt(((XY-ci)**2).sum(1)); rz=float(dz[z1].max()); wz=lambda n:(D2[m0][None]<r0*np.exp(c['wsd']*R.standard_normal(n))[:,None]) if c['wround'] else (z1[None]&(dz[None]<=1.01*rz*np.exp(c['wsd']*R.standard_normal(n))[:,None]))
        def run(n,s):
            X=np.zeros((n,V),np.int64); new=10; run.carry=np.zeros(n,bool)
            if two: run.carry=R.random(n)<t; X[np.ix_(run.carry,z)]=1 # THE LINE: the only difference between the stories
            if c['dial']: q=R.random((n,c['groups']))<c['dial']; b=np.arange(new,new+n*c['groups']).reshape(n,-1); X=np.where(q[:,gr],b[:,gr],X); new+=n*c['groups']
            if c['patchy']: q=(R.random(n)<c['patchy'])[:,None]&(D2[R.integers(0,V,n)]<R.uniform(200,900,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n
            sp=np.exp(R.normal(-c['spread']**2/2,c['spread'],n)); old=X
            for e,C in enumerate(Cs):
                r=C.sum(1); tot=(1+r)*v; X=X.copy(); new=go(int(R.integers(2**31-1)),np.cumsum(tot)/tot.sum(),np.cumsum(C/np.maximum(r,1e-12)[:,None],1),1/(1+r),np.minimum(c['L']*s/3*sp*tot.sum(),2e4),X,new)
                if e==1:
                    for q,b in mv: X[:,q]=X[:,b]
                    old=X
                if e==c.get('when',0) and c['wave']: q=(R.random(n)<c['wave'])[:,None]&(wz(n) if WAVES else D2[ms[1]][None]<R.uniform(350,900,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n
            q=(R.random(n)<c['late'])[:,None]&(D2[ms[2]][None]<R.uniform(250,1300,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n; own=lambda m:new+m*n*V+np.arange(n*V).reshape(n,V); fz=np.minimum(R.gamma(c['fuzzy'],1/c['fuzzy'],n),6)[:,None]; X=np.where(R.random((n,V))<c['slip']*fz,own(0),X); Y=np.where(R.random((n,V))<.67,copies(R,Cs[2],X,n),old); Y=np.where(R.random((n,V))<c['own'],own(1),Y); Y=np.where(R.random((n,V))<c['syn']*fz,Y,X); return np.stack([X,Y],2) # a loan replaces the word; some answers are one-offs (slip), in some meanings more than others (fuzzy); then a second word: the language's own, a neighbour's, or one it had before
        if not raw: # a quick look at 40 words first, to drop hopeless draws early
            q=run(40,1.); f=figures(same(q),known(Kb)[HALF],(0,0))
            if (np.abs(f-T)[:5]>3*TOL[:5]).any(): continue
        Xb=run(len(Kb),1.); cb=run.carry; E=same(Xb); f=figures(E,known(Kb),_count(Xb,Kb))
        if raw: return (f,c,Xb,z) if raw=='all' else (f,c)
        if (np.abs(f-T)<=TOL*(LOOSE if ch or seed<2_000_000 else 1.)).all(): Xt=run(len(Kt),c['slow']); return Xb,Xt,Kb,Kt,t,c['L'],c,tries,E,z if two else np.zeros(V,bool),np.r_[cb,run.carry]
    return None
def rates(E,K): k=known(K); return ((E&k).sum(0)/np.maximum(k.sum(0),1)).astype(np.float32)
def small(X,K):
    o=np.full(X.shape,255,np.uint8)
    for w in range(len(X)): o[w,K[w]]=np.unique(X[w,K[w]],return_inverse=True)[1].reshape(-1,2)
    return o
def one(a):
    s,ch=a; q=world(s,s%2) if ch is None else world(s,s%2,(.3,.7),ch,6000)
    return (s,s%2,ch) if q is None else (np.concatenate([rates(q[8],q[2]),rates(same(q[1]),q[3])]),np.concatenate([small(q[0],q[2]),small(q[1],q[3])]),(s,s%2,q[4],q[5],q[7],-1 if ch is None else CASES.index(ch),*[float(q[6][k]) for k in CK]),q[9],q[10])
def _raw(s): return world(s,s%2,raw=True)[0]
if __name__=='__main__':
    cores=int(os.environ.get('CORES','6'))
    if sys.argv[1]=='real':
        sys.argv=['x','lib']; import word_sets as S; t,_,D=S.sets(); b=t[t.set=='borders']; A=[[D[l,m].get(v) for v in S.NM] for l,m in zip(b.list,b.meaning)]; E=np.array([[bool(a[i] and a[j] and a[i]&a[j]) for i,j in zip(*iu)] for a in A]); K=np.array([[bool(x) for x in a] for a in A]); u=[[w for x in a if x for w in x] for a in A]; n=(np.mean([len(set(a)) for a in u]),np.mean([sum(a.count(w)==1 for w in set(a)) for a in u])); pd.DataFrame(dict(what=WHAT,real=figures(E,K[:,iu[0]]&K[:,iu[1]],n),allowed=TOL)).round(4).to_csv('results/real_border_figures.csv',index=False); print(open('results/real_border_figures.csv').read())
    elif sys.argv[1]=='rate':
        t=time.time()
        with mp.Pool(cores) as p: F=np.array(p.map(_raw,range(12000),chunksize=100))
        T=real(); ok=np.abs(F-T)<=TOL; print(round(time.time()-t),'s for 12000 draws; kept',ok.all(1).sum()); print(pd.DataFrame(dict(what=WHAT,real=T,low=np.quantile(F,.05,0),mid=np.median(F,0),high=np.quantile(F,.95,0),above=(F<T).mean(0),kept=ok.mean(0))).round(3).to_string(index=False)); two=np.arange(12000)%2==1; print('kept: one',ok.all(1)[~two].sum(),'two',ok.all(1)[two].sum())
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); C=[None] if len(sys.argv)<5 else CASES if sys.argv[4]=='every' else sys.argv[4].split(','); t=time.time()
        with mp.Pool(cores) as p: r=list(p.imap_unordered(one,[(s,c) for s in range(a,b) for c in C],chunksize=5))
        bad=[x for x in r if isinstance(x[0],int)]; r=sorted([x for x in r if not isinstance(x[0],int)],key=lambda x:(x[2][5],x[2][0])); np.savez(f'data/{"w5v" if WAVES else "w5" if C==[None] else "w5s"}_{a}.npz',X=np.array([x[0] for x in r]),W=np.array([x[1] for x in r]),y=np.array([x[2] for x in r]),Z=np.array([x[3] for x in r]),S=np.array([x[4] for x in r])); y=np.array([x[2] for x in r]); print(len(r),'histories,',len(bad),'never fitted, in',round(time.time()-t),'s; draws needed, middle value: one',np.median(y[y[:,1]==0,4])+1,'two',np.median(y[y[:,1]==1,4])+1,flush=True)
