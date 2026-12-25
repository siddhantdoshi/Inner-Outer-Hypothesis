"""Rules D3 and D6. Usage: centre_dates.py young FIRST LAST  (odds of the young forms alone against random sets of the same size; seed -1 = the real young forms, -2 = the old ones of the same number, drawn from old only)
centre_dates.py final  (forms without a record before 1000 CE cannot count as carried; older-stage records enter as a chance)"""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,bayes_masked as K,numpy as np,pandas as pd; from old_change import records,ratios
X,M,nm=T.data('A'); a=pd.read_csv('results/list_a_matrix.csv'); D=pd.read_csv('results/old_stage_words.csv').set_index('meaning'); st=np.array([D.stage[m] for m in a.meaning]); assert len(st)==len(X); JC=K.ordinary(*T.data('C')[:2])[1]; one=np.ones(75)
if sys.argv[1]=='young':
    y=np.flatnonzero(st=='later'); o=np.flatnonzero((st=='Sanskrit')|(st=='Prakrit'))
    for s in range(int(sys.argv[2]),int(sys.argv[3])):
        R=np.random.default_rng(s+100); i=y if s==-1 else R.choice(len(X),len(y),replace=False); t=C.Test(X[i],M[i]); print('young' if s==-1 else 'random',s,'%.3f %.3f'%(t.run(J=JC,seed=s+5),t.run(J=one,seed=s+5)),flush=True)
else:
    rec,LR,c=ratios(records(),C.NM,list(a.meaning)); print('chance that a language changed its word since the older record: had it now %.2f, lacks it now %.2f; forms with a usable record: %d'%(c[1],c[0],(rec[:,0]>=0).sum()))
    sets={'all forms may be carried':np.ones(len(X),bool),'not the young ones':st!='later','only Sanskrit or Prakrit':(st=='Sanskrit')|(st=='Prakrit')}
    for n,can in sets.items():
        for q,(r,l) in {'dates only':(None,None),'dates and older stages':(rec,LR)}.items():
            if len(sys.argv)>2 and sys.argv[2]!=q.split()[-1]: continue
            t=C.Test(X,M,can=can,rec=r,LR=l); v=[]
            for b,J in (('own',None),('other list',JC),('equal',one)): z=[t.run(J=J,seed=k,detail=True) for k in (1,2)]; v.append(b+' '+' '.join('x%.3g'%10**e[0] for e in z)+' (share 95%% below %.2f)'%np.quantile(np.concatenate([e[1]['share'] for e in z]),.95))
            print(f'{n} ({can.sum()}), {q}: '+' | '.join(v),flush=True)
