from lib import *
import lib
setup(False); y,z,N,two,bur,oldb=(getattr(lib,k) for k in 'y z N two bur oldb'.split()); O=two|oldb
full=np.c_[rate('b'),rate('s'),rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl'),rate('v20',(0,1,2))]; parts=[(k,(0,1,2)) for k in('b','s','v20')]
for k in(4,0):
    tr,te=split(k)
    for mode in('theirs','as often'):
        told,L=mk_told(mode,tr); r=np.random.default_rng(9); big=lambda a:(a.sum(1)>3)&(a.sum(1)<V-3); sw=(bur&~two)&big(z[:,1])&(r.random(N)<.5); told=told.copy(); told[sw]=z[sw,1]
        X=given(told,3,4,[]); show(f'O line alone; pool {mode} fold {k}',cal(fit(X,O,tr,2)(X[te]),O[te]),O[te]); X=np.c_[full,given(told,3,4,parts)]; c=cal(fit(X,O,tr)(X[te]),O[te]); show(f'O ages+leavers+20 very slow+line; pool {mode} fold {k}',c,O[te],f'real split {(c[two[te]]>L20).mean():.3f}'); del X
