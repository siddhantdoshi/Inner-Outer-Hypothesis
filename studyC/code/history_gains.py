"""What would make the answer on question 3 more conclusive? Invented histories only; no real word is read, and the frozen method is not touched.
The generator is the one in history_real.py, with four things kept that it throws away: more test meanings, how fast each meaning changes, and what the languages said in two older periods.
history_gains.py bank FIRST LAST  -> data/g_FIRST.npz (data/gv_FIRST.npz with WAVES=1: later bursts of new words, equally often in both stories; data/ge_FIRST.npz with WAVES=1 EARLY=1: a quarter of the bursts come before the ancient texts)
history_gains.py check            the old texts must show the old line better than today's words do
history_gains.py judge g|gv|ge       -> results/gains_g.csv, results/gains_gv.csv, results/gains_ge.csv
history_gains.py age              -> results/gains_age.csv   was the line there by about 330 BCE?
Time runs from 0 to 1 = about 1500 BCE to today. ANCIENT texts are read at 1/3 (about 330 BCE: Ashoka, Pali, Prakrits), MEDIEVAL ones at 5/6 (about 1400 CE)."""
import sys,os,time,glob; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
import history_worlds as H; import history_real as Q; from history_real import V,EA,NM,D2,NEAR,LP,XY,G,iu,W0,COAST,go,draw,copies,same,known,figures,rates,HALF,TOL,LOOSE,WAVES
MED=[NM.index(x) for x in 'Awadhi Braj Maithili Marwari Gujarati Punjabi Bengali Marathi Assamese Odia Kashmiri'.split()]; ANC=[NM.index(x) for x in 'Punjabi Gujarati Braj Magahi Odia Marathi'.split()]; COVER={'med':.6,'anc':.3}; _M={}; EARLY=bool(os.environ.get('EARLY')); THREE=[NM.index(x) for x in 'Punjabi Gujarati Magahi'.split()]; THIN=.1; CHANCERY=.4
def masks():
    if not _M: M=pd.read_pickle('data/word_masks.pkl'); g=np.random.default_rng(0); _M.update(b=M['borders'],t=M['test'],t4=np.concatenate([M['test'],M['test'][g.integers(0,len(M['test']),3*len(M['test']))]]))
    return _M
def config(R):
    c=draw(R); near=np.exp(-D2[c['centre']]**2/2/c['wide']**2); mid=np.sqrt(near[EA[:,0]]*near[EA[:,1]]); lj=c['base']+c['bsd']*R.standard_normal(len(EA))+c['ease']*(mid-mid.mean())
    if c['wall']>1: w=W0[R.integers(len(W0))]; lj=lj-np.log(c['wall'])*(w[EA[:,0]]!=w[EA[:,1]])
    off=np.where(R.random(V)<c['cut'],c['cutby'],1.); off[NM.index('Kashmiri')]*=c['far_kashmiri']; F=np.where(G|(D2>1000),0,np.exp(c['base'])*c['far']*np.exp(-D2/c['reach'])); np.fill_diagonal(F,0)
    ms=[int(R.choice(H.CM)) if c['moving'] else c['centre'] for _ in range(3)]; a=lambda m:(np.exp(c['d']*LP)*(1+c['k']*NEAR[m]))[None]; c['Cs']=[(H.rates(lj+c['shift']*.6*R.standard_normal(len(EA)),c['d'],c['k'],m)+F*a(m))*off[:,None]*off[None] for m in ms]; c['ms']=ms
    v=np.exp(c['vsd']*R.standard_normal(V)-c['vsd']**2/2); n0=NEAR[c['centre']]/NEAR[c['centre']].max(); c['v']=v*(c['slowedge']+(1-c['slowedge'])*n0); z=H.Z[R.integers(len(H.Z))]
    if c['middle']: z=np.isin(np.arange(V),np.argsort(D2[R.choice(H.CM)])[:R.integers(8,19)])
    elif c['odd']:
        while True:
            q,b=R.choice(V,2,False); z=np.isin(np.arange(V),np.r_[np.argsort(D2[q])[:R.integers(3,8)],np.argsort(D2[b])[:R.integers(3,8)]])
            if D2[q,b]>900: break
    c['z']=z; c['mv']=[(int(q),int(R.choice(np.flatnonzero(D2[q]>700)))) for q in R.choice(V,c['moved'],False)]; c['gr']=np.argmin(D2[R.choice(V,c['groups'],False)],0)
    if EARLY and R.random()<.25: c['when']=-1 # a burst about 900 BCE, before the ancient texts
    if WAVES: c['m0']=int(R.choice(H.CM)); c['r0']=float(np.sort(D2[c['m0']])[R.integers(8,19)]); c['z1']=H.Z[R.integers(len(H.Z))]; ci=XY[c['z1']].mean(0); c['dz']=np.sqrt(((XY-ci)**2).sum(1)); c['rz']=float(c['dz'][c['z1']].max())
    return c
