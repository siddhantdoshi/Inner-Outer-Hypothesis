"""Does the classifier still work when histories break the assumptions it was trained on? (stage 4)
history_stress.py train        learns from the whole bank -> data/net.pt
history_stress.py FIRST LAST   for every kind of broken assumption, LAST-FIRST histories with one migration and as many with two (share .3 to .7) -> data/stress_FIRST.csv
history_stress.py report       false alarms and finds at the ordinary 5% cut
CHANGES (none of them is known to the classifier):
  none        the training assumptions again, as a yardstick
  uneven      words differ much more in speed (.9 instead of .5)
  slower      the test words are far slower than the border words (.25 instead of .55)
  faster      the test words are as fast as the border words
  late half   half of all words hit by late loans, instead of 0 to 8%
  edge powers the centres of power lie at the edges, not in the middle
  wall        the borders round a compact region are five times harder to cross, in every era
  shifting    borders change much more from era to era (1.0 instead of .4)
  moved       two languages take over all their words from a far-away language half way through
  dialects    at the start, small neighbouring groups already differ in 30% of the words, with no line between two halves"""
import sys,os,glob; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
CH=['none','uneven','slower','faster','late half','edge powers','wall','shifting','moved','dialects']; TG=(.670,.411)
def world(ch,kind,seed,Kb,Kt):
    import history_worlds as H; from trace_model import V,EA,NM,D2; R=np.random.default_rng([seed,CH.index(ch),kind=='two']); W0=H.Z[(H.Z.sum(1)>=5)&(H.Z.sum(1)<=16)]
    for tries in range(4000):
        L=np.exp(R.normal(np.log(.35),.45)); lj=R.normal(np.log(1.5),.6)+R.uniform(.4,1.1)*R.standard_normal(len(EA)); d,k=R.uniform(0,.8),R.uniform(0,3); cm=[NM.index(x) for x in ('Sindhi','Gujarati','Bengali','Kashmiri','Marathi','Punjabi')] if ch=='edge powers' else H.CM; ms=[int(R.choice(cm)) for _ in range(3)]
        if ch=='wall': w=W0[R.integers(len(W0))]; lj=lj-np.log(5)*(w[EA[:,0]]!=w[EA[:,1]])
        Cs=[H.rates(lj+(1. if ch=='shifting' else .4)*R.standard_normal(len(EA)),d,k,m) for m in ms]; late=.5 if ch=='late half' else R.uniform(0,.08); z=H.Z[R.integers(len(H.Z))] if kind=='two' else None; t=R.uniform(.3,.7) if kind=='two' else 0
        mv=[(int(a),int(R.choice(np.flatnonzero(D2[a]>700)))) for a in R.choice(V,2,False)] if ch=='moved' else []; gr=np.argmin(D2[R.choice(V,6,False)],0) if ch=='dialects' else None
        def run(n,s):
            sp=np.exp(R.normal(-.125 if ch!='uneven' else -.405,.9 if ch=='uneven' else .5,n))
            if not mv and gr is None: return H.run(R,Cs,L*s,sp,z,t,late,ms)
            X=np.zeros((n,V),int); new=100
            if z is not None: X[np.ix_(R.random(n)<t,z)]=1
            if gr is not None: a=R.random((n,6))<.3; b=np.arange(100,100+n*6).reshape(n,6); X=np.where(a[:,gr],b[:,gr],X); new=100+n*6
            for e in range(3): # as H.run, era by era, so that something can happen in between
                X=step(R,Cs[e],L*s/3,sp,X,new); new=X.max()+1
                if e==1:
                    for a,b in mv: X[:,a]=X[:,b]
            hit=(R.random(n)<late)[:,None]&(D2[ms[2]][None]<R.uniform(250,1300,n)[:,None]); return np.where(hit,(new+np.arange(n))[:,None],X)
        sb,st=1.,{'slower':.25,'faster':1.}.get(ch,.55); Xb=run(len(Kb),sb)
        if max(abs(H.agree(Xb,Kb,EA)-TG[0]),abs(H.agree(Xb,Kb,H.FAR)-TG[1]))<.06: return Xb,run(len(Kt),st),t,tries
    return None
