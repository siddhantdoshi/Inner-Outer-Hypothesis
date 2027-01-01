"""Is the jump of genes_jump.py real, or a poor fit of the smooth curve? -> results/genetics_jump_checks.csv"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,genes_jump as J; d=J.load('genetics_ancestry.csv','steppe','steppe_se'); rows=[]
def curve(d,kind):
    k=J.km(d.lat,d.lon,34.8,72.4).values/1000; x,y=(d.lon.values-77)/5,(d.lat.values-26)/5; c=pd.get_dummies(d.cls).values.astype(float)
    return np.c_[c,{'distance':k[:,None],'distance, curved':np.c_[k,k**2],'distance, curved twice':np.c_[k,k**2,k**3],'a tilted plane':np.c_[x,y],'a curved surface':np.c_[x,y,x*y,x**2,y**2],'slope differs by class':np.c_[c*k[:,None]]}[kind]]
def F_(B,S,n): B=B[:,np.abs(B).sum(0)>0]; H=B@np.linalg.pinv(B); M=np.eye(n)-H; Z=np.stack([s[0] for s in S]).astype(float)@M; q=(Z**2).sum(1); return H,M,Z,q,q>1.5,n-np.linalg.matrix_rank(B)-1
def run(nm,d,kind):
    d=d.reset_index(drop=True); S=J.steps(d); F=F_(curve(d,kind),S,len(d)); v=d.v.values; t,i,b=J.best(v,F); N=J.shuffled(v,d.cls.values,F,500); p=(1+(N>=t).sum())/501
    # neighbours resemble each other for many reasons: smooth random maps with the real range of likeness
    r=F[1]@v; D=np.array([J.km(d.lat,d.lon,a,o) for a,o in zip(d.lat,d.lon)]); q=np.outer(r,r); g=~np.eye(len(d),dtype=bool); near=q[g&(D<150)].mean()/r.var(); far=q[g&(D>150)&(D<400)].mean()/r.var(); s=max(min(near,.9),0); K=s*np.exp(-D/250)+(1-s)*np.eye(len(d)); L=np.linalg.cholesky(K+1e-9*np.eye(len(d))); N2=np.array([J.best(F[0]@v+r.std()*L@J.R.standard_normal(len(d)),F)[0] for _ in range(500)]); p2=(1+(N2>=t).sum())/501
    rows.append(dict(groups=nm,n=len(d),smooth_part=kind,best_line=S[i][1],jump_inside=round(b,1),chance_shuffled=round(p,3),likeness_of_neighbours=round(near,2),chance_smooth_random_maps=round(p2,3)))
pk=~d.group.isin(['Kalash','Pathan'])
for kind in('distance','distance, curved','distance, curved twice','a tilted plane','a curved surface','slope differs by class'): run('all',d,kind)
for kind in('distance','distance, curved','a curved surface'): run('without the two groups from Pakistan',d[pk],kind)
run('castes only, without Pakistan',d[pk&d.cls.isin(['high','middle','low'])],'distance, curved'); run('castes only, without Pakistan',d[pk&d.cls.isin(['high','middle','low'])],'a curved surface')
o=pd.DataFrame(rows); print(o.to_string()); o.to_csv('results/genetics_jump_checks.csv',index=False)
# one fixed, interpretable look: the north-west plains and hills against the Ganges plain, same class
