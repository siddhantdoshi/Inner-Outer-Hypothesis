"""How is long ā pronounced? Uses only recordings already on disk. Transcripts locate the words; the vowel is measured from the sound: first two resonances (F1, F2) in the middle third of every ā, by forced alignment.
A rounded, 'aw'-like ā has a lower F1 and F2, and a smaller gap between them. Usage: vowel_a_measure.py list | <shard> <shards>"""
import sys,os,glob,re,unicodedata,warnings; warnings.filterwarnings('ignore'); import numpy as np,pandas as pd
def clips():
    m=[]
    for f in glob.glob('data/map_l/manifest.csv')+glob.glob('data/audio_l/manifest*.csv'): x=pd.read_csv(f); m.append(x)
    a=pd.read_csv('data/audio/manifest.csv'); a['iso']=None; m.append(a)
    d=pd.concat(m,ignore_index=True); d=d[d.path.map(lambda p:isinstance(p,str) and os.path.exists(p))].drop_duplicates('path'); return d
if __name__=='__main__' and sys.argv[1]=='list':
    d=clips(); print(len(d),d.columns.tolist()); print(d.iso.notna().sum(),'with transliterated transcript',d.transcript.notna().sum() if 'transcript' in d else ''); 
    for c in ('group','dkey','district','lang'): 
        if c in d: print(c,d[c].value_counts().head(45).to_dict())
def main(sh,ns):
    import torch,torchaudio,librosa,parselmouth; from torchaudio.pipelines import MMS_FA as B
    torch.set_num_threads(2); al=B.get_model(with_star=False).eval(); D=B.get_dict(star=None)
    def rom(w): w=w.replace('ś','sh').replace('ṣ','sh').replace('r̥','ru').replace('ṁ','n').replace('m̐','n').replace('c','ch').replace('chh','ch'); w=unicodedata.normalize('NFD',w); return re.sub('[^a-z]','',''.join(c for c in w if not unicodedata.combining(c)))
    d=clips(); d=d[d.iso.notna()&d.district.notna()]; d=d[~d.district.isin(['Karnataka'])].sample(frac=1,random_state=4); d['n']=d.groupby('district').cumcount(); keep=d.district.isin(['Gandhinagar','Nagaur','Churu','Bikaner','Jaipur','Barmer','Jaisalmer','Navsari']); d=d[keep|(d.n<45)].sort_values('path').iloc[sh::ns]; o=[]
    for i in d.itertuples():
        try:
            ws=str(i.iso).split(); R=[rom(w) for w in ws]; ok=[j for j in range(len(ws)) if R[j]]; y,_=librosa.load(i.path,sr=16000); x=torch.tensor(y)[None]
            with torch.no_grad(): em,_=al(x)
            a,s=torchaudio.functional.forced_align(em,torch.tensor([[D[c] for j in ok for c in R[j]]],dtype=torch.int32),blank=0); sp=torchaudio.functional.merge_tokens(a[0],s[0].exp()); k=len(y)/em.shape[1]/16000; fem=str(i.gender).lower().startswith('f'); F=parselmouth.Sound(y.astype('float64'),16000).to_formant_burg(time_step=.005,max_number_of_formants=5,maximum_formant=5500 if fem else 5000); c=0
            for j in ok:
                w=unicodedata.normalize('NFC',ws[j]); r=R[j]; vs=[m for m in re.finditer('[aāiīuūēōe o]',w) if True]; A=[q for q,ch in enumerate(r) if ch in 'aeiou']; V=[m.group() for m in re.finditer('ai|au|[aāiīuūēō]',w)]
                if len(A)==len(V):
                    for q,v in zip(A,V):
                        if v in 'āaōī':
                            p=c+q; t0=sp[p].start*k; t1=(sp[p+1].start if p+1<len(sp) else sp[p].end)*k; t1=min(t1,t0+.3); g=[(F.get_value_at_time(1,t),F.get_value_at_time(2,t)) for t in np.linspace(t0+(t1-t0)/3,t0+2*(t1-t0)/3,5)]; g=np.array([z for z in g if z[0]==z[0] and z[1]==z[1]])
                            if len(g)>=3 and t1-t0>=.04: f1,f2=np.median(g,0); nx=re.sub('[^a-zāīūṇṁṅñṭḍṛḷ]','',w[w.find(v)+1:w.find(v)+2]) if V.count(v)==1 else ''; o.append((i.path,i.district,i.spk,i.gender,w,v,nx,f1,f2,t1-t0,float(sp[p].score)))
                c+=len(r)
        except Exception as e: print('fail',i.path[-40:],repr(e)[:80],flush=True)
    pd.DataFrame(o,columns='path district spk gender word vowel next f1 f2 dur score'.split()).to_csv(f'data/map_l/vowel{sh}.csv',index=False); print('done',sh,len(d),'clips',len(o),'vowels')
if __name__=='__main__' and sys.argv[1]!='list': main(int(sys.argv[1]),int(sys.argv[2]))
