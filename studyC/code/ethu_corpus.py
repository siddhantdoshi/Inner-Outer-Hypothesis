"""Which word for leftover / eaten-from food do Chhattisgarhi, Awadhi, Bhojpuri, Magahi, Maithili web texts use? (FineWeb-2)"""
import sys,re,collections,pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import HfFileSystem
J=re.compile(r'(?<![\u0900-\u097f])(?:जूठ|जुठ|जुट्ठ|जूँठ|उच्छिष्ट)[\u0900-\u097f]*'); E=re.compile(r'(?<![\u0900-\u097f])(?:अइठ|अइँठ|अइंठ|अँइठ|अंइठ|अईंठ|अईठ|ऐंठ|ऐँठ|ऐठ|एंठ|एँठ|एठ|निरइठ|निरैठ|निरइँठ|अनइठ|अनैठ)[\u0900-\u097f]*')
def run(L):
    fs=HfFileSystem(); F=[f for s in('train','test') for f in fs.glob(f'datasets/HuggingFaceFW/fineweb-2/data/{L}_Deva/{s}/*.parquet')]; out=[f'\n##### {L} files {len(F)}']; n=ch=0; j=collections.Counter(); e=collections.Counter(); ex=[]; jx=[]
    for f in F[:2]:
        pf=pq.ParquetFile(fs.open(f,block_size=2**22))
        for g in range(min(pf.num_row_groups,25)):
            for t in pf.read_row_group(g,columns=['text']).column('text').to_pylist():
                n+=1; ch+=len(t); j.update(J.findall(t))
                for m in J.finditer(t): 
                    if len(jx)<6: jx.append(t[max(0,m.start()-60):m.end()+50].replace('\n',' '))
                for m in E.finditer(t): e[m.group()]+=1; ex.append((m.group(),t[max(0,m.start()-60):m.end()+60].replace('\n',' ')))
    food=[x for x in ex if re.search('खा[एयनवतइईके]|खाना|भात|भोजन|जूठ|जुठ|बरतन|बर्तन|थारी|थाली|पतरी|पत्तल|बासन',x[1])]
    out+= [f'docs {n} chars {ch:,}',f'juth: {sum(j.values())} {j.most_common(8)}',f'eth: {sum(e.values())} {e.most_common(14)}','juth examples:']+['   '+x for x in jx]+['eth near food:']+[f'   [{a}] {b}' for a,b in food[:12]]; return '\n'.join(out)
with ThreadPoolExecutor(5) as p:
    for r in p.map(lambda L:(lambda:run(L))() ,sys.argv[1:]): print(r,flush=True)
