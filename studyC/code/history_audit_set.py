"""The final classifier on the histories an independent auditor made (seeds 20000 on, generator history_worlds.py), beside the auditor's per-meaning scorer and the older scorers. history_audit_set.py FOLDER"""
import sys,os; sys.path.insert(0,'code'); import numpy as np,pandas as pd,pickle; import history_final as HF; from history_wide import pairs,net
A=sys.argv[1]; M=pd.read_pickle('data/word_masks.pkl'); S=pickle.load(open('data/final_net.pkl','rb')); R={}
for k in ('one','two3','two6','loans'):
    h=pd.read_pickle(f'{A}/{k}.pkl'); d=pd.concat([pd.read_csv(f'{A}/{x}_{k}.csv') for x in 'vc' if os.path.exists(f'{A}/{x}_{k}.csv')])[['seed','base','nb','pm25']].set_index('seed'); X=np.array([pairs(q[3],q[4],M['borders'],M['test']) for q in h]); t=pd.DataFrame(dict(seed=[q[2] for q in h],final=HF.score(S,X),first=net('data/net.pt')(X))).set_index('seed'); R[k]=d.join(t,how='inner'); print(k,len(R[k]),end='; ')
print(); g=np.random.default_rng(0); auc=lambda a,b:((a[:,None]>b[None])+.5*(a[:,None]==b[None])).mean()
def lr(X,y,l=1.):
    X=np.c_[np.ones(len(X)),X]; b=np.zeros(X.shape[1])
    for _ in range(40): p=1/(1+np.exp(-X@b)); b+=np.linalg.solve((X*(p*(1-p))[:,None]).T@X+l*np.eye(len(b)),X.T@(y-p)-l*b)
    return b
o=R['one']; mu,sd=pd.concat(R.values()).mean(),pd.concat(R.values()).std(); z=lambda d:((d-mu)/sd)[['final','pm25']].values; both={k:np.zeros(len(R[k])) for k in R}; fo={k:g.integers(0,5,len(R[k])) for k in R}
for f in range(5): # each history judged by weights learnt without it
    tr=[(z(R[k])[fo[k]!=f],float(k!='one')) for k in ('one','two3','two6')]; w=lr(np.concatenate([a for a,_ in tr]),np.concatenate([np.full(len(a),y) for a,y in tr]))
    for k in R: both[k][fo[k]==f]=(np.c_[np.ones((fo[k]==f).sum()),z(R[k])[fo[k]==f]]@w)
for k in R: R[k]['final + per meaning']=both[k]
for nm,c in (('word tracing','base'),('neighbours today','nb'),('per meaning','pm25'),('first classifier','first'),('final classifier','final'),('final + per meaning',)*2):
    s=f'{nm:20s}'
    for k in ('two6','two3','loans'):
        a,b=R[k][c].values,R['one'][c].values; B=[(auc(x:=g.choice(a,len(a)),y:=g.choice(b,len(b))),(x>np.quantile(y,.95)).mean()) for _ in range(300)]; q=np.quantile(B,[.05,.95],0); s+=f' | {k} rank {auc(a,b):.2f} ({q[0,0]:.2f}-{q[1,0]:.2f}), past 5% {(a>np.quantile(b,.95)).mean():.0%} ({q[0,1]:.0%}-{q[1,1]:.0%})'
    print(s)
print('final classifier over 20 to 1:',{k:f"{(R[k].final>3).mean():.0%}" for k in R})
