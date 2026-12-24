"""Redo targeted feature maps on filtered speakers. Rules: drop stock-phrase speakers; set aside 'standard' speakers only in districts where >=10% of decided
speakers (and >=5) are local (user's rule: others there use local forms); the form being mapped is removed from the filter's evidence first."""
import io,contextlib,re,sys,numpy as np,pandas as pd; sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()):
    import standard_filter as H, standard_filter_all as O
R=np.random.default_rng(0); hw=H.w[['speakerID','language','district','state','w','l']]
tok=pd.concat([hw]+[t.assign(language=L) for L,t in O.TOK.items() if L!='Hindi'],ignore_index=True)
raj=H.d[H.d.state=='Rajasthan']; f=raj.assign(a=raj.iso.str.contains(r'raṁga .*najara|najara ā'),b=raj.iso.str.contains(r'raṁga .*dikhē ?r|dikhēr[ōī]')).groupby('speakerID')[['a','b']].mean(); stock=set(f[(f.a>.2)|(f.b>.2)].index); print('stock-phrase speakers dropped',len(stock))
pun=pd.read_parquet('data/clean.parquet',columns=['language','state','district','iso','speakerID']); pun=pun[pun.language.isin(['Punjabi','Konkani','Khandeshi','Bhili'])]; pw=pun.assign(w=pun.iso.str.split()).explode('w').dropna(subset=['w'])[['speakerID','language','district','state','w']]; pw['l']=False
tok=pd.concat([tok,pw],ignore_index=True); tok=tok[~tok.speakerID.isin(stock)]
STEM=r'^(?:lāg|lag|likh|lakh|līkh|lih|rakh|rākh|ṭhēv|mūk|baiṭh|bais|bas|bēs|banā|ban|kar|kē|lagā|lagāv|lāv)'
def cop(w):
    if re.fullmatch(r'hai|haiṁ|haī|ha|hē|hau',w): return 'h-'
    if re.fullmatch(r'(?:cha|chē|chai|chaiṁ|chēṁ|chathi|chanhi|chī|chīyē|chiyai|chalai|achi|achanti|achē|āchē|āchēna|āchi|chau|chō|chuṁ)',w): return 'chh-'
    if re.fullmatch(r'bā|bāṭē|bāṭā|bāṛē|bāḍē|bāṛī|bāḍī|bāni|bāyē|bāḍa',w): return 'b-'
    if re.fullmatch(r'āhē|āhēta|āhēṁta|āhāta|āhāt',w): return 'āh-'
def part(w):
    if re.match(r'^(?:kēl[āēī]$|kēlēl|kēlā|bannē|karaṇ|karan)',w): return '-l-' if w.startswith('kēl') and len(w)<=8 and w not in('kēlā',) else None
    m=re.match(STEM,w)
    if not m: return None
    r=w[m.end():]
    if re.fullmatch(r'(?:ā|āv|v|y|ā?y|īv)?(?:l|al|ēl|ilā?ēl|alēl|lēl|il|āyal|āēl)(?:ō|ā|ī|ē|a|uṁ|u|ṁ|āṁ|ēṁ)?',r): return '-l-'
    if re.fullmatch(r'(?:ā|āy|āv|y|ī)?(?:ēṛ|ēḍ|yōḍ|yōṛ|ōḍ|ōṛ|iyōḍ|iyōṛ|ēd|yōd)(?:ō|ā|ī|ē|a)',r): return '-ṛ-/-ḍ-'
    if re.fullmatch(r'(?:ā|āy|ī)?(?:yō|yā|iyō|iyā|uṁ|ā|ō|ī|ē|yuṁ|ṇuṁ)',r) and r not in('ē','ā'): return 'other perfect'
adj=lambda w: next((e for e in ('uṁ','ō','ā') if re.fullmatch(r'(?:kāl|kāḷ|baṛ|baḍ|mōṭ|nān|dhōl|dhōḷ|pīl|pīḷ|nīl|lāṁb|lamb|chōṭ|har|bhūr)'+e,w)),None)
FE={'copula "is"':cop,'participle ending':part,'masculine/neuter adjective ending':adj}
def verdict(t,fn):
    x=t.assign(l=t.l&t.w.map({w:fn(w) is None for w in t.w.unique()})); g=x.groupby(['speakerID','language']).agg(n=('w','size'),l=('l','sum'),district=('district','first')); g['types']=x[x.l].groupby(['speakerID','language']).w.nunique().reindex(g.index).fillna(0)
    cut=np.where(g.index.get_level_values(1).isin(['Gujarati','Bengali','Marathi','Odia']),O.cut,H.cut); g['v']=np.where(g.n>=60,np.where(g.l/g.n>cut,'local','standard'),np.where(g.types>=3,'local','undecided'))
    q=g.reset_index(); q['grp']=np.where(q.language=='Hindi','Hindi','loc'); dd=q[q.v!='undecided'].groupby('district').v.agg(lambda s:((s=='local').mean()>=.1)&((s=='local').sum()>=5)); g['area']=g.district.map(dd).fillna(False).values; g['keep']=~((g.v=='standard')&g.area); return g
allr=[]; V=None
for name,fn in FE.items():
    v=verdict(tok,fn); V=v if V is None else V; m={w:fn(w) for w in tok.w.unique()}; x=tok.assign(c=tok.w.map(m)).dropna(subset=['c']); s=x.groupby(['speakerID','language','c']).size().unstack(fill_value=0); s=s.div(s.sum(axis=1),axis=0).join(v[['district','v','keep']])
    cats=[c for c in s.columns if c not in('district','v','keep')]; print('\n###',name)
    print('words counted:',{c:' '.join(x[x.c==c].w.value_counts().head(14).index) for c in cats})
    for (D,L),g in s.reset_index().groupby(['district','language']):
        for lab,h in (('all',g),('filtered',g[g.keep]),('local only',g[g.v=='local'])):
            if len(h)<8: continue
            M=h[cats].values; B=M[R.integers(len(M),size=(200,len(M)))].mean(1)
            for i,c in enumerate(cats): allr.append((name,D,L,lab,c,len(h),M[:,i].mean(),*np.quantile(B[:,i],[.025,.975])))
    t=pd.DataFrame(allr,columns=['feature','district','language','set','form','n','share','lo','hi']); u=t[t.feature==name]
    s2=s.reset_index(); r=[]
    for lab,h in (('all',s2),('filtered',s2[s2.keep]),('local only',s2[s2.v=='local'])): z=h.groupby('language')[cats].mean().mul(100).round(0); z['n']=h.groupby('language').size(); r.append(z[z.n>=15].add_suffix(' '+{'all':'A','filtered':'F','local only':'L'}[lab]))
    print(pd.concat(r,axis=1).round(0).to_string())
t.to_csv('results/remap_districts.csv',index=False); print('\nset aside as standard:',int((~V.keep).sum()),'of',len(V)); V.reset_index().to_csv('results/remap_speakers.csv',index=False)
