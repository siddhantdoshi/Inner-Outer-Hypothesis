"""How much hangs on 'from' (se) and 'down' (nice)? Bars chosen forms from being carried. Borders from the other list."""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,bayes_masked as K,numpy as np,pandas as pd
X,M,_=T.data('A'); D=pd.read_csv('results/old_stage_words.csv'); y=(D.stage=='later').values; JC=K.ordinary(*T.data('C')[:2])[1]; m=D.meaning.values
for n,bar in (('nothing',np.zeros(62,bool)),('only "from"',m=='from a father'),('only "down"',m=='down'),('both',np.isin(m,['from a father','down'])),('all young except "down"',y&(m!='down')),('all young except "from"',y&(m!='from a father')),('all young',y)):
    t=C.Test(X,M,can=~bar); print('barred:',n,' '.join('x%.3g'%10**t.run(J=JC,seed=q,final=(2500,70)) for q in (1,2)),flush=True)
