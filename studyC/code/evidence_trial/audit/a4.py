# losers given raw figures and some tuning
from lib import *
import lib; from sklearn.ensemble import HistGradientBoostingClassifier as HG; from sklearn.svm import SVC; from sklearn.decomposition import PCA
import sys; tg=sys.argv[1]; setup(tg=='A'); y,z,N,two=lib.y,lib.z,lib.N,lib.two; t=two if tg=='A' else two|lib.oldb
X=np.c_[rate('b'),rate('s')]
if tg=='O': X=np.c_[X,rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl')]
tr,te=split(4); sb=(X-X[tr].mean(0))/(X[tr].std(0)+1e-6); S={}
S['network, 4 copies']=fit(X,t,tr)(X[te]); show('network, 4 copies',cal(S['network, 4 copies'],t[te]),t[te]); s1=fit(X,t,tr,1)(X[te]); show('network, 1 copy',cal(s1,t[te]),t[te])
iv=np.random.default_rng(0).choice(tr,len(tr)//8,False); it=np.setdiff1d(tr,iv); best=None
for C_ in(3e-5,1e-4,5e-4,2e-3,1e-2):
    m=LR(C=C_,max_iter=400).fit(sb[it],t[it]); a=auc(m.decision_function(sb[iv]),t[iv]); best=max(best or (0,0),(a,C_))
s=LR(C=best[1],max_iter=400).fit(sb[tr],t[tr]).decision_function(sb[te]); show(f'linear, tuned {best}',cal(s,t[te]),t[te]); S['lin']=s
if N<15000: s=HG(max_iter=500,learning_rate=.04,max_leaf_nodes=8,l2_regularization=20,max_features=.1,min_samples_leaf=40).fit(sb[tr],t[tr]).decision_function(sb[te]); show('boosted trees on the raw figures',cal(s,t[te]),t[te])
for np_,ga,C_ in((150,.1,1.),(300,.1,1.),(300,.3,2.)):
    pc=PCA(np_,random_state=0,svd_solver='randomized').fit(sb[tr]); Q=pc.transform(sb); Q=Q/Q[:,:].std()/np_**.5; sub=tr[:12000]; s=SVC(C=C_,gamma=ga*3,cache_size=1000).fit(Q[sub],t[sub]).decision_function(Q[te]); show(f'kernel, {np_} axes kept at their own size, gamma {ga*3:.1f} C {C_}',cal(s,t[te]),t[te])
