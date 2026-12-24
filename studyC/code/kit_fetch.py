"""Fetch Marwari/Rajasthani clips for the blind listening kit: words whose Gujarati/Marathi cognates have retroflex l."""
import re, os, glob, numpy as np, pandas as pd, pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=f"{R}/audio_check/_new"; os.makedirs(OUT,exist_ok=True)
d=pd.read_parquet(f"{R}/data/clean.parquet",columns=['language','dkey','iso','transcript','src_file','file_row','speakerID','duration'])
d=d[d.language.isin(['Marwari','Rajasthani'])&d.dkey.isin(['Rajasthan|Churu','Rajasthan|Nagaur'])&d.duration.between(2,10)]
L=r'\b(kāl[ōāī]|pīl[ōāī]|dhōl[ōāī]|bādala)\b'; C=r'\b(kāḷ[ōāī]|pīḷ[ōāī]|dhōḷ[ōāī]|bādaḷa)\b'
pick=[]
for name,pat,n in [('l_written_l',L,14),('l_written_retroflex',C,5)]:
    s=d[d.iso.str.contains(pat)&~d.speakerID.isin([x for p in pick for x in p.speakerID])].copy()
    s['word']=s.iso.str.extract(pat.replace('\\b(','(\\b').replace(')\\b','\\b)'))[0]
    s=s.sample(frac=1,random_state=7).drop_duplicates('speakerID')
    s['k']=s.groupby(s.word.str[:3]).cumcount(); pick.append(s.sort_values('k').head(n).assign(check=name))
p=pd.concat(pick); fs=HfFileSystem(); rec=[]
for r in p.itertuples():
    L_,f=r.src_file.split('/'); b=np.cumsum(pd.read_csv(f"{R}/data/hash/{L_}/{f[:-8]}_rowgroups.csv").n.values)
    g=int(np.searchsorted(b,r.file_row,side='right')); off=int(r.file_row-(b[g-1] if g else 0))
    try:
        with fs.open(f"datasets/ARTPARK-IISc/Vaani/audio/{r.src_file}",'rb',block_size=8*2**20) as fh:
            row=pq.ParquetFile(fh).read_row_group(g,columns=['audio','transcript']).slice(off,1).to_pylist()[0]
        assert row['transcript']==r.transcript
        fn=f"{len(rec):02d}.wav"; open(f"{OUT}/{fn}",'wb').write(row['audio']['bytes'])
        rec.append(dict(file=fn,check=r.check,word=r.word,district=r.dkey.split('|')[1],label=r.language,transcript=r.transcript)); print(fn,r.check,r.word,flush=True)
    except Exception as e: print('fail',r.src_file,repr(e)[:150],flush=True)
pd.DataFrame(rec).to_csv(f"{OUT}/new.csv",index=False)
