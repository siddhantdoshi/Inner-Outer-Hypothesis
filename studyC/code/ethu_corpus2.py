"""Read the ambiguous cases: bare noun/adjective shapes (aith, aitha, nirai th) in Chhattisgarhi, Awadhi, Bhojpuri."""
import re,sys,pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import HfFileSystem
W=re.compile(r'(?<![\u0900-\u097f])(?:(?:अइ|अई|ऐ|ए|अँइ|अंइ|अइँ|अइं|अईं|ऐं|ऐँ|एं|एँ)(?:ठ|ठा|ठे|ठो|ठी|ठवा|ठहा|ठार)|(?:निर|अन|नि)(?:इ|ई|इँ|इं)ठ[\u0900-\u097f]*|(?:निरै|अनै|निरैं)ठ[\u0900-\u097f]*)(?![\u0900-\u097f])')
TW=re.compile(r'मेंछ|मेछ|मूंछ|मूँछ|पूंछ|पूछी|कान|पोटा|पेट|गरदन|गर्दन|रस्सी|डोर|घमंड|गरब|अकड़|मुरेर|मुरक|हाथ|मुँह|मुंह')
def run(L):
    fs=HfFileSystem(); o=[f'## {L}']; n=t0=0; s=set()
    for f in [f for d in('train','test') for f in fs.glob(f'datasets/HuggingFaceFW/fineweb-2/data/{L}_Deva/{d}/*.parquet')][:2]:
        pf=pq.ParquetFile(fs.open(f,block_size=2**22)); n+=pf.num_row_groups
        for g in range(min(pf.num_row_groups,40)):
            for t in pf.read_row_group(g,columns=['text']).column('text').to_pylist():
                for m in W.finditer(t):
                    c=t[max(0,m.start()-55):m.end()+45].replace('\n',' ')
                    if c in s: continue
                    s.add(c)
                    if TW.search(c) and not m.group().startswith(('निर','अन')): t0+=1
                    else: o.append(f'  [{m.group()}] {c}')
    o.insert(1,f'row groups {n}; clearly twist/pride by context {t0}; others {len(o)-1}'); return '\n'.join(o)
with ThreadPoolExecutor(3) as p:
    for r in p.map(run,['hne','awa','bho']): print(r)
