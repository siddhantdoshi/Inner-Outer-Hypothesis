"""How close do people on the two sides of a border live, is the border empty, and which side has more people? Rules N1-N5 of note 16, written before the data was opened.
Usage: border_people.py extract -> data/hyde/india.pkl (people and density around India, one grid per year found in data/hyde/*_pop.zip)
       border_people.py score   -> results/border_people.csv (GRAPH=areas: 75 borders of touching areas, results/border_people_areas.csv)"""
import sys,os; os.environ.setdefault('NODES','results/list_nodes.csv'); sys.path.insert(0,'code'); import glob,pickle,re,zipfile,numpy as np,pandas as pd; from scipy.spatial import cKDTree
PER=['1500 BCE-500 BCE','500 BCE-200 BCE','200 BCE-300','300-700','700-1200','1200-1525','1525-1750','1750-1900']; USE=[[-1000],[-1000,0],[0],[500],[1000],[1400],[1600],[1800]]; R0=6371.
N,S,W0,E0=39.,11.,62.,101. # window with a wide margin round the language areas
def read(a):
    z,n=a
    with zipfile.ZipFile(z).open(n) as f: h=dict(f.readline().decode().split() for _ in range(6)); t=np.fromstring(f.read(),sep=' ',dtype=np.float64).reshape(int(h['nrows']),int(h['ncols']))
    c=float(h['cellsize']); la=float(h['yllcorner'])+c*(t.shape[0]-np.arange(t.shape[0])-.5); lo=float(h['xllcorner'])+c*(np.arange(t.shape[1])+.5); i=(la>S)&(la<N); j=(lo>W0)&(lo<E0); t[t==float(h['NODATA_value'])]=np.nan; return t[np.ix_(i,j)],la[i],lo[j]
def year(n): y,e=re.search(r'_(\d+)(BC|AD)\.asc',n).groups(); return -int(y) if e=='BC' else int(y)
def extract():
    J=[(z,n) for z in sorted(glob.glob('data/hyde/*_pop.zip')) for n in zipfile.ZipFile(z).namelist() if n.startswith(('popc','popd'))]
    from multiprocessing import Pool
    with Pool(4) as P: r=P.map(read,J,chunksize=1)
    D={(n[:4],year(n)):q[0] for (z,n),q in zip(J,r)}; pickle.dump((D,r[0][1],r[0][2]),open('data/hyde/india.pkl','wb')); print('years:',sorted({k[1] for k in D}),'grid',r[0][0].shape)
def xyz(la,lo): a,b=np.radians(la),np.radians(lo); return R0*np.c_[np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)]
chord=lambda km:2*R0*np.sin(km/2/R0)
def load():
    """per land square: area label, position, land area (km2); people per year"""
    import shaded_maps as M; D,la,lo=pickle.load(open('data/hyde/india.pkl','rb')); Y,X=np.meshgrid(la,lo,indexing='ij'); ok=~np.isnan(D['popc',0]); Y,X=Y[ok],X[ok]; gx,gy,G=M.areas(); d,i=cKDTree(np.c_[gx.ravel(),gy.ravel()]).query(np.c_[X,Y]); g=np.where(d<.0849,G.ravel()[i],-1) # .0849 = half the diagonal of the 0.12 degree area grid
    P={y:np.nan_to_num(D['popc',y][ok]) for k,y in D if k=='popc'}; geo=(R0*np.radians(1/12))**2*np.cos(np.radians(Y)); num=sum(P.values()); c=np.stack([np.where(D['popd',y][ok]>0,P[y]/np.where(D['popd',y][ok]>0,D['popd',y][ok],1),np.nan) for y in P]); A=np.where(np.isnan(c).all(0),geo,np.nanmedian(np.where(np.isnan(c).all(0),geo,c),0)); return g,Y,X,A,geo,P,list(M.NM)
def score():
    from bayes_model import E; g,Y,X,A,geo,P,NM=load(); Q=xyz(Y,X); T=[cKDTree(Q[g==i]) for i in range(len(NM))]; near=np.array([t.query(Q)[0] for t in T])<=chord(50); rows=[]; ix=[np.flatnonzero(g==i) for i in range(len(NM))]
    for i,j in E:
        a,b=ix[i],ix[j]; d=2*R0*np.arcsin(np.clip(np.sqrt(((Q[a][:,None]-Q[b][None])**2).sum(-1))/2/R0,0,1)); C={h:.5**(d/h) for h in (25,50,100)}; z=near[i]&near[j]; both=np.r_[a,b]
        for p,U in zip(PER,USE):
            if any(y not in P for y in U): continue
            v=np.mean([P[y] for y in U],0); pa,pb=v[a],v[b]; n={h:pa@c@pb/(pa.sum()*pb.sum()) for h,c in C.items()}; dens=v[both].sum()/A[both].sum(); e=(v[z].sum()/A[z].sum()/dens) if z.any() else np.nan
            rows.append((NM[i],NM[j],p,n[50],n[25],n[100],e,pa.sum()/pb.sum()*n[50],pb.sum()/pa.sum()*n[50],pa.sum(),pb.sum(),v[z].sum()/A[z].sum() if z.any() else np.nan,dens,A[z].sum()))
    t=pd.DataFrame(rows,columns=['a','b','period','nearness','nearness25','nearness100','empty_border','pull_a_on_b','pull_b_on_a','people_a','people_b','density_border','density_areas','border_land_km2']); f='results/border_people'+('_areas' if os.environ.get('GRAPH')=='areas' else '')+'.csv'; t.round({'nearness':5,'nearness25':5,'nearness100':5,'empty_border':3,'pull_a_on_b':5,'pull_b_on_a':5,'people_a':0,'people_b':0,'density_border':2,'density_areas':2,'border_land_km2':0}).to_csv(f,index=False); return t
if __name__=='__main__':
    if sys.argv[1]=='extract': extract()
    else:
        t=score(); print(len(t),'rows,',t.groupby('period').size().iloc[0],'borders'); print(t.groupby('period',sort=False)[['nearness','empty_border','density_border','density_areas']].median().round(3)); w=t.pivot_table(index=['a','b'],columns='period',values='empty_border',sort=False); print(w.round(2).to_string())
