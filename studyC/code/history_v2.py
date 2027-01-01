"""Second generator of invented word histories. It keeps everything in history_gains.config() and adds what the first one lacked:
- time in 35 slices of 100 years (1500 BCE to 2000 CE), so conditions can come and go
- kingdoms: for some centuries a region copies more inside, less across its border, and more from its capital; there may be several at once, anywhere
- REAL dated states (Cliopatria) as a test case only, never for teaching
- lines of any shape: regions that grow at random from language to language, strips, and the older ovals and double patches
- a later burst of new words at any time, over any area, sometimes over a kingdom
history_v2.py same                      the new engine must agree with the old one when nothing new is switched on
history_v2.py stress FIRST LAST         -> data/v2s_FIRST.npz      history_v2.py judge   -> results/v2_stress.csv (the frozen classifier on them)"""
import sys,os,time,glob,pickle; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp; from numba import njit
import history_gains as G,history_real as Q,history_worlds as H; from history_real import V,EA,NM,D2,NEAR,XY,COAST,copies,same,known,figures,rates,HALF,TOL,draw
SL=35; year=lambda s:-1500+100*s; at=lambda y:int(np.clip(round((y+1500)/100),0,SL)); NB=[np.flatnonzero(Q.G[i]) for i in range(V)]; ERA=np.minimum(np.arange(SL)*3//SL,2)
def grow(R,size,strip=False,seed=None):
    """a connected region that grows at random from language to language; a strip keeps growing from where it last grew"""
    a=[int(R.integers(V)) if seed is None else seed]
    while len(a)<size:
        f=[j for j in NB[a[-1]] if j not in a] if strip and R.random()<.85 else []
        if not f: f=[j for i in a for j in NB[i] if j not in a] # a language touching several members is more likely to join
        if not f: break
        a.append(int(R.choice(f)))
    return np.isin(np.arange(V),a)
def line(R,c):
    u=R.random()
    if c.get('shape'): kind=c['shape']
    else: kind='oval' if u<.3 else 'middle' if u<.6 else 'patches' if u<.7 else 'grown' if u<.85 else 'strip'
    if kind=='oval': return H.Z[R.integers(len(H.Z))],kind
    if kind=='middle': return np.isin(np.arange(V),np.argsort(D2[R.choice(H.CM)])[:R.integers(8,19)]),kind
    if kind=='patches':
        while True:
            q,b=R.choice(V,2,False)
            if D2[q,b]>900: return np.isin(np.arange(V),np.r_[np.argsort(D2[q])[:R.integers(3,8)],np.argsort(D2[b])[:R.integers(3,8)]]),kind
    if kind=='coast': return np.isin(np.arange(V),COAST),kind
    return grow(R,int(R.integers(5,21)),kind=='strip'),kind
def kingdom(R,**f):
    u=R.uniform; cap=int(R.integers(V)); d=dict(cap=cap,size=int(R.integers(3,17)),start=int(R.integers(5,33)),long=int(np.exp(u(0,np.log(8.5)))),boost=np.exp(u(0,1.5)),wall=np.exp(-u(0,2.)),pull=u(0,10) if R.random()<.7 else 0.); d.update({k:x for k,x in f.items() if k!='where'})
    if f.get('where')=='middle': d['cap']=int(R.choice(H.CM))
    d['z']=np.isin(np.arange(V),np.argsort(D2[d['cap']])[:d['size']]) if R.random()<.5 else grow(R,d['size'],seed=d['cap']); return d
_S=None
def states():
    """share of time two languages were in the same real state, and were both in recorded states, for each century"""
    global _S
    if _S is None:
        import border_states as B; x,y,g,nm,o=pickle.load(open('data/cliopatria/india.pkl','rb')); n=len(x); A=np.array([(g==i)/max((g==i).sum(),1) for i in range(len(nm))]); assert list(nm)==list(NM); S,K=[],[]
        for s in range(SL):
            a=[];b=[]
            for yr in (year(s)+20,year(s)+50,year(s)+80):
                w=B.states(o,yr,n); p=w.astype(float)@A.T if len(w) else np.zeros((1,V)); c=np.minimum(p.sum(0),1); a.append(np.minimum(p.T@p,1)); b.append(np.outer(c,c))
            S.append(np.mean(a,0)); K.append(np.mean(b,0))
        _S=np.array(S),np.array(K)
    return _S
CASES={'as before':{},'kingdoms come and go':dict(kings=(1,6)),'one long kingdom round the middle':dict(big=dict(where='middle',size=12,long=8,boost=3.,wall=.2,pull=8.)),'the same, very strong':dict(big=dict(where='middle',size=12,long=12,boost=5.,wall=.08,pull=20.)),'one long kingdom anywhere':dict(big=dict(size=10,long=8,boost=3.,wall=.2,pull=8.)),'real dated states':dict(real=(3.,.35)),'real dated states, strong':dict(real=(5.,.12)),'several strong centres at once':dict(kings=(3,6),only=dict(wall=1.,boost=1.,pull=15.,long=10)),'grown lines':dict(shape='grown'),'strips':dict(shape='strip'),'a line along the coast':dict(shape='coast')}
def config(R,force=None,p_king=0.,p_wave=0.):
    c=G.config(R); f=force or {}; c.update({k:x for k,x in f.items() if k in('shape',)})
    if f.get('shape') or p_king: c['z'],c['kind']=line(R,c)
    ks=[]
    if 'kings' in f: ks=[kingdom(R,**f.get('only',{})) for _ in range(R.integers(*f['kings']))]
    if 'big' in f: ks=[kingdom(R,**{**f['big'],'start':int(R.integers(8,SL-f['big']['long']+1))})]
    if p_king and R.random()<p_king: ks=[kingdom(R) for _ in range(1+min(R.geometric(.4)-1,5))]
    c['kings']=ks; C=np.array([c['Cs'][e] for e in ERA])
    for k in ks:
        i=k['z']; m=np.where(i[:,None]&i[None],k['boost'],np.where(i[:,None]!=i[None],k['wall'],1.)); m[np.ix_(i,[k['cap']])]*=1+k['pull']; C[k['start']:k['start']+k['long']]*=m[None]
    if 'real' in f: S,K=states(); b,w=f['real']; C=C*np.exp(np.log(b)*S+np.log(w)*(K-S).clip(0))
    C[:,np.arange(V),np.arange(V)]=0; c['C']=C; c['go']=pace(c,1.); return burst(R,c,p_wave)
def pace(c,a):
    """a: how fast brand-new words arise, against borrowing from other languages (1 = as in the border words)"""
    C=c['C']; r=C.sum(2); tot=(a+r)*c['v'][None]; return np.cumsum(tot,1)/tot.sum(1)[:,None],np.cumsum(C/np.maximum(r,1e-12)[:,:,None],2),a/(a+r),tot.sum(1)
def burst(R,c,p_wave):
    """a later burst of new words: when, over which area, in which share of the meanings"""
    ks=c['kings']; c['wave']=0.
    if p_wave and R.random()<p_wave:
        c['wave'],c['when'],c['wsd']=R.uniform(.1,.9),int(R.integers(2,SL)),R.uniform(0,.4) if R.random()<.4 else 0.
        if ks and R.random()<.3: k=ks[R.integers(len(ks))]; c['when'],w=int(np.clip(k['start']+R.integers(k['long']),2,SL-1)),k['z']
        else: w=line(R,{})[0] # same mix of shapes as the old line, so that no shape speaks for either
        ci=XY[w].mean(0); d=np.sqrt(((XY-ci)**2).sum(1)); c['warea']=w; c['wd']=np.where(w,d/max(d[w].max(),1),1+d/max(d[w].max(),1)) # how readily a language joins when the area varies from word to word
    return c
@njit(cache=True)
def go(seed,cumI,cumJ,q,tot,k,sp,a,b,X,new):
    np.random.seed(seed); V=X.shape[1]
    for s in range(a,b):
        for w in range(X.shape[0]):
            for _ in range(np.random.poisson(min(k*sp[w]*tot[s],7000.))):
                i=min(np.searchsorted(cumI[s],np.random.random()),V-1)
                if np.random.random()<q[s,i]: X[w,i]=new; new+=1
                else: X[w,i]=X[w,min(np.searchsorted(cumJ[s,i],np.random.random()),V-1)]
    return new
def run(R,c,n,s,t,reads=(),a_new=1.,tidy=1.):
    """-> words today (two per language), what was said at the start of each slice in `reads`, which meanings carry the old line, speeds"""
    pg=c['go'] if a_new==1. else pace(c,a_new) # slow words may take up brand-new words at a rate of their own; tidy: share of the usual slips and one-off answers
    X=np.zeros((n,V),np.int64); new=10; carry=R.random(n)<t; X[np.ix_(carry,c['z'])]=1; ms=c['ms'] # the only difference between the stories
    if c['dial']: q=R.random((n,c['groups']))<c['dial']; b=np.arange(new,new+n*c['groups']).reshape(n,-1); X=np.where(q[:,c['gr']],b[:,c['gr']],X); new+=n*c['groups']
    if c['patchy']: q=(R.random(n)<c['patchy'])[:,None]&(D2[R.integers(0,V,n)]<R.uniform(200,900,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n
    sp=np.exp(R.normal(-c['spread']**2/2,c['spread'],n)); old=X; k=c['L']*s/SL; ev=sorted({0,24,SL,*reads,*([c['when']] if c['wave'] else [])}); snap={}; X=X.copy()
    for a,b in zip(ev,ev[1:]+[SL]):
        if a in reads: snap[a]=X.copy() # a text is read before a burst in the same century
        if a==24:
            for q,j in c['mv']: X[:,q]=X[:,j]
            old=X.copy()
        if c['wave'] and a==c['when']: w=c['warea'][None] if not c['wsd'] else c['wd'][None]<np.exp(c['wsd']*R.standard_normal(n))[:,None]; X=np.where((R.random(n)<c['wave'])[:,None]&w,(new+np.arange(n))[:,None],X); new+=n
        if b>a: new=go(int(R.integers(2**31-1)),*pg,k,sp,a,b,X,new)
    q=(R.random(n)<c['late'])[:,None]&(D2[ms[2]][None]<R.uniform(250,1300,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n; own=lambda m:new+m*n*V+np.arange(n*V).reshape(n,V); fz=np.minimum(R.gamma(c['fuzzy'],1/c['fuzzy'],n),6)[:,None]; X=np.where(R.random((n,V))<c['slip']*tidy*fz,own(0),X); Y=np.where(R.random((n,V))<.67,copies(R,c['Cs'][2],X,n),old); Y=np.where(R.random((n,V))<c['own']*tidy,own(1),Y); Y=np.where(R.random((n,V))<c['syn']*fz,Y,X); return np.stack([X,Y],2),snap,carry,sp
def fits(x,lim): Kb=G.masks()['b']; E=same(x); return E,(np.abs(figures(E,known(Kb),Q._count(x,Kb))-Q.real())<=lim).all()
def find(R,two,lim,th=(.1,.9),most=20000,**kw):
    """conditions whose border words resemble the real ones -> c, border words, their pair table, t"""
    Kb=G.masks()['b']; T=Q.real()
    for tries in range(most):
        c=config(R,**kw); t=R.uniform(*th)*two; f=figures(same(run(R,c,40,1.,t)[0]),known(Kb)[HALF],(0,0))
        if (np.abs(f-T)[:5]>3*TOL[:5]).any(): continue
        x=run(R,c,len(Kb),1.,t); E,ok=fits(x[0],lim)
        if ok: return c,x,E,t,tries+1
def _stress(a):
    s,k=a; R=np.random.default_rng([s,55,k]); two=s%2; Kt=G.masks()['t']; r=find(R,two,TOL*1.6,(.3,.7),8000,force=list(CASES.values())[k])
    if r is None: return k,two
    c,x,E,t,n=r; y=run(R,c,len(Kt),c['slow'],t); return np.r_[rates(E,G.masks()['b']),rates(same(y[0]),Kt)].astype(np.float32),(s,two,t,k,n,c['late'])
def _same(s):
    R=np.random.default_rng(s); c=config(R); z=[(x[:,:,0][:,:,None]==x[:,:,0][:,None]).mean(0)[np.triu_indices(V,1)] for x in (G.run(R,c,1500,1.,.5)[0],G.run(R,c,1500,1.,.5)[0],run(R,c,1500,1.,.5)[0])]; return np.abs(z[0]-z[1]).mean(),np.abs(z[0]-z[2]).mean(),(z[0]-z[2]).mean()
if __name__=='__main__':
    t0=time.time(); cores=int(os.environ.get('CORES','6')); mode=sys.argv[1]
    if mode=='same':
        with mp.Pool(cores) as p: a=np.array(p.map(_same,range(60)))
        print('average gap between two runs of the old engine',a[:,0].mean().round(4),'; old against new',a[:,1].mean().round(4),'; mean difference',a[:,2].mean().round(4),round(time.time()-t0),'s')
    if mode=='stress':
        a,b=int(sys.argv[2]),int(sys.argv[3])
        with mp.Pool(cores) as p: r=list(p.imap_unordered(_stress,[(s,k) for s in range(a,b) for k in range(len(CASES))],chunksize=3))
        bad=[x for x in r if isinstance(x[0],int)]; r=[x for x in r if not isinstance(x[0],int)]; np.savez(f'data/v2s_{a}.npz',X=np.array([x[0] for x in r]),y=np.array([x[1] for x in r])); print(len(r),'histories;',len(bad),'never fitted',pd.Series([list(CASES)[x[0]] for x in bad],dtype=object).value_counts().to_dict(),round(time.time()-t0),'s',flush=True)
    if mode=='judge':
        import torch,history_frozen as F; fs=[np.load(f) for f in sorted(glob.glob('data/v2s_[0-9]*.npz'))]; X=np.concatenate([f['X'] for f in fs]); y=np.concatenate([f['y'] for f in fs]); s=F.score(torch.load(F.OUT,weights_only=False),X); o=[]; L,l=np.log(20),np.log(3)
        for k,nm in enumerate(CASES): m=y[:,3]==k; a,b=s[m&(y[:,1]==0)],s[m&(y[:,1]==1)]; o.append(dict(case=nm,one=len(a),two=len(b),one_over_20=(a>L).mean(),one_over_3=(a>l).mean(),one_under_third=(a<-l).mean(),two_over_20=(b>L).mean(),two_over_3=(b>l).mean(),two_under_third=(b<-l).mean(),draws=np.median(y[m,4])))
        o=pd.DataFrame(o).round(3); o.to_csv('results/v2_stress.csv',index=False); print(o.to_string(index=False))
