"""The learning and judging histories of the second version (step 2 of the plan, fixed 31 December 2026): history_v2.py with lines of any shape, kingdoms in 30% of the histories and a later burst in half of them, independent of the story.
Kept for every history: the words of the 93 border and 59 test meanings today, and what every language said in eight past centuries, so any set of ancient sources can be imitated later.
history_layers.py bank FIRST LAST   -> data/v2_FIRST.npz.   history_layers.py solo FIRST LAST -> data/v3_FIRST.npz: one history for each set of conditions, no past dates.  Seeds from 2,000,000 are for judging: their border words must match the real ones strictly (learning: up to 1.6 times further off).
Each set of conditions gives up to four histories: one or two migrations, with or without a burst. Conditions where one of the four never fits the border words give fewer; only complete sets of four are used later (load() in history_texts.py), so that nothing but the old split and the burst differs between the stories. Each has its own share, burst and words, and is checked again against the real border words."""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,multiprocessing as mp; import history_v2 as N,history_gains as G; from history_v2 import V,same,rates
READS=(8,12,15,18,21,23,26,28); PK,PW=.3,.5 # start of these centuries: 700 BCE, 300 BCE, 1 CE, 300 CE, 600 CE, 800 CE, 1100 CE, 1300 CE
KEYS='seed two share late burst when dial spread L kings kind burst_area'.split(); KIND=['oval','middle','patches','grown','strip','coast']
def pack(x,snap):
    """word numbers made small, meaning by meaning, the same number meaning the same word at every date"""
    n=len(x); A=np.concatenate([x.transpose(0,2,1).reshape(n,2,V)]+[snap[r][:,None] for r in READS],1); o=np.empty(A.shape,np.uint8)
    for w in range(n): o[w]=np.unique(A[w],return_inverse=True)[1].reshape(A[w].shape)
    return o # meanings x (word, second word, eight past dates) x languages
def world(seed):
    R=np.random.default_rng([seed,123]); lim=N.TOL*(1. if seed>=2_000_000 else 1.6); M=G.masks(); nb,nt=len(M['b']),len(M['t']); r=N.find(R,int(R.random()<.5),lim,p_king=PK,p_wave=PW)
    if r is None: return []
    c=r[0]; o=[]
    for two,pw in ((0,0),(0,1),(1,0),(1,1)):
        for _ in range(60 if seed<2_000_000 else 150):
            N.burst(R,c,pw); t=R.uniform(.1,.9)*two; x=N.run(R,c,nb,1.,t,READS); E,ok=N.fits(x[0],lim)
            if ok: break
        else: continue
        y=N.run(R,c,nt,c['slow'],t,READS); w=c['wave']; o.append((np.r_[rates(E,M['b']),rates(same(y[0]),M['t'])],np.concatenate([pack(*x[:2]),pack(*y[:2])]),[seed,two,t,c['late'],w,c['when'] if w else -1,c['dial'],c['spread'],c['L'],len(c['kings']),KIND.index(c['kind']),c['warea'].sum() if w else 0],np.stack([c['z']&bool(two),c['warea'] if w else np.zeros(V,bool)])))
    return o
def solo(seed):
    """one history from conditions of its own. The story (one or two migrations, with or without a burst) is fixed first, by the seed, and conditions are drawn until THAT story fits the border words. So no story is judged only under conditions that also suit the others (audit of 1 January 2027)"""
    R=np.random.default_rng([seed,321]); M=G.masks(); two,bur=seed%2,seed//2%2; r=N.find(R,two,N.TOL*(1. if seed>=2_000_000 else 1.6),p_king=PK,p_wave=float(bur))
    if r is None: return []
    c,x,E,t,_=r; y=N.run(R,c,len(M['t']),c['slow'],t); w=c['wave']; W=np.concatenate([np.stack([x[0]],0)[0],y[0]]).transpose(0,2,1); o=np.empty(W.shape,np.uint8)
    for i in range(len(W)): o[i]=np.unique(W[i],return_inverse=True)[1].reshape(W[i].shape)
    return [(np.r_[rates(E,M['b']),rates(same(y[0]),M['t'])],o,[seed,two,t,c['late'],w,c['when'] if w else -1,c['dial'],c['spread'],c['L'],len(c['kings']),KIND.index(c['kind']),c['warea'].sum() if w else 0],np.stack([c['z']&bool(two),c['warea'] if w else np.zeros(V,bool)]))]
if __name__=='__main__':
    a,b=int(sys.argv[2]),int(sys.argv[3]); t0=time.time()
    with mp.Pool(int(os.environ.get('CORES','6'))) as p: r=[h for s in p.imap(world if sys.argv[1]=='bank' else solo,range(a,b),chunksize=4) for h in s]
    np.savez_compressed(f'data/{"v2" if sys.argv[1]=="bank" else "v3"}_{a}.npz',X=np.array([h[0] for h in r],np.float32),W=np.array([h[1] for h in r]),y=np.array([h[2] for h in r],np.float32),Z=np.array([h[3] for h in r])); y=np.array([h[2] for h in r]); print(b-a,'conditions,',len(r),'histories, two',y[:,1].mean().round(3),', burst',(y[:,4]>0).mean().round(3),', burst by story',[(y[y[:,1]==i,4]>0).mean().round(3) for i in (0,1)],round(time.time()-t0),'s',flush=True)
