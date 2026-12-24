import sys,time,pyarrow.parquet as pq,re,collections,pandas as pd
from huggingface_hub import HfFileSystem
from indic_transliteration import sanscript as S
from indic_transliteration.sanscript import transliterate as tr
code,sch,a,b=sys.argv[1:5]; a,b=int(a,16),int(b,16); fs=HfFileSystem(); t0=time.time()
f=sorted(fs.glob(f'datasets/HuggingFaceFW/fineweb-2/data/{code}/train/*.parquet'))[0]
c=collections.Counter(); docs=collections.Counter(); nd=0; W=re.compile(f'[{chr(a)}-{chr(b)}\u200c\u200d]+')
with fs.open(f,'rb',block_size=8*2**20) as h:
    p=pq.ParquetFile(h); 
    for g in range(p.metadata.num_row_groups):
        for t in p.read_row_group(g,columns=['text']).column(0).to_pylist():
            w=W.findall(t[:20000]); c.update(w); docs.update(set(w)); nd+=1
        if nd>=30000 or time.time()-t0>200: break
m=collections.Counter(); d=collections.Counter()
for w,n in docs.items():
    if n<3: continue
    x=re.sub(r"[^a-zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣṁm̐̃ẏṟṉḻ']",'',tr(w,getattr(S,sch),S.ISO).lower())
    if x: m[x]+=c[w]; d[x]+=n
pd.DataFrame(dict(w=list(m),n=[m[x] for x in m],docs=[d[x] for x in m])).to_parquet(f'data/std/{code}.parquet'); print(code,'docs',nd,'words',len(m),round(time.time()-t0),'s')
