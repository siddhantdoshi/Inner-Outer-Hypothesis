"""Checks on border_terrain.py: (1) every route walked again step by step from the heights; (2) quickest route found again with a separate plain-Python search on hilly borders; (3) made-up flat land; (4) does averaging the heights over larger squares hide the mountains? (5) delay against an all-flat map, detours included.
-> results/border_terrain_check.txt; adds the column slower_than_flat_map to results/border_terrain.csv"""
import sys; sys.path.insert(0,'code'); import heapq,pickle,numpy as np,pandas as pd,multiprocessing as mp,border_terrain as B; from border_terrain import NM,E,FLAT,L
z,la,lo,sea=B.land(); H,W=z.shape; dy=np.radians(la[1]-la[0])*6371; dxs=np.radians(lo[1]-lo[0])*6371*np.cos(np.radians(la)); RT,_,_,_=pickle.load(open('data/etopo/routes.pkl','rb')); t=pd.read_csv('results/border_terrain.csv').iloc[:,:5]; IX={(NM.index(a),NM.index(b)):k for k,(a,b) in enumerate(zip(t.a,t.b))}; PT=[(int(np.abs(la-a).argmin()),int(np.abs(lo-b).argmin())) for a,b in zip(L.lat,L.lon)]
def step(y,x,v,u): d=float(np.hypot((v-y)*dy,(u-x)*dxs[min(y,v)])); return d/(6*np.exp(-3.5*abs((z[v,u]-z[y,x])/1000/d+.05)))
def search(a,b,m=130):
    (y0,x0),(y1,x1)=PT[a],PT[b]; lo_y,hi_y,lo_x,hi_x=max(min(y0,y1)-m,0),min(max(y0,y1)+m,H-1),max(min(x0,x1)-m,0),min(max(x0,x1)+m,W-1); T={(y0,x0):0.}; q=[(0.,y0,x0)]; done=set()
    while q:
        c,y,x=heapq.heappop(q)
        if (y,x)==(y1,x1): return c
        if (y,x) in done: continue
        done.add((y,x))
        for v in range(y-1,y+2):
            for u in range(x-1,x+2):
                if (v,u)==(y,x) or not(lo_y<=v<=hi_y and lo_x<=u<=hi_x) or sea[v,u]: continue
                n=c+step(y,x,v,u)
                if n<T.get((v,u),1e9): T[v,u]=n; heapq.heappush(q,(n,v,u))
def coarse(a):
    k,(i,j)=a; h,w=H//k,W//k; zz=z[:h*k,:w*k].reshape(h,k,w,k).mean((1,3)); ss=sea[:h*k,:w*k].reshape(h,k,w,k).mean((1,3))>.5; l1,l2=la[:h*k].reshape(h,k).mean(1),lo[:w*k].reshape(w,k).mean(1); g,dx,d=B.graph(zz,l1,l2,ss); p=lambda n:int(np.abs(l1-L.lat[n]).argmin()*w+np.abs(l2-L.lon[n]).argmin()); u=B.dijkstra(g,indices=[p(i),p(j)]); g2,_,_=B.graph(zz*0,l1,l2,ss*0>0); f=B.dijkstra(g2,indices=[p(i),p(j)]); return k,(i,j),(u[0,p(j)]+u[1,p(i)])/(f[0,p(j)]+f[1,p(i)])
def s2(a): return a,search(*a)
if __name__=='__main__':
    out=open('results/border_terrain_check.txt','w'); say=lambda *x:(print(*x,flush=True),print(*x,file=out)); e=[]
    for (i,j),(h,km,r) in RT.items(): y,x=np.divmod(np.array(r),W); e.append(abs(sum(step(*q) for q in zip(y[:-1].tolist(),x[:-1].tolist(),y[1:].tolist(),x[1:].tolist()))/h-1))
    say(f'1. {len(RT)} routes walked again: largest difference {max(e):.2%}'); hill=[tuple(E[k]) for k in t.sort_values('slower_than_flat',ascending=False).index if t.route_km[k]<330][:6]; n=lambda i,j:f'{NM[i]}-{NM[j]}'
    big=[(1,q) for q in ()]; HL=[tuple(E[k]) for k in t.sort_values('slower_than_flat',ascending=False).index][:10]+[tuple(E[k]) for k,(a,b) in enumerate(zip(t.a,t.b)) if {a,b} in ({'Malvi','Nimadi'},{'Bundeli','Malvi'},{'Marathi','Nimadi'})]
    with mp.get_context('fork').Pool(6) as P: r2=P.map(s2,[q for a in hill for q in (a,a[::-1])],chunksize=1); r4=P.map(coarse,[(k,q) for k in (2,4,8) for q in HL],chunksize=1)
    say('2. separate search:',', '.join(f'{n(*a)} {c:.2f} h against {RT[a][0]:.2f}' for a,c in r2))
    g,_,_=B.graph(z*0,la,lo,z>1e9); 
    fl=[]
    for (i,j) in E: dY=abs(PT[i][0]-PT[j][0]); dX=abs(PT[i][1]-PT[j][1]); lo_,hi_=sorted((PT[i][0],PT[j][0])); d=np.mean(dxs[lo_:hi_+1]); m=min(dY,dX); fl.append((m*np.hypot(dy,d)+(dY-m)*dy+(dX-m)*d)/FLAT)
    i,j=E[0]; q=B.dijkstra(g,indices=PT[i][0]*W+PT[i][1])[PT[j][0]*W+PT[j][1]]; say(f'3. flat land, {n(i,j)}: search {q:.2f} h, by formula {fl[0]:.2f} h'); t['slower_than_flat_map']=(t.hours/np.array(fl)).round(3); t.to_csv('results/border_terrain.csv',index=False)
    say('4. slower than an all-flat map, heights averaged over about 2 km, 4 km, 7 km, 15 km:'); c={}
    for k,q,v in r4: c.setdefault(q,[]).append(v)
    for q in HL: say(f'   {n(*q)}: {t.slower_than_flat_map[IX[q]]:.2f}, '+', '.join(f'{v:.2f}' for v in c[q]))
    s=t.sort_values('slower_than_flat_map',ascending=False); say('5. slower than an all-flat map, detours included:',', '.join(f'{r.a}-{r.b} {r.slower_than_flat_map:.2f}' for r in s.head(24).itertuples())); say(f'   above 1.05: {(s.slower_than_flat_map>1.05).sum()}, above 1.02: {(s.slower_than_flat_map>1.02).sum()} of 71; rank correlation of hours with straight-line hours {t.hours.corr(pd.Series(fl),method="spearman"):.3f}')
