import pandas as pd,numpy as np,torch,torchaudio,librosa,re,unicodedata,warnings; warnings.filterwarnings('ignore')
from torchaudio.pipelines import MMS_FA as B; from transformers import Wav2Vec2Model
from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler; from sklearn.pipeline import make_pipeline; from sklearn.metrics import roc_auc_score as AUC
pd.set_option('display.width',230); pd.set_option('display.max_colwidth',70)
k=pd.read_csv('audio_check/answer_key_3.csv').merge(pd.read_csv('audio_check/listening_answers_3.csv',encoding='utf-8-sig'),on='id'); o=pd.read_csv('data/audio_l/tokens.csv'); E=np.load('data/audio_l/emb.npy'); m=pd.read_csv('data/audio_l/manifest.csv')
ex=set(m[m.path.isin(k.path)].speakerID); r=o[(o.set=='ref')&(o.conf>=.3)&~o.spk.isin(ex)]; r=r[r.groupby(['spk','word']).cumcount()<3]; P=make_pipeline(StandardScaler(),LogisticRegression(C=.002,max_iter=3000,class_weight='balanced')).fit(E[r.index],(r.y=='ḷ').astype(int)); print('kit speakers held out of learning:',len(ex))
def rom(w):
    w=w.replace('ś','sh').replace('ṣ','sh').replace('r̥','ru').replace('ṁ','n').replace('m̐','n').replace('c','ch').replace('chh','ch'); w=unicodedata.normalize('NFD',w); return re.sub('[^a-z]','',''.join(c for c in w if not unicodedata.combining(c)))
al=B.get_model(with_star=False).eval(); D=B.get_dict(star=None); W=Wav2Vec2Model.from_pretrained('facebook/mms-300m').eval(); S=[]
for i in k.itertuples():
    ws=i.iso.split(); R=[rom(w) for w in ws]; ok=[j for j in range(len(ws)) if R[j]]; t=next(j for j in ok if ws[j]==i.word); y,_=librosa.load(i.path,sr=16000); x=torch.tensor(y)[None]
    with torch.no_grad(): em,_=al(x); H=W((x-x.mean())/(x.std()+1e-7),output_hidden_states=True).hidden_states[12][0].numpy()
    a,s=torchaudio.functional.forced_align(em,torch.tensor([[D[c] for j in ok for c in R[j]]],dtype=torch.int32),blank=0); sp=torchaudio.functional.merge_tokens(a[0],s[0].exp()); L=sp[sum(len(R[j]) for j in ok if j<t)+R[t].index('l')]; fr=int((L.start+L.end)/2*len(y)/em.shape[1]/320); S.append(float(P.decision_function(H[max(0,fr-1):fr+3].mean(0)[None])[0]))
k['model']=S; k['g']=k.kind.str.split().str[0]; k.to_csv('audio_check/kit3_scored.csv',index=False); print(pd.crosstab([k.g,k.known.fillna('')],k.l))
print(k[['id','kind','word','known','l','sure','exclude','model','notes']].fillna('').round(2).to_string(index=False))
non=k.l.str.contains('retroflex|ழ|ṛ'); pl=k.l.str.contains('plain'); u=(non|pl)&k.exclude.isna()
def rep(n,q):
    t=non[q].astype(int).values; s=k.model[q].values
    if 0<t.sum()<len(t): R=np.random.default_rng(1); b=[AUC(t[z],s[z]) for z in (R.integers(len(t),size=len(t)) for _ in range(1000)) if 0<t[z].sum()<len(z)]; print(f'{n}: n={len(t)}, heard non-plain {t.sum()}, AUC {AUC(t,s):.2f} ({np.quantile(b,.025):.2f}-{np.quantile(b,.975):.2f}), agree at cut 0: {((s>0)==t).mean():.0%}')
raj=k.g=='raj'; ng=k.sure!='guess'
rep('Rajasthan NEW, all answered',u&raj); rep('Rajasthan NEW, not guesses',u&raj&ng); rep('All, not guesses',u&ng); rep('Gujarati+Marathi, listener',u&k.g.isin(['Gujarati','Marathi']))
q=u&k.known.notna()&(k.known!=''); print('listener vs standard pronunciation:',((k.known[q]=='ḷ')==non[q]).mean().round(2),'of',q.sum(),'| model vs standard:',((k.known[q]=='ḷ')==(k.model[q]>0)).mean().round(2))
A=pd.read_csv('audio_check/listening_answers.csv',encoding='utf-8-sig').set_index('id').l; z=k[k.g=='repeat']; z=z.assign(first=z.kind.str.split().str[1].map(A)); print(z[['kind','word','first','l','sure','model']].round(2).to_string(index=False)); print('repeat consistency',(z['first'].str.contains('plain')==z.l.str.contains('plain')).mean())
