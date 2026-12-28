"""Four invented histories for the word-tracing model. Usage: trace_test.py WORLD FIRST LAST
WORLD: ordinary | dense (one migration, dense and powerful middle) | two (second arrival, th=.6) | loans (one migration, 25% of test words hit by a late word from the centre)
Border words and test words are separate. Borders, density and centre are learnt from the border words only, in the same way for both stories; the test words then compare them.
Histories of 'mixed' draw everything from the starting beliefs, th from Beta(1,4)-like shares; used to turn the score into odds.
Prints: world, seed, score = log10 of the average over regions and shares of (pair likelihood two / one), tempered; best share; true/learnt border correlation."""
import sys; sys.path.insert(0,'code'); import trace_model as T,numpy as np,torch; from trace_model import V,EA,NM
U=np.triu_indices(V,1); Z=T.regions(most=120); B0=(Z[:,:,None]!=Z[:,None,:]).astype(float); TH=np.array([.15,.3,.45,.6,.8,1.]); CM=[NM.index(x) for x in ('Braj','Hindi-Urdu','Kannauji','Awadhi','Magahi','Bundeli')]
FAST,SLOW=.9,.45   # new words per language since the start: border words (faster) and test words (slower)
def ll(P,n,s): P=P[...,U[0],U[1]].clip(1e-4,1-1e-4); return (s[U]*torch.log(P)+(n-s)[U]*torch.log(1-P)).sum(-1)
def learn(n,s,L,it=70):
    """border strengths, density and centre from the border words: pair likelihood with starting beliefs, best point, one start per centre place is replaced by the average nearness"""
    n,s=torch.tensor(n),torch.tensor(s); q=torch.zeros(len(EA),dtype=torch.float64,requires_grad=True); b=torch.tensor([np.log(1.5),0.,0.],dtype=torch.float64,requires_grad=True); o=torch.optim.Adam([q,b],.12)
    for _ in range(it):
        o.zero_grad(); C=T.rates(b[0]+.8*q,torch.nn.functional.softplus(b[1])*.7,torch.nn.functional.softplus(b[2])*2,CM[0]); A,_=T.grow(C,L,n=22); f=-ll(A,n,s)/8+.5*(q**2).sum()+.5*((b-torch.tensor([.4,0.,0.]))**2).sum(); f.backward(); o.step()
    return (b[0]+.8*q).detach(),float(torch.nn.functional.softplus(b[1])*.7),float(torch.nn.functional.softplus(b[2])*2)
def compare(lj,d,k,n,s,L,c=30.):
    C=T.rates(lj,d,k,CM[0]); A,B=T.grow(C,L,B0,n=30); n,s=torch.tensor(n),torch.tensor(s); one=ll(A,n,s); t=torch.tensor(TH)[:,None,None,None]; two=ll(A[None,None]-t*B[None],n,s); x=(two-one)/c; g=torch.logsumexp(x.flatten(),0)-np.log(x.numel()); i=int(x.argmax()); return float(g/np.log(10)),TH[i//len(Z)],Z[i%len(Z)]
def one(a):
    w,seed=a; R=np.random.default_rng(seed+{'ordinary':0,'dense':10**5,'two':2*10**5,'loans':3*10**5}[w]); lj=np.log(R.choice([1.,1.5,2.5]))+.8*R.standard_normal(len(EA)); m=int(R.choice(CM)); d,k=(R.uniform(.8,1.5),R.uniform(2,6)) if w=='dense' else (0.,0.) if w=='ordinary' else (R.uniform(0,.8),R.uniform(0,2)); C=T.rates(lj,d,k,m).numpy(); z=th=None
    kw=dict(z=Z[R.integers(len(Z))],th=.6) if w=='two' else {}; K1=R.random((150,V))<.85; K2=R.random((100,V))<.9
    Xb=T.world(R,C,FAST,150,**kw); Xt=T.world(R,C,SLOW,100,m=m,late=.25 if w=='loans' else 0,**kw); nb,sb=T.pairs(Xb,K1); nt,st=T.pairs(Xt,K2); l2,d2,k2=learn(nb,sb,FAST); g,b,r=compare(l2,d2,k2,nt,st,SLOW)
    return w,seed,g,b,np.corrcoef(l2.numpy(),lj)[0,1],(max((r==kw['z']).mean(),0) if kw else np.nan),st[U].sum()/nt[U].sum()
if __name__=='__main__':
    import multiprocessing as mp,time; t0=time.time(); w=sys.argv[1].split(','); a,b=int(sys.argv[2]),int(sys.argv[3])
    with mp.Pool(6) as p:
        R=[]; 
        for r in p.imap_unordered(one,[(x,s) for s in range(a,b) for x in w]): R.append(r)
    for x in w:
        q=np.array([r[2:] for r in R if r[0]==x],float); print(f'{x}: {len(q)} histories, score median {np.median(q[:,0]):+.2f} (5-95%: {np.quantile(q[:,0],.05):+.2f} to {np.quantile(q[:,0],.95):+.2f}); above +1.3: {(q[:,0]>1.3).mean():.0%}, below -1.3: {(q[:,0]<-1.3).mean():.0%}; borders recovered r = {q[:,2].mean():.2f}; region overlap {np.nanmean(q[:,3]) if x=="two" else np.nan:.2f}; average agreement {q[:,4].mean():.2f}')
    print(f'{time.time()-t0:.0f} s')
