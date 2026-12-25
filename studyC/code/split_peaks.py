"""Search for narrow peaks the main sampler could miss: single splits of the map that many forms follow. For any split the score is exact, so the summed weight of all splits found is a firm lower limit on the odds for TWO.
odds = sum over splits z of prior(z) * [average over share t of product over forms of (1-t)+t*R_f(z)]
Usage: split_peaks.py RUN BORDERS(own|C|A|equal) SWEEPS"""
import sys; sys.path.insert(0,'code'); import numpy as np,real_test as T,bayes_model as B; from real_test import K,NM,EA,V; from scipy.special import logsumexp; from multiprocessing import Pool
TH=B.TH; _pr=4*(1-TH)**3*np.gradient(TH); LW=np.log(_pr/_pr.sum()); BZ=.3
def tables(X,M,O):
    X=X*M; F=len(X); S=X.sum(1); n=M.sum(1); G=np.zeros((F,V+1,V+1)); a,b=np.meshgrid(np.arange(V+1),np.arange(V+1),indexing='ij')
    for f in range(F): ok=(b<=a)&(a<=n[f])&(S[f]-b>=0)&(S[f]-b<=n[f]-a); p,k=a[ok],b[ok]; G[f,p,k]=np.logaddexp(B.T1[p,k]+B.T0[n[f]-p,S[f]-k],B.T1[p,p-k]+B.T0[n[f]-p,n[f]-p-S[f]+k])-np.log(2)-O[f]
    with np.errstate(divide='ignore'): return X,G,np.array([np.logaddexp(np.log1p(-t),np.log(t)+G) if t>0 else 0*G for t in TH]).reshape(len(TH),-1) # [share, form*size*count]
def scorer(X,M,FT):
    off=np.arange(len(X))*(V+1)**2; zz=B.logZ(BZ,0.); Z0=logsumexp([zz])
    def score(z): k=(z@X.T).astype(int); n=(z@M.T).astype(int); i=off+n*(V+1)+k; L=np.stack([f.take(i).sum(1) for f in FT],1)+LW; return logsumexp(L,1)-BZ*(z[:,EA[:,0]]!=z[:,EA[:,1]]).sum(1)-Z0, L
    return score
def search(a):
    X,M,O,seed,sweeps,N=a; R=np.random.default_rng(seed); X,G,FT=tables(X,M,O); sc=scorer(X,M,FT); z=(R.random((N,V))<R.uniform(.15,.85,(N,1))).astype(int); cur=sc(z)[0]; seen={}
    for t in range(sweeps):
        b=min(1,.15+1.2*t/sweeps) # warm start, then the true target
        for i in R.permutation(V):
            w=z.copy(); w[:,i]^=1; new=sc(w)[0]; a=np.log(R.random(N))<b*(new-cur); z[a]=w[a]; cur[a]=new[a]
            for q in np.flatnonzero(new>np.log(1e-7)): seen[(w[q] if w[q,0] else 1-w[q]).tobytes()]=new[q]
    return seen
if __name__=='__main__':
    run,bo=sys.argv[1:3]; sw=int(sys.argv[3]); X,M,names=T.data(run); OJ=K.ordinary(X,M)
    if bo!='own': from split_total import given; OJ=given(X,M,np.ones(len(EA)) if bo=='equal' else K.ordinary(*T.data(bo)[:2])[1])
    P=Pool(int(__import__('os').environ.get('PROCS',6))); r=P.map(search,[(X,M,OJ[0],s,sw,150) for s in range(6)],chunksize=1); print(run,bo,'weight found per search:',' '.join(f'x{2*np.exp(logsumexp(list(s.values()))) if s else 0:.3g}' for s in r)); al={}
    for s in r: al.update(s)
    ks=list(al); v=np.array([al[k] for k in ks]); o=np.argsort(-v); print(f'   all searches together: {len(v)} splits, x{2*np.exp(logsumexp(v)):.3g} (each split counts twice: either side may be called outer)')
    X_,G,FT=tables(X,M,OJ[0]); sc=scorer(X_,M,FT); w=np.exp(v-logsumexp(v)); Zs=np.array([np.frombuffer(k,int) for k in ks]); h=NM.index('Hindi-Urdu'); Zs=np.where(Zs[:,[h]]==1,1-Zs,Zs); p=w@Zs; print('   other side from Hindi:',', '.join(f'{NM[i]} {p[i]:.2f}' for i in np.argsort(-p) if p[i]>.2))
    z=Zs[o[:1]]; L=sc(z)[1][0]; k=(z@X_.T).astype(int)[0]; n=(z@M.T).astype(int)[0]; g=G[np.arange(len(X)),n,k]/np.log(10); q=np.argsort(-g); print(f'   best split alone x{2*np.exp(v[o[0]]):.3g}, best share {TH[L.argmax()]}; other side:',', '.join(NM[i] for i in np.flatnonzero(z[0])),'\n   forms that follow it (log10 R):',', '.join(f'{names[i]} {g[i]:.1f}' for i in q[:9]),flush=True)
