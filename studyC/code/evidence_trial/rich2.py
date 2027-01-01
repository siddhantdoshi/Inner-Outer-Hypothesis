"""Invented histories with richer evidence: how old each form is, early leavers, more words, words of other speeds. rich.py FIRST LAST -> out/rich_FIRST.npz"""
import sys,os,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import numpy as np,history_v2 as N,history_gains as G,history_real as Q,slow_words as SW; from history_real import V,iu,NM
I,J=iu; Kb,Kt=G.masks()['b'],G.masks()['t']; RD=(10,12,22,24) # start of 500 BCE, 300 BCE, 700 CE, 900 CE
HOME={'Sinhala':(['Gujarati','Marathi','Odia','Bengali'],(10,12),(.45,.75)),'Romani':(['Hindi-Urdu','Kannauji','Braj','Punjabi'],(22,24),(.4,.7)),'Domari':(['Hindi-Urdu','Haryanvi','Marwari','Punjabi'],(22,24),(.3,.6))}
def pairs(x,K): E=N.same(x); k=K[:,I]&K[:,J]; return ((E&k).sum(0)/np.maximum(k.sum(0),1)).astype(np.float32)
def feats(R,x,snap,K,who,pd,pf,keep=None):
    """agreement; agreement in an old form; disagreement although both have an old form; agreement of each early leaver with each language"""
    n=len(x); old=np.zeros(x.shape,bool)
    for w in range(n):
        f=np.unique(x[w]); was=np.isin(f,snap[12][w]); mark=np.where(was,R.random(len(f))<pd,R.random(len(f))<pf); old[w]=mark[np.searchsorted(f,x[w])]
    k=K[:,I]&K[:,J]; E=N.same(x)&k; a,b=x[:,I],x[:,J]; oa=old[:,I]; so=np.zeros_like(E)
    for i in(0,1):
        for j in(0,1): so|=(a[:,:,i]==b[:,:,j])&oa[:,:,i]
    both=old[:,I].any(2)&old[:,J].any(2); m=np.maximum(k.sum(0),1); o=[E.sum(0)/m,(so&k).sum(0)/m,(~E&both&k).sum(0)/m]
    lv=[]
    for h,d,p in who: w=snap[d][:,h].copy(); w[R.random(n)>p]=-1; kk=(R.random(n)<.85)[:,None]&K; lv.append((((x==w[:,None,None]).any(2))&kk).sum(0)/np.maximum(kk.sum(0),1))
    if keep is not None: keep.append((np.stack([np.unique(q,return_inverse=True)[1].reshape(q.shape) for q in x]).astype(np.uint8),old,K))
    return [np.concatenate(o).astype(np.float32),np.concatenate(lv).astype(np.float32)]
import fast,quick; fast.on(); slow_feats=feats; feats=quick.feats
def world(seed):
    R=np.random.default_rng([seed,911]); two,bur=seed%2,seed//2%2
    for _ in range(60):
        r=N.find(R,two,N.TOL*1.6,p_king=.75,p_wave=float(bur))
        if r is None: return None
        c,x,E,t,_=r; q=SW.slow(R,c,t,SW.TOLS*1.6,reads=RD)
        if q is not None: break
    else: return None
    y,_,d=q; who=[(NM.index(h[R.integers(len(h))]),int(dt[R.integers(len(dt))]),R.uniform(*p)) for h,dt,p in HOME.values()]; pd,pf=R.uniform(.5,.85),R.uniform(0,.1); o={}; kp=[]
    o['b'],o['bl']=feats(R,x[0],x[1],Kb,who,pd,pf,kp); o['s'],o['sl']=feats(R,y[0],y[1],Kt,who,pd,pf,kp)
    z=N.run(R,c,480,d['s'],t,RD,d['a'],d['tidy']); Kx=Kt[R.integers(59,size=480)]
    for m in(60,180,480): o[f's{m}'],o[f'sl{m}']=feats(R,z[0][:m],{k:v[:m] for k,v in z[1].items()},Kx[:m],who,pd,pf,kp if m==180 else None)
    z=N.run(R,c,400,1.,t,RD); Kx=Kb[R.integers(93,size=400)]; o['f400'],o['fl400']=feats(R,z[0],z[1],Kx,who,pd,pf)
    z=N.run(R,c,120,d['s']*.35,t,RD,d['a'],d['tidy']); Kx=Kt[R.integers(59,size=120)]
    for m in(20,120): o[f'v{m}'],_=feats(R,z[0][:m],{k:v[:m] for k,v in z[1].items()},Kx[:m],who,pd,pf)
    W=np.concatenate([a[0] for a in kp]); W[~np.concatenate([a[2] for a in kp])]=255; o['W'],o['O']=W,np.packbits(np.concatenate([a[1] for a in kp]))
    w=c['wave']; return o,[seed,two,t,c['late'],w,c['when'] if w else -1,c['L'],d['s'],d['a'],pd],np.stack([c['z']&bool(two),c['warea'] if w else np.zeros(V,bool)])
if __name__=='__main__':
    import multiprocessing as mp; a,b=int(sys.argv[1]),int(sys.argv[2]); t0=time.time()
    with mp.Pool(int(os.environ.get('CORES','2'))) as p: F=[r for r in p.imap_unordered(world,range(a,b),chunksize=4) if r is not None]
    np.savez(f'{HERE}/../out/rich_{a}.npz',y=np.array([f[1] for f in F]),z=np.stack([f[2] for f in F]),**{k:np.stack([f[0][k] for f in F]).astype(np.uint8 if k in 'WO' else np.float16) for k in F[0][0]}); print(a,b-a,'asked',len(F),'made',round(time.time()-t0),'s',flush=True)
