import pandas as pd,numpy as np,re,os,threading,time
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
d=pd.read_parquet('data/clean.parquet',columns=['language','district','iso','speakerID','src_file','file_row','duration','gender','transcript']); d=d[d.language.isin(['Marwari','Rajasthani'])&d.district.isin(['Churu','Nagaur'])&d.duration.between(2,12)]
f=d.assign(a=d.iso.str.contains(r'raṁga .*najara|najara ā'),b=d.iso.str.contains(r'raṁga .*dikhē ?r|dikhēr[ōī]')).groupby('speakerID')[['a','b']].mean(); d=d[~d.speakerID.isin(f[(f.a>.2)|(f.b>.2)].index)]
used=pd.read_csv('audio_check/answer_key.csv').transcript; d=d[~d.transcript.isin(used)]
x=d.assign(w=d.iso.str.split()).explode('w'); x=x[x.w.fillna('').str.fullmatch(r"[^lḷ]*[āiīuūēō][lḷ][āiīuūēō][^lḷ]*")]; x['k']=x.w.str.replace('ḷ','l'); x['stem']=x.k.str.replace(r'[āīōēuṁ]+$','',regex=True)
eng={'kōl','hēl','mōbāil','pēṭrōl','stāil','sāikil','ṭrōl','phul','ḍēlī','bilḍiṁg','ṭēl','bil','hōl','phāil','ṭāil','mil'}; x=x[~x.stem.isin(eng)]
c=x.groupby('stem').speakerID.nunique().sort_values(ascending=False); print(c.head(40).to_dict())
R=np.random.default_rng(12); pick=[]; us=set()
for s in c[c>=4].index[:18]:
    q=x[(x.stem==s)&~x.speakerID.isin(us)].sample(frac=1,random_state=5).drop_duplicates('speakerID').head(2); us|=set(q.speakerID); pick.append(q)
p=pd.concat(pick).head(34); g=pd.read_csv('data/audio_l/manifest.csv'); L=threading.local(); os.makedirs('data/kit3',exist_ok=True)
def get(r):
    a,b=r.src_file.split('/'); cs=np.cumsum(pd.read_csv(f'data/hash/{a}/{b[:-8]}_rowgroups.csv').n.values); G=int(np.searchsorted(cs,r.file_row,side='right')); o=int(r.file_row-(cs[G-1] if G else 0))
    if not hasattr(L,'fs'): L.fs=HfFileSystem()
    for k in range(3):
        try:
            with L.fs.open('datasets/ARTPARK-IISc/Vaani/audio/'+r.src_file,'rb',block_size=8*2**20) as h: by=pq.ParquetFile(h).read_row_group(G,columns=['audio']).column(0)[o].as_py()['bytes']
            q=f'data/kit3/{a}_{b[6:11]}_{r.file_row}.wav'; open(q,'wb').write(by); return dict(path=q,word=r.w,district=r.district,label=r.language,speakerID=r.speakerID,iso=r.iso,kind='raj')
        except Exception as e: time.sleep(10*(k+1))
with ThreadPoolExecutor(5) as e: o=[z for z in e.map(get,list(p.itertuples())) if z]
pd.DataFrame(o).to_csv('data/kit3/raj.csv',index=False); print(len(o),'clips')
