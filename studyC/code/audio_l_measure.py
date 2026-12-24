import pandas as pd,numpy as np,torch,torchaudio,librosa,re,sys,parselmouth,warnings,unicodedata; warnings.filterwarnings('ignore')
from torchaudio.pipelines import MMS_FA as B
from transformers import Wav2Vec2Model
ENG=re.compile(r'^(kalar|hōṭ|hṭ|ṭēb|ṭēv|alag|pēṭr|mōbā|mōbāi|skū|bil|sṭa|sṭā|sṭī|phu|pōl|gēl|bōla|ḍāya|mēḍ|lāī|kōl|hēl|sāik|sāya|ḍēl|mŏ|mōḍ|bēl)')
W=pd.read_csv('data/audio_l/words.csv'); Y=dict(zip(W.w,W.y)); Y={w:y for w,y in Y.items() if not ENG.match(w) and w[re.search('[lḷ]',w).start()+1] in 'āiīuūēō'}
m=pd.read_csv('data/audio_l/manifest.csv'); m['set']='ref'
k=pd.read_csv('audio_check/answer_key.csv').merge(pd.read_csv('audio_check/listening_answers.csv',encoding='utf-8-sig'),on='id'); k=k[k.part=='B']
from importlib import import_module; sys.path.insert(0,'code'); from prep import clean_and_translit
u=pd.DataFrame(dict(path='audio_check/blind/'+k.id+'.wav',language='Marwari',district=k.district,speakerID=k.id,iso=[clean_and_translit(t)[0] for t in k.transcript],set='user',tgt=k.word,uid=k.id)); m=pd.concat([m,u],ignore_index=True)
def rom(w):
    w=w.replace('ś','sh').replace('ṣ','sh').replace('r̥','ru').replace('ṁ','n').replace('m̐','n').replace('c','ch').replace('chh','ch'); w=unicodedata.normalize('NFD',w); return re.sub(r'[^a-z]','',''.join(c for c in w if not unicodedata.combining(c)))
dev='mps'; al=B.get_model(with_star=False).eval(); D=B.get_dict(star=None); W2=Wav2Vec2Model.from_pretrained('facebook/mms-300m').eval().to(dev); out=[]; E=[]; fail=0
def forms(snd,t0,t1):
    f=snd.to_formant_burg(time_step=.005,max_number_of_formants=5,maximum_formant=5200,window_length=.025); ts=np.arange(t0,t1,.005); return np.array([[f.get_value_at_time(i,t) for i in (1,2,3,4)] for t in ts])
for r in m.itertuples():
    ws=str(r.iso).split(); R=[rom(w) for w in ws]; ok=[i for i,x in enumerate(R) if x]
    tg=[i for i in ok if (ws[i]==r.tgt if r.set=='user' else ws[i] in Y)]
    if not tg: continue
    if r.set=='user': tg=tg[:1]
    try:
        y,_=librosa.load(r.path,sr=16000); x=torch.tensor(y)[None]
        with torch.no_grad(): em,_=al(x)
        em=torch.log_softmax(em,-1) if em.max()>0 else em
        tk=[D[c] for i in ok for c in R[i]]; a,s=torchaudio.functional.forced_align(em,torch.tensor([tk],dtype=torch.int32),blank=0); sp=torchaudio.functional.merge_tokens(a[0],s[0].exp()); assert len(sp)==len(tk)
        ra=len(y)/em.shape[1]/16000; pos={}; c=0
        for i in ok: pos[i]=c; c+=len(R[i])
        with torch.no_grad(): H=W2(((x-x.mean())/(x.std()+1e-7)).to(dev),output_hidden_states=True).hidden_states[12][0].float().cpu().numpy()
        snd=parselmouth.Sound(y.astype(float),16000); F=forms(snd,.05,len(y)/16000-.05); I=librosa.feature.rms(y=y,frame_length=400,hop_length=80)[0]; v=I[:len(F)]>np.quantile(I,.4) if len(I)>=len(F) else np.ones(len(F),bool); mu=np.nanmedian(F[v[:len(F)]],0)
        for i in tg:
            j=pos[i]+R[i].index('l'); L=sp[j]; nx=sp[j+1]; pv=sp[j-1]; t0,t1=L.start*ra,L.end*ra; mid=(t0+t1)/2; f=forms(snd,mid-.06,mid+.0601)[:25]; fr=int(mid*50); g=int(mid*200)
            rec=dict(set=r.set,language=r.language,district=r.district,spk=r.speakerID,uid=getattr(r,'uid',None),word=ws[i],y=Y.get(ws[i]),conf=float(np.mean([L.score,nx.score,pv.score])),t=mid,gap_prev=mid-pv.end*ra,gap_next=nx.start*ra-mid,dip=float(np.log(I[max(0,g-3):g+4].mean()+1e-6)-np.log(np.r_[I[max(0,g-16):g-8],I[g+8:g+16]].mean()+1e-6)))
            for q in range(4):
                z=f[:,q]/mu[q]; rec[f'F{q+1}_mid']=np.nanmedian(z[9:16]); rec[f'F{q+1}_pre']=np.nanmedian(z[1:7]); rec[f'F{q+1}_post']=np.nanmedian(z[18:24]); 
            rec['F3min']=np.nanmin(f[:,2]/mu[2]); rec['F3F2']=np.nanmedian((f[9:16,2]-f[9:16,1])/mu[2]); rec['F4F3']=np.nanmedian((f[9:16,3]-f[9:16,2])/mu[3]); out.append(rec); E.append(H[max(0,fr-1):fr+3].mean(0))
    except Exception as e:
        fail+=1
        if fail<4: print('fail',r.path,repr(e)[:150])
o=pd.DataFrame(out); o.to_csv('data/audio_l/tokens.csv',index=False); np.save('data/audio_l/emb.npy',np.array(E)); print('tokens',o.groupby(['set','language','y'],dropna=False).agg(n=('t','size'),spk=('spk','nunique'),conf=('conf','median')),'\nfailed clips',fail); print(o[o.set=='ref'].groupby(['language','y']).word.agg(lambda s:s.value_counts().head(9).to_dict()).to_string())
