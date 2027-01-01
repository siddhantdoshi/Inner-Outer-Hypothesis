"""Can the line be found from the slow (test) words alone? Invented histories only; no real word is read.   -> results/line_from_slow.csv
Each word set is reduced to 'how much more or less do two languages agree than ordinary spread predicts', and compared with 3,000 candidate lines by a matched filter: a line's expected mark, weighed by how agreement varies when there is no line.
Halves: the line is chosen with one half of the slow words and then scored, once, on the other half."""
import sys,time; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,history_gains as G; from history_real import _same,iu; t0=time.time(); I,J=iu; V=31
M=G.masks(); R=np.random.default_rng(0); o=R.permutation(59); H=[np.sort(o[:30]),np.sort(o[30:])]
def load(f):
    d=np.load(f); y=d['y']; q=y[:,3]<=.3; W,X,y,Z=d['W'][q][:,93:,:2].transpose(0,1,3,2).astype(np.int64),d['X'][q],y[q],d['Z'][q]; K=M['t']; k=K[:,I]&K[:,J]; E=np.array([_same(w,I,J)&k for w in W]); h=[(E[:,a].sum(1)/np.maximum(k[a].sum(0),1)) for a in H]; return dict(border=X[:,:465],slow=X[:,465:],half1=h[0],half2=h[1],y=y,z=Z[:,0].astype(bool))
A,B=load('data/v2_1000000.npz'),load('data/v2_1006000.npz'); print(len(A['y']),len(B['y']),round(time.time()-t0),'s',flush=True)
none=lambda d:(d['y'][:,1]==0)&(d['y'][:,4]==0); split=lambda d:(d['y'][:,1]==1)&(d['y'][:,4]==0)
L=np.unique(A['z'][split(A)],axis=0); L=L[(L.sum(1)>3)&(L.sum(1)<V-3)]; L=L[R.permutation(len(L))[:3000]]; S=-(L[:,I]!=L[:,J]).astype(float) # across the line: less agreement
def prepare(kind):
    """what ordinary spread predicts, learnt from histories with no line: slow words given the border words; border words given nothing but the average"""
    n=none(A)
    if kind=='border': mu=A['border'][n].mean(0); res=lambda d:d['border']-mu
    else: x=np.c_[np.ones(n.sum()),A['border'][n]]; c=np.linalg.solve(x.T@x+3.*np.eye(466),x.T@A[kind][n]); res=lambda d:d[kind]-np.c_[np.ones(len(d['y'])),d['border']]@c
    r=res(A)[n]; C=np.cov(r.T); C+=np.eye(465)*np.trace(C)/465*.1; return res(B),np.linalg.inv(C)
def scan(r,P,S): w=S@P; return r@w.T/np.sqrt((w*S).sum(1))
away=lambda a,b:np.minimum((a!=b).sum(-1),(a==b).sum(-1)); n,s=none(B),split(B); cells={'neither':n,'split only':s}; TS=-(B['z'][:,I]!=B['z'][:,J]).astype(float); rows=[]
def row(nm,x,line=None):
    cut=np.quantile(x[n],.99); rk=pd.Series(np.r_[x[n],x[s]]).rank().values; a=(rk[n.sum():].sum()-s.sum()*(s.sum()+1)/2)/s.sum()/n.sum(); m=away(line[s],B['z'][s]) if line is not None else None
    rows.append(dict(how=nm,real_lines_found_at_1_percent_false=(x[s]>cut).mean(),telling_apart=a,misplaced=np.nan if m is None else np.median(m),within_4=np.nan if m is None else (m<=4).mean()))
K={k:prepare(k) for k in('border','slow','half1','half2')}; row('chance: a random line',R.random(len(n)),L[R.integers(len(L),size=len(n))])
def own(r,P): w=TS@P; return (r*w).sum(1)/np.sqrt(np.maximum((w*TS).sum(1),1e-9))
told=own(*K['slow']); f=scan(*K['slow'],S); rt=f[np.arange(len(n)),R.integers(len(L),size=len(n))]; told[~B['z'].any(1)]=rt[~B['z'].any(1)]; row('true line told, scored on slow words',told)
b=scan(*K['border'],S); j=b.argmax(1); row('line from border words, scored on slow words',f[np.arange(len(n)),j],L[j])
j=f.argmax(1); row('line from slow words, scored on the same words',f.max(1),L[j])
h1,h2=scan(*K['half1'],S),scan(*K['half2'],S); i=np.arange(len(n)); j=h1.argmax(1); row('line from half the slow words, scored on the other half',h2[i,j],L[j]); k=h2.argmax(1); row('both halves in turn, added',h2[i,j]+h1[i,k],L[k])
g=f+b; row('border and slow words together, scored on the same words',g.max(1),L[g.argmax(1)])
import torch,history_frozen as F; row('frozen classifier, which is never shown a line',F.score(torch.load(F.OUT,weights_only=False),np.concatenate([B['border'],B['slow']],1).astype(np.float32)))
D=pd.DataFrame(rows).round(3); D.to_csv('results/line_from_slow.csv',index=False); print(n.sum(),'histories without a line,',s.sum(),'with an old split'); print(D.to_string(index=False)); print(round(time.time()-t0),'s')
