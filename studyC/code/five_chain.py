"""Step 4: do the districts that use a form (share>=30%, 5+ speakers) form one chain (each within 250 km of another)? If not, what lies between the blocks?"""
import pandas as pd,numpy as np
from scipy.sparse.csgraph import connected_components
def km(a,b,c,d): r=np.radians; return 6371*2*np.arcsin(np.sqrt(np.sin((r(c)-r(a))/2)**2+np.cos(r(a))*np.cos(r(c))*np.sin((r(d)-r(b))/2)**2))
d=pd.read_parquet('results/five_map_speakers.parquet'); d=d[d.language!='Hindi']
g=d.groupby(['form','variant','dkey']).agg(s=('share','mean'),n=('share','size'),lat=('lat','median'),lon=('lon','median'),lab=('language',lambda x:x.value_counts().index[0])).reset_index().dropna(); g=g[g.n>=5]
for f,v in [('1/2 is','chh'),('1/2 is','b'),('3/4 participle','l'),('3/4 participle','ṛ'),('5 infinitive/future','b/v'),('8/9 not','nath'),('8/9 not','naikh'),('10 masc -o','ō'),('11 much','ghaṇ'),('13 soil','māṭ'),('15 inside','bhītar'),('16 touch','lāg'),('19 counting','-ṭā/-gō')]:
    x=g[(g.form==f)&(g.variant==v)]; 
    if f.startswith('10'): x=x[~x.lab.isin(['Bengali','Odia','Surjapuri'])]
    y=x[x.s>=(.05 if v in('nath','naikh') else .3)]
    if not len(y): print(f,v,'none'); continue
    la,lo=y.lat.values,y.lon.values; D=km(la[:,None],lo[:,None],la[None],lo[None]); _,c=connected_components(D<250); print(f'\n{f} [{v}] districts with it {len(y)} of {len(x)}; blocks {c.max()+1}')
    for k in range(c.max()+1):
        z=y[c==k]; o=D[c==k][:,c!=k]; print('   block:',len(z),'districts,',z.lab.value_counts().to_dict(),'| nearest other block',round(o.min()) if o.size else '-','km')
