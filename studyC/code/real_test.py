"""The inner-outer test on the real lists. Rules 9-17 in note 12, committed before the first run.
Usage: real_test.py main | worlds RUN [n] | stress RUN | maps"""
import os,sys; os.environ['NODES']='results/list_nodes.csv'; os.environ['OMP_NUM_THREADS']='1'; sys.path.insert(0,'code')
import json,numpy as np,pandas as pd,bayes_model as B,bayes_masked as K; from bayes_model import L,E; from bayes_borders import BB,HH; from scipy.special import logsumexp; from multiprocessing import Pool; from list_c_sources import SURVEY
N=400; TAG='_old' if os.environ.get('OLDGRAPH')=='1' else ''; V=len(L); NM=list(L.Name); LIST10=[i for i,n in enumerate(NM) if n not in SURVEY]; EA=np.array(E)
def data(run):
    """run: A, AS, C, A21, C21 (21 = only the survey languages; the others become unknown)"""
    T=[pd.read_csv(f'results/list_{x.lower()}_matrix.csv') for x in run if x in 'ASC']; X=np.vstack([t[NM].values for t in T]); names=[f'{x}: {a}' for t,x in zip(T,[c for c in run if c in 'ASC']) for a in t.iloc[:,0].astype(str)+' ('+t.iloc[:,1].astype(str)+')']
    if '21' in run: X=X.copy(); X[:,LIST10]=-1
    M=(X>=0).astype(int); Y=(X==1).astype(int); k=(Y*M).sum(1); ok=(k>=3)&(M.sum(1)-k>=3); return Y[ok],M[ok],[n for n,o in zip(names,ok) if o]
def one(a): X,M,kw=a; return K.fit(X,M,N=N,**kw)
def median(run,pool):
    X,M,names=data(run); r=pool.map(one,[(X,M,{'seed':s}) for s in range(5)]); b=[x[0] for x in r]; return dict(run=run,forms=len(X),log10BF=float(np.median(b)),lo=float(min(b)),hi=float(max(b)),share=float(np.median([x[1] for x in r])),outer=dict(zip(NM,np.mean([x[2] for x in r],0).round(3).tolist())),forms_log10R=dict(zip(names,np.mean([x[4] for x in r],0).round(2).tolist())))
def worlds_slow(run,n,seed=0,anneal=3000,steps=5000):
    """n one-migration worlds: same count of 'has it' among known cells, same unknown cells, same learnt borders."""
    X,M,_=data(run); O,J,Q=K.ordinary(X,M,full=True); R=np.random.default_rng(seed); F=len(X); C=n*F; f=np.tile(np.arange(F),n); g=np.array([R.choice(Q.shape[1],p=Q[i]/Q[i].sum()) for i in f]); b=BB.numpy()[g]; h=HH.numpy()[g]; W=np.zeros((V,V)); W[EA[:,0],EA[:,1]]=J; W=W+W.T; m=M[f]; x=np.zeros((C,V)); r=np.arange(C)
    u=np.where(m==1,R.random((C,V)),2.); o=np.argsort(u,1); k=(X*M).sum(1)[f]; rk=np.empty_like(o); rk[r[:,None],o]=np.arange(V); x[(rk<k[:,None])&(m==1)]=1; free=[np.flatnonzero(m[c]==0) for c in range(C)]
    for t in range(anneal+steps):
        bt=b*min(1,t/anneal); w=R.random((C,V)); i=np.argmax(np.where((m==1)&(x==1),w,-1),1); j=np.argmax(np.where((m==1)&(x==0),w,-1),1); s=2*x-1; fi=(W[i]*s).sum(1); fj=(W[j]*s).sum(1); d=-.5*bt*2*(fi-fj+2*W[i,j]); a=np.log(R.random(C))<d; x[r[a],i[a]]=0; x[r[a],j[a]]=1 # swap keeps the count
        if t%3==0:
            q=np.array([v[R.integers(len(v))] if len(v) else -1 for v in free]) if t==0 else np.where(q0>=0,[v[R.integers(len(v))] if len(v) else 0 for v in free],-1) if t%30==0 else q; q0=q; c=q>=0; s=2*x-1; l=h[c]+bt[c]*(W[q[c]]*s[c]).sum(1); x[r[c],q[c]]=(R.random(c.sum())<1/(1+np.exp(-l))).astype(float)
    return [(x[c*F:(c+1)*F].astype(int),M) for c in range(n)]
