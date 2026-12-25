"""Strength of the dated test: invented worlds with a centre and unequal borders, in which a second migration carried a given share of the forms that are old enough; older records at the real words and languages.
The statistic is the dated odds used on the real list (young forms cannot count; older records included; each story learns its own borders). Usage: centre_dates_worlds.py SHARE FIRST LAST"""
import sys; sys.path.insert(0,'code'); import centre_model as C,centre_worlds as W,split_total as SP,real_test as T,bayes_masked as K,numpy as np,pandas as pd; from old_change import records,ratios
X,M,_=T.data('A'); D=pd.read_csv('results/old_stage_words.csv'); mn=list(D.meaning); can=(D.stage!='later').values; J=K.ordinary(X,M)[1]; Q=SP.how(X,M,J); S0=records(); _,_,c=ratios(S0,C.NM,mn); S0=S0[(S0.now>=0)&(S0.then!='both')]; share=float(sys.argv[1])
for s in range(int(sys.argv[2]),int(sys.argv[3])):
    R=np.random.default_rng(s+31000); Y=SP.world(X,M,J,Q,s)[0]*M; ctr=R.choice(np.flatnonzero(W.mid)); o=[C.order(ctr,w) for w in (C.KM,C.KM/J)]; side=np.full(len(X),-1)
    for f in range(len(X)):
        u=R.random(); how='line' if can[f] and u<share else 'centre' if R.random()<.3 else ''
        while how:
            if how=='line': h=R.integers(2); z=W.mid if h else 1-W.mid; y=(R.random(C.V)<np.where(z==1,R.beta(8,2),R.beta(2,8))).astype(int)
            else: b=np.zeros(C.V,int); b[o[R.integers(2)][:R.integers(1,C.V)]]=1; y=W.follow(b,R)
            y=y*M[f]
            if y.sum()>=3 and (M[f]-y).sum()>=3: Y[f]=y; side[f]=h if how=='line' else -1; break
    S=S0.copy(); f=[mn.index(m) for m in S.meaning]; l=[C.NM.index(x) for x in S.language]; S['now']=Y[f,l]; t=[]
    for i,j,n in zip(f,l,S.now): e=n if side[i]<0 else int(W.mid[j]==side[i]); p=(1-c[n]) if side[i]<0 else (.9 if e==n else .5); t.append(e if R.random()<p else 1-e)
    S['then']=np.where(np.array(t)==1,'tracked','rival'); rec,LR,_=ratios(S,C.NM,mn); r,d=C.Test(Y,M,can=can,rec=rec,LR=LR).run(seed=s,detail=True); print(share,s,'%.3f %d %.3f'%(r,(side>=0).sum(),d['share'].mean()),flush=True)
