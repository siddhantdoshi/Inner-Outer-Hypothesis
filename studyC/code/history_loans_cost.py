"""What does allowing for many late loans cost? Networks taught with loans in up to 60% of the words against networks taught with at most 10%, same number of histories, judged on the same held-back histories."""
import sys; sys.path.insert(0,'code'); import numpy as np,history_words as H,history_frozen as F
X,y=H.load(1_000_000,1_100_000,keys='Xy',kind='w5'); late=y[:,15]; J=np.arange(len(X))>=.7*len(X); low=np.flatnonzero(~J&(late<=.1)); g=np.random.default_rng(0); every=g.choice(np.flatnonzero(~J),len(low),False); print('histories to learn from',len(low),'; with many loans in the first set',f'{(late[every]>.1).mean():.0%}')
S={'many loans allowed':[F.teach(X[every],y[every,1],s) for s in range(3)],'few loans':[F.teach(X[low],y[low,1],s) for s in range(3)]}
for nm,m in (('judged where loans are few',J&(late<=.1)),('judged where loans are 10-30%',J&(late>.1)&(late<=.3)),('judged where loans are 30-60%',J&(late>.3))):
    print(nm,m.sum())
    for k,s in S.items(): H.tell(k,F.score(s,X[m]),y[m])
