"""Invented histories with far more variety, for training and testing the classifier (stage 4, second round). The first classifier (history_bank.py) was fooled when an assumption broke (history_stress.py).
history_wide.py bank FIRST LAST     -> data/wide_FIRST.npz : half one migration, half two (share drawn evenly from .1 to .9)
history_wide.py train               learns from the bank, leaving out every seed that ends in 0-4 of each 40 -> data/wide_net.pt, and tests on those left out
history_wide.py stress FIRST LAST   cases outside the training (see STRESS), judged by the classifier and by word tracing -> data/wstress_FIRST.csv
history_wide.py report
Both kinds of history get the same drawn conditions, so that none of them can give the answer away:
  speed of test words against border words .25 to 1.2; spread of word speeds .3 to .9; languages that change at different speeds; late loans mostly 0-10%, sometimes to 50%; borders that shift little or much; centres in the middle or at the edges, weak or strong;
  (round 3 adds: edges that change more slowly, patchy starting maps, more late loans, stronger centres)
  sometimes a hard wall round a region; sometimes one or two languages that take over a far-away language's words; in half of them 4 to 10 small groups that differed at the start in up to 45% of the words."""
import sys,os,glob,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
ROUND=int(os.environ.get('ROUND','4')); W3={2:'data/wide_'}.get(ROUND,f'data/w{ROUND}_'); TG=(.670,.411); CK='slow spread vsd late shift wall moved dial groups edgeC d k patchy slowedge'.split()
STRESS=('typical','plain','faster','slower','many loans','strong dialects','patchy start','slow edges','hard wall','very strong centre','many moved','very slow edges','fast edges','middle wave','sea trade','all at once','odd line','line round the middle','early loans')
def draw(R):
    u=R.uniform; c=dict(slow=float(np.exp(u(np.log(.25),np.log(1.2)))),spread=u(.3,.9),vsd=u(0,.4),late=u(0,.1) if R.random()<.75 else u(.1,.5),shift=u(.2,1.),wall=u(1.5,6) if R.random()<.2 else 1.,moved=int(R.integers(1,3)) if R.random()<.2 else 0,dial=u(.05,.45) if R.random()<.5 else 0.,groups=int(R.integers(4,11)),edgeC=R.random()<.3,d=u(0,1.2),k=u(0,6),patchy=0.,slowedge=1.,wave=0.,sea=0.,line='',early=False)
    if ROUND>=3:
        if R.random()<.35: c['slowedge']=u(.25,1.)
        if R.random()<.35: c['patchy']=u(.1,.6)
        if R.random()<.1: c['late']=u(.3,.7)
        if R.random()<.2: c['k'],c['d']=u(5,15),u(.5,1.6)
    if ROUND>=4 and R.random()<.15: c['line']='odd'
    return c
def change(c,ch):
    c=dict(c); pl=dict(slow=.55,spread=.5,vsd=0.,shift=.4,wall=1.,moved=0,dial=0.,edgeC=False,patchy=0.,slowedge=1.,wave=0.,sea=0.,line='',early=False); c['late']=min(c['late'],.08) if ch!='typical' else c['late']
    if ch!='typical': c.update(pl); c['d'],c['k']=c['d']*.7,c['k']*.5
    c.update({'faster':dict(slow=1.6),'slower':dict(slow=.15),'many loans':dict(late=.65),'strong dialects':dict(dial=.6,groups=6),'patchy start':dict(patchy=.5),'slow edges':dict(slowedge=.35),'hard wall':dict(wall=10.),'very strong centre':dict(k=14.,d=1.5),'many moved':dict(moved=4),'very slow edges':dict(slowedge=.15),'fast edges':dict(slowedge=2.5),'middle wave':dict(wave=.4),'sea trade':dict(sea=.8),'odd line':dict(line='odd'),'line round the middle':dict(line='middle'),'early loans':dict(late=.4,early=True),'all at once':dict(slowedge=.4,patchy=.3,dial=.3,late=.25,wall=3.)}.get(ch,{})); return c
