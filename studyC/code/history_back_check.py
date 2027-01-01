"""Do histories traced backwards (history_back.py) match those played forwards (history_v2.py)? Every stress case, moved languages, bursts, slow words with their own rate. Each setting: forwards twice and backwards once.   -> results/back_check.csv"""
import sys,time; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,history_v2 as N,history_back as B,history_real as Q; from history_real import iu
I,J=iu; n=2500; R=np.random.default_rng(11); rows=[]; tm=[0,0]; cases=[('kingdoms and bursts',dict(p_king=.75,p_wave=1.))]*6+[('moved languages',dict(p_king=.75,p_wave=.5))]*8+[(k,dict(force=v)) for k,v in N.CASES.items() for _ in range(2)]
def pic(r):
    x,sn,_,_=r; E=N.same(x); u=E.mean(1); k=[len(np.unique(w)) for w in x[:1500]]; one=[(np.unique(w,return_counts=True)[1]==1).sum() for w in x[:1500]]; old=sn[10]; b=E[:2480].reshape(-1,62,465).mean(1) # 62 words at a time, about the size of a real word set
    return dict(pairs=E.mean(0),second=(x[:,:,0]!=x[:,:,1]).mean(0),early=(old[:,I]==old[:,J]).mean(0),kept=(old==x[:,:,0]).mean(0),words=np.quantile(u,[.1,.25,.5,.75,.9]),forms=np.array([np.mean(k)/10,np.std(k)/10,np.mean(one)/10]),wander=b.std(0))
for i,(nm,kw) in enumerate(cases):
    while True:
        c=N.config(R,**kw)
        if nm!='moved languages' or c['mv']: break
    t=R.uniform(.2,.9)*(i%2); a,s,tidy=(1.,1.,1.) if i%3 else (.2,.5,.5); p=[]
    for f in(N.run,N.run,B.run): q=time.process_time(); p.append(pic(f(R,c,n,s,t,(10,24),a_new=a,tidy=tidy))); tm[f is B.run]+=time.process_time()-q
    for k in p[0]: rows.append(dict(case=nm,figure=k,old_old=np.abs(p[0][k]-p[1][k]).mean(),old_new=(np.abs(p[0][k]-p[2][k]).mean()+np.abs(p[1][k]-p[2][k]).mean())/2,shift=((p[0][k]+p[1][k])/2-p[2][k]).mean(),worst=np.abs((p[0][k]+p[1][k])/2-p[2][k]).max(),worst_old=np.abs(p[0][k]-p[1][k]).max()))
o=pd.DataFrame(rows); o.to_csv('results/back_check.csv',index=False); g=o.groupby('figure')[['old_old','old_new','shift','worst','worst_old']].mean(); g['shift_z']=o.groupby('figure')['shift'].apply(lambda x:x.mean()/(x.std()/np.sqrt(len(x)))); print(g.round(4).to_string()); print(o[o.figure=='pairs'].groupby('case')[['old_old','old_new','shift']].mean().round(4).to_string()); print('time',round(tm[0]/2,1),round(tm[1],1))
