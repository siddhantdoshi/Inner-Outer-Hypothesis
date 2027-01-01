"""Step 4 (note 26): what would grammar items, and a line fixed beforehand, add? Histories without later bursts, matched to the real border and slow words as in slow_words.py.
rehearse_more.py make FIRST N STRICT(0/1) -> data/v5_FIRST.npz   |   judge -> results/rehearse_more.csv
Kinds of grammar item, 32 of each, known in every language (the best case):  measured: 2 to 4 times the speed of slow words, marked by a split 0.8 to 1.4 times as often (step 1A);
  kind: as slow as slow words, marked 1.5 times as often;   hoped: three times slower than slow words, marked as often (the assumption behind the earlier promise)"""
import sys,os,glob,time; sys.path.insert(0,'code'); MODE=sys.argv[1]; ARG=sys.argv[2:]; sys.argv=['x','none']; import numpy as np,pandas as pd,slow_words as SW,history_v2 as N,history_gains as G,history_real as Q; from history_real import V,iu; NG=32; KINDS=('measured','kind','hoped')
def world(a):
    seed,strict=a; R=np.random.default_rng([seed,2026]); M=G.masks(); two=seed%2; m=1. if strict else 1.6
    for _ in range(60):
        r=N.find(R,two,N.TOL*m,p_king=.75,p_wave=0.)
        if r is None: return None
        c,x,E,t,_=r; q=SW.slow(R,c,t,SW.TOLS*m)
        if q is not None: break
    else: return None
    if c['late']>.3: return None
    y,Et,d=q; rate=lambda E,K:((E&Q.known(K)).sum(0)/np.maximum(Q.known(K).sum(0),1)).astype(np.float32); o=[rate(E,M['b']),rate(Et,M['t'])]; f,k=np.exp(R.uniform(np.log(2),np.log(4))),R.uniform(.8,1.4)
    for sp,mk in((f,k),(1.,1.5),(1/3,1.)): o.append(N.same(N.run(R,c,NG,d['s']*sp,min(t*mk,.97),(),d['a'],d['tidy'])[0]).mean(0).astype(np.float32))
    return np.concatenate(o),[seed,two,t,c['late'],d['s'],f,k],c['z']
def make(a,n,strict):
    import multiprocessing as mp; t0=time.time()
    with mp.Pool(int(os.environ.get('CORES','6'))) as p: F=[r for r in p.imap_unordered(world,[(s,strict) for s in range(a,a+n)],chunksize=4) if r is not None]
    np.savez_compressed(f'data/v5_{a}.npz',X=np.stack([f[0] for f in F]),y=np.array([f[1] for f in F]),Z=np.stack([f[2] for f in F])); print(n,'asked,',len(F),'made,',int(sum(f[1][1] for f in F)),'with a split',round(time.time()-t0),'s')
if __name__=='__main__' and MODE=='make': make(int(ARG[0]),int(ARG[1]),int(ARG[2]))
def lines(y,Z,seed,sets):
    """a proposed line for every history: the true one, or for a history without a split some other history's true line from the same set of histories, chosen so that line shapes are equally common in both (else the shape itself gives the answer away)"""
    r=np.random.default_rng(seed); L=Z.copy()
    for g in sets: src=g[y[g,1]==1]; to=g[y[g,1]==0]; L[to]=Z[r.permutation(np.resize(src,len(to)))]
    return L
def smudge(L,k,seed):
    """k languages put on the wrong side"""
    r=np.random.default_rng(seed); L=L.copy()
    for i in range(len(L)): j=r.permutation(V)[:k]; L[i,j]=~L[i,j]
    return L
