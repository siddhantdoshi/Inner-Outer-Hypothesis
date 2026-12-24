import pandas as pd,numpy as np,torch,librosa,warnings,os; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from transformers import AutoFeatureExtractor,WavLMForXVector
a=pd.read_csv('data/voice_east/manifest.csv')
b=pd.read_csv('data/audio/manifest.csv'); b=b[(b.row>=0)&b.spk.notna()&(b.duration>=3)]; b=b.assign(dist=b.dkey.str.split('|').str[1],rg=b.src_file+'#'+b.rg.astype(str))
b=b.groupby(['dist','spk']).head(4); ns=b.groupby('dist').spk.nunique(); b=b[b.dist.isin(ns[ns>=15].index)]
v=pd.read_csv('data/voice/manifest.csv'); v=v[v['set'].str.startswith('stock')]; v=v.groupby('spk').head(4).assign(dist='KNOWN DUPLICATES',gender='Female',rg='x')
c=pd.concat([x[['dist','spk','gender','rg','path']] for x in (a,b,v)],ignore_index=True); c=c.groupby(['dist','spk']).filter(lambda x:len(x)>=2).reset_index(drop=True); print(len(c),'clips',c.spk.nunique(),'keys',flush=True)
M='microsoft/wavlm-base-plus-sv'; fe=AutoFeatureExtractor.from_pretrained(M); net=WavLMForXVector.from_pretrained(M).eval().to('mps')
def ld(p):
    y,_=librosa.load(p,sr=16000,duration=4); return np.pad(y,(0,max(0,64000-len(y))),mode='wrap')[:64000]
with ThreadPoolExecutor(6) as e: Y=list(e.map(ld,c.path))
E=[]
for i in range(0,len(Y),32):
    with torch.no_grad(): E.append(net(**{k:t.to('mps') for k,t in fe(Y[i:i+32],sampling_rate=16000,return_tensors='pt').items()}).embeddings.float().cpu().numpy())
np.save('data/voice/wide.npy',np.concatenate(E)); c.to_csv('data/voice/wide.csv',index=False)
