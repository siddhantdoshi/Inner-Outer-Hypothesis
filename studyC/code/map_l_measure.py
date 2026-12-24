"""usage: map_l_measure.py <shard 0/1>. Embeds the l of the target word for each fetched clip as it arrives."""
import sys,os,glob,time,re,unicodedata,json,numpy as np,pandas as pd,torch,torchaudio,librosa,warnings; warnings.filterwarnings('ignore')
from torchaudio.pipelines import MMS_FA as B; from transformers import Wav2Vec2Model
sh=int(sys.argv[1]); torch.set_num_threads(3); al=B.get_model(with_star=False).eval(); D=B.get_dict(star=None); W=Wav2Vec2Model.from_pretrained('facebook/mms-300m').eval().to('mps')
def rom(w):
    w=w.replace('ś','sh').replace('ṣ','sh').replace('r̥','ru').replace('ṁ','n').replace('m̐','n').replace('c','ch').replace('chh','ch'); w=unicodedata.normalize('NFD',w); return re.sub('[^a-z]','',''.join(c for c in w if not unicodedata.combining(c)))
while not os.path.exists('data/map_l/manifest.csv'): time.sleep(5)
m=pd.read_csv('data/map_l/manifest.csv').iloc[sh::2].reset_index(drop=True); E=[];o=[]
for i in m.itertuples():
    try:
        ws=str(i.iso).split(); R=[rom(w) for w in ws]; ok=[j for j in range(len(ws)) if R[j]]; t=next(j for j in ok if ws[j]==i.word); y,_=librosa.load(i.path,sr=16000); x=torch.tensor(y)[None]
        with torch.no_grad(): em,_=al(x); H=W(((x-x.mean())/(x.std()+1e-7)).to('mps'),output_hidden_states=True).hidden_states[12][0].float().cpu().numpy()
        a,s=torchaudio.functional.forced_align(em,torch.tensor([[D[c] for j in ok for c in R[j]]],dtype=torch.int32),blank=0); sp=torchaudio.functional.merge_tokens(a[0],s[0].exp()); c0=sum(len(R[j]) for j in ok if j<t); q=c0+R[t].index('l',1 if R[t][0]=='l' else 0); L=sp[q]; fr=int((L.start+L.end)/2*len(y)/em.shape[1]/320); z=[k.score for k in sp[max(c0,q-1):q+2]]
        E.append(H[max(0,fr-1):fr+3].mean(0)); o.append(dict(i._asdict(),conf=float(np.mean(z))))
    except Exception as e: print('fail',i.path,repr(e)[:90],flush=True)
np.save(f'data/map_l/emb{sh}.npy',np.array(E)); pd.DataFrame(o).drop(columns='Index').to_csv(f'data/map_l/tok{sh}.csv',index=False); print('done',len(o))
