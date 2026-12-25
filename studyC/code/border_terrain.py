"""How long is the quickest walk between two neighbouring language points, and how much slower is it than flat ground? Rules T1-T4 of note 16. Usage: border_terrain.py -> results/border_terrain.csv, data/etopo/routes.pkl"""
import sys,os; os.environ.setdefault('NODES','results/list_nodes.csv'); sys.path.insert(0,'code'); import pickle,numpy as np,pandas as pd,multiprocessing as mp; from scipy.io import netcdf_file; from scipy.ndimage import label; from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
from bayes_model import L,E; NM=list(L.Name); FLAT=6*np.exp(-3.5*.05)
def land():
    f=netcdf_file('data/etopo/etopo2022_60s_southasia.nc','r',mmap=False); z=f.variables['z'][:].astype(float); la=f.variables['latitude'][:].astype(float); lo=f.variables['longitude'][:].astype(float); k,_=label(z<0,np.ones((3,3))); sea=k==k[np.abs(la-15).argmin(),np.abs(lo-68).argmin()]; b=k[np.abs(la-15).argmin(),np.abs(lo-88).argmin()]; return z,la,lo,sea|(k==b) # Arabian Sea and Bay of Bengal
def speed(s): return 6*np.exp(-3.5*np.abs(s+.05)) # km/h, Tobler; s = rise over run
def graph(z,la,lo,sea):
    H,W=z.shape; ix=np.arange(H*W).reshape(H,W); dy=np.radians(la[1]-la[0])*6371; dx=np.radians(lo[1]-lo[0])*6371*np.cos(np.radians(la)); I,J,T,D=[],[],[],[]
    for a,b in ((0,1),(1,0),(1,1),(1,-1)):
        r0=slice(0,H-a); r1=slice(a,H); c0=slice(max(0,-b),W-max(0,b)); c1=slice(max(0,b),W-max(0,-b)); d=np.hypot(a*dy,b*dx[r0])[:,None]*np.ones((1,W-abs(b))); ok=~(sea[r0,c0]|sea[r1,c1]); s=(z[r1,c1]-z[r0,c0])/1000/d; u,v=ix[r0,c0][ok],ix[r1,c1][ok]; I+=[u,v]; J+=[v,u]; T+=[(d/speed(s))[ok],(d/speed(-s))[ok]]; D+=[d[ok],d[ok]]
    I,J=np.concatenate(I).astype(np.int32),np.concatenate(J).astype(np.int32); return csr_matrix((np.concatenate(T).astype(np.float32),(I,J)),shape=(H*W,)*2),dx,dy
def walk(i):
    """times from language i to its neighbours, with the route"""
    t,p=dijkstra(G,indices=PT[i],return_predecessors=True); out={}
    for a,b in E:
        if i not in (a,b): continue
        j=b if a==i else a; r=[PT[j]]
        if not np.isfinite(t[PT[j]]): out[i,j]=(np.nan,np.nan,[]); continue
        while r[-1]!=PT[i]: r.append(p[r[-1]])
        r=np.array(r[::-1]); y,x=np.divmod(r,W); km=np.hypot(np.diff(y)*dy,np.diff(x)*dx[np.minimum(y[1:],y[:-1])]).sum(); out[i,j]=(float(t[PT[j]]),float(km),r)
    return out
if __name__=='__main__':
    z,la,lo,sea=land(); H,W=z.shape; G,dx,dy=graph(z,la,lo,sea); PT=[int(np.abs(la-a).argmin()*W+np.abs(lo-b).argmin()) for a,b in zip(L.lat,L.lon)]; bad=[NM[i] for i in range(len(NM)) if sea.ravel()[PT[i]]]; print('points in the sea:',bad,'; land cells',int((~sea).sum()))
    R={}; 
    with mp.get_context('fork').Pool(6) as P:
        for o in P.imap_unordered(walk,range(len(NM))): R.update(o)
    rows=[]
    for a,b in E: (t1,k1,_),(t2,k2,_)=R[a,b],R[b,a]; f=(k1+k2)/2/FLAT; rows.append((NM[a],NM[b],round((t1+t2)/2,1),round((k1+k2)/2),round((t1+t2)/2/f,3)))
    d=pd.DataFrame(rows,columns=['a','b','hours','route_km','slower_than_flat']); d.to_csv('results/border_terrain.csv',index=False); pickle.dump((R,W,la,lo),open('data/etopo/routes.pkl','wb')); print(d.sort_values('slower_than_flat',ascending=False).to_string(index=False))
