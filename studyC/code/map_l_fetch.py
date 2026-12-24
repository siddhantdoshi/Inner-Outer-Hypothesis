import pandas as pd,numpy as np,re,os,threading,time
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
d=pd.read_parquet('data/clean.parquet',columns=['language','state','district','iso','speakerID','src_file','file_row','duration','gender','transcript','lon']); d=d[d.duration.between(1.5,12)]
f=d[d.state=='Rajasthan']; f=f.assign(a=f.iso.str.contains(r'raṁga .*najara|najara ā'),b=f.iso.str.contains(r'raṁga .*dikhē ?r|dikhēr[ōī]')).groupby('speakerID')[['a','b']].mean(); d=d[~d.speakerID.isin(f[(f.a>.2)|(f.b>.2)].index)]
v=pd.read_csv('results/standard_filter.csv'); loc=set(v[v.verdict=='local'].speakerID); S=d.state.str.replace(' ','')
G={'Rajasthan (Marwari)':d.language.eq('Marwari')&S.eq('Rajasthan'),'Rajasthan (Rajasthani)':d.language.eq('Rajasthani')&S.eq('Rajasthan'),'Rajasthan (Hindi label: Jaipur, Bikaner)':d.language.eq('Hindi')&d.district.isin(['Jaipur','Bikaner']),'Haryana':S.eq('Haryana')&d.language.isin(['Hindi','Haryanvi']),'Punjab':S.eq('Punjab')&d.language.eq('Punjabi'),'Western UP':S.eq('UttarPradesh')&(d.lon<79.2)&d.language.isin(['Hindi','Khariboli']),'Chhattisgarhi':d.language.eq('Chhattisgarhi'),'Halbi (Bastar)':d.language.eq('Halbi'),'Konkani':d.language.eq('Konkani'),'Odia':d.language.eq('Odia'),'Bengali':d.language.eq('Bengali'),'Bhojpuri':d.language.eq('Bhojpuri')}
T={'black':r'kā[lḷ](?:ā|ō|ī|ē|uṁ|yā|īyā)','yellow':r'(?:pī|piva)[lḷ](?:ā|ō|ī|ē|uṁ|yā)','cloud':r'(?:b|v)āda[lḷ](?:a|ō|ē|ōṁ|āṁ|ī)','blue':r'nī[lḷ](?:ā|ō|ī|ē|uṁ|yā|a)','plain':r'khālī|gulābī|khulā|khulē|khulī|pahalā|pahalī|pahalē|pahilā|thailā|thailī|thailē|bōlā|bōlī|bōlē|nikalā|nikālā|philhāla|phūlōṁ|galī|gilāsa'}
O={'black':r'kaḷā','yellow':r'haḷadi(?:ā|ẏā)','blue':r'nīḷa|nēḷi|nīḷā','plain':r'bhalā|nālī|nāli|pilā|pilāmānē|galā|ṭhēlā|jhulā|thilā|hēlā'}; BN={**T,'plain':r'khōlā|khālī|khāli|gulāpī|cālācchē|cālāccē|chēlērā|chēlēṭā|chēlē|mēlā|phulēra|bhālō|khēlā'}; PN={**T,'plain':T['plain']+r'|khullā|pahilāṁ|hēlō|ḍālī'}; CH={**T,'plain':T['plain']+r'|hālē|lagālā|vālē|vālā|calā|cala|ghūlā'}
x=d.assign(w=d.iso.str.split()).explode('w').dropna(subset=['w']); R=np.random.default_rng(23); P=[]
for g,q in G.items():
    y=x[q.reindex(x.index,fill_value=False).values]; us=set()
    for k,p in (O if g=='Odia' else BN if g=='Bengali' else PN if g=='Punjab' else T).items():
        n={'black':18,'yellow':16,'cloud':6,'blue':8,'plain':14}[k]
        if g=='Odia': n={'black':22,'yellow':10,'blue':10,'plain':14}[k]
        z=y[y.w.str.fullmatch(p)&~y.speakerID.isin(us)].sample(frac=1,random_state=int(R.integers(1e6))).drop_duplicates('speakerID')
        if g=='Haryana': z=z.assign(o=~z.speakerID.isin(loc)).sort_values('o',kind='stable')
        z=z.head(n); us|=set(z.speakerID); P.append(z.assign(group=g,cls=k,local=z.speakerID.isin(loc)))
p=pd.concat(P); print(p.groupby(['group','cls']).size().unstack(fill_value=0).to_string(),'\n total',len(p),flush=True); os.makedirs('data/map_l',exist_ok=True); L=threading.local(); t0=time.time()
def get(r):
    a,b=r.src_file.split('/'); cs=np.cumsum(pd.read_csv(f'data/hash/{a}/{b[:-8]}_rowgroups.csv').n.values); g=int(np.searchsorted(cs,r.file_row,side='right')); o=int(r.file_row-(cs[g-1] if g else 0)); q=f'data/map_l/{a}_{b[6:11]}_{r.file_row}.wav'; rec=dict(path=q,group=r.group,cls=r.cls,word=r.w,iso=r.iso,spk=r.speakerID,district=r.district,local=r.local,gender=r.gender)
    if os.path.exists(q): return rec
    if not hasattr(L,'fs'): L.fs=HfFileSystem()
    for k in range(5):
        try:
            with L.fs.open('datasets/ARTPARK-IISc/Vaani/audio/'+r.src_file,'rb',block_size=8*2**20) as h: by=pq.ParquetFile(h).read_row_group(g,columns=['audio']).column(0)[o].as_py()['bytes']
            open(q+'.t','wb').write(by); os.replace(q+'.t',q); return rec
        except Exception as e: time.sleep((60 if '429' in str(e) else 8)*(k+1)); er=e
    print('fail',r.src_file,str(er)[:80],flush=True)
with ThreadPoolExecutor(8) as e: o=[z for z in e.map(get,list(p.sample(frac=1,random_state=1).itertuples())) if z]
pd.DataFrame(o).to_csv('data/map_l/manifest.csv',index=False); print('DONE',len(o),round(time.time()-t0),'s')
