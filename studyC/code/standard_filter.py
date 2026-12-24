"""Standard-Hindi filter (03 §5b). Fixed before comparing with the listening kit.
Standard word = used by Hindi-labelled speakers in >=8 districts (built on half the Hindi speakers). Local word = not standard, >=5 speakers in the same district & label use it,
and not an English gloss word. Speaker score = local words / all words. Cut-off = 95th percentile of the OTHER half of Hindi speakers with >=60 words.
<60 words: 'local' if >=3 different local words, else undecided."""
import pandas as pd,numpy as np,re,collections
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate as tr
d=pd.read_parquet('data/clean.parquet',columns=['language','state','district','iso','speakerID','transcript'])
NH=['Marwari','Rajasthani','Shekhawati','Jaipuri','Haryanvi','Khariboli','Bundeli','Awadhi','Bhojpuri','Magahi','Maithili','Bajjika','Angika','Chhattisgarhi','Halbi','Nimadi','Malvi']
d=d[d.language.isin(NH+['Hindi'])].reset_index(drop=True)
eng=collections.Counter(tr(w,sanscript.DEVANAGARI,sanscript.ISO).lower() for t in d.transcript for w in re.findall(r'(\S+)\s*\{',t)); _all=collections.Counter(w for t in d.iso for w in t.split()); eng={w for w,n in eng.items() if n>=2 and n>=.5*_all[w]}  # English only if glossed in at least half its uses
d['hh']=d.speakerID.map(lambda s:hash(s)%2) if False else pd.util.hash_array(d.speakerID.values.astype(object))%2
w=d.assign(w=d.iso.str.split()).explode('w').dropna(subset=['w']); w=w[~w.w.isin(eng)]
h=w[(w.language=='Hindi')&(w.hh==0)&~w.state.isin(['Rajasthan','Haryana'])]; std=set(h.groupby('w').district.nunique().loc[lambda x:x>=8].index); print('standard words',len(std))
n=w[(w.language!='Hindi')&~w.w.isin(std)].groupby(['district','language','w']).speakerID.nunique(); loc=set(n[n>=5].reset_index().w); print('local words',len(loc))
w['l']=w.w.isin(loc); s=w.groupby(['speakerID','language']).agg(words=('w','size'),l=('l','sum'),types=('w',lambda x:len(set(x)&loc)),state=('state','first'),district=('district','first'),hh=('hh','first')).reset_index(); s['score']=s.l/s.words
ref=s[(s.language=='Hindi')&(s.hh==1)&(s.words>=60)&~s.state.isin(['Rajasthan','Haryana'])]; cut=ref.score.quantile(.95); print(f'cut-off {cut:.3f} (n={len(ref)}, median {ref.score.median():.3f})')
s['verdict']=np.where(s.words>=60,np.where(s.score>cut,'local','standard'),np.where(s.types>=3,'local','undecided')); s.to_csv('results/standard_filter.csv',index=False)
t=pd.crosstab(s.language,s.verdict); t['n']=t.sum(axis=1); print(t.div(t.n,axis=0).drop(columns='n').round(2).assign(n=t.n).query('n>=20').to_string())
k=pd.read_csv('audio_check/answer_key.csv').merge(pd.read_csv('audio_check/listening_answers.csv',encoding='utf-8-sig'),on='id'); k=k[k.speech.isin(['local variety','mixed','standard Hindi'])].copy()
x=d.drop_duplicates('transcript').set_index('transcript'); k['spk']=k.transcript.map(x.speakerID); k=k.merge(s[['speakerID','language','verdict','words','score']],left_on=['spk','label'],right_on=['speakerID','language'],how='left')
def cl(t):
    i=x.iso.get(t,''); return ' '.join(q for q in i.split() if q in loc and q not in eng)
k['clip_local']=k.transcript.map(cl); print(pd.crosstab(k.speech,k.verdict.fillna('no data'))); print(k[['id','label','speech','verdict','words','score','clip_local']].round(3).to_string(index=False))
r=s[(s.language.isin(['Marwari','Rajasthani']))]; print('most common local words, Rajasthan:',w[w.l&w.language.isin(['Marwari','Rajasthani'])].w.value_counts().head(40).index.tolist())