def slow_step(R,C,v,L,sp,X,new):
    V=X.shape[1]; W=len(sp); r=C.sum(1); tot=(1+r)*v; n=int(np.ceil(L*tot.max()*np.quantile(sp,.95)/.15))+1; h=L/n; cum=np.cumsum(C/np.maximum(r,1e-12)[:,None],1); pe=1-np.exp(-np.outer(sp,tot)*h); q=1/(1+r)
    for _ in range(n):
        ev=R.random((W,V))<pe; inn=ev&(R.random((W,V))<q); w,i=np.nonzero(ev&~inn); j=(R.random(len(i))[:,None]>cum[i]).sum(1).clip(0,V-1); Y=X.copy(); Y[w,i]=X[w,j]; c=inn.sum(); Y[inn]=np.arange(new,new+c); new+=c; X=Y
    return X,new
def step(*a):
    from history_fast import step as f; return (f if ROUND>=4 else slow_step)(*a)
def world(seed,two,th=None,ch=None):
    import history_worlds as H; from trace_model import V,EA,NM,D2,NEAR; M=pd.read_pickle('data/word_masks.pkl'); Kb,Kt=M['borders'],M['test']; R=np.random.default_rng([seed,int(two),77,STRESS.index(ch) if ch else 99]); W0=H.Z[(H.Z.sum(1)>=5)&(H.Z.sum(1)<=16)]; EDGE=[NM.index(x) for x in ('Sindhi','Gujarati','Bengali','Kashmiri','Marathi','Punjabi')]
    for tries in range(400 if ch else 3000): # a case that needs more draws than this does not fit the real agreement; it is left out and counted
        c=draw(R); c=change(c,ch) if ch else c; L=np.exp(R.normal(np.log(.35),.45)); lj=R.normal(np.log(1.5),.6)+R.uniform(.4,1.1)*R.standard_normal(len(EA)); ms=[int(R.choice(EDGE if c['edgeC'] else H.CM)) for _ in range(3)]
        if c['wall']>1: w=W0[R.integers(len(W0))]; lj=lj-np.log(c['wall'])*(w[EA[:,0]]!=w[EA[:,1]])
        Cs=[H.rates(lj+c['shift']*R.standard_normal(len(EA)),c['d'],c['k'],m) for m in ms]; z=H.Z[R.integers(len(H.Z))]; t=(R.uniform(.1,.9) if th is None else R.uniform(*th)) if two else 0.; v=np.exp(c['vsd']*R.standard_normal(V)-c['vsd']**2/2)*(c['slowedge']+(1-c['slowedge'])*NEAR[ms[0]]/NEAR[ms[0]].max())
        mv=[(int(a),int(R.choice(np.flatnonzero(D2[a]>700)))) for a in R.choice(V,c['moved'],False)]; gr=np.argmin(D2[R.choice(V,c['groups'],False)],0)
        if c['sea']: # edge languages with a coast copy each other directly, far apart as they are
            co=[NM.index(x) for x in ('Sindhi','Kutchi','Gujarati','Marathi','Konkani','Odia','Bengali')]; Q=np.zeros((V,V)); Q[np.ix_(co,co)]=c['sea']; np.fill_diagonal(Q,0); Cs=[C+Q for C in Cs]
        if c['line']=='middle': z=np.isin(np.arange(V),np.argsort(D2[R.choice(H.CM)])[:R.integers(8,19)])
        if c['line']=='odd': # two separate patches: a shape that is not among the 160 lines the methods know
            while True:
                a,b=R.choice(V,2,False); z=np.isin(np.arange(V),np.r_[np.argsort(D2[a])[:R.integers(3,8)],np.argsort(D2[b])[:R.integers(3,8)]])
                if D2[a,b]>900: break
        def run(n,s):
            X=np.zeros((n,V),int); new=10
            if two: X[np.ix_(R.random(n)<t,z)]=1
            if c['dial']: a=R.random((n,c['groups']))<c['dial']; b=np.arange(new,new+n*c['groups']).reshape(n,-1); X=np.where(a[:,gr],b[:,gr],X); new+=n*c['groups']
            if c['patchy']: a=(R.random(n)<c['patchy'])[:,None]&(D2[R.integers(0,V,n)]<R.uniform(200,900,n)[:,None]); X=np.where(a,(new+np.arange(n))[:,None],X); new+=n
            sp=np.exp(R.normal(-c['spread']**2/2,c['spread'],n))
            for e in range(3):
                X,new=step(R,Cs[e],v,L*s/3,sp,X,new)
                if e==1:
                    for a,b in mv: X[:,a]=X[:,b]
                if e==0 and c['early']: a=(R.random(n)<c['late'])[:,None]&(D2[ms[0]][None]<R.uniform(250,1300,n)[:,None]); X=np.where(a,(new+np.arange(n))[:,None],X); new+=n
                if e==0 and c['wave']: a=(R.random(n)<c['wave'])[:,None]&(D2[ms[1]][None]<R.uniform(350,900,n)[:,None]); X=np.where(a,(new+np.arange(n))[:,None],X); new+=n # new words spread over the whole middle at once, a third of the way through
            hit=(R.random(n)<(0 if c['early'] else c['late']))[:,None]&(D2[ms[2]][None]<R.uniform(250,1300,n)[:,None]); return np.where(hit,(new+np.arange(n))[:,None],X)
        Xb=run(len(Kb),1.)
        if max(abs(H.agree(Xb,Kb,EA)-TG[0]),abs(H.agree(Xb,Kb,H.FAR)-TG[1]))<.06: return Xb,run(len(Kt),c['slow']),Kb,Kt,t,L,c,tries
