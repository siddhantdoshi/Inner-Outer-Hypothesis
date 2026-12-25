"""How often were two neighbouring language areas in the same state? Rules P1-P6 of note 16, written before the data was opened.
Usage: border_states.py extract GEOJSON  -> data/cliopatria/india.pkl (states that touch our map, as grid masks)
       border_states.py score            -> results/border_states.csv, results/border_states_coverage.csv"""
import sys,os; os.environ.setdefault('NODES','results/list_nodes.csv'); sys.path.insert(0,'code'); import json,pickle,numpy as np,pandas as pd
PERIODS=[(-1500,-500),(-500,-200),(-200,300),(300,700),(700,1200),(1200,1525),(1525,1750),(1750,1900)]; lab=lambda p:'-'.join(f'{abs(y)}{" BCE" if y<0 else ""}' for y in p)
def grid():
    import shaded_maps as S; X,Y,G=S.areas(); k=G>=0; return X[k],Y[k],G[k],S.NM
def inside(x,y,poly):
    """points in a GeoJSON polygon (first ring = outline, others = holes)"""
    from matplotlib.path import Path; q=np.c_[x,y]; m=Path(np.array(poly[0])[:,:2]).contains_points(q)
    for h in poly[1:]: m&=~Path(np.array(h)[:,:2]).contains_points(q)
    return m
def extract(path):
    x,y,g,NM=grid(); B=(x.min(),y.min(),x.max(),y.max()); d=json.load(open(path)); out=[]
    for f in d['features']:
        p,ge=f['properties'],f['geometry']
        if not ge or p['ToYear']<-1500 or p['FromYear']>1900: continue
        P=[ge['coordinates']] if ge['type']=='Polygon' else ge['coordinates'] if ge['type']=='MultiPolygon' else []; m=np.zeros(len(x),bool)
        for poly in P:
            r=np.array(poly[0])[:,:2]
            if r[:,0].max()<B[0] or r[:,0].min()>B[2] or r[:,1].max()<B[1] or r[:,1].min()>B[3]: continue
            m|=inside(x,y,poly)
        if m.any(): out.append(dict(name=p['Name'],type=p.get('Type'),a=int(p['FromYear']),b=int(p['ToYear']),mask=np.packbits(m)))
    pickle.dump((x,y,g,NM,out),open('data/cliopatria/india.pkl','wb')); print(len(d['features']),'records,',len(out),'touch our map between 1500 BCE and 1900,',len({o['name'] for o in out}),'names; types',pd.Series([o['type'] for o in out]).value_counts().to_dict())
def states(o,y,n):
    """single states (no umbrella labels, no relations) in year y: one row of grid points each"""
    s=[np.unpackbits(r['mask'])[:n].astype(bool) for r in o if r['a']<=y<=r['b'] and r['type']=='POLITY' and not r['name'].startswith('(')]; return np.array(s) if s else np.zeros((0,n),bool)
def score():
    from bayes_model import E; x,y,g,NM,o=pickle.load(open('data/cliopatria/india.pkl','rb')); n=len(x); A=np.array([(g==i)/max((g==i).sum(),1) for i in range(len(NM))]); assert (A.sum(1)>.99).all(),[NM[i] for i in np.flatnonzero(A.sum(1)<.99)]; Y=[]; C=[]
    yrs=[t for t in range(-1500,1901,10) if t]
    for t in yrs:
        s=states(o,t,n); c=A@(s.any(0) if len(s) else np.zeros(n)); C.append(c)
        if not len(s): Y.append([np.nan]*len(E)); continue
        u,w=np.unique(s,axis=1,return_inverse=True); w=np.asarray(w).ravel(); p=np.array([np.bincount(w,A[i],u.shape[1]) for i in range(len(NM))]); same=(u.T.astype(int)@u.astype(int)>0).astype(float) # u: which states hold a point; two points match if they share at least one, so overlapping states are not counted twice
        Y.append([(p[i]@same@p[j])/(c[i]*c[j]) if min(c[i],c[j])>=.5 else np.nan for i,j in E])
    Y=np.clip(np.array(Y),0,1); C=np.array(C); yrs=np.array(yrs); R=pd.DataFrame(dict(a=[NM[i] for i,j in E],b=[NM[j] for i,j in E])); K=pd.DataFrame(dict(language=NM))
    for p in PERIODS:
        k=(yrs>=p[0])&(yrs<p[1]+(p[1]==1900)); q=Y[k]; ok=(~np.isnan(q)).mean(0)>=1/3
        with np.errstate(all='ignore'): R[lab(p)]=np.where(ok,np.nanmean(np.where(np.isnan(q),np.nan,q),0),np.nan).round(3)
        K[lab(p)]=C[k].mean(0).round(2)
    G='_areas' if os.environ.get('GRAPH')=='areas' else ''; R.to_csv(f'results/border_states{G}.csv',index=False); K.to_csv('results/border_states_coverage.csv',index=False); return R,K
if __name__=='__main__':
    if sys.argv[1]=='extract': extract(sys.argv[2])
    if sys.argv[1]=='score':
        import warnings; warnings.simplefilter('ignore'); R,K=score(); c=[lab(p) for p in PERIODS]; print('borders with a score, of',len(R),':',R[c].notna().sum().to_dict()); print('average score:',R[c].mean().round(2).to_dict()); print('mean share of land in a recorded state:',K[c].mean().round(2).to_dict()); print(K.to_string(index=False)); print(R.to_string(index=False))