def worlds(run,n,seed=0,anneal=9000,steps=15000):
    """Same as worlds_slow (kept for checking), with cheaper random picks and three times the steps."""
    X,M,_=data(run); O,J,Q=K.ordinary(X,M,full=True); R=np.random.default_rng(seed); F=len(X); C=n*F; f=np.tile(np.arange(F),n); g=np.concatenate([[R.choice(Q.shape[1],p=q/q.sum()) for q in Q] for _ in range(n)]); b=BB.numpy()[g]; h=HH.numpy()[g]; W=np.zeros((V,V)); W[EA[:,0],EA[:,1]]=J; W=W+W.T; m=M[f]; r=np.arange(C); nk=m.sum(1); od=np.argsort(-m,1,kind='stable'); x=np.zeros((C,V)); k=(X*M).sum(1)[f] # od: known cells first, then unknown
    for c in range(C): x[c,R.choice(od[c,:nk[c]],k[c],replace=False)]=1
    un=np.flatnonzero(nk<V)
    for t in range(anneal+steps):
        bt=b*min(1,t/anneal); i=od[r,(R.random(C)*nk).astype(int)]; j=od[r,(R.random(C)*nk).astype(int)]; q=np.flatnonzero(x[r,i]>x[r,j]); iq,jq=i[q],j[q]; s=2*x[q]-1; d=-bt[q]*(((W[iq]-W[jq])*s).sum(1)+2*W[iq,jq]); a=q[np.log(R.random(len(q)))<d]; x[a,i[a]]=0; x[a,j[a]]=1
        if t%3==0 and len(un): p=od[un,(nk[un]+R.random(len(un))*(V-nk[un])).astype(int)]; s=2*x[un]-1; l=h[un]+bt[un]*(W[p]*s).sum(1); x[un,p]=R.random(len(un))<1/(1+np.exp(-l))
    return [(x[c*F:(c+1)*F].astype(int),M) for c in range(n)]
