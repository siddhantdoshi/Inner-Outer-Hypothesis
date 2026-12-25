"""Rule D8 of note 17: nothing is barred for being recorded late; only FINDS of the tracked word in older stages count. Usage: centre_finds.py own|other|equal"""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,bayes_masked as K,numpy as np,pandas as pd; from old_change import records
X,M,_=T.data('A'); mn=list(pd.read_csv('results/list_a_matrix.csv').meaning); S=records(); S=S[S.now>=0]; S=S.assign(found=S.then!='rival'); r={n:S[S.now==n].found.mean() for n in (0,1)}; p={1:.9,0:min(.9,.9*r[0]/r[1])}
def table(contact):
    R=[[(C.NM.index(x.language),(.5 if x.now else contact)/p[x.now],.9/p[x.now]) for x in S[(S.meaning==m)&S.found].itertuples()] for m in mn]; w=max(map(len,R))+1; rec=np.full((len(R),w),-1); LR=np.ones((len(R),w,2))
    for i,q in enumerate(R):
        for j,(l,a,b) in enumerate(q): rec[i,j]=l; LR[i,j]=(a,b)
    return rec,LR
b=sys.argv[1]; J={'own':None,'other':K.ordinary(*T.data('C')[:2])[1],'equal':np.ones(75)}[b]
print(b,'finds',int(S.found.sum()),'in forms',S[S.found].meaning.nunique(),'| found rate: has now %.2f, lacks now %.2f'%(r[1],r[0]))
for n in ('no older records',.1,.03,.3):
    rec,LR=(None,None) if isinstance(n,str) else table(n); t=C.Test(X,M,rec=rec,LR=LR); z=[t.run(J=J,seed=q,final=(4000,100),detail=True) for q in (1,2,3)]; print('  ',b,'contact' if not isinstance(n,str) else '',n,' '.join('x%.3g'%10**e[0] for e in z),'| carried share 95%% below %.2f'%np.quantile(np.concatenate([e[1]['share'] for e in z]),.95),flush=True)
