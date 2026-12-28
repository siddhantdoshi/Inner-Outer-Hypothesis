"""The trained classifier against word tracing on the SAME invented histories: those already scored in data/stage4.csv, made again from their seeds. None of them is in the training bank (its seeds start at 50000).
history_compare.py -> data/compare.csv and a table. Every method gets its own cut, where 5% of the ordinary one-migration histories pass."""
import sys,os,glob; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
def pairs(a):
    import history_worlds as H; from history_bank import U,TG; kind,seed,fx=a; M=pd.read_pickle('data/word_masks.pkl'); Xb,Xt,tr=H.world(kind,int(seed),M['borders'],M['test'],None if np.isnan(fx) else fx,TG); o=[]
    for X,K in ((Xb,M['borders']),(Xt,M['test'])): E=(X[:,:,None]==X[:,None])&K[:,:,None]&K[:,None]; o.append((E.sum(0)/np.maximum(K.T.astype(int)@K,1))[U])
    return np.concatenate(o).astype(np.float32),tr['th'],tr['L']
if __name__=='__main__':
    import torch; from history_classifier import feats,train
    d=pd.read_csv('data/stage4.csv'); d=d[d.fixed!=.5].reset_index(drop=True)
    with mp.Pool(int(os.environ.get('CORES','4'))) as p: r=p.map(pairs,list(zip(d.kind,d.seed,d.fixed)),chunksize=4)
    assert np.allclose([x[1] for x in r],d.th) and np.allclose([x[2] for x in r],d.L),'a history came out different from the one that was scored'
    F=[np.load(f) for f in sorted(glob.glob('data/bank_*.npz'))]; X,Y=(np.concatenate([f[k] for f in F]) for k in 'Xy'); Q=feats(X); mu,sd=Q.mean(0),Q.std(0)+1e-6; T=torch.tensor((feats(np.array([x[0] for x in r]))-mu)/sd,dtype=torch.float32)
    ms=[train((Q-mu)/sd,Y[:,0],s) for s in range(5)]
    with torch.no_grad(): d['net']=torch.stack([m(T)[:,0] for m in ms]).mean(0).numpy()
    d.to_csv('data/compare.csv',index=False); print(len(X),'training histories;',len(d),'compared'); g=np.random.default_rng(0); ks=[('one',-1),('dense',-1),('loans',-1),('two',-1),('two',.3),('two',.6)]; d['fixed']=d.fixed.fillna(-1)
    def rates(e): return np.array([[(e[(e.kind==k)&(e.fixed==f)][m]>e[e.kind=='one'][m].quantile(.95)).mean() for k,f in ks] for m in ('trace','nb','net')])
    P=rates(d); B=np.array([rates(d.groupby(['kind','fixed'],group_keys=False).sample(frac=1,replace=True,random_state=int(g.integers(1e9)))) for _ in range(300)])
    for i,m in enumerate(('word tracing','neighbours today','classifier')): print(f'{m:17s}',' | '.join(f'{k}{"" if f<0 else " "+str(f)} {P[i,j]:.0%} ({np.quantile(B[:,i,j],.05):.0%}-{np.quantile(B[:,i,j],.95):.0%})' for j,(k,f) in enumerate(ks)))
    t=d[(d.kind=='two')]; print('classifier minus tracing, two migrations with share over .3: passes',f'{((t[t.th>.3].net>d[d.kind=="one"].net.quantile(.95)).mean()-(t[t.th>.3].trace>d[d.kind=="one"].trace.quantile(.95)).mean()):+.0%}, n {(t.th>.3).sum()}; rank agreement of the two scores {d.net.corr(d.trace,method="spearman"):.2f}')
