"""Gates 2 and 3 of note 17: invented worlds shaped like List A, with unequal borders (as learnt from List A) and a strong centre.
Usage: centre_worlds.py KIND FIRST LAST ; KIND one = 30% of forms from a centre, the rest ordinary; two15 / two30 = as one, but 15% / 30% of all forms follow the line round the middle"""
import sys; sys.path.insert(0,'code'); import centre_model as C,split_total as SP,real_test as T,bayes_masked as K,numpy as np
MID=['Braj','Kannauji','Bundeli','Awadhi','Bagheli','Bhojpuri','Magahi','Maithili','Sadri','Malvi','Nimadi','Marwari','Dhundari','Hindi-Urdu','Haryanvi','Chhattisgarhi']; mid=np.isin(C.NM,MID).astype(int)
def follow(side,R): # word on one side: kept by about 80% there, leaked to about 20% elsewhere
    a,b=R.beta(8,2),R.beta(2,8); s=side if R.random()<.5 else 1-side; return (R.random(C.V)<np.where(s==1,a,b)).astype(int)
def world(X,M,J,Q,kind,seed):
    R=np.random.default_rng(seed); Y=SP.world(X,M,J,Q,seed)[0]*M; share={'one':0,'two15':.15,'two30':.30}[kind]; c=R.choice(np.flatnonzero(mid)); o=[C.order(c,w) for w in (C.KM,C.KM/J)]
    for f in range(len(X)):
        u=R.random(); how='line' if u<share else 'centre' if u<share+(1-share)*.3 else ''
        while how:
            if how=='line': y=follow(mid,R)
            else: b=np.zeros(C.V,int); b[o[R.integers(2)][:R.integers(1,C.V)]]=1; y=follow(b,R)
            y=y*M[f]
            if y.sum()>=3 and (M[f]-y).sum()>=3: Y[f]=y; break
    return Y
if __name__=='__main__':
    X,M,_=T.data('A'); J=K.ordinary(X,M)[1]; Q=SP.how(X,M,J)
    for s in range(int(sys.argv[2]),int(sys.argv[3])):
        Y=world(X,M,J,Q,sys.argv[1],s); r,d=C.Test(Y,M).run(seed=s,detail=True); q=C.Test(Y,M,off=True).run(seed=s); print(sys.argv[1],s,'%.3f %.3f %.3f'%(r,q,d['share'].mean()),flush=True)
