"""Gandhinagar (Mehsani-type Gujarati is spoken there) against Valsad and Navsari in the south: is long ā closer to 'aw'? Speakers identified by speakerID; ranges and chances from redrawing or reshuffling speakers. Two yardsticks: each speaker's own ī (needs no ō), and the district's own ō."""
import glob,numpy as np,pandas as pd
d=pd.concat([pd.read_csv(f) for f in glob.glob('data/map_l/vowel*.csv')]).drop_duplicates(['path','word','vowel','f1','dur']); m=pd.read_csv('data/audio_l/manifest.csv').drop_duplicates('path').set_index('path'); d=d[d.path.isin(m.index)&d.district.isin(['Gandhinagar','Valsad','Navsari'])].copy(); s=[c for c in ('speakerID','spk','speakers') if c in m.columns and m[c].notna().any()][0]; d['spk']=d.path.map(m[s]).astype(str); d['g']=d.gender.astype(str).str[0].str.lower()
d=d[d.f1.between(200,1200)&d.f2.between(500,3500)&(d.score>.2)&(d.dur<.3)]; d['s1']=12*np.log2(d.f1); d['s2']=12*np.log2(d.f2); d['vowel']=d.vowel.replace('aō','ō'); R=np.random.default_rng(0)
print('speaker column:',s); print(d.groupby(['district','g']).agg(speakers=('spk','nunique'),vowels=('spk','size')).to_string())
def spk(x,v,ref): # per speaker: median of vowel v minus median of reference vowel
    a=x[x.vowel==v].groupby('spk')[['s1','s2']].agg(['median','size']); r=x[x.vowel==ref].groupby('spk')[['s1','s2']].agg(['median','size']); t=pd.DataFrame({'h':a.s1['median']-r.s1['median'],'b':a.s2['median']-r.s2['median'],'n':a.s1['size'],'nr':r.s1['size']}).dropna(); t=t[(t.n>=2)&(t.nr>=2)]; return t.join(x.groupby('spk')[['district','g']].first())
def show(x,label,v='ā',ref='ī'):
    t=spk(x,v,ref); N=t.district=='Gandhinagar'; print(f'\n{label} ({v} against each speaker\'s own {ref}): speakers north {N.sum()}, south {(~N).sum()}')
    for c,n in (('h','height F1'),('b','front-back F2')):
        def df(t,N): return np.nanmean([t[c][N&(t.g==g)].mean()-t[c][~N&(t.g==g)].mean() for g in 'mf' if (N&(t.g==g)).sum()>2 and (~N&(t.g==g)).sum()>2])
        r=df(t,N); b=[]; p=[]
        for _ in range(2000): u=t.iloc[R.integers(0,len(t),len(t))]; b.append(df(u,u.district=='Gandhinagar')); p.append(df(t,pd.Series(R.permutation(N.values),index=t.index)))
        print(f'  {n}: north minus south {r:+.2f} semitones ({np.nanquantile(b,.025):+.2f} to {np.nanquantile(b,.975):+.2f}); shuffled as large {np.mean(np.abs(p)>=abs(r)):.3f}')
show(d,'All ā'); show(d[(d.vowel!='ā')|d.word.str.contains('ā[nṇṁm]')],'ā before n, ṇ, m'); show(d[(d.vowel!='ā')|~d.word.str.contains('ā[nṇṁm]')],'ā elsewhere'); show(d,'Check: short a',v='a'); show(d,'Check: ō',v='ō')
w=d[(d.vowel=='ā')&d.word.str.contains('^pā[nṇ]ī')]; print('\npāṇī-type words:',w.groupby(['district','g']).agg(n=('f1','size'),speakers=('spk','nunique'),F1=('f1','median'),F2=('f2','median')).round(0).to_string())
top=d[d.vowel=='ā'].groupby(['word','district']).size().unstack(fill_value=0); top['min']=top[['Gandhinagar','Valsad']].min(axis=1); print(top.sort_values('min',ascending=False).head(10).to_string())
