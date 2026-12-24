import pandas as pd,numpy as np,re,os,threading,time,sys
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
Vw='aāiīuūēō'; d=pd.read_parquet('data/clean.parquet',columns=['language','district','iso','speakerID','src_file','file_row','duration','gender','transcript']); d=d[d.language.isin(['Marathi','Gujarati'])&d.duration.between(2,14)]
T=[]
for L,c in (('Marathi','mar_Deva'),('Gujarati','guj_Gujr')):
    s=pd.read_parquet(f'data/std/{c}.parquet').groupby('w').docs.sum(); ok={}
    for w,n in s[s>=50].items():
        m=[i for i,x in enumerate(w) if x in 'lḷ']
        if len(m)!=1 or not (0<m[0]<len(w)-1) or w[m[0]-1] not in Vw or w[m[0]+1] not in Vw or len(w)<3: continue
        i=m[0]; tw=w[:i]+('ḷ' if w[i]=='l' else 'l')+w[i+1:]
        if s.get(tw,0)<.05*n: ok[w]=w[i]
    x=d[d.language==L]; x=x.assign(w=x.iso.str.split()).explode('w'); x=x[x.w.isin(ok)]; x['y']=x.w.map(ok); x['ctx']=x.w.map(lambda w:(lambda i:w[i-1]+'_'+w[i+1])(re.search('[lḷ]',w).start())); T.append(x); print(L,x.y.value_counts().to_dict(),{k:g.w.value_counts().head(12).to_dict() for k,g in x.groupby('y')},flush=True)
t=pd.concat(T); rg=[]
B={}
for f in t.src_file.unique(): a,b=f.split('/'); B[f]=np.cumsum(pd.read_csv(f'data/hash/{a}/{b[:-8]}_rowgroups.csv').n.values)
t['g']=[int(np.searchsorted(B[f],r,side='right')) for f,r in zip(t.src_file,t.file_row)]; t['off']=[int(r-(B[f][g-1] if g else 0)) for f,r,g in zip(t.src_file,t.file_row,t.g)]
R=np.random.default_rng(2); J=[]
for L,x in t.groupby('language'):
    q=x.groupby(['src_file','g']).y.agg(a=lambda s:(s=='ḷ').sum(),b=lambda s:(s=='l').sum()); q['s']=np.minimum(q.a,8)+np.minimum(q.b,8)+R.random(len(q))*.5; q['n']=x.groupby(['src_file','g']).speakerID.nunique(); J+=[(L,*i) for i in q.sort_values('s',ascending=False).head(26).index]
os.makedirs('data/audio_l',exist_ok=True); loc=threading.local()
def get(j):
    L,f,g=j; x=t[(t.src_file==f)&(t.g==g)]
    if not hasattr(loc,'fs'): loc.fs=HfFileSystem()
    for k in range(4):
        try:
            with loc.fs.open('datasets/ARTPARK-IISc/Vaani/audio/'+f,'rb',block_size=8*2**20) as h: au=pq.ParquetFile(h).read_row_group(g,columns=['audio']).column(0)
            o=[]
            for r in x.drop_duplicates('file_row').itertuples():
                p=f"data/audio_l/{f.replace('/','_')[:-8]}_{r.file_row}.wav"; open(p,'wb').write(au[r.off].as_py()['bytes']); o.append(dict(path=p,language=L,district=r.district,speakerID=r.speakerID,gender=r.gender,iso=r.iso))
            return o
        except Exception as e: er=e; time.sleep(15*(k+1))
    print('fail',j,str(er)[:80]); return []
with ThreadPoolExecutor(6) as e: o=[y for z in e.map(get,J) for y in z]
o=pd.DataFrame(o); o.to_csv('data/audio_l/manifest.csv',index=False); print(o.groupby('language').agg(clips=('path','size'),spk=('speakerID','nunique'),districts=('district','nunique')))
t[['w','y']].drop_duplicates().to_csv('data/audio_l/words.csv',index=False)
