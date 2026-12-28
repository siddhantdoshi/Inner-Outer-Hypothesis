"""How fast do languages change their word for a meaning? From dated older stages (rule: both the older and today's answer known, only one of the two words then), against published rates.
A record that shows one word does not prove the other was absent, so the share changed is an upper limit for 'replaced' and says nothing about words that came and went. Dates: middle of the texts used, years before 1900."""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd; from old_change import records
AGE={'Marathi':(600,'Old Marathi, about 1300'),'Punjabi':(350,'Adi Granth, about 1550'),'Awadhi':(400,'about 1500'),'Marwari':(400,'about 1500'),'Gujarati':(500,'about 1400'),'Bengali':(700,'about 1200 (few)'),'Maithili':(550,'about 1350 (few)'),'Hindi-Urdu':(400,'about 1500 (few)')}
def per(k,n,t):
    """rate per 1,000 years if changes are random in time, with a 90% range (Beta posterior on the share)"""
    g=np.random.default_rng(1).beta(k+.5,n-k+.5,20000); r=-np.log(1-g)/t*1000; return np.median(r),np.quantile(r,.05),np.quantile(r,.95)
if __name__=='__main__':
    S=records(); u=S[(S.now>=0)&(S.then!='both')].copy(); u['ch']=(u.then=='tracked').astype(int)!=u.now; lab=pd.read_csv('results/meaning_labels.csv'); lab=lab[lab.list=='A'].set_index('meaning'); u['type']=u.meaning.map(lab.type).fillna('grammar'); u['pub']=u.meaning.map(lab.replacement_rate); u['age']=u.language.map(lambda l:AGE[l][0]); R=[]
    for l,g in u.groupby('language'): R.append((l,AGE[l][1],int(g.ch.sum()),len(g),*np.round(per(g.ch.sum(),len(g),AGE[l][0]),2)))
    f=lambda g:(int(g.ch.sum()),len(g),*np.round(per(g.ch.sum(),len(g),np.average(g.age)),2)); R.append(('all','',*f(u))); [R.append((f'all, {t}','',*f(g))) for t,g in u.groupby('type')]; p=u.dropna(subset=['pub']); m=p['pub'].median(); R.append((f'published rate below {m:.2f}','',*f(p[p['pub']<m]))); R.append((f'published rate {m:.2f} or more','',*f(p[p['pub']>=m])))
    t=pd.DataFrame(R,columns=['group','date','changed','records','rate','low','high']); t.to_csv('results/dated_rates.csv',index=False); print(t.to_string(index=False)); print('published rate, mean over the same meanings:',round(p['pub'].mean(),2))
