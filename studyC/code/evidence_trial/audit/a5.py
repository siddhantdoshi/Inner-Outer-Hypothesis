from lib import *
import lib
setup(True); N,two=lib.N,lib.two; tr,te=split(4)
g=np.load('TRIAL/audit/gen.npz'); gy,gz=g['y'],g['z']; gt=gy[:,1]==1; M=len(gt)
def gr(k,part=(0,)): a=g[k].astype(np.float32).reshape(M,3,465); return np.concatenate([np.c_[a[:,i],con(a[:,i])] for i in part],1)
def gl(k): a=g[k].astype(np.float32).reshape(M,3,31); w=H.Z/np.maximum(H.Z.sum(1,keepdims=True),1)-(~H.Z.astype(bool))/np.maximum((1-H.Z).sum(1,keepdims=True),1); return np.concatenate([np.c_[a[:,i],a[:,i]@w.T] for i in range(3)],1).astype(np.float32)
def go(nm,X,tests):
    m=fit(X,two,tr); s=m(X[te]); l=LR(C=10).fit(s[:,None],two[te]); show('LEARNT '+nm,cal(s,two[te]),two[te])
    for k,T in tests: show('   made: '+k,l.decision_function(m(T)[:,None]),gt)
    return m,l
B=np.c_[rate('b'),rate('s')]; gB=np.c_[gr('b'),gr('s')]; print(M,'fresh')
go('today',B,[('as assumed',gB)])
names=[('v','as assumed'),('v_half','old line in half as many slow items'),('v_quarter','a quarter'),('v_none','none'),('v_fast','changing twice as fast')]
for n in(20,120): go(f'+{n} very slow',np.c_[B,rate(f'v{n}')],[(d_,np.c_[gB,gr(f'{k}{n}')]) for k,d_ in names])
ag=np.c_[rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl')]; lv=np.c_[gl('bl'),gl('sl')]
go('+ages+leavers',np.c_[B,ag],[('as assumed',np.c_[gB,gr('b',(1,2)),gr('s',(1,2)),lv]),('old texts mostly from the middle',np.c_[gB,gr('b_mid',(1,2)),gr('s_mid',(1,2)),lv])])
# t
a=np.load('TRIAL/audit/a2.npz'); t=a['t']
for k in('today','+20 very slow','+120 very slow','20 very slow+line EVEN POOL'):
    c=a[k]; 
    print(k,'yes by share of words carrying the old line',{f'{lo}-{hi}':round(float((c[two&(t>=lo)&(t<hi)]>L20).mean()),3) for lo,hi in((.1,.3),(.3,.5),(.5,.7),(.7,.9))},'true over false yes',round((c[two]>L20).sum()/max((c[~two]>L20).sum(),1)),[ (f'{lo}-{hi}:1',round(((c[two]>np.log(lo))&(c[two]<np.log(hi))).sum()/max(((c[~two]>np.log(lo))&(c[~two]<np.log(hi))).sum(),1),1)) for lo,hi in((2,5),(5,10),(10,20),(20,40),(40,1e9))])
def d_(p,q_):
    x,y_=a[p][two]>L20,a[q_][two]>L20; v=y_.astype(float)-x; return f'{q_} minus {p}: {v.mean():+.3f} +- {1.96*v.std()/len(v)**.5:.3f}; on one judging fifth +- {1.96*v.std()/(len(v)/5)**.5:.3f}'
for p,q_ in(('today','+ages+leavers'.replace('/','_')),('today','+20 very slow'),('+20 very slow','+480 slow'),('+480 slow','+480 slow, ages, leavers'),('today','line 3 wrong EVEN POOL'),('+20 very slow','20 very slow+line EVEN POOL'),('20 very slow+line EVEN POOL','120 very slow+line EVEN POOL'),('today','today again, other seeds')): print(d_(p,q_))
