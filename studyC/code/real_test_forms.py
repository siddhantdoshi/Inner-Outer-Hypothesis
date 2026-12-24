"""Which single forms fit each published map? Description only: rows are log10 of P(form | carried by that map's two groups) / P(form | ordinary history). Also counts who has the form inside and outside."""
import sys; sys.path.insert(0,'code'); import real_test as T,numpy as np,pandas as pd; from real_test import K,B,NM,OUT,OPEN; from scipy.special import logsumexp
rows=[]
for run in ('AS','C'):
    X,M,names=T.data(run); O=K.ordinary(X,M)[0]; X=X*M; S=X.sum(1); n=M.sum(1)
    for nm in OUT:
        op=[NM.index(v) for v in OPEN[nm]]; g=[]
        for r in range(2**len(op)):
            z=np.array([v in OUT[nm] for v in NM],int)
            for c,i in enumerate(op): z[i]=r>>c&1
            k1,n1=X@z,M@z; n0=n-n1; k0=S-k1; g.append(np.logaddexp(B.T1[n1,k1]+B.T0[n0,k0],B.T1[n1,n1-k1]+B.T0[n0,n0-k0])-np.log(2))
        R=(logsumexp(g,0)-np.log(len(g))-O)/np.log(10); a=np.array([v in OUT[nm] for v in NM]); b=~a&~np.isin(NM,OPEN[nm])
        for i,f in enumerate(names): rows.append((nm,f,round(R[i],2),f'{X[i,a].sum()}/{M[i,a].sum()}',f'{X[i,b].sum()}/{M[i,b].sum()}'))
d=pd.DataFrame(rows,columns=['map','form','log10R','outer or east: has it','inner or west: has it']); d.to_csv('results/test_forms_by_map.csv',index=False)
for (nm),g in d.groupby('map'):
    for l,h in (('A+S',g[~g.form.str.startswith('C:')]),('C',g[g.form.str.startswith('C:')])): print(f"\n{nm} {l}: fit it 3x or better {(h.log10R>=.477).sum()}, against it 3x or worse {(h.log10R<=-.477).sum()}, of {len(h)}"); print(h.nlargest(7,'log10R').iloc[:,1:].to_string(index=False,header=False))
