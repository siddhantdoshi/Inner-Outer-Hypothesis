"""Neighbour graph of Indo-Aryan varieties. Coordinates from Jambu; neighbours = Delaunay triangulation, edges over 650 km removed."""
import duckdb,numpy as np,pandas as pd,os
from scipy.spatial import Delaunay
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES=['Sindhi','Kutchi','Gujarati','Marathi','Konkani','Halbi','Odia','Sambalpuri','Bengali','Assamese','Kamtapuri','Maithili','Magahi','Bhojpuri','Awadhi','Bagheli','Chhattisgarhi','Bundeli','Braj','Kannauji','Haryanvi','Punjabi','Lahnda','Dogri','Kashmiri','Garhwali','Kumaoni','Nepali','Marwari','Mewari','Dhundari','Hadauti','Malvi','Nimadi','Bhili','Ahirani','Khandeshi','Sadri','Angika','Hindi-Urdu']
def km(a,b,c,d): r=np.radians; return 6371*2*np.arcsin(np.sqrt(np.sin((r(c)-r(a))/2)**2+np.cos(r(a))*np.cos(r(c))*np.sin((r(d)-r(b))/2)**2))
def load():
    f=os.environ.get('NODES') or R+'/data/jambu/graph_nodes.csv'
    if not os.path.exists(f):
        c=duckdb.connect(R+'/data/jambu/jambu.db',read_only=True); L=c.sql("select Name,ID,try_cast(Latitude as double) lat,try_cast(Longitude as double) lon,(select count(*) from forms where Language_ID=languages.ID) n from languages").df()
        L=L[L.Name.isin(NAMES)].dropna().sort_values('n',ascending=False).drop_duplicates('Name'); L.to_csv(f,index=False)
    L=pd.read_csv(f).reset_index(drop=True); P=L[['lon','lat']].values; E=set()
    for s in Delaunay(P).simplices:
        for a,b in ((0,1),(1,2),(0,2)): E.add(tuple(sorted((int(s[a]),int(s[b])))))
    E=[(a,b) for a,b in sorted(E) if km(P[a,1],P[a,0],P[b,1],P[b,0])<650]
    ix={n:i for i,n in enumerate(L.Name)}; E=sorted(set(E)|{tuple(sorted((ix[a],ix[b]))) for a,b in (('Marathi','Halbi'),('Marathi','Chhattisgarhi')) if a in ix and b in ix})
    if os.environ.get('OLDGRAPH')!='1': # added 2026-12-24 after the first real run: Assamese was left with no neighbour at all, so it is linked to the nearest language
        for i in set(range(len(L)))-{k for e in E for k in e}: j=min((k for k in range(len(L)) if k!=i),key=lambda k:km(P[i,1],P[i,0],P[k,1],P[k,0])); E=sorted(E+[tuple(sorted((i,j)))])
    if os.environ.get('GRAPH')=='areas': ix={n:i for i,n in enumerate(L.Name)}; E=sorted(tuple(sorted((ix[a],ix[b]))) for a,b in pd.read_csv(R+'/results/list_edges_areas.csv').values) # neighbours = touching areas (graph_areas.py, 2026-12-25)
    return L,E
if __name__=='__main__':
    L,E=load(); print(L.to_string()); print('missing',set(NAMES)-set(L.Name)); print(len(L),'nodes',len(E),'edges'); 
    for i,n in enumerate(L.Name): print(n,'-',', '.join(L.Name[b if a==i else a] for a,b in E if i in(a,b)))
