"""Checks on rule D8. Usage: centre_finds_check.py real own|other|equal   (strict meanings; without Old Punjabi)
centre_finds_check.py worlds SHARE FIRST LAST   (invented worlds, strict finds without Old Punjabi: is a planted migration still found, and is one migration left alone?)"""
import sys; sys.path.insert(0,'code'); import centre_model as C,centre_worlds as W,split_total as SP,real_test as T,bayes_masked as K,old_records as O,numpy as np,pandas as pd
X,M,_=T.data('A'); a=pd.read_csv('results/list_a_matrix.csv').set_index('meaning'); mn=list(a.index)
for m,g in O.STRICT.items(): h=O.HEADS[m]; O.HEADS[m]=(h[0],h[1],g)
S=O.table()[1].fillna(''); S=S[S.language.isin(a.columns)]; S['now']=[int(a.loc[m,l]) for m,l in zip(S.meaning,S.language)]; S=S[S.now>=0]; S['found']=S.tracked!=''; NP=S[S.language!='Punjabi']
def table(S,contact=.1):
    r={n:max(S[S.now==n].found.mean(),.02) for n in (0,1)}; p={1:.9,0:min(.9,.9*r[0]/r[1])}; R=[[(C.NM.index(x.language),(.5 if x.now else contact)/p[x.now],.9/p[x.now]) for x in S[(S.meaning==m)&S.found].itertuples()] for m in mn]; w=max(map(len,R))+1; rec=np.full((len(R),w),-1); LR=np.ones((len(R),w,2))
    for i,q in enumerate(R):
        for j,(l,u,v) in enumerate(q): rec[i,j]=l; LR[i,j]=(u,v)
    return rec,LR,r,p
if sys.argv[1]=='real':
    b=sys.argv[2]; J={'own':None,'other':K.ordinary(*T.data('C')[:2])[1],'equal':np.ones(75)}[b]
    for n,s in (('strict',S),('strict, no Old Punjabi',NP)):
        rec,LR,r,p=table(s); print(b,n,'finds',int(s.found.sum()),'rates %.2f %.2f'%(r[1],r[0]),' '.join('x%.3g'%10**C.Test(X,M,rec=rec,LR=LR).run(J=J,seed=q,final=(4000,100)) for q in (1,2,3)),flush=True)
        if b=='own': print('   down:',s[(s.meaning=='down')&s.found][['language','tracked']].values.tolist(),'| from:',int(((s.meaning=='from a father')&s.found).sum()),'finds | found where lacking today:',', '.join(f'{x.meaning}-{x.language}' for x in s[s.found&(s.now==0)].itertuples()))
else:
    J=K.ordinary(X,M)[1]; Q=SP.how(X,M,J); share=float(sys.argv[2]); _,_,r,p=table(NP)
    for s in range(int(sys.argv[3]),int(sys.argv[4])):
        R=np.random.default_rng(s+51000); Y=SP.world(X,M,J,Q,s)[0]*M; o=[C.order(R.choice(np.flatnonzero(W.mid)),w) for w in (C.KM,C.KM/J)]; side=np.full(len(X),-1)
        for f in range(len(X)):
            how='line' if R.random()<share else 'centre' if R.random()<.3 else ''
            while how:
                if how=='line': h=R.integers(2); z=W.mid if h else 1-W.mid; y=(R.random(C.V)<np.where(z==1,R.beta(8,2),R.beta(2,8))).astype(int)
                else: b=np.zeros(C.V,int); b[o[R.integers(2)][:R.integers(1,C.V)]]=1; y=W.follow(b,R)
                y=y*M[f]
                if y.sum()>=3 and (M[f]-y).sum()>=3: Y[f]=y; side[f]=h if how=='line' else -1; break
        N=NP.copy(); f=[mn.index(m) for m in N.meaning]; l=[C.NM.index(x) for x in N.language]; N['now']=Y[f,l]; N['found']=[R.random()<min(1,r[1]/.9)*(p[n] if side[i]<0 else .9 if W.mid[j]==side[i] else .5 if n else .1) for i,j,n in zip(f,l,N.now)]
        rec,LR,_,_=table(N); print(share,s,'%.3f %.3f %d'%(C.Test(Y,M).run(seed=s),C.Test(Y,M,rec=rec,LR=LR).run(seed=s),(side>=0).sum()),flush=True)
