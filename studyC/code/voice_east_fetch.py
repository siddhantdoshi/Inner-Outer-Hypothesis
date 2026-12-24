import pandas as pd,numpy as np,glob,os,threading,time
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
T=[('Maithili','Samastipur'),('Bhojpuri','Deoria'),('Bajjika','Vaishali'),('Bengali','PaschimMedinipur'),('Odia','Khordha'),('Marathi','Nagpur')]; R=np.random.default_rng(5); jobs=[]
for L,D in T:
    c=pd.read_parquet('data/clean.parquet',columns=['language','district','src_file']); f=c[(c.language==L)&(c.district==D)].src_file.unique(); f=R.permutation(f); G=[]
    for x in f:
        b=x.split('/')[1]; n=pd.read_csv(f'data/hash/{L}/{b[:-8]}_rowgroups.csv').n.values; G+=[(x,int(g),int(n[:g].sum()),D) for g in range(len(n))]
    jobs+=[G[i] for i in R.permutation(len(G))[:11]]
loc=threading.local()
def get(j):
    x,g,off,D=j
    if not hasattr(loc,'fs'): loc.fs=HfFileSystem()
    for t in range(4):
        try:
            with loc.fs.open('datasets/ARTPARK-IISc/Vaani/audio/'+x,'rb',block_size=8*2**20) as h: d=pq.ParquetFile(h).read_row_group(g,columns=['audio','district','gender','pincode','stay(years)','duration']).to_pandas()
            d=d[(d.district==D)&d.duration.between(3,15)]; d['spk']=d.pincode.astype(str)+'|'+d.gender.astype(str)+'|'+d['stay(years)'].astype(str); d=d.groupby('spk').head(4); o=[]
            for i,r in d.iterrows():
                p=f"data/voice_east/{x.replace('/','_')[:-8]}_{g}_{i}.wav"; open(p,'wb').write(r.audio['bytes']); o.append(dict(spk=r.spk,path=p,dist=D,gender=r.gender,rg=f'{x}#{g}'))
            return o
        except Exception as e: er=e; time.sleep(20*(t+1))
    print('fail',j,str(er)[:80],flush=True); return []
with ThreadPoolExecutor(5) as e: r=[y for z in e.map(get,jobs) for y in z]
r=pd.DataFrame(r); r.to_csv('data/voice_east/manifest.csv',index=False); print(r.groupby(['dist','gender']).agg(clips=('path','size'),spk=('spk','nunique')))