def pairs(Xb,Xt,Kb,Kt):
    from history_bank import U; o=[]
    for X,K in ((Xb,Kb),(Xt,Kt)): E=(X[:,:,None]==X[:,None])&K[:,:,None]&K[:,None]; o.append((E.sum(0)/np.maximum(K.T.astype(int)@K,1))[U])
    return np.concatenate(o).astype(np.float32)
_S=None
def splits(X,K):
    """for each possible line: in how many words do both sides agree among themselves and differ from each other? (averages over words lose this)"""
    global _S
    if _S is None: import history_worlds as H; from history_bank import U; a,b=H.Z[:,U[0]],H.Z[:,U[1]]; _S=[x.astype(np.float32).T for x in (a&b,~a&~b,a!=b)]
    from history_bank import U; k=(K[:,U[0]]&K[:,U[1]]).astype(np.float32); e=k*(X[:,U[0]]==X[:,U[1]]); i,o,c=((e@m)/np.maximum(k@m,1) for m in _S); s=np.minimum(i,o)-c; t=np.sort(s,0); return np.concatenate([(s>.25).mean(0),(s>.5).mean(0),t[-max(1,len(t)//4):].mean(0),i.mean(0)-o.mean(0)]).astype(np.float32)
def full(q): return np.concatenate([pairs(*q[:4]),splits(q[0],q[2]),splits(q[1],q[3])])
def one(s):
    q=world(s,s%2); return None if q is None else ((full if ROUND<4 else lambda q:pairs(*q[:4]))(q),(s,s%2,q[4],q[5],q[7],*[float(q[6][k]) for k in CK]))
def sone(a):
    ch,two,s=a; q=world(s,two,(.3,.7),ch)
    if q is None: return None
    import two_models as M; return ch,two,s,q[4],q[7],M.trace(q[0],q[2],q[1],q[3])[0],full(q)
NP=930
def inputs(X,how='all'):
    from history_classifier import feats; f=feats(X[:,:NP]); return f if how=='pairs' or X.shape[1]==NP else np.c_[f,X[:,NP:]*3]
def net(f='data/w3_net.pt'):
    import torch; from history_classifier import net as N; s=torch.load(f,weights_only=False); ms=[]
    for w in s['w']: m=N(s['n']); m.load_state_dict(w); m.eval(); ms.append(m)
    def g(X):
        with torch.no_grad(): return torch.stack([m(torch.tensor((inputs(X,s.get('how','pairs'))-s['mu'])/s['sd'],dtype=torch.float32))[:,0] for m in ms]).mean(0).numpy()
    return g
def fit(a):
    seed,tmp=a
    import torch; torch.set_num_threads(1); from history_classifier import train; z=np.load(tmp); return {k:v.numpy() for k,v in train(z['Q'],z['y'],seed).state_dict().items()}
if __name__=='__main__':
    mode=sys.argv[1]; cores=int(os.environ.get('CORES','5'))
    if mode=='bank':
        a,b=int(sys.argv[2]),int(sys.argv[3]); t=time.time()
        with mp.Pool(cores) as p: r=[x for x in p.imap_unordered(one,range(a,b),chunksize=4) if x]
        np.savez(f'{W3}{a}.npz',X=np.array([x for x,_ in r]),y=np.array([y for _,y in r])); print(len(r),'of',b-a,'histories in',round(time.time()-t),'s',flush=True)
    if mode=='train': # train [pairs|all] [at most N histories]
        import torch; how=sys.argv[2] if len(sys.argv)>2 else 'all'; most=int(sys.argv[3]) if len(sys.argv)>3 else 10**9; F=[np.load(f) for f in sorted(glob.glob(W3+'[0-9]*.npz'),key=lambda f:int(f.split('_')[-1][:-4]))]; X,Y=(np.concatenate([f[k] for f in F]) for k in 'Xy'); h=(Y[:,0]//2%20<2); l=np.flatnonzero(~h)[:most]; Q=inputs(X[l],how); mu,sd=Q.mean(0),Q.std(0)+1e-6; tmp=f'data/tmp_{how}_{most}.npz'; np.savez(tmp,Q=((Q-mu)/sd).astype(np.float32),y=Y[l,1]); fn='data/w3_net.pt' if how=='all' and most==10**9 else f'data/w3_try_{how}_{most}.pt'
        with mp.Pool(min(cores,5)) as p: w=p.map(fit,[(s,tmp) for s in range(5)])
        torch.save(dict(w=[{k:torch.tensor(v) for k,v in s.items()} for s in w],mu=mu,sd=sd,n=Q.shape[1],how=how),fn); os.remove(tmp); d=pd.DataFrame(Y[h],columns=['seed','two','th','L','tries']+CK); d['new']=net(fn)(X[h]); d['round2']=net('data/wide_net_round2.pt')(X[h]); d.to_csv(fn.replace('.pt','_held.csv'),index=False); print(how,len(Q),'to learn from,',len(d),'held out')
        for m in ('new','round2'):
            one_,two_=d[d.two==0],d[d.two==1]; c=one_[m].quantile(.95); ll=np.mean(np.log1p(np.exp(np.where(d.two==1,-d[m],d[m])))); print(f'  {m}: right side of even {((d[m]>0)==(d.two==1)).mean():.1%}, average surprise {ll:.3f} (guessing: .693); at the 5% cut ({c:+.1f}) finds',', '.join(f'share {a}-{b} {(two_[two_.th.between(a,b)][m]>c).mean():.0%}' for a,b in ((.1,.3),(.3,.5),(.5,.7),(.7,.9))),f'| over 20 to 1 for two: one {(one_[m]>3).mean():.1%}, two {(two_[m]>3).mean():.0%} | under 1 to 20: one {(one_[m]<-3).mean():.0%}, two {(two_[m]<-3).mean():.1%}')
    if mode=='stress':
        a,b=int(sys.argv[2]),int(sys.argv[3]); J=[(c,k,s) for s in range(a,b) for c in (STRESS if len(sys.argv)<5 else sys.argv[4].split(',')) for k in (0,1)]
        with mp.Pool(cores) as p: r=[x for x in p.imap_unordered(sone,J,chunksize=2) if x]
        d=pd.DataFrame([x[:6] for x in r],columns='case two seed th tries trace'.split()); X=np.array([x[6] for x in r]); import pickle,history_final as HF; d['new']=HF.score(pickle.load(open('data/final_net.pkl','rb')),X[:,:NP]); d['old']=net('data/wide_net_round2.pt')(X); d.to_csv(f'data/wstress_{a}.csv',index=False); print(len(d),'of',len(J),'histories')
    if mode=='report':
        d=pd.concat([pd.read_csv(f) for f in glob.glob('data/wstress_*.csv')]); h=pd.read_csv('data/final_held.csv'); h2=pd.read_csv('data/wide_held_round2.csv'); cut=dict(new=h[h.two==0].score.quantile(.95),old=h2[h2.two==0].new.quantile(.95),trace=d[(d.case=='typical')&(d.two==0)].trace.quantile(.95)); print('cuts',{k:round(v,2) for k,v in cut.items()}); o=[]
        for c in STRESS:
            g=d[d.case==c]; f=lambda k,m:f'{(g[g.two==k][m]>cut[m]).mean():.0%}'; o.append((c,(g.two==0).sum(),(g.two==1).sum(),*[f(0,m) for m in cut],f'{(g[g.two==0].new>3).mean():.0%}',*[f(1,m) for m in cut],f'{(g[g.two==1].new>3).mean():.0%}'))
        print(pd.DataFrame(o,columns=['case','n one','n two','false: new','round 2','tracing','new >20:1','found: new','round 2','tracing','new >20:1']).to_string(index=False)); print('one false alarm in 20 is the aim; with 60 histories a 5% rate can read 0 to 11%')
    if mode=='table': # the stress table for the note, and how honest the odds are on histories left out of the training
        d=pd.concat([pd.read_csv(f) for f in glob.glob('data/wstress_*.csv')]); o=[]
        for c in STRESS:
            g=d[d.case==c]; a,b=g[g.two==0].new,g[g.two==1].new; o.append(dict(case=c,one=len(a),two=len(b),one_over_20=(a>np.log(20)).mean(),one_over_3=(a>np.log(3)).mean(),one_under_third=(a<-np.log(3)).mean(),two_over_20=(b>np.log(20)).mean(),two_over_3=(b>np.log(3)).mean(),two_under_third=(b<-np.log(3)).mean(),draws_one=g[g.two==0].tries.median()+1,draws_two=g[g.two==1].tries.median()+1))
        t=pd.DataFrame(o).round(3); t.to_csv('results/stress_table.csv',index=False); print(t.to_string(index=False)); h=pd.read_csv('data/final_held.csv'); b=pd.cut(h.score,[-20,-np.log(20),-np.log(3),0,np.log(3),np.log(20),40],labels=['under 1:20','1:20-1:3','1:3-even','even-3','3-20','over 20']); k=h.groupby(b,observed=True).agg(n=('two','size'),really_two=('two','mean'),said=('score',lambda s:(1/(1+np.exp(-s))).mean())).round(3); k.to_csv('results/final_calibration.csv'); print(k)
        for nm,q in (('one',h.two==0),('two .1-.3',(h.two==1)&(h.th<.3)),('two .3-.5',(h.two==1)&h.th.between(.3,.5)),('two .5-.7',(h.two==1)&h.th.between(.5,.7)),('two .7-.9',(h.two==1)&(h.th>.7))): s=h[q].score; print(nm,len(s),f'over 20 {(s>np.log(20)).mean():.1%}, 3-20 {s.between(np.log(3),np.log(20)).mean():.0%}, between {s.between(-np.log(3),np.log(3)).mean():.0%}, under a third {(s<-np.log(3)).mean():.0%}')
