"""Known-answer check of the corrected model (scatter share learnt). 'scattered' = share of forms shuffled across languages, as noisy word choice would do. Gaps marked unknown throughout."""
import sys,time,numpy as np; n=int(sys.argv[1]) if len(sys.argv)>1 else 8; sys.argv=sys.argv[:1]; sys.path.insert(0,'code'); from multiprocessing import Pool
import bayes_sim as W,bayes_masked as K; from bayes_sim_masked import THIN; V,L=W.V,W.L
def world(a):
    nm,F,th,sc,seed=a; R=np.random.default_rng(seed); z=W.ring(R); s=np.ones(len(W.E)); X=np.array([W.carried(R,z) if R.random()<th else W.plain(R,s) for _ in range(F)])
    for i in range(F):
        if R.random()<sc: X[i]=R.permutation(X[i])
    M=(R.random(X.shape)>np.where(L.Name.isin(THIN),.3,.05)).astype(int); k=(X*M).sum(1); keep=(k>=2)&(((1-X)*M).sum(1)>=2); X,M=X[keep],M[keep]; r=K.fit(X,M,seed=seed); p,q=r[2][z==1],r[2][z==0]; auc=(p[:,None]>q).mean()+.5*(p[:,None]==q).mean(); return nm,r[0],r[1],max(auc,1-auc)
SC=[('ONE, 62 forms, none scattered',62,0,0),('ONE, 62 forms, 40% scattered',62,0,.4),('TWO 15%, 62 forms, none scattered',62,.15,0),('TWO 30%, 62 forms, none scattered',62,.3,0),('TWO 30%, 62 forms, 20% scattered',62,.3,.2),('TWO 15%, 100 forms, none scattered',100,.15,0)]
if __name__=='__main__':
    t=time.time(); J=[(*s,9000*i+k) for k in range(n) for i,s in enumerate(SC)]
    with Pool(7) as p: r=p.map(world,J,chunksize=1)
    print(f'{len(J)} worlds, {time.time()-t:.0f}s')
    for s in SC: q=[x for x in r if x[0]==s[0]]; b=np.array([x[1] for x in q]); print(f'{s[0]:38s} median 10^{np.median(b):5.1f}  range 10^{b.min():5.1f}..10^{b.max():5.1f}  passed 100: {(b>2).sum()} of {n}  leans to one (<1/3): {(b<-.477).sum()}  share {np.mean([x[2] for x in q]):.2f}  split {np.mean([x[3] for x in q]):.2f}')
