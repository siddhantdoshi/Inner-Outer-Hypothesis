"""Dates without a centre: do the dates alone bring the readings together? Usage: centre_dates_alone.py own|other|equal"""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,bayes_masked as K,numpy as np,pandas as pd
X,M,_=T.data('A'); can=(pd.read_csv('results/old_stage_words.csv').stage!='later').values; J={'own':None,'other':K.ordinary(*T.data('C')[:2])[1],'equal':np.ones(75)}[sys.argv[1]]
print('no centre, young forms barred, borders',sys.argv[1],' '.join('x%.3g'%10**C.Test(X,M,off=True,can=can).run(J=J,seed=q,final=(3000,80)) for q in (1,2,3)))