def run(R,c,n,s,t):
    """-> words today (two per language), speed of each meaning, words at 1/3 and at 5/6 of the time, which meanings carry the old line"""
    X=np.zeros((n,V),np.int64); new=10; carry=R.random(n)<t; X[np.ix_(carry,c['z'])]=1; ms=c['ms'] # the only difference between the stories: t is 0 for one migration
    if c['dial']: q=R.random((n,c['groups']))<c['dial']; b=np.arange(new,new+n*c['groups']).reshape(n,-1); X=np.where(q[:,c['gr']],b[:,c['gr']],X); new+=n*c['groups']
    if c['patchy']: q=(R.random(n)<c['patchy'])[:,None]&(D2[R.integers(0,V,n)]<R.uniform(200,900,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n
    sp=np.exp(R.normal(-c['spread']**2/2,c['spread'],n)); old=X
    def era(X,C,part,new): r=C.sum(1); tot=(1+r)*c['v']; X=X.copy(); return X,go(int(R.integers(2**31-1)),np.cumsum(tot)/tot.sum(),np.cumsum(C/np.maximum(r,1e-12)[:,None],1),1/(1+r),np.minimum(c['L']*s*part*sp*tot.sum(),2e4),X,new)
    def burst(X,new): w=np.exp(c['wsd']*R.standard_normal(n))[:,None]; w=D2[c['m0']][None]<c['r0']*w if c['wround'] else c['z1'][None]&(c['dz'][None]<=1.01*c['rz']*w); return np.where((R.random(n)<c['wave'])[:,None]&w,(new+np.arange(n))[:,None],X),new+n
    for e,C in enumerate(c['Cs']):
        if e==0 and c['wave'] and c['when']==-1: X,new=era(X,C,1/6,new); X,new=burst(X,new); X,new=era(X,C,1/6,new)
        elif e<2: X,new=era(X,C,1/3,new)
        else: X,new=era(X,C,1/6,new); med=X; X,new=era(X,C,1/6,new)
        if e==0: anc=X
        if e==1:
            for q,b in c['mv']: X[:,q]=X[:,b]
            old=X
        if c['wave'] and e==c['when']: X,new=burst(X,new)
    q=(R.random(n)<c['late'])[:,None]&(D2[ms[2]][None]<R.uniform(250,1300,n)[:,None]); X=np.where(q,(new+np.arange(n))[:,None],X); new+=n; own=lambda m:new+m*n*V+np.arange(n*V).reshape(n,V); fz=np.minimum(R.gamma(c['fuzzy'],1/c['fuzzy'],n),6)[:,None]; X=np.where(R.random((n,V))<c['slip']*fz,own(0),X); Y=np.where(R.random((n,V))<.67,copies(R,c['Cs'][2],X,n),old); Y=np.where(R.random((n,V))<c['own'],own(1),Y); Y=np.where(R.random((n,V))<c['syn']*fz,Y,X)
    seen=lambda A,C,m:np.where(R.random((n,V))<.05,own(m),np.where(R.random((n,V))<.15,copies(R,C,A,n),A)) # a text may use a neighbour's word (15%) or a one-off (5%)
    return np.stack([X,Y],2),sp,seen(anc,c['Cs'][0],2),seen(med,c['Cs'][2],3),carry
def pair(A,KA,B,KB):
    k=KA[:,:,None]&KB[:,None,:]; e=(A[:,:,None]==B[:,None,:])&k; n=k.sum(0); return np.where(n>0,e.sum(0)/np.maximum(n,1),np.nan).astype(np.float32)
def world(seed):
    """one set of conditions that fits the real border words -> up to four histories, two of each story"""
    M=masks(); R=np.random.default_rng([seed,77,int(WAVES)]); T=Q.real(); Kb,Kt,K4=M['b'],M['t'],M['t4']; lim=TOL*(2.2 if seed<2_000_000 else LOOSE); o=[] # learning histories are matched more loosely, to make more of them
    def border(c,t):
        x=run(R,c,len(Kb),1.,t); E=same(x[0]); return x,E,(np.abs(figures(E,known(Kb),Q._count(x[0],Kb))-T)<=lim).all()
    for _ in range(20000):
        c=config(R); two=R.random()<.5; t=R.uniform(.1,.9)*two; f=figures(same(run(R,c,40,1.,t)[0]),known(Kb)[HALF],(0,0))
        if (np.abs(f-T)[:5]>3*TOL[:5]).any() or not border(c,t)[2]: continue
        break
    else: return []
    for two in (0,1,0,1):
        for _ in range(8):
            t=R.uniform(.1,.9)*two; x,E,ok=border(c,t)
            if ok: break
        else: continue
        y=run(R,c,len(K4),c['slow'],t); E4=same(y[0]); k4=known(K4); n=len(Kt); rt=lambda i:((E4[i]&k4[i]).sum(0)/np.maximum(k4[i].sum(0),1)); ls=np.log(y[1][:n]); f=[rates(E,Kb),rt(slice(n)),rt(slice(2*n)),rt(slice(4*n))]
        for r in (1.,.5): lab=r*(ls-ls.mean())/ls.std()+np.sqrt(1-r*r)*R.standard_normal(n); q=np.argsort(lab); f+=[rt(q[:n//2]),rt(q[n//2:])] # slow half, fast half; by the true speeds, then by labels that match them only roughly (correlation .5)
        old=[]
        for w,L,j in (('med',MED,3),('anc',ANC,2)):
            for i in ((slice(None),) if w=='med' else (slice(None),)):
                A=np.concatenate([x[j],y[j][:n]])[:,L]; KA=R.random(A.shape)<COVER[w]; N=np.concatenate([x[0][:,:,0],y[0][:n,:,0]]); KN=np.concatenate([Kb,Kt]); a=np.triu_indices(len(L),1)
                A=A*2; N=N*2 # border and test meanings are never compared with each other: pair() works meaning by meaning
                old+=[pair(A,KA,A,KA)[a],pair(A,KA,N,KN).ravel()]
        A=np.concatenate([x[2],y[2][:n]])[:,THREE]*2; A=np.where(R.random(A.shape)<CHANCERY,A[:,2:],A); KA=R.random(A.shape)<THIN; a=np.triu_indices(3,1); old+=[pair(A,KA,A,KA)[a],pair(A,KA,N,KN).ravel()] # thin inscriptions: three places, 10% of the meanings as counted for Girnar, Kalsi and Mansehra, 40% of the words taken over from the eastern original
        o.append((np.concatenate(f+old).astype(np.float32),(seed,two,t,c['late'],c['wave'],c.get('when',0),c['dial'],c['spread'],c['L']),c['z']))
    return o
nM,nA=len(MED),len(ANC); PARTS=[('b',465),('t',465),('t2',465),('t4',465),('slow',465),('fast',465),('slow~',465),('fast~',465),('mm',nM*(nM-1)//2),('mn',nM*V),('aa',nA*(nA-1)//2),('an',nA*V),('ta',3),('tn',3*V)]
def split(X): e=np.cumsum([0]+[n for _,n in PARTS]); return {k:X[:,a:b] for (k,_),a,b in zip(PARTS,e[:-1],e[1:])}
def lines(A,I,J):
    """old texts: how much more alike languages are within the sides of each of the 160 lines than across, beyond what distance explains"""
    A=np.where(np.isnan(A),np.nanmean(A,1,keepdims=True),A); d=D2[I,J]/1000; B=np.c_[np.ones(len(d)),d,d**2,np.exp(-d/.3)]; P=np.eye(len(d))-B@np.linalg.pinv(B); S=(H.Z[:,I]==H.Z[:,J]).astype(float); q=(S.sum(1)>2)&((1-S).sum(1)>2); S=S[q]; w=S/S.sum(1,keepdims=True)-(1-S)/(1-S).sum(1,keepdims=True); f=((A@P)@w.T).astype(np.float32); return np.c_[A,f*3,np.sort(f,1)[:,-5:]*3].astype(np.float32)
def sides(L): a=np.triu_indices(len(L),1); L=np.array(L); return (L[a[0]],L[a[1]]),(np.repeat(L,V),np.tile(np.arange(V),len(L)))
def inputs(P):
    import history_words as W; f=lambda t:W.feats(np.c_[P['b'],P[t]]); m,a=sides(MED),sides(ANC); med=lambda:np.c_[lines(P['mm'],*m[0]),lines(P['mn'],*m[1])]; anc=lambda:np.c_[lines(P['aa'],*a[0]),lines(P['an'],*a[1])]
    three=[ANC.index(NM.index(x)) for x in ('Punjabi','Gujarati','Magahi')]; ia=np.triu_indices(nA,1); k1=np.isin(ia[0],three)&np.isin(ia[1],three); k2=np.isin(np.repeat(np.arange(nA),V),three) # north-west, west and east, as in Ashoka's inscriptions
    few=lambda:np.c_[np.nan_to_num(P['aa'][:,k1],nan=.5),lines(P['an'][:,k2],a[1][0][k2],a[1][1][k2])]
    return {'as now: 59 test words, today':lambda:f('t'),'twice as many test words':lambda:f('t2'),'four times as many':lambda:f('t4'),'slow and fast words apart, rough labels':lambda:np.c_[f('t'),f('slow~'),f('fast~')],'slow and fast words apart, speeds known':lambda:np.c_[f('t'),f('slow'),f('fast')],'medieval texts, 11 languages':lambda:np.c_[f('t'),med()],'ancient texts, 6 places':lambda:np.c_[f('t'),anc()],'ancient texts, only 3 places':lambda:np.c_[f('t'),few()],'ancient texts, 3 places, thin and partly copied':lambda:np.c_[f('t'),np.nan_to_num(P['ta'],nan=.5),lines(P['tn'],*sides(THREE)[1])],'both kinds of text':lambda:np.c_[f('t'),med(),anc()],'texts, twice the words, rough speeds':lambda:np.c_[f('t2'),f('slow~'),f('fast~'),med(),anc()]}
def load(kind,lo,hi): F=[np.load(f) for f in sorted(glob.glob(f'data/{kind}_[0-9]*.npz')) if lo<=int(f.split('_')[-1][:-4])<hi]; return np.concatenate([f['X'] for f in F]),np.concatenate([f['y'] for f in F])
def teach(Qt,y,Qv,seed,ep=10,bs=256):
    import torch; from torch import nn; import history_words as W
    torch.manual_seed(seed); D=W.DEV; Qt=torch.tensor(Qt).to(D); Y=torch.tensor(y,dtype=torch.float32).to(D); n=len(Qt); v,t=torch.arange(n-n//20,n).to(D),torch.arange(n-n//20).to(D); m=W.Pairs(Qt.shape[1]).to(D); o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=3e-2); sch=torch.optim.lr_scheduler.OneCycleLR(o,2e-3,total_steps=ep*(len(t)//bs+1),pct_start=.15); L=nn.BCEWithLogitsLoss(); best=(9,)
    for e in range(ep):
        m.train()
        for i in t[torch.randperm(len(t)).to(D)].split(bs): o.zero_grad(); L(m(Qt[i]),Y[i]).backward(); o.step(); sch.step()
        m.eval()
        with torch.no_grad():
            a=float(L(m(Qt[v]),Y[v]))
            if a<best[0]: best=(a,m(torch.tensor(Qv).to(D)).cpu().numpy())
    return best[1]
if __name__=='__main__':
    mode=sys.argv[1]; t0=time.time()
    if mode=='age': # another question on the ge histories: was there a line by the time of the ancient texts (from a second migration, or from a burst before them), or not? Odds are corrected to an even starting belief
        X,y=load('ge',1_000_000,2_000_000); Xv,z=load('ge',2_000_000,3_000_000); q=y[:,3]<=.3; X,y=X[q],y[q]; q=z[:,3]<=.3; Xv,z=Xv[q],z[q]; f=lambda y:(y[:,1]==1)|((y[:,4]>0)&(y[:,5]==-1)); a0,o0=f(y),f(z); A,B=inputs(split(X)),inputs(split(Xv)); out=[]; later=~o0&(z[:,4]>0); strong=o0&(np.maximum(z[:,2],np.where(z[:,5]==-1,z[:,4],0))>.5)
        for k in A:
            if 'speeds known' in k or 'twice as many' in k: continue
            a,b=A[k](),B[k](); mu,sd=a.mean(0),a.std(0)+1e-6; s=np.mean([teach(((a-mu)/sd).astype(np.float32),a0,((b-mu)/sd).astype(np.float32),i) for i in range(3)],0)-np.log(a0.mean()/(1-a0.mean())); L=np.log(20); out.append(dict(what=k,old=o0.sum(),not_old=(~o0).sum(),finds_old=(s[o0]>np.quantile(s[~o0],.95)).mean(),old_over_20=(s[o0]>L).mean(),strong_old_over_20=(s[strong]>L).mean(),not_old_over_20=(s[~o0]>L).mean(),later_burst_over_20=(s[later]>L).mean(),not_old_under_20th=(s[~o0]<-L).mean(),old_under_20th=(s[o0]<-L).mean()))
        out=pd.DataFrame(out).round(3); out.to_csv('results/gains_age.csv',index=False); print(out.to_string(index=False)); print(round(time.time()-t0),'s')
    if mode=='bank':
        a,b=int(sys.argv[2]),int(sys.argv[3])
        with mp.Pool(int(os.environ.get('CORES','6'))) as p: r=[h for s in p.imap(world,range(a,b),chunksize=5) for h in s]
        np.savez(f'data/{"ge" if EARLY else "gv" if WAVES else "g"}_{a}.npz',X=np.array([h[0] for h in r]),y=np.array([h[1] for h in r]),Z=np.array([h[2] for h in r])); print(b-a,'sets of conditions,',len(r),'histories, in',round(time.time()-t0),'s; two',np.mean([h[1][1] for h in r]).round(3),flush=True)
    if mode=='check':
        R=np.random.default_rng(1); o=[]
        for _ in range(60):
            c=config(R); X,sp,A,Md,ca=run(R,c,400,1.,.5); z=c['z']
            if not 3<=z.sum()<=28: continue
            f=lambda B,q:np.mean([(B[q][:,i]==B[q][:,j]).mean() for i in np.flatnonzero(z)[:6] for j in np.flatnonzero(~z)[:6]]); o.append([f(B,~ca)-f(B,ca) for B in (A,Md,X[:,:,0])])
        print('extra disagreement across the line in words that carried it: ancient, medieval, today',np.mean(o,0).round(3))
    if mode=='judge':
        out=[]
        for kind,nm in [x for x in (('g','no later burst'),('gv','later bursts possible'),('ge','bursts possible, some before the ancient texts')) if x[0]==sys.argv[2]]:
            X,y=load(kind,1_000_000,2_000_000); Xv,z=load(kind,2_000_000,3_000_000); q=y[:,3]<=.3; X,y=X[q],y[q]; q=z[:,3]<=.3; Xv,z=Xv[q],z[q]; A,B=inputs(split(X)),inputs(split(Xv)); two=z[:,1]==1; print(nm,': learnt from',len(X),'judged on',len(z),flush=True)
            for k in A:
                a,b=A[k](),B[k](); mu,sd=a.mean(0),a.std(0)+1e-6; a,b=((a-mu)/sd).astype(np.float32),((b-mu)/sd).astype(np.float32); s=np.mean([teach(a,y[:,1],b,i) for i in range(3)],0); c=np.quantile(s[~two],.95); big=two&(z[:,2]>.5); burst=z[:,4]>0; ll=np.log1p(np.exp(np.where(two,-s,s)))
                r=dict(histories=nm,what=k,right=((s>0)==two).mean(),surprise=ll.mean(),finds_two=(s[two]>c).mean(),finds_strong_two=(s[big]>c).mean(),two_over_20=(s[two]>np.log(20)).mean(),strong_two_over_20=(s[big]>np.log(20)).mean(),one_over_20=(s[~two]>np.log(20)).mean(),one_under_20th=(s[~two]<-np.log(20)).mean(),two_under_20th=(s[two]<-np.log(20)).mean(),one_burst_over_20=(s[~two&burst]>np.log(20)).mean() if burst.any() else np.nan,settled=(np.abs(s)>np.log(20)).mean(),**{f'one, burst {w}: over 20':(s[~two&burst&(z[:,5]==i)]>np.log(20)).mean() for i,w in ((-1,'900 BCE'),(0,'330 BCE'),(1,'830 CE'),(2,'today')) if (~two&burst&(z[:,5]==i)).any()}); out.append(r); print({a:(round(float(b),3) if not isinstance(b,str) else b) for a,b in r.items() if a!='histories'},round(time.time()-t0),'s',flush=True)
        pd.DataFrame(out).round(4).to_csv(f'results/gains_{sys.argv[2]}.csv',index=False)
