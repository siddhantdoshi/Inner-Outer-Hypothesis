"""Do the older records help? Invented worlds with older records at the same words and languages as the real ones.
Ordinary words change side at the real rate; carried words stood on their side then with chance 0.9. Usage: centre_dates_check.py KIND FIRST LAST"""
import sys; sys.path.insert(0,'code'); import centre_model as C,centre_worlds as W,split_total as SP,real_test as T,bayes_masked as K,numpy as np,pandas as pd; from old_change import records,ratios
X,M,_=T.data('A'); a=pd.read_csv('results/list_a_matrix.csv'); mn=list(a.meaning); J=K.ordinary(X,M)[1]; Q=SP.how(X,M,J); S0=records(); _,_,c=ratios(S0,C.NM,mn); S0=S0[(S0.now>=0)&(S0.then!='both')]; kind=sys.argv[1]
for s in range(int(sys.argv[2]),int(sys.argv[3])):
    R=np.random.default_rng(s+7000); base=SP.world(X,M,J,Q,s)[0]*M; Y=W.world(X,M,J,Q,kind,s); S=S0.copy(); f=[mn.index(m) for m in S.meaning]; l=[C.NM.index(x) for x in S.language]; S['now']=Y[f,l]; carried=np.zeros(len(X),bool)
    if kind!='one': # a form counts as carried if its map fits the planted line better than its ordinary map did
        g=lambda Z:np.abs((Z*W.mid*M).sum(1)/np.maximum((W.mid*M).sum(1),1)-(Z*(1-W.mid)*M).sum(1)/np.maximum(((1-W.mid)*M).sum(1),1)); carried=(g(Y)>.45)&(Y!=base).any(1)
    t=[]
    for i,j,n in zip(f,l,S.now):
        if carried[i]: d=((Y[i]*W.mid*M[i]).sum()/max((W.mid*M[i]).sum(),1))>((Y[i]*(1-W.mid)*M[i]).sum()/max(((1-W.mid)*M[i]).sum(),1)); e=int(d==bool(W.mid[j])); t.append(e if R.random()<.9 else 1-e)
        else: t.append(n if R.random()>c[n] else 1-n)
    S['then']=np.where(np.array(t)==1,'tracked','rival'); rec,LR,_=ratios(S,C.NM,mn); print(kind,s,'%.2f %.2f %d'%(C.Test(Y,M).run(seed=s,its=3),C.Test(Y,M,rec=rec,LR=LR).run(seed=s,its=3),carried.sum()),flush=True)
