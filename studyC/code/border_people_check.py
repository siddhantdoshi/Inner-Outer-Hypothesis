"""Checks on border_people.py. Usage: border_people_check.py pattern | scores -> results/border_people_check_pattern.txt, results/border_people_check_scores.txt
pattern: does HYDE give each year its own map of India, or one map multiplied by a different total?
scores:  nearness and empty border again with separate code (random people drawn one by one; plain haversine distances to every square)"""
import sys; sys.path.insert(0,'code'); import os,numpy as np,pandas as pd,border_people as B
what=sys.argv[1]; out=open(f'results/border_people_check_{what}.txt','w'); say=lambda *x:(print(*x),print(*x,file=out)); g,Y,X,A,geo,P,NM=B.load(); ys=sorted(P); IN=g>=0
if what=='pattern':
    say('squares inside language areas:',int(IN.sum()),'; land area used / geometric, 5th-95th percentile:',np.percentile(A[IN]/geo[IN],[5,50,95]).round(3)); say('people inside our areas, millions:',{y:round(P[y][IN].sum()/1e6,1) for y in ys})
    for y in ys:
        k=IN&(P[1600]>1)&(P[y]>1); r=P[y][k]/P[1600][k]; v,n=np.unique(r.round(3),return_counts=True); o=np.argsort(-n)[:5]; say(f'{y}: people / people in 1600, most common ratios:',', '.join(f'{v[i]} in {n[i]/k.sum():.0%}' for i in o),f'; correlation of the two maps (log) {np.corrcoef(np.log(P[y][k]),np.log(P[1600][k]))[0,1]:.4f}')
    say('\nshare of all people in our areas, %:'); sh=pd.DataFrame({y:[100*P[y][g==i].sum()/P[y][IN].sum() for i in range(len(NM))] for y in ys},index=NM); say(sh.round(1).to_string())
    k=IN&(P[1600]>1)&(P[-1000]>1); r=(P[-1000][k]/P[1600][k]); say('\nwhere each ratio (1000 BCE / 1600) sits: median ratio and middle 90% per language area'); 
    for i in range(len(NM)): q=r[g[k]==i]; say(f'   {NM[i]}: {np.median(q):.4f} ({np.percentile(q,5):.4f} to {np.percentile(q,95):.4f})')
else:
    from bayes_model import E
    t=pd.read_csv('results/border_people'+('_areas' if os.environ.get('GRAPH')=='areas' else '')+'.csv'); rng=np.random.default_rng(1); h=lambda a,b,c,d:6371*2*np.arcsin(np.sqrt(np.sin(np.radians(c-a)/2)**2+np.cos(np.radians(a))*np.cos(np.radians(c))*np.sin(np.radians(d-b)/2)**2)); near={}
    def close(i):
        if i not in near:
            a=np.flatnonzero(g==i); m=np.full(len(Y),1e9)
            w=np.flatnonzero((np.abs(Y-Y[a].mean())<12)&(np.abs(X-X[a].mean())<14))
            for s in np.array_split(a,max(1,len(a)//150)): m[w]=np.minimum(m[w],h(Y[w][:,None],X[w][:,None],Y[s][None],X[s][None]).min(1))
            near[i]=m<=50
        return near[i]
    d1=[];d2=[];se=[]
    for i,j in E[::3]:
        for y,p in ((-1000,B.PER[0]),(1800,B.PER[-1])):
            r=t[(t.a==NM[i])&(t.b==NM[j])&(t.period==p)].iloc[0]; a,b=np.flatnonzero(g==i),np.flatnonzero(g==j); n=400000; s=rng.choice(a,n,p=P[y][a]/P[y][a].sum()); u=rng.choice(b,n,p=P[y][b]/P[y][b].sum()); c=.5**(h(Y[s],X[s],Y[u],X[u])/50); d1.append(c.mean()-r.nearness); se.append(c.std()/n**.5)
            z=close(i)&close(j)
            if z.any(): D=lambda k:P[y][k].sum()/A[k].sum(); d2.append(D(z)/D((g==i)|(g==j))-r.empty_border)
    d1,se=np.array(d1),np.array(se); say(f'nearness, {len(d1)} border-years, {n:,} random pairs each: largest difference {np.abs(d1).max():.5f}, or {np.abs(d1/np.hypot(se,3e-6)).max():.1f} standard errors; typical {np.sqrt(np.mean((d1/np.hypot(se,3e-6))**2)):.2f}'); say(f'empty border, {len(d2)} border-years: largest difference {np.abs(d2).max():.4f}')
