import sys,time,numpy as np; sys.argv=[sys.argv[0]]+sys.argv[1:2]; sys.path.insert(0,'code'); from multiprocessing import Pool
import bayes_sim as W,bayes_masked as K; V,L=W.V,W.L
THIN=['Braj','Bundeli','Bagheli','Awadhi','Kannauji','Haryanvi','Chhattisgarhi','Hadauti','Malvi','Mewari','Nimadi','Dhundari','Marwari','Halbi','Angika','Bhili','Dogri']
def world(a):
    nm,F,th,hide,seed=a; R=np.random.default_rng(seed); z=W.ring(R); s=np.ones(len(W.E)); X=np.array([W.carried(R,z) if R.random()<th else W.plain(R,s) for _ in range(F)])
    miss=np.where(L.Name.isin(THIN),.6,.1); M=(R.random(X.shape)>miss).astype(int)
    if not hide: X=X*M; M=np.ones_like(X)
    k=(X*M).sum(1); keep=(k>=2)&((1-X)*M).sum(1).__ge__(2); X,M=X[keep],M[keep]; r=K.fit(X,M,seed=seed); p,q=r[2][z==1],r[2][z==0]; auc=(p[:,None]>q).mean()+.5*(p[:,None]==q).mean(); return nm,r[0],r[1],max(auc,1-auc)
SC=[('ONE, thin middle, gaps read as absent',80,0,0),('ONE, thin middle, gaps marked unknown',80,0,1),('TWO 15%, gaps marked unknown',80,.15,1),('TWO 30%, gaps marked unknown',80,.3,1)]
if __name__=='__main__':
    n=int(sys.argv[1]); t=time.time(); J=[(*s,7000*i+k) for k in range(n) for i,s in enumerate(SC)]
    with Pool(7) as p: r=p.map(world,J,chunksize=1)
    print(f'{len(J)} worlds, {time.time()-t:.0f}s')
    for s in SC: q=[x for x in r if x[0]==s[0]]; b=np.array([x[1] for x in q]); print(f'{s[0]:42s} median 10^{np.median(b):5.1f}  range 10^{np.quantile(b,.1):5.1f}..10^{np.quantile(b,.9):5.1f}  >100: {(b>2).mean():4.0%}  <1/3: {(b<-.477).mean():4.0%}  share {np.mean([x[2] for x in q]):.2f}  split {np.mean([x[3] for x in q]):.2f}')
