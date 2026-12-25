"""Attacks on the wall result of border_late.py (chosen after seeing it, so they can only weaken it). Usage: border_late_check.py direction | free FIRST LAST | drop | leave (each language made unknown in turn)"""
import sys; m=sys.argv[1]; a=sys.argv[2:]; sys.argv=['x','null']; sys.path.insert(0,'code'); import border_late as B,numpy as np,pandas as pd,torch
X,M,W=B.words(); t=pd.read_csv('results/late_words.csv'); mid=np.isin(B.NM,B.MID); EA=np.array(B.E); wall=mid[EA[:,0]]!=mid[EA[:,1]]; inn=mid[EA[:,0]]&mid[EA[:,1]]; out=~mid[EA[:,0]]&~mid[EA[:,1]]
import list_a_build as LA; same=np.array([w in set(LA.ITEMS) for w in t.meaning]) # meanings that List A also maps
def split(x): # no spread model: how often do two neighbours differ, across the wall / inside / outside
    k=(M[:,EA[:,0]]*M[:,EA[:,1]]).astype(bool); d=x[:,EA[:,0]]!=x[:,EA[:,1]]; f=lambda e:d[:,e][k[:,e]].mean(); return f(wall),f(inn),f(out)
if m=='direction':
    print('meanings also in List A:',list(t.meaning[same])); f=lambda s:((X*M)[s][:,mid].sum()/M[s][:,mid].sum(),(X*M)[s][:,~mid].sum()/M[s][:,~mid].sum()); print('has the loan, middle vs edges: all %.2f %.2f | Grierson %.2f %.2f | modern %.2f %.2f'%(*f(t.set=='Grierson')[:0],*f(np.ones(34,bool)),*f((t.set=='Grierson').values),*f((t.set!='Grierson').values)))
    print('neighbours differ: across wall %.3f, inside %.3f, outside %.3f'%split(X)); r=[(round(float((X*M)[:,i].sum()/M[:,i].sum()),2),n+('*' if mid[i] else '')) for i,n in enumerate(B.NM)]; print('share of the loans, * = middle:',', '.join(f'{n} {v}' for v,n in sorted(r,reverse=True)))
    k=(M[:,EA[:,0]]*M[:,EA[:,1]]).astype(bool); d=(X[:,EA[:,0]]!=X[:,EA[:,1]])&k; r=d.sum(0)/k.sum(0); o=np.argsort(-r); print('wall borders, share of words that differ:',', '.join(f'{B.NM[EA[e,0]]}-{B.NM[EA[e,1]]} {r[e]:.2f}' for e in o if wall[e]))
if m=='free':
    f=B.Fit(X,M); f.run(); r=split(X); R=[]
    for k in ('equal','random','smooth'):
        for s in range(int(a[0]),int(a[1])): v=split(np.where(M==1,B.invent(X,M,f.Q,B.borders(k,s),s),0)); print(k,s,round(v[0]-(v[1]*inn.sum()+v[2]*out.sum())/(inn.sum()+out.sum()),4),flush=True)
if m in ('source','sub','gsub'): # source: modern words, only the languages whose words come from field surveys | sub: the words whose meaning List A does not map
    d=pd.read_pickle('data/listc/raw_all.pkl'); sv=set(d[d.kind=='survey'].v); isv=np.array([n in sv for n in B.NM]); Y,N,k=X.copy(),M.copy(),(t.set!='Grierson').values if m=='source' else ~same&((t.set=='Grierson').values if m=='gsub' else True)
    if m=='source': N[:,~isv]=0
    Y,N=(Y*N)[k],N[k]; h=(Y.sum(1)>=3)&((N-Y).sum(1)>=3); Y,N=Y[h],N[h]; f=B.Fit(Y,N); f.run(); P=B.predictors(); g=[f.run(P[p],steps=60)[0] for p in ('wall','list_A')]; print('REAL',m,len(Y),'words | survey languages:',int(isv.sum()),'middle',int((isv&mid).sum()),'| not survey:',[n for n,q in zip(B.NM,isv) if not q],'| gain wall %.2f list_A %.2f'%tuple(g),'| loan share middle %.2f edges %.2f'%(Y[:,mid].sum()/N[:,mid].sum(),Y[:,~mid].sum()/N[:,~mid].sum()),flush=True)
    for q in ('equal','random','smooth'):
        for s in range(int(a[0]),int(a[1])): z=B.Fit(B.invent(Y,N,f.Q,B.borders(q,s),s),N); z.run(); print('INV',m,q,s,*[round(z.run(P[p])[0],3) for p in ('wall','list_A')],*[round(v,3) for v in g],flush=True)
if m=='drop':
    P=B.predictors(); L=lambda n,k:print(n,k.sum(),'words |',' | '.join(f"{p}: gain {v[0]:.2f} weight {v[1][0]:.2f}" for p in ('wall','list_A') for v in [(lambda g:(g.run(),g.run(P[p],steps=60))[1])(B.Fit(X[k],M[k]))]))
    L('all',np.ones(34,bool)); L('meaning not in List A',~same); L('Grierson, meaning not in List A',~same&(t.set=='Grierson').values); n=(X*M).sum(1)/M.sum(1); L('loan in under half',n<.5); L('loan in half or more',n>=.5)
    from split_total import given; g=[(w,np.sum(given(X,M,np.exp(w*B.wall()[:,0]))[0] if isinstance(given(X,M,np.exp(w*B.wall()[:,0])),tuple) else given(X,M,np.exp(w*B.wall()[:,0])))/np.log(10)) for w in np.arange(-.5,2.01,.125)]; b=max(g,key=lambda q:q[1]); print('separate code, grid of weights: best weight',b[0],'gain without penalty',round(b[1]-dict(g)[0.0],2))
    p=B.wall()[:,0]; rn=np.random.default_rng(0); f=B.Fit(X,M); f.run(); v0=f.run(p[:,None])[0]; q=[]
    for _ in range(300): c=rn.permutation(B.V); z=mid[c]; e=(z[EA[:,0]]!=z[EA[:,1]]).astype(float); q.append(f.run(-(e-e.mean())[:,None])[0]) if e.std()>0 else 0
    print('300 random groups of 16 languages: real wall beats %.1f%%'%(100*np.mean(np.array(q)<v0)))
if m=='leave':
    P=B.predictors()
    for n,k in (('34 late words',np.ones(34,bool)),('12 Grierson late words',(t.set=='Grierson').values)):
        r=[]
        for i in range(-1,B.V):
            N=M[k].copy(); N[:,i]=N[:,i] if i<0 else 0; Y=X[k]*N; h=(Y.sum(1)>0)&((N-Y).sum(1)>0); f=B.Fit(Y[h],N[h]); f.run(); r.append((round(f.run(P['wall'],steps=60)[0],2),round(f.run(P['list_A'],steps=60)[0],2),'none' if i<0 else B.NM[i]))
        print(n,'| nothing left out',r[0][:2]); 
        for j,q in ((0,'wall'),(1,'list_A')): z=sorted(r[1:],key=lambda v:v[j]); print('  ',q,'lowest:',', '.join(f'{v[2]} {v[j]}' for v in z[:5]),'| highest:',', '.join(f'{v[2]} {v[j]}' for v in z[-2:]))
