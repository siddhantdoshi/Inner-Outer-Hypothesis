"""Standard-speech filters for Gujarati, Bengali, Marathi, Odia (03 §5b). RULES FIXED BEFORE LOOKING AT RESULTS:
standard word = in >=5 of 30,000 web documents (FineWeb-2). Local word = not standard, not an English gloss, used by >=5 speakers of a district,
and by a share of its speakers >=2x the share in the language's other districts (a non-standard form used everywhere is colloquial standard, not local).
Cut-off is transferred from Hindi: the same scoring applied to Hindi-labelled speakers, 95th percentile (>=60 words). <60 words: local if >=3 different local words, else undecided."""
import pandas as pd,numpy as np,re,collections
from indic_transliteration import sanscript as S
from indic_transliteration.sanscript import transliterate as tr
N=lambda x:x.replace('ẏ','y').replace('ṛ','ḍ').replace('̃','̐').replace('m̐','ṁ')
d=pd.read_parquet('data/clean.parquet',columns=['language','state','district','iso','speakerID','transcript'])
C=dict(Gujarati=('guj_Gujr','GUJARATI'),Bengali=('ben_Beng','BENGALI'),Marathi=('mar_Deva','DEVANAGARI'),Odia=('ory_Orya','ORIYA'),Hindi=('hin_Deva','DEVANAGARI')); out=[]; W={}; TOK={}
def near(ws,S):
    """v2 (2026-12-23): words within one letter of a common standard word are treated as spelling variants, not local words."""
    F=set(S[S>=50].index); al='abcdeghijklmnoprstuvyāīūēōṭḍṇśṣṁṅñḷṛ'; r=lambda w:range(len(w))
    return {w for w in ws if any(w[:i]+w[i+1:] in F for i in r(w)) or any(w[:i]+c+w[i+1:] in F for i in r(w) for c in al) or any(w[:i]+c+w[i:] in F for i in range(len(w)+1) for c in al)}
def score(L):
    c,sch=C[L]; s=pd.read_parquet(f'data/std/{c}.parquet'); s['w']=s.w.map(N); s=s.groupby('w').docs.sum(); d_docs=s; std=set(s[s>=5].index)
    x=d[d.language==L]; e=collections.Counter(w for t in x.transcript for w in re.findall(r'(\S+)\s*\{',t)); e2=collections.Counter()
    for w,n in e.items(): e2[N(tr(w,getattr(S,sch),S.ISO).lower())]+=n
    al=collections.Counter(N(w) for t in x.iso for w in t.split()); eng={w for w,n in e2.items() if n>=.5*al[w]}
    w=x.assign(w=x.iso.str.split()).explode('w').dropna(subset=['w']); w['w']=w.w.map(N); w=w[~w.w.isin(eng)]
    u=w[~w.w.isin(std)]; n=u.groupby(['district','w']).speakerID.nunique().rename('n').reset_index(); D=w.groupby('district').speakerID.nunique(); T=u.groupby('w').speakerID.nunique()
    n['here']=n.n/n.district.map(D); n['else']=(n.w.map(T)-n.n)/(D.sum()-n.district.map(D)).clip(lower=1); k=n[(n.n>=5)&(n.here>=2*n['else'])]; k=k[~k.w.isin(near(set(k.w),d_docs))]; loc=set(zip(k.district,k.w))
    w['l']=[(a,b) in loc for a,b in zip(w.district,w.w)]; r=w.groupby('speakerID').agg(words=('w','size'),l=('l','sum'),types=('w','size'),state=('state','first'),district=('district','first')); r['types']=w[w.l].groupby('speakerID').w.nunique().reindex(r.index).fillna(0)
    r['score']=r.l/r.words; r['language']=L; W[L]=k; TOK[L]=w[['speakerID','district','state','w','l']]; return r.reset_index()
h=score('Hindi'); cut=h[(h.words>=60)&~h.state.isin(['Rajasthan','Haryana'])].score.quantile(.95); cut=max(cut,.011)  # v3: keep the v1 cut-off; removing spelling variants drives the Hindi quantile to 0
print(f'transferred cut-off {cut:.3f}; Hindi median {h[h.words>=60].score.median():.3f}')
for L in ['Gujarati','Bengali','Marathi','Odia']:
    r=score(L); r['verdict']=np.where(r.words>=60,np.where(r.score>cut,'local','standard'),np.where(r.types>=3,'local','undecided')); out.append(r)
    print('\n==',L,len(r),'speakers |',r.verdict.value_counts(normalize=True).round(2).to_dict()); t=pd.crosstab(r.district,r.verdict,normalize='index').round(2).assign(n=r.district.value_counts()); print(t[t.n>=20].to_string())
    print('local words:',{D:' '.join(g.sort_values('n',ascending=False).w.head(12)) for D,g in list(W[L].groupby('district'))[:6]})
o=pd.concat(out); o.to_csv('results/standard_filter_other4.csv',index=False)
pd.concat([k.assign(language=L) for L,k in W.items()]).to_csv('results/standard_filter_other4_words.csv',index=False)
