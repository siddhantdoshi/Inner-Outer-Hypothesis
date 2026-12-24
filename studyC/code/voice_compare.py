import pandas as pd,numpy as np,torch,librosa,warnings; warnings.filterwarnings('ignore')
from transformers import AutoFeatureExtractor,WavLMForXVector
from scipy.sparse.csgraph import connected_components
M='microsoft/wavlm-base-plus-sv'; fe=AutoFeatureExtractor.from_pretrained(M); net=WavLMForXVector.from_pretrained(M).eval().to('mps')
v=pd.read_csv('data/voice/manifest.csv')
a=pd.read_csv('data/audio/manifest.csv'); a=a[(a.row>=0)&(a.gender=='Female')&a.speakerID.notna()&(a.speakerID!='NA')&(a.duration>=3)]
a=a.groupby('speakerID').filter(lambda x:len(x)>=4).groupby('speakerID').head(4); ids=a.speakerID.unique()[:45]; a=a[a.speakerID.isin(ids)]
c=pd.concat([v,pd.DataFrame(dict(set='calib',spk=a.speakerID,path=a.path,src=a.dkey))],ignore_index=True)
E=[]
for p in c.path:
    y,_=librosa.load(p,sr=16000,duration=8); y=librosa.effects.trim(y,top_db=30)[0]; y=y if len(y)>16000 else np.pad(y,(0,16000-len(y)))
    with torch.no_grad(): e=net(**{k:t.to('mps') for k,t in fe(y,sampling_rate=16000,return_tensors='pt').items()}).embeddings[0].cpu().numpy()
    E.append(e/np.linalg.norm(e))
E=np.array(E); np.save('data/voice/emb.npy',E); c.to_csv('data/voice/all.csv',index=False)