def step(R,C,L,sp,X,new):
    V=X.shape[1]; W=len(sp); r=C.sum(1); tot=1+r; n=int(np.ceil(L*tot.max()*np.quantile(sp,.95)/.15))+1; h=L/n; cum=np.cumsum(C/np.maximum(r,1e-12)[:,None],1); pe=1-np.exp(-np.outer(sp,tot)*h)
    for _ in range(n):
        ev=R.random((W,V))<pe; inn=ev&(R.random((W,V))<1/tot); w,i=np.nonzero(ev&~inn); j=(R.random(len(i))[:,None]>cum[i]).sum(1).clip(0,V-1); Y=X.copy(); Y[w,i]=X[w,j]; c=inn.sum(); Y[inn]=np.arange(new,new+c); new+=c; X=Y
    return X
def one(a):
    from history_bank import U; ch,kind,seed=a; M=pd.read_pickle('data/word_masks.pkl'); q=world(ch,kind,seed,M['borders'],M['test'])
    if q is None: return None
    o=[]
    for X,K in ((q[0],M['borders']),(q[1],M['test'])): E=(X[:,:,None]==X[:,None])&K[:,:,None]&K[:,None]; o.append((E.sum(0)/np.maximum(K.T.astype(int)@K,1))[U])
    return ch,kind,seed,q[2],q[3],np.concatenate(o).astype(np.float32)
def net():
    import torch; from history_classifier import feats,net as N; s=torch.load('data/net.pt',weights_only=False); ms=[]
    for w in s['w']: m=N(s['n']); m.load_state_dict(w); m.eval(); ms.append(m)
    def f(X):
        with torch.no_grad(): return torch.stack([m(torch.tensor((feats(X)-s['mu'])/s['sd'],dtype=torch.float32))[:,0] for m in ms]).mean(0).numpy()
    return f
if __name__=='__main__':
    if sys.argv[1]=='train':
        import torch; from history_classifier import feats,train; F=[np.load(f) for f in sorted(glob.glob('data/bank_*.npz'))]; X,Y=(np.concatenate([f[k] for f in F]) for k in 'Xy'); Q=feats(X); mu,sd=Q.mean(0),Q.std(0)+1e-6; ms=[train((Q-mu)/sd,Y[:,0],s) for s in range(5)]; torch.save(dict(w=[m.state_dict() for m in ms],mu=mu,sd=sd,n=Q.shape[1]),'data/net.pt'); print('trained on',len(X))
    elif sys.argv[1]=='report':
        d=pd.concat([pd.read_csv(f) for f in glob.glob('data/stress_*.csv')]); c=d[(d.change=='none')&(d.kind=='one')].score.quantile(.95); print(f'cut {c:+.2f}, from {((d.change=="none")&(d.kind=="one")).sum()} ordinary histories')
        for ch in CH:
            a,b=(d[(d.change==ch)&(d.kind==k)] for k in ('one','two')); e=lambda p,n:1.6*np.sqrt(max(p*(1-p),.02)/max(n,1)); p,q=(a.score>c).mean(),(b.score>c).mean(); print(f'{ch:12s} n {len(a)}+{len(b)}  false alarms {p:.0%} (+-{e(p,len(a)):.0%}), odds over 20 {(a.score>3).mean():.0%} | found {q:.0%} (+-{e(q,len(b)):.0%}), odds over 20 {(b.score>3).mean():.0%} | medians {a.score.median():+.1f} {b.score.median():+.1f} | draws needed {a.tries.median():.0f}, {b.tries.median():.0f}')
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); J=[(c,k,s) for s in range(a,b) for c in CH for k in ('one','two')]
        with mp.Pool(int(os.environ.get('CORES','5'))) as p: r=[x for x in p.imap_unordered(one,J,chunksize=2) if x]
        d=pd.DataFrame([x[:5] for x in r],columns='change kind seed th tries'.split()); d['score']=net()(np.array([x[5] for x in r])); d.to_csv(f'data/stress_{a}.csv',index=False); print(len(d),'of',len(J),'histories')
