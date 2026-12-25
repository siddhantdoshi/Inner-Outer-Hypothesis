"""Sensitivity: the 'Hindi-Urdu' column of List A is Grierson's VERNACULAR Hindostani of the upper Doab (bappu te, tale). Swap in his literary columns and rerun. Usage: centre_hindi.py show | COLUMN"""
import sys; sys.path.insert(0,'code'); import duckdb,numpy as np,pandas as pd,list_columns as LC,list_a_load as LL
from list_a_build import cells,state
def column(c): LC.COL['Hindi-Urdu']=c; LL.COL=LC.COL; q=LL.load(); return q
a=pd.read_csv('results/list_a_matrix.csv')
def new(c): q=column(c); return [state(cells(q,m),w,'Hindi-Urdu') for m,w in zip(a.meaning,a.word)],q
if sys.argv[1]=='lib': pass
elif sys.argv[1]=='show':
    con=duckdb.connect('data/jambu/jambu.db',read_only=True); cols=con.sql("select regexp_extract(Source,'form ([^\\]]*?)-\\d+_',1) col,count(*) n from forms where Source like 'grierson-lsi1928%' group by 1").df(); h=cols[cols.col.str.contains('HIND|URDU|DAKH|DELHI')]; print(h.to_string(index=False)); base,_=new('VERNACULARHINDOSTANI'); print('rebuild matches the matrix:',base==a['Hindi-Urdu'].tolist())
    for c in h.col:
        s,q=new(c)
        if sum(v>=0 for v in s)>30: print(c,'known',sum(v>=0 for v in s),'| differs:',', '.join(f"{m} {o}->{n}" for m,o,n in zip(a.meaning,a['Hindi-Urdu'],s) if o!=n),'| from:',q[(q.v=='Hindi-Urdu')&(q.k==64)].form.tolist(),'down:',q[(q.v=='Hindi-Urdu')&(q.k==106)].form.tolist())
else:
    s,_=new(sys.argv[1]); import centre_model as C,real_test as T,bayes_masked as K; X,M,_=T.data('A'); JC=K.ordinary(*T.data('C')[:2])[1]; s=np.array(s); i=C.HI; X=X.copy(); M=M.copy(); X[:,i]=(s==1); M[:,i]=(s>=0); D=pd.read_csv('results/old_stage_words.csv'); old=(D.stage!='later').values
    for n,can in (('all forms',np.ones(62,bool)),('young barred',old)):
        for off in (True,False):
            t=C.Test(X,M,off=off,can=can); print(sys.argv[1],n,'no centre' if off else 'with centre','own',' '.join('x%.3g'%10**t.run(seed=q) for q in (1,2)),'| other list',' '.join('x%.3g'%10**t.run(J=JC,seed=q,final=(2500,70)) for q in (1,2)),'| equal',' '.join('x%.3g'%10**t.run(J=np.ones(75),seed=q,final=(2500,70)) for q in (1,2)),flush=True)
