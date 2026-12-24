import pandas as pd,glob,numpy as np
from concurrent.futures import ThreadPoolExecutor
C=['language','languagesKnown','gender','state','district','pincode','stay(years)','isTranscriptionAvailable']
fs=[f for f in glob.glob('data/raw/*/*.parquet') if f.split('/')[2] not in('Urdu','Bengali','Odia','Marathi')]
def rd(f):
    d=pd.read_parquet(f,columns=C); d['languagesKnown']=d.languagesKnown.map(lambda x:'|'.join(sorted(map(str,x))) if x is not None else '')
    return d.groupby(['language','languagesKnown','gender','state','district','pincode','stay(years)'],dropna=False).size().rename('n').reset_index()
with ThreadPoolExecutor(6) as e: d=pd.concat(e.map(rd,fs))
d['yrs']=pd.to_numeric(d['stay(years)'].astype(str).str.extract(r'\((\d+)\)')[0],errors='coerce'); d['nplaces']=d['stay(years)'].astype(str).str.count(r'\(')
d['st']=d.state.str.replace(' ','')
d['spk']=d.pincode.astype(str)+'|'+d.gender.astype(str)+'|'+d['stay(years)'].astype(str)+'|'+d.languagesKnown
s=d.groupby(['spk','language']).agg(n=('n','sum'),yrs=('yrs','first'),st=('st','first'),dist=('district','first'),known=('languagesKnown','first'),g=('gender','first'),npl=('nplaces','first')).reset_index()
s=s[(s.npl==1)&s.yrs.between(18,80)]; s['band']=pd.cut(s.yrs,[17,25,35,45,80],labels=['18-25','26-35','36-45','46+'])
print('years distribution by state'); print(s.groupby('st').yrs.describe()[['count','25%','50%','75%']].query('count>300').round(0).to_string())
reg={'Rajasthan':'Rajasthani|Marwari|Marwadi|Shekhawati|Jaipuri|Dhundhari|Mewari|Harauti|Bagri|Mewati|Wagdi','Haryana':'Haryanvi|Bagri|Mewati','Bihar':'Bhojpuri|Magahi|Maithili|Angika|Bajjika|Bihari|Surjapuri','UttarPradesh':'Bhojpuri|Awadhi|Bundeli|Khariboli|Braj|Kannauji','MadhyaPradesh':'Malvi|Nimadi|Bundeli|Bagheli|Bhili|Gondi','Gujarat':'Gujarati','Punjab':'Punjabi'}
print('\nHindi-labelled speakers: share who list a regional language as known')
for st,p in reg.items():
    x=s[(s.st==st)&(s.language=='Hindi')]; x=x.assign(k=x.known.str.contains(p)); t=x.groupby('band',observed=False).k.agg(['mean','size']); print(f'{st:14s}',' '.join(f'{b}: {r["mean"]:.0%} (n={int(r["size"])})' for b,r in t.iterrows()))
print('\nEstimated share labelled Hindi (Hindi files are a 1-in-8 sample, so weighted x8; same districts)')
for st,p in reg.items():
    x=s[(s.st==st)&(s.language.eq('Hindi')|s.language.str.contains(p))]; w=np.where(x.language=='Hindi',8,1); x=x.assign(w=w*x.n,h=(x.language=='Hindi')*w*x.n); t=x.groupby('band',observed=False)[['h','w']].sum(); print(f'{st:14s}',' '.join(f'{b}: {r.h/r.w:.0%}' for b,r in t.iterrows()))
# within local-labelled transcripts: hindi vs local function words by age
c=pd.read_parquet('data/clean.parquet',columns=['language','state','district','iso','speakerID','gender']); c['yrs']=pd.to_numeric(c.speakerID.str.extract(r'\((\d+)\)$')[0],errors='coerce'); c=c[c.yrs.between(18,80)]
H=r'\b(?:hai|haiṁ|rahā|rahē|huā|huē|huī|yahāṁ|kucha|mēṁ)\b'
c['H']=c.iso.str.count(H)/c.iso.str.split().str.len(); c['band']=pd.cut(c.yrs,[17,25,35,45,80],labels=['18-25','26-35','36-45','46+'])
print('\nStandard-Hindi function words, share of all words, LOCAL-labelled speakers (speaker means); rho = rank correlation with years')
from scipy.stats import spearmanr
for name,q in {'Rajasthan':c.state.eq('Rajasthan')&c.language.isin(['Marwari','Rajasthani','Shekhawati']),'Bhojpuri':c.language.eq('Bhojpuri'),'Magahi':c.language.eq('Magahi'),'Bajjika':c.language.eq('Bajjika'),'Maithili (8th Schedule)':c.language.eq('Maithili'),'Angika':c.language.eq('Angika')}.items():
    x=c[q].groupby('speakerID').agg(H=('H','mean'),yrs=('yrs','first'),band=('band','first'),dist=('district','first'),n=('H','size')); x=x[x.n>=3]
    y=x.H-x.groupby('dist').H.transform('mean'); r=spearmanr(x.yrs,y)
    print(f'{name:24s}',' '.join(f'{b}: {v.H.mean():.3f} (n={len(v)})' for b,v in x.groupby('band',observed=False)),f'| within-district rho={r[0]:.2f} p={r[1]:.1g}')
