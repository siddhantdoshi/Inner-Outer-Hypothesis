from lib import *
import lib,pandas as pd
setup(True); y,z,N,two=lib.y,lib.z,lib.N,lib.two
base=np.c_[rate('b'),rate('s')]; ag=np.c_[rate('b',(1,2)),rate('s',(1,2))]; lv=np.c_[leave('bl'),leave('sl')]; v20,v120,s480=rate('v20'),rate('v120'),rate('s480'); p0=[('b',(0,)),('s',(0,))]
bw=get('b').astype(np.float32).reshape(N,3,465)[:,0]@P; sw=get('s').astype(np.float32).reshape(N,3,465)[:,0]@P
OUT={}; 
def rows(k):
    tr,te=split(k); t1,_=mk_told('theirs',tr); t2,L=mk_told('as often',tr)
    # best-looking line: the one of 3000 true-elsewhere lines with the strongest contrast in this history's own words
    U=np.unique(L,axis=0); Su=np.where(U[:,I]==U[:,J],1.,-1.); Su=Su-Su.mean(1,keepdims=True); Su/=Su.std(1,keepdims=True); sc=(bw+sw)@Su.T; t3=np.where(two[:,None],z[:,0],U[sc.argmax(1)]); h=np.random.default_rng(5).random(N)<.5; t4=np.where(h[:,None],t3,t2)
    yield 'today',base,None
    yield 'today again, other seeds',base,'seed'
    yield '+ages+leavers',np.c_[base,ag,lv],None
    yield '+20 very slow',np.c_[base,v20],None
    yield '+120 very slow',np.c_[base,v120],None
    yield '+480 slow',np.c_[base,s480],None
    yield '+480 slow, ages, leavers',np.c_[base,ag,lv,s480,rate('s480',(1,2)),leave('sl480')],None
    for nm,tt in(('THEIRS',t1),('EVEN POOL',t2),('HALF BEST-LOOKING',t4)):
        f=lambda parts,t_=tt:given(t_,3,4,parts)
        yield f'line 3 wrong {nm}',np.c_[base,f(p0)],(np.c_[base,f(p0,t3)] if nm=='EVEN POOL' else None)
        yield f'20 very slow+line {nm}',np.c_[base,v20,f(p0+[('v20',(0,))])],(np.c_[base,v20,f(p0+[('v20',(0,))],t3)] if nm=='EVEN POOL' else None)
        yield f'120 very slow+line {nm}',np.c_[base,v120,f(p0+[('v120',(0,))])],(np.c_[base,v120,f(p0+[('v120',(0,))],t3)] if nm=='EVEN POOL' else None)
for k in range(5):
    tr,te=split(k)
    for nm,X,alt in rows(k):
        m=fit(X,two,tr,seed=10 if isinstance(alt,str) else 0); s=m(X[te]); c=cal(s,two[te]); OUT.setdefault(nm,np.zeros(N))[te]=c
        if isinstance(alt,np.ndarray):
            # same teacher and same calibration, but the line offered where there is no split is the best-looking one
            s2=m(alt[te]); l=LR(C=10).fit(s[:,None],two[te]); OUT.setdefault(nm+' -> judged with best-looking null lines',np.zeros(N))[te]=l.decision_function(s2[:,None])
    print('fold',k,round(time.time()-t0),'s',flush=True)
np.savez('TRIAL/audit/a2.npz',**{k.replace('/','_'):v for k,v in OUT.items()},t=y[:,2],two=two)
B=np.random.default_rng(0); ii=[B.integers(N,size=N) for _ in range(400)]; r=[]
for nm,c in OUT.items():
    f=lambda i:(c[i][two[i]]>L20).mean(); bs=np.quantile([f(i) for i in ii],[.025,.975]); fo=[(c[te][two[te]]>L20).mean() for te in(split(k)[1] for k in range(5))]; r.append((nm,auc(c,two),(c[two]>L20).mean(),*bs,min(fo),max(fo),(c[~two]>L20).mean(),(c[~two]<-L20).mean()))
print(pd.DataFrame(r,columns='row auc yes lo hi foldmin foldmax falseyes clearno'.split()).round(4).to_string(index=False))