def judge():
    import history_worlds as H,history_frozen as F,torch; from torch import nn; from sklearn.linear_model import LogisticRegression as LR; t0=time.time(); D=[np.load(f) for f in sorted(glob.glob('data/v5_*.npz'))]; X,y,Z=(np.concatenate([d[k] for d in D]) for k in 'XyZ'); Z=Z.astype(bool); strict=y[:,0]>=7_500_000; tr,te=np.flatnonzero(~strict),np.flatnonzero(strict); two=y[:,1]==1; I,J=iu; d=Q.D2[iu]/1000; print(len(tr),'to learn from,',len(te),'to judge, of them with a split',two[te].sum(),flush=True)
    B=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-B@np.linalg.pinv(B); S=(H.Z[:,I]==H.Z[:,J]).astype(float); k=(S.sum(1)>2)&((1-S).sum(1)>2); S=S[k]; w=S/S.sum(1,keepdims=True)-(1-S)/(1-S).sum(1,keepdims=True); part={n:X[:,465*i:465*i+465] for i,n in enumerate(('borders','slow',*KINDS))}; con=lambda A:((A@P)@w.T).astype(np.float32); f={n:np.c_[a,con(a)*3] for n,a in part.items()}
    frozen=F.score(torch.load('data/a2_main.pt',weights_only=False)['frozen'],X[:,:930])[:,None].astype(np.float32); base=[frozen,f['borders'],f['slow']] # the published method's own answer is given to every version, so that all start from what 40,000 histories taught it
    def given(L,hide=0):
        kn=np.ones(L.shape,bool); r=np.random.default_rng(8)
        if hide:
            for i in range(len(L)): kn[i,r.permutation(V)[:hide]]=False # places whose side nobody knows
        s=(L[:,I]==L[:,J]).astype(float); u=(kn[:,I]&kn[:,J]).astype(float); a,b=s*u/np.maximum((s*u).sum(1,keepdims=True),1),(1-s)*u/np.maximum(((1-s)*u).sum(1,keepdims=True),1); return lambda ks:np.concatenate([(((part[n]@P)*(a-b)).sum(1))[:,None]*10 for n in ks]+[(L&kn).sum(1)[:,None]/31.],1).astype(np.float32)
    def fit(Xs,n=5,ep=12):
        A=np.concatenate(Xs,1); mu,sd=A[tr].mean(0),A[tr].std(0)+1e-6; T=torch.tensor(((A-mu)/sd).astype(np.float32)).to('mps'); Y=torch.tensor(two.astype(np.float32)).to('mps'); o=[]
        for s in range(n):
            torch.manual_seed(s); m=nn.Sequential(nn.Linear(A.shape[1],256),nn.GELU(),nn.Dropout(.4),nn.Linear(256,128),nn.GELU(),nn.Dropout(.4),nn.Linear(128,1)).to('mps'); g=np.random.default_rng(s).permutation(tr); v,u=torch.tensor(g[:len(g)//12]).to('mps'),torch.tensor(g[len(g)//12:]).to('mps'); op=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=3e-2); sch=torch.optim.lr_scheduler.OneCycleLR(op,2e-3,total_steps=ep*(len(u)//256+1),pct_start=.15); loss=nn.functional.binary_cross_entropy_with_logits; best=(9,)
            for e in range(ep):
                m.train()
                for i in u[torch.randperm(len(u)).to('mps')].split(256): op.zero_grad(); loss(m(T[i])[:,0],Y[i]).backward(); op.step(); sch.step()
                m.eval()
                with torch.no_grad():
                    l=float(loss(m(T[v])[:,0],Y[v]))
                    if l<best[0]: best=(l,m(T[torch.tensor(te).to('mps')])[:,0].cpu().numpy())
            o.append(best[1])
        return np.mean(o,0)
    rows=[]; t=two[te]; fold=np.arange(len(te))%5
    def tell(nm,line,s):
        c=np.zeros(len(t))
        for q in range(5): h=fold!=q; c[fold==q]=LR(C=10).fit(s[h,None],t[h]).decision_function(s[~h,None])-np.log(t[h].mean()/(1-t[h].mean()))
        r=pd.Series(s).rank().values; n=t.sum(); L=np.log(20); rows.append(dict(words=nm,line=line,tells_apart=(r[t].sum()-n*(n+1)/2)/n/(~t).sum(),clear_yes_when_true=(c[t]>L).mean(),clear_no_when_true=(c[~t]<-L).mean(),false_yes=(c[~t]>L).mean(),false_no=(c[t]<-L).mean(),found_if_1_percent_false=(s[t]>np.quantile(s[~t],.99)).mean())); print({k:v if isinstance(v,str) else round(float(v),3) for k,v in rows[-1].items()},round(time.time()-t0),'s',flush=True)
    tell('the published method as it is','none',frozen[te,0]); L=lines(y,Z,5,[tr,te]); W={'today':[],**{f'today + 32 grammar, {k}':[f[k]] for k in KINDS}}
    tell('only the shape of the proposed line (must be near 0.5)','true',fit([L.astype(np.float32)],2))
    for ln,kk in(('none',None),('0 of 31 wrong',0),('4 of 31 wrong',4),('11 of 31 unknown, 2 wrong',2)):
        g=given(smudge(L,kk,6),11 if 'unknown' in ln else 0) if kk is not None else None
        for nm,e in W.items(): ks=('borders','slow',*([nm.split(', ')[1]] if e else [])); tell(nm,ln,fit([*base,*e,*([g(ks)] if g else [])]))
    pd.DataFrame(rows).round(4).to_csv('results/rehearse_more.csv',index=False)
if __name__=='__main__' and MODE=='judge': judge()
