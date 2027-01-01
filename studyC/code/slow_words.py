"""Slow words with a rate of their own for brand-new words (1 January 2027, after rule 3 stopped the real run: the real slow words are more alike everywhere than the invented ones were).
Ten overall figures of the real slow words are used, the same for both stories. The two that compare middle and edge, or single out a language, are left out and were not looked at.   slow_words.py try N   |  bank FIRST LAST -> data/v4_FIRST.npz  |  stress FIRST N -> data/v4s_FIRST.npz (N per case)"""
import sys,os,json,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,history_real as Q,history_v2 as N,history_gains as G; from history_real import V,iu
import history_back as _B; N.run=lambda R,c,n,*a,**k: twins(R,_B.run(R,c,n,*a,**k)) if TWIN else _B.run(R,c,n,*a,**k); N.pace=lambda c,a:None # the same process traced backwards from today: faster, same results (history_back_check.py). In use from the strict judging histories on
TWIN=0.
def twins(R,o):
    """stress case: second words travel together with first words. In the real border words, two languages that share a word and both have a second one share that too in 31% of cases; in the usual invented histories at most 21% (audit)"""
    x=o[0].copy(); top=x.max()+1
    for w in range(len(x)): # each first word has one companion; a language with two words uses it with chance TWIN
        u,k=np.unique(x[w,:,0],return_inverse=True); q=(R.random(V)<TWIN)&(x[w,:,1]!=x[w,:,0]); x[w,q,1]=top+k[q]; top+=len(u)
    return (x,*o[1:])
def sharing_two(x,K):
    """of the pairs that share a word and both have two, the share that have both in common"""
    k=K[:,iu[0]]&K[:,iu[1]]; a,b=x[:,iu[0]],x[:,iu[1]]; t=(a[...,0]!=a[...,1])&(b[...,0]!=b[...,1])&k; h=((a[...,0]==b[...,0])|(a[...,0]==b[...,1])).astype(int)+((a[...,1]==b[...,0])|(a[...,1]==b[...,1])); return ((h==2)&t).sum()/max(((h>0)&t).sum(),1)
USE=np.array([not any(k in w for k in('central','least')) for w in Q.WHAT]); _T=None
def target():
    global _T
    if _T is None: f=json.load(open('results/real_run.json'))['rule3']['main']['figures']; _T=np.array([f[w] if u else np.nan for w,u in zip(Q.WHAT,USE)])
    return _T
TOLS=Q.TOL*np.sqrt(93/59) # fewer words, so more chance variation
def figs(x):
    Kt=G.masks()['t']; E=N.same(x); return E,Q.figures(E,Q.known(Kt),Q._count(x,Kt))
def draw(R): return dict(s=float(np.exp(R.uniform(np.log(.15),np.log(1.2)))),a=float(np.exp(R.uniform(np.log(.05),np.log(1.2)))),tidy=float(R.uniform(.15,1.)))
def slow(R,c,t,lim,tries=40,reads=()):
    """slow words under given conditions that resemble the real ones overall -> run's answer, their pair table, draw; or None"""
    for _ in range(tries):
        d=draw(R); y=N.run(R,c,59,d['s'],t,reads,d['a'],d['tidy']); E,f=figs(y[0])
        if (np.abs(f-target())[USE]<=lim[USE]).all(): return y,E,d
