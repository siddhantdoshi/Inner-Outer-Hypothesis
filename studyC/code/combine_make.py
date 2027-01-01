"""The same invented histories as rehearse_more.py (same seeds, same words), with their kingdoms kept, because a kingdom can stop words, customs and marriages at one border and so imitate a second migration.
combine_make.py FIRST N STRICT -> data/v6_FIRST.npz"""
import sys,os,time; A=[int(x) for x in sys.argv[1:4]] if __name__=='__main__' else []; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,rehearse_more as RM; from history_real import V
RM.NG=1; _find=RM.N.find; LAST={}
def find(*a,**k):
    r=_find(*a,**k); LAST['c']=r[0] if r else None; return r
RM.N.find=find
def world(a):
    r=RM.world(a)
    if r is None: return None
    K=np.zeros((6,V),bool); Q=np.zeros((6,5),np.float32)
    for i,k in enumerate(LAST['c']['kings'][:6]): K[i]=k['z']; Q[i]=k['start'],k['long'],k['wall'],k['boost'],k['pull']
    return r[0][:930],r[1],r[2],K,Q
if __name__=='__main__':
    import multiprocessing as mp; a,n,strict=A; t0=time.time()
    with mp.Pool(int(os.environ.get('CORES','6'))) as p: F=[r for r in p.imap_unordered(world,[(s,strict) for s in range(a,a+n)],chunksize=4) if r is not None]
    F.sort(key=lambda f:f[1][0]); o=[np.stack([np.asarray(f[i]) for f in F]) for i in range(5)]; np.savez_compressed(f'data/v6_{a}.npz',X=o[0],y=o[1],Z=o[2],K=o[3],Q=o[4])
    f=f'data/v5_{a}.npz'; same='no older file'
    if os.path.exists(f): d=np.load(f); j=np.argsort(d['y'][:,0]); m=min(len(j),len(F)); same=bool(np.array_equal(d['X'][j][:m,:930],o[0][:m]))
    print(a,len(F),'made; same words as before:',same,round(time.time()-t0),'s',flush=True)
