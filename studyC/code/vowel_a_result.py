"""Is long ā 'aw'-like anywhere? Few speakers say enough ō words to be compared with themselves, so each district is compared with itself: its ā against its own ō and ī, men and women separately, then averaged. Speakers are redrawn 1,000 times for the ranges.
aw = how far ā has moved from the usual ā towards that district's own ō (0 = usual, 100 = same as ō)."""
import glob,numpy as np,pandas as pd
d=pd.concat([pd.read_csv(f) for f in glob.glob('data/map_l/vowel*.csv')]).drop_duplicates(['path','word','vowel','f1','dur']); d=d[d.f1.between(200,1200)&d.f2.between(500,3500)&(d.score>.2)&(d.dur<.3)].copy(); d['s1']=12*np.log2(d.f1); d['s2']=12*np.log2(d.f2); d['g']=d.gender.astype(str).str[0].str.lower(); d=d[d.g.isin(['m','f'])]; d['spk']=d.path.map(pd.read_csv('data/audio_l/manifest.csv').drop_duplicates('path').set_index('path').speakerID).fillna(d.spk).astype(str) # the Gujarati and Marathi clips keep the speaker in another column
R=np.random.default_rng(0); W=d[d.vowel=='ā']; n_=W.word.str.contains('ā[nṇ][^ ]')
def cell(x,vs=('ā','ō','ī','a'),least=(12,8,8,8)): # per gender, medians by vowel; None if too few
    o={}
    for g,y in x.groupby('g'):
        m=[y[y.vowel==v] for v in vs]
        if all(len(a)>=l for a,l in zip(m,least)): o[g]=np.array([[a.s1.median(),a.s2.median()] for a in m])
    return o
def aw(c,ref): # shift of (ā minus ō) against the reference, along the line from ā to ō
    v=[]
    for g,m in c.items(): r=ref[g]; q=(m[0]-m[1]); t=(r[0]-r[1]); v.append(100*(1-(q@t)/(t@t)))
    return np.mean(v) if v else np.nan
def run(x,label,least=(12,8,8,8)):
    ref=cell(x); out=[]
    for k,y in x.groupby('district'):
        c=cell(y,least=least)
        if not c: continue
        S=[z for _,z in y.groupby('spk')]; b=[]
        for _ in range(150): z=pd.concat([S[i] for i in R.integers(0,len(S),len(S))]); b.append(aw(cell(z,least=(5,4,4,4)),ref))
        m=np.mean(list(c.values()),0); out.append((k,y.spk.nunique(),int((y.vowel=='ā').sum()),int((y.vowel=='ō').sum()),aw(c,ref),*np.nanquantile(b,[.025,.975]),2**(m[0][0]/12),2**(m[0][1]/12),2**(m[1][0]/12),2**(m[1][1]/12)))
    o=pd.DataFrame(out,columns='district speakers ā ō aw low high F1ā F2ā F1ō F2ō'.split()).sort_values('aw',ascending=False).round(0); print('\n'+label+'\n'+o.to_string(index=False)); return o
if __name__=='__main__':
    o=run(d,'all long ā'); o.to_csv('results/vowel_a_by_district.csv',index=False)
    e=d[(d.vowel!='ā')|d.word.str.contains('ā[nṇṁm]')]; run(e,'only ā in words with ā before n, ṇ or m (like pāṇī)',(6,8,8,8))
    f=d[(d.vowel!='ā')|d.word.str.contains('ā$')]; run(f,'only words ending in ā',(8,8,8,8))
