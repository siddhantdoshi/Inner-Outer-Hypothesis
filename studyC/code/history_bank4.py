"""Round 4 bank: many histories from the compiled generator, kept word by word. history_bank4.py FIRST LAST [CASE,CASE..]  -> data/w4w_FIRST.npz
X: how often each pair of languages shares a word (930 numbers); W: the words themselves, renumbered 0,1,2.. within each meaning, 255 where the real data has a gap (93 border then 59 test meanings by 31 languages)"""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,multiprocessing as mp
def small(X,K):
    o=np.full(X.shape,255,np.uint8)
    for w in range(len(X)): o[w,K[w]]=np.unique(X[w,K[w]],return_inverse=True)[1]
    return o
def one(a):
    import history_wide as H; s,ch=a; q=H.world(s,s%2) if ch is None else H.world(s,s%2,(.3,.7),ch)
    return None if q is None else (H.pairs(*q[:4]),np.concatenate([small(q[0],q[2]),small(q[1],q[3])]),(s,s%2,q[4],q[5],q[7],-1 if ch is None else H.STRESS.index(ch),*[float(q[6][k]) for k in H.CK]))
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); C=sys.argv[3].split(',') if len(sys.argv)>3 else [None]; t=time.time()
    import history_wide as H; C=list(H.STRESS) if C==['every'] else C
    with mp.Pool(int(os.environ.get('CORES','6'))) as p: r=[x for x in p.imap_unordered(one,[(s,c) for s in range(a,b) for c in C],chunksize=20) if x]
    r.sort(key=lambda x:(x[2][5],x[2][0])); np.savez(f'data/{"w4w" if C==[None] else "w4s"}_{a}.npz',X=np.array([x for x,_,_ in r]),W=np.array([w for _,w,_ in r]),y=np.array([y for *_,y in r])); print(len(r),'of',(b-a)*len(C),'histories in',round(time.time()-t),'s')
