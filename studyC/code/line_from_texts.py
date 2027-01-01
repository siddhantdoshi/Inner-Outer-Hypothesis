"""Can the line be found from the ancient texts, with every piece of evidence weighed by its strength? Invented histories only; no real word form is read.   -> results/line_from_texts.csv
Evidence: how often each text (or modern language) agrees with each modern language, border and slow words apart. For each of 3,000 lines: log odds = (expected mark) x (weights) x (what was seen), less half the expected mark squared.
The expected mark of each text and word set, and the weights (how much each figure wanders, and together with which others), are learnt from invented histories with and without a line. So a fresh, clean text counts for more and a noisy one for less."""
import sys,time; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,history_texts as T; from history_real import iu; t0=time.time(); I,J=iu; V=31; H=T.J; n_=len(H); wi,wj=np.tril_indices(n_,-1); R=np.random.default_rng(0)
def agree(A,N):
    """texts x modern languages, and texts x texts"""
    o=[]
    for s in (slice(0,93),slice(93,152)):
        a=A[:,s]; k=a>0; m=np.maximum(k.sum(1),1)
        for i in range(n_): o.append(((a[:,:,i][:,:,None]==N[:,s])&k[:,:,i][:,:,None]).sum(1)/m[:,[i]])
        o.append(((a[:,:,wi]==a[:,:,wj])&k[:,:,wi]&k[:,:,wj]).sum(1)/np.maximum((k[:,:,wi]&k[:,:,wj]).sum(1),1))
    return np.concatenate(o,1).astype(np.float32)
P,Q,B=[],[],[] # the two sides of every figure, and its kind
for s in range(2):
    for i in range(n_): P.append(np.full(V,H[i])); Q.append(np.arange(V)); B.append(np.full(V,100*s+i))
    P.append(H[wi]); Q.append(H[wj]); B.append(np.full(len(wi),100*s+50))
SIDE={'modern':(np.r_[I,I],np.r_[J,J],np.r_[np.zeros(465),np.ones(465)]),'texts':tuple(np.concatenate(x) for x in(P,Q,B)),'every language':(np.r_[I,I],np.r_[J,J],np.r_[np.zeros(465),np.ones(465)])}; SIDE['perfect texts']=SIDE['texts']
def load(f,seed):
    d=np.load(f); y=d['y']; q=(y[:,3]<=.3)&(y[:,4]==0); W=d['W'][q]; r=np.random.default_rng(seed); N=W[:,:,0].astype(np.int16)+1; K=T.cover(); O=W[:,:,3].astype(np.int16)
    return dict(y=y[q],z=d['Z'][q][:,0].astype(bool),modern=d['X'][q].astype(np.float32),texts=agree(T.read(W,r,K),N),**{'perfect texts':agree(T.read(W,r,T.cover(True),True),N),'every language':np.concatenate([(O[:,s][:,:,I]==O[:,s][:,:,J]).mean(1) for s in(slice(0,93),slice(93,152))],1).astype(np.float32)})
D=[load(f'data/v2_{a}.npz',i) for i,a in enumerate((1000000,1006000,1012000))]; A={k:np.concatenate([D[0][k],D[1][k]]) for k in D[0]}; E=D[2]; one=lambda d:d['y'][:,1]==0; print(len(A['y']),len(E['y']),round(time.time()-t0),'s',flush=True)
L=np.unique(A['z'][~one(A)],axis=0); L=L[(L.sum(1)>3)&(L.sum(1)<V-3)]; L=L[R.permutation(len(L))[:3000]]; n,s=one(E),~one(E); away=lambda a,b:np.minimum((a!=b).sum(-1),(a==b).sum(-1)); rows=[]
def fit(use,part=None):
    X,Xe=[np.concatenate([d[u] for u in use],1) for d in(A,E)]; p,q=[np.concatenate([SIDE[u][k] for u in use]) for k in(0,1)]; b=np.concatenate([SIDE[u][2]+1000*i for i,u in enumerate(use)]); mu,sd=X[one(A)].mean(0),X[one(A)].std(0)+1e-3; X,Xe=(X-mu)/sd,(Xe-mu)/sd
    if part is not None: g=part(b); X,Xe,p,q,b=X[:,g],Xe[:,g],p[g],q[g],b[g]
    C=np.cov(X[one(A)].T); C=.9*C+.1*np.eye(len(C)); z=A['z'][~one(A)]; S=-(z[:,p]!=z[:,q]).astype(np.float32); w=np.zeros(len(b))
    for k in np.unique(b): g=b==k; w[g]=max((S[:,g]*X[~one(A)][:,g]).sum()/(S[:,g]**2).sum(),0) # strength of this kind of evidence
    return Xe@np.linalg.inv(C),np.linalg.inv(C),w,p,q
def score(M,Z,each=False):
    r,P_,w,p,q=M; S=(Z[:,p]!=Z[:,q])*-w; c=.5*((S@P_)*S).sum(1); return (r*S).sum(1)-c if each else r@S.T-c
def row(nm,x,line=None):
    cut=np.quantile(x[n],.99); k=pd.Series(np.r_[x[n],x[s]]).rank().values; m=None if line is None else away(line[s],E['z'][s]); rows.append(dict(how=nm,real_lines_found_at_1_percent_false=(x[s]>cut).mean(),telling_apart=(k[n.sum():].sum()-s.sum()*(s.sum()+1)/2)/s.sum()/n.sum(),misplaced=np.nan if m is None else np.median(m),within_4=np.nan if m is None else (m<=4).mean())); print({a:b if isinstance(b,str) else round(float(b),3) for a,b in rows[-1].items()},round(time.time()-t0),'s',flush=True)
mean=lambda f:np.logaddexp.reduce(f,1)-np.log(f.shape[1]); ii=np.arange(len(n)); slow=fit(['modern'],lambda b:b==1); fs=score(slow,L)
for nm,u in {'words of today':['modern'],'ancient texts alone':['texts'],'texts and today, weighed together':['texts','modern'],'perfect, complete texts alone':['perfect texts'],'perfect texts and today':['perfect texts','modern'],'all 31 languages recorded in 300 BCE (impossible)':['every language']}.items():
    M=fit(u); f=score(M,L); j=f.argmax(1); row(nm+': best line',f.max(1),L[j]); row(nm+': average over lines',mean(f))
    if 'alone' in nm: row(nm+': best line, then judged on slow words of today',fs[ii,j],L[j])
    t=score(M,E['z'],True); q=f[ii,R.integers(len(L),size=len(ii))]; t[n]=q[n]; row(nm+': true line told',t)
import history_gains as G # and a network that learns its own weights and never picks one line
for nm,u in {'words of today':['modern'],'ancient texts alone':['texts'],'texts and today':['texts','modern'],'perfect texts and today':['perfect texts','modern'],'all 31 languages recorded in 300 BCE, and today':['every language','modern']}.items():
    a,b=[np.concatenate([d[k] for k in u],1) for d in(A,E)]; mu,sd=a.mean(0),a.std(0)+1e-6; a,b=[((x-mu)/sd).astype(np.float32) for x in(a,b)]; x=np.mean([G.teach(a,~one(A),b,i) for i in range(5)],0); row(nm+': network, no line chosen',x)
pd.DataFrame(rows).round(3).to_csv('results/line_from_texts.csv',index=False)
