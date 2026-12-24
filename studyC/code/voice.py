import pandas as pd,numpy as np,os,sys,threading
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
d=pd.read_parquet('data/clean.parquet',columns=['language','dkey','iso','speakerID','gender','src_file','file_row','duration'])
d=d[d.dkey.isin(['Rajasthan|Churu','Rajasthan|Nagaur'])&(d.language!='Hindi')].copy()
d['f1']=d.iso.str.contains(r'raṁga .*najara|najara ā'); d['f2']=d.iso.str.contains(r'raṁga .*dikhē ?r|dikhēr[ōī]')
s=d.groupby('speakerID').agg(n=('f1','size'),f1=('f1','mean'),f2=('f2','mean'),lab=('language',lambda x:x.mode()[0]),g=('gender','first')); s=s[s.n>=8]
fem=s[(s.g=='Female')&(s.lab=='Rajasthani')]
sets={'stock1':fem[fem.f1>.2],'stock2':fem[(fem.f2>.2)&(fem.f1<=.2)],'control':fem[(fem.f1<.03)&(fem.f2<.03)]}
sets['control']=sets['control'].sample(min(30,len(sets['control'])),random_state=1); print({k:len(v) for k,v in sets.items()},flush=True)
jobs=[(k,i) for k,v in sets.items() for i in v.index[:30]]; os.makedirs('data/voice',exist_ok=True); L=threading.local()
def get(j):
    k,sp=j; x=d[(d.speakerID==sp)&d.duration.between(3,15)]; best=None
    for f,y in x.groupby('src_file'):
        a,b=f.split('/'); c=np.cumsum(pd.read_csv(f'data/hash/{a}/{b[:-8]}_rowgroups.csv').n.values); g=np.searchsorted(c,y.file_row,side='right'); r=np.bincount(g).argmax(); m=(g==r).sum()
        if best is None or m>best[0]: best=(m,f,int(r),[int(v-(c[r-1] if r else 0)) for v in y.file_row[g==r]][:6])
    if best is None: return []
    if not hasattr(L,'fs'): L.fs=HfFileSystem()
    for t in range(4):
        try:
            with L.fs.open('datasets/ARTPARK-IISc/Vaani/audio/'+best[1],'rb',block_size=8*2**20) as h: au=pq.ParquetFile(h).read_row_group(best[2],columns=['audio']).column(0)
            out=[]
            for q in best[3]:
                p=f"data/voice/{abs(hash((sp,q)))}.wav"; open(p,'wb').write(au[q].as_py()['bytes']); out.append(dict(set=k,spk=sp,path=p,src=best[1]))
            return out
        except Exception as e:
            import time; time.sleep(20*(t+1)); er=e
    print('fail',sp,str(er)[:100],flush=True); return []
with ThreadPoolExecutor(5) as e: r=[x for y in e.map(get,jobs) for x in y]
r=pd.DataFrame(r); r.to_csv('data/voice/manifest.csv',index=False); print(r.groupby('set').agg(clips=('path','size'),spk=('spk','nunique')))