def _try(s):
    R=np.random.default_rng([s,77]); two=s%2; r=N.find(R,two,N.TOL*1.6,p_king=.75,p_wave=float(s//2%2))
    if r is None: return None
    c,x,E,t,_=r; o=[]
    for _ in range(40): d=draw(R); o.append(np.r_[figs(N.run(R,c,59,d['s'],t,(),d['a'],d['tidy'])[0])[1],d['s'],d['a'],d['tidy'],s%4])
    return np.array(o)
def world(a):
    """one history with conditions of its own; the story is fixed first, by the seed, and conditions are drawn until border AND slow words both look like the real ones overall. case: a stress case of history_v2, without bursts"""
    global TWIN; seed,case=a; TWIN=.6 if case==len(N.CASES) else 0.; R=np.random.default_rng([seed,654]); M=G.masks(); two,bur=seed%2,(seed//2%2 if case is None else 0); m=1. if 2_000_000<=seed<3_000_000 else 1.6; kw=dict(p_king=.75,p_wave=float(bur)) if case is None else dict(force=list(N.CASES.values())[case]) if case<len(N.CASES) else dict(p_king=.75)
    for _ in range(60):
        r=N.find(R,two,N.TOL*m,**kw) if case is None else N.find(R,two,N.TOL*m,(.1,.9),8000,**kw)
        if r is None: return None
        c,x,E,t,_=r; q=slow(R,c,t,TOLS*m)
        if q is not None: break
    else: return None
    y,Et,d=q; w=c['wave']; rate=lambda E,K:((E&Q.known(K)).sum(0)/np.maximum(Q.known(K).sum(0),1)).astype(np.float32); W=np.concatenate([x[0],y[0]]).transpose(0,2,1); o=np.empty(W.shape,np.uint8)
    for i in range(len(W)): o[i]=np.unique(W[i],return_inverse=True)[1].reshape(W[i].shape)
    return np.r_[rate(E,M['b']),rate(Et,M['t'])],o,[seed,two,t,c['late'],w,c['when'] if w else -1,c['dial'],c['spread'],c['L'],len(c['kings']),-1 if case is None else case,c['warea'].sum() if w else 0,d['s'],d['a'],d['tidy']],np.stack([c['z']&bool(two),c['warea'] if w else np.zeros(V,bool)])
def bank(a,b,cases=False):
    import multiprocessing as mp; t0=time.time(); J=[(s,None) for s in range(a,b)] if not cases else [(s,k) for k in (range(len(N.CASES)) if not cases or a<5_500_000 else [len(N.CASES)]) for s in range(a+k*1000,a+k*1000+b)]
    with mp.Pool(int(os.environ.get('CORES','6'))) as p: F=[x for x in p.imap_unordered(world,J,chunksize=4) if x is not None]
    y=np.array([f[2] for f in F]); print(a,len(J),'asked,',len(F),'made; by story',[int(((y[:,1]==i)&((y[:,4]>0)==j)).sum()) for i in(0,1) for j in(0,1)],round(time.time()-t0),'s',flush=True); np.savez_compressed(f"data/{'v4s' if cases else 'v4'}_{a}.npz",X=np.stack([f[0] for f in F]),W=np.stack([f[1] for f in F]),y=y,Z=np.stack([f[3] for f in F]))
def evidence(n):
    """how often does each story look like the real words overall, per draw? This is what fixing the story first throws away. No map is scored. -> results/slow_evidence.csv"""
    import multiprocessing as mp; t0=time.time()
    with mp.Pool(int(os.environ.get('CORES','2'))) as p: F=[x for x in p.map(_odds,range(n),chunksize=4) if x is not None]
    tr=np.array([f[0] for f in F],float); k=np.array([f[1] for f in F]); f=np.array([f[2] for f in F]); T=target(); B=np.random.default_rng(0); rows=[]; g=[np.flatnonzero(k==j) for j in range(4)] # 0 neither, 1 split only, 2 burst only, 3 both
    fit={m:(np.abs(f-T)[:,:,USE]<=TOLS[USE]*m).all(2).mean(1) for m in(1.,1.6)}; ev=lambda i,m:len(i)/tr[i].sum()*fit[m][i].mean()
    R_={'frozen kind: split only / neither':lambda G,m:ev(G[1],m)/ev(G[0],m),'A old split / no old split':lambda G,m:(ev(G[1],m)+ev(G[3],m))/(ev(G[0],m)+ev(G[2],m)),'B burst / no burst':lambda G,m:(ev(G[2],m)+ev(G[3],m))/(ev(G[0],m)+ev(G[1],m)),'C any line / none':lambda G,m:np.mean([ev(G[j],m) for j in(1,2,3)])/ev(G[0],m)}
    for m in(1.,1.6):
        for nm,h in R_.items(): b=[h([x[B.integers(len(x),size=len(x))] for x in g],m) for _ in range(1000)]; rows.append((nm,m,h(g,m),*np.quantile(b,[.025,.975])))
    o=pd.DataFrame(rows,columns='question slow_word_tolerance times_more_likely_to_match low high'.split()).round(3); o.to_csv('results/slow_evidence.csv',index=False); print(len(F),'conditions',round(time.time()-t0),'s'); print(o.to_string(index=False))
def _odds(s):
    R=np.random.default_rng([s,88]); r=N.find(R,s%2,N.TOL*1.6,p_king=.75,p_wave=float(s//2%2))
    if r is None: return None
    c,x,E,t,tries=r; o=[]
    for _ in range(20): d=draw(R); o.append(figs(N.run(R,c,59,d['s'],t,(),d['a'],d['tidy'])[0])[1])
    return tries,s%4,np.array(o)
if __name__=='__main__' and sys.argv[1]!='try':
  if sys.argv[1]=='evidence': evidence(int(sys.argv[2]))
  else:
    bank(int(sys.argv[2]),int(sys.argv[3]),sys.argv[1]=='stress')
elif __name__=='__main__':
    import multiprocessing as mp; t0=time.time()
    with mp.Pool(int(os.environ.get('CORES','6'))) as p: F=[x for x in p.map(_try,range(int(sys.argv[2])),chunksize=2) if x is not None]
    A=np.concatenate(F); f=A[:,:12]; T=target(); i=USE
    print(len(F),'conditions',round(time.time()-t0),'s'); print(pd.DataFrame(dict(what=np.array(Q.WHAT)[i],real=T[i],allowed=TOLS[i],low=np.quantile(f,.05,0)[i],mid=np.median(f,0)[i],high=np.quantile(f,.95,0)[i])).round(3).to_string(index=False))
    for m in(1.,1.6): ok=(np.abs(f-T)[:,i]<=TOLS[i]*m).all(1); q=ok.reshape(len(F),40).any(1); k=A[ok]; print('tolerance x',m,': draws kept',ok.mean().round(4),'conditions with a fit within 40',q.mean().round(3),'by story',[q[[int(z[0,15])==j for z in F]].mean().round(2) for j in range(4)],'kept speed, new words, tidy: medians',np.median(k[:,12:15],0).round(2) if len(k) else '')