def _w(a): return worlds(*a)
def pworlds(run,n,seed,pool): # same worlds for the main check and the published maps
    return sum(pool.map(_w,[(run,10,1000*seed+i) for i in range(n//10)],chunksize=1),[]) # in batches of 10, side by side
def line(p):
    """fewest confidently placed languages on the wrong side of any straight line on the map"""
    c=np.flatnonzero((p>=.8)|(p<=.2)); y=(p[c]>=.8).astype(int); P=L[['lon','lat']].values[c]; best=min(y.sum(),len(y)-y.sum())
    for a in np.linspace(0,np.pi,361):
        s=y[np.argsort(P@[np.cos(a),np.sin(a)])]; l=np.concatenate([[0],np.cumsum(s)]); z=np.arange(len(s)+1)-l; e=l+(z[-1]-z); best=min(best,e.min(),(len(s)-e).min())
    return len(c),int(best)
OUT={'Grierson':['Lahnda','Sindhi','Kutchi','Marathi','Konkani','Bhojpuri','Maithili','Magahi','Sadri','Odia','Bengali','Assamese'],'Southworth':['Bengali','Assamese','Odia','Bhojpuri','Maithili','Magahi','Sadri','Marathi','Konkani','Gujarati','Sindhi','Kutchi'],'East-west':['Awadhi','Bagheli','Chhattisgarhi','Bhojpuri','Maithili','Magahi','Sadri','Odia','Bengali','Assamese']}
OPEN={'Grierson':['Awadhi','Bagheli','Chhattisgarhi','Kashmiri'],'Southworth':['Kashmiri'],'East-west':['Nepali']}
def fixed(X,M,name,OJ=None):
    """log10 Bayes factor for TWO with the split given in advance (open languages averaged over) against ONE"""
    O=(OJ or K.ordinary(X,M))[0]; op=[NM.index(v) for v in OPEN[name]]; z=np.array([v in OUT[name] for v in NM],float); Z=np.array([[*z] for _ in range(2**len(op))])
    for r in range(len(Z)):
        for c,i in enumerate(op): Z[r,i]=r>>c&1
    X=X*M; S=X.sum(1); n=M.sum(1); k1=(Z@X.T).astype(int); n1=(Z@M.T).astype(int); n0=n-n1; k0=S-k1; g=np.logaddexp(B.T1[n1,k1]+B.T0[n0,k0],B.T1[n1,n1-k1]+B.T0[n0,n0-k0])-np.log(2)
    lev=np.array([logsumexp((np.logaddexp(np.log1p(-t)+O,np.log(t)+g)-O).sum(1))-np.log(len(Z)) if t>0 else 0 for t in B.TH]); pr=4*(1-B.TH)**3; d=np.gradient(B.TH); lw=lev+np.log(pr*d)-np.log((pr*d).sum()); q=np.exp(lw-logsumexp(lw)); return logsumexp(lw)/np.log(10),(q*B.TH).sum()
def wo(a): return K.ordinary(*a)
def three(a):
    """one changed setting, three random starts; the border fit does not depend on the start, so it is done once"""
    k,X,M,kw,kp=a; old=B.T1,B.T0; OJ=K.ordinary(X,M,sd=kw.get('sd',.8))
    if kp: B.T1,B.T0=B.tab(10*kp,10-10*kp),B.tab(10-10*kp,10*kp)
    b=[K.fit(X,M,N=N,seed=s,OJ=OJ,**kw)[0] for s in range(3)]; B.T1,B.T0=old; return k,float(np.median(b))
if __name__=='__main__':
    c=sys.argv[1]; P=Pool(int(os.environ.get('PROCS',7)))
    if c=='main':
        for run in sys.argv[2:] or ['A','AS']:
            r=median(run,P); json.dump(r,open(f'results/test_{run}{TAG}.json','w'),ensure_ascii=False,indent=1); p=np.array([r['outer'][v] for v in NM]); print(f"{run}: {r['forms']} forms, log10 BF for TWO {r['log10BF']:.2f} (range {r['lo']:.2f} to {r['hi']:.2f}), share carried {r['share']:.2f}; placed with 80% confidence {line(p)[0]}, wrong side of best straight line {line(p)[1]}"); print('   group without Hindi:',', '.join(f'{v} {x:.2f}' for v,x in sorted(r['outer'].items(),key=lambda t:-t[1]))); print('   strongest forms:',', '.join(f'{k} {v}' for k,v in sorted(r['forms_log10R'].items(),key=lambda t:-t[1])[:14]),flush=True)
    if c=='worlds':
        run=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 100; W=pworlds(run,n,0,P); r=P.map(one,[(X,M,{'seed':7000+i}) for i,(X,M) in enumerate(W)],chunksize=1); b=np.array([x[0] for x in r]); real=json.load(open(f'results/test_{run}{TAG}.json'))['log10BF']; np.savetxt(f'results/test_worlds_{run}{TAG}.txt',b,fmt='%.3f'); print(f'{run}: {n} matched one-migration worlds: median {np.median(b):.2f}, 95% below {np.quantile(b,.95):.2f}, highest {b.max():.2f}, passed 100: {(b>=2).sum()}; real {real:.2f} beats {(b<real).sum()}',flush=True)
    if c=='stress':
        run=sys.argv[2]; X,M,names=data(run); f=json.load(open(f'results/test_{run}{TAG}.json'))['forms_log10R']; top=sorted(f,key=lambda k:-f[k])[:5]; ix=[i for i,n in enumerate(names) if n not in top]; S={'borders tighter':dict(sd=.4),'borders looser':dict(sd=1.6),'split ignores neighbours':dict(bz=0.),'split prefers neighbours more':dict(bz=.6),'even belief about share':dict(even=True)}
        J=[(k,X,M,kw,None) for k,kw in S.items()]+[(f'groups keep {k:.0%}',X,M,{},k) for k in (.7,.9)]+[(f"without the five strongest ({'; '.join(top)})",X[ix],M[ix],{},None)]
        for v in range(V): m=M.copy(); m[:,v]=0; k=(X*m).sum(1); ok=(k>=2)&(m.sum(1)-k>=2); J.append(('- '+NM[v],X[ok],m[ok],{},None))
        r=P.map(three,J,chunksize=1); print('\n'.join(f'{run} {k}: {b:.2f}' for k,b in r if k[0]!='-')); print(f'{run} leaving out one language: '+', '.join(f'{k[2:]} {b:.2f}' for k,b in sorted((x for x in r if x[0][0]=='-'),key=lambda t:t[1])),flush=True)
    if c=='maps':
        for run in sys.argv[2:] or ['A','AS','C','C21']:
            X,M,_=data(run); W=pworlds(run,100,0,P); O=K.ordinary(X,M); OW=P.map(wo,W,chunksize=1)
            for nm in OUT: r=fixed(X,M,nm,O); w=np.array([fixed(x,m,nm,o)[0] for (x,m),o in zip(W,OW)]); print(f'{run} {nm}: log10 BF {r[0]:.2f}, share {r[1]:.2f}; matched one-migration worlds median {np.median(w):.2f}, highest {w.max():.2f}, real beats {(w<r[0]).sum()} of 100',flush=True)
