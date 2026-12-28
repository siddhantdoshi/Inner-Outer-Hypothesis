"""Second candidate model for question 3 (stage 4): every word is traced back in time to where it was copied from.
A language i gives a meaning a brand-new word at rate 1 (in units of the word's own rate L), and copies the word of neighbour j at rate C[i,j] = J[i,j] * a[j]:
J = ease of the border (same both ways), a[j] = pull of language j = (people)^d * (1 + k * nearness to a centre m). Density and centre are in BOTH stories.
At the start every language has the same word (one migration), or languages inside a region have another word for a share th of the meanings (two).
A[i,j] = chance that i and j share the word follows an exact linear equation, so th enters as A = A1 - th * B(region). No real word is read here."""
import sys; sys.path.insert(0,'code'); import numpy as np,torch; torch.set_num_threads(1)
import form_shapes as F; from form_shapes import NM,XY; import pandas as pd
V=31; _e=pd.read_csv('results/list_edges_areas.csv'); EA=np.array([(NM.index(a),NM.index(b)) for a,b in zip(_e.a,_e.b)]); I,JX=torch.tensor(EA[:,0]),torch.tensor(EA[:,1]); D2=np.sqrt(((XY[:,None]-XY[None])**2).sum(2))
_p=pd.read_csv('results/border_people_areas.csv'); _p=_p[_p.period=='700-1200']; PEOPLE=np.array([max([r.people_a for r in _p.itertuples() if r.a==v]+[r.people_b for r in _p.itertuples() if r.b==v]) for v in NM]); LP=np.log(PEOPLE/np.exp(np.log(PEOPLE).mean())); NEAR=np.exp(-D2**2/2/300**2)
def rates(lj,d=0.,k=0.,m=0):
    """matrix of copying rates, torch"""
    lj=torch.as_tensor(lj,dtype=torch.float64); M=torch.zeros(V,V,dtype=torch.float64); e=torch.exp(lj); M=M.index_put((I,JX),e).index_put((JX,I),e); a=torch.exp(torch.as_tensor(d,dtype=torch.float64)*torch.tensor(LP))*(1+torch.as_tensor(k,dtype=torch.float64)*torch.tensor(NEAR[m])); return M*a[None]
def grow(C,L,B0=None,n=40):
    """L = innovations per language since the start -> A1 (shared word, one start) and, for each region pattern in B0 (R x V x V), the part lost when the two sides start apart"""
    r=C.sum(1); s=r[:,None]+r[None]+2; h=L/n; E=torch.exp(-s*h); G=(1-E)/s; eye=torch.eye(V,dtype=torch.float64); off=1-eye; A=torch.ones(V,V,dtype=torch.float64); B=None if B0 is None else torch.as_tensor(B0,dtype=torch.float64)
    f=lambda X:C@X+X@C.T
    for _ in range(n):
        K=f(A); P=(A*E+G*K)*off+eye; A=(A*E+G*.5*(K+f(P)))*off+eye
        if B is not None: K=f(B); P=(B*E+G*K)*off; B=(B*E+G*.5*(K+f(P)))*off
    return A,B
def world(R,C,L,W,z=None,th=0.,late=0.,m=0,n=None):
    """W invented meanings: X[W,V] = word number. z = region of the second arrival, th = share of meanings in which it brought another word; late = share of meanings hit by a late word spreading from centre m"""
    C=np.asarray(C); r=C.sum(1); tot=1+r; n=n or int(np.ceil(L*tot.max()/.12)); h=L/n; X=np.zeros((W,V),int); new=2
    if z is not None: X[np.ix_(R.random(W)<th,z)]=1
    cum=np.cumsum(C/np.maximum(r,1e-12)[:,None],1); pe=1-np.exp(-tot*h); t0=int(n*.77); hit=R.random(W)<late   # .77 of the time = about 1100 CE if the start is 1500 BCE
    for t in range(n):
        ev=R.random((W,V))<pe; inn=ev&(R.random((W,V))<1/tot); cp=ev&~inn; w,i=np.nonzero(cp); j=(R.random(len(i))[:,None]>cum[i]).sum(1).clip(0,V-1); Y=X.copy(); Y[w,i]=X[w,j]; c=inn.sum(); Y[inn]=np.arange(new,new+c); new+=c; X=Y
        if late and t==t0: s=np.zeros((W,V),bool); d=D2[m][None]<R.uniform(250,1300,W)[:,None]; X=np.where(hit[:,None]&d,(new+np.arange(W))[:,None],X); new+=W
    return X
def pairs(X,K):
    """K = known (W x V). -> meanings both known, meanings shared"""
    k=K.astype(float); n=k.T@k; s=np.zeros((V,V))
    for x,q in zip(X,K): s+=(x[:,None]==x[None])&q[:,None]&q[None]
    return n,s
def regions(lo=5,hi=20,most=160,seed=0):
    """candidate regions of a second arrival: every split by an ellipse with 5 to 20 languages inside, thinned evenly"""
    Z=np.unique(~F.ZM.astype(bool),axis=0); c=Z.sum(1); Z=Z[(c>=lo)&(c<=hi)]; g=np.random.default_rng(seed); return Z[np.sort(g.choice(len(Z),min(most,len(Z)),False))]
if __name__=='__main__':
    g=np.random.default_rng(1); lj=np.log(1.5)+.8*g.standard_normal(len(EA)); Z=regions(); z=Z[len(Z)//2]; B0=(z[:,None]!=z[None])[None].astype(float); print('regions',len(Z),'sizes',np.bincount(Z.sum(1)))
    for d,k in ((0,0),(1,3)):
        C=rates(lj,d,k,NM.index('Braj')); A,B=grow(C,.7,B0); Th=(A-.6*B[0]).numpy(); X=world(g,C,.7,20000,z,.6); S=np.mean([(X[a:a+2000,:,None]==X[a:a+2000,None,:]).mean(0) for a in range(0,20000,2000)],0); u=np.triu_indices(V,1); print(f'density {d} centre {k}: equation against simulation, largest gap {np.abs(S-Th)[u].max():.3f}, average {np.abs(S-Th)[u].mean():.4f}; neighbours share {Th[EA[:,0],EA[:,1]].mean():.2f}, all pairs {Th[u].mean():.2f}, across the line lost {(.6*B[0].numpy())[u][B0[0][u]>0].mean():.3f}')
