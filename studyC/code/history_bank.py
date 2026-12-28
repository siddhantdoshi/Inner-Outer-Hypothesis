"""A bank of invented histories for training a classifier (stage 4). history_bank.py FIRST LAST -> data/bank_FIRST.npz : share of meanings in which each pair of languages has the same word, for border words and test words; labels.
Half have one migration (10% of them dense, 10% with many late loans), half two, with the share th drawn evenly from 0.1 to 0.9."""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
U=np.triu_indices(31,1); TG=(.670,.411)
def one(s):
    import history_worlds as H; M=pd.read_pickle('data/word_masks.pkl'); g=np.random.default_rng(s+10**7); two=s%2; kind='two' if two else ('one','dense','loans')[g.choice(3,p=[.8,.1,.1])]; th=g.uniform(.1,.9) if two else None
    Xb,Xt,tr=H.world(kind,s+50000,M['borders'],M['test'],th,TG); o=[]
    for X,K in ((Xb,M['borders']),(Xt,M['test'])): E=(X[:,:,None]==X[:,None])&K[:,:,None]&K[:,None]; o.append((E.sum(0)/np.maximum(K.T.astype(int)@K,1))[U])
    return np.concatenate(o).astype(np.float32),(two,tr['th'],{'one':0,'dense':1,'loans':2,'two':3}[kind],tr['L'])
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); t=time.time()
    with mp.Pool(int(os.environ.get('CORES','5'))) as p: r=p.map(one,range(a,b),chunksize=8)
    np.savez(f'data/bank_{a}.npz',X=np.array([x for x,_ in r]),y=np.array([y for _,y in r],float)); print(b-a,'histories in',round(time.time()-t),'s')
