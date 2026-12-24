import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler; from sklearn.pipeline import make_pipeline; from sklearn.model_selection import GroupKFold
mk=lambda:make_pipeline(StandardScaler(),LogisticRegression(C=.002,max_iter=3000,class_weight='balanced'))
o=pd.read_csv('data/audio_l/tokens.csv'); E=np.load('data/audio_l/emb.npy'); r=o[(o.set=='ref')&(o.conf>=.3)]; r=r[r.groupby(['spk','word']).cumcount()<3]; y=(r.y=='ḷ').astype(int).values; X=E[r.index]
s=np.zeros(len(r))
for a,b in GroupKFold(10).split(X,groups=r.spk): s[b]=mk().fit(X[a],y[a]).decision_function(X[b])
cl=lambda w:'black' if w.startswith(('kāl','kāḷ')) else 'yellow' if w.startswith(('pīl','pīḷ','pival','pivaḷ')) else 'cloud' if w.startswith(('vādaḷ','bādal')) else 'blue' if w.startswith(('nīl','nīḷ','niḷ','nil')) else 'plain' if '​'==w else None
g=r.assign(score=s,cls=r.word.map(cl),group=r.language,spk=r.spk); g.loc[g.y=='l','cls']=g.loc[g.y=='l','cls'].fillna('plain'); g=g.dropna(subset=['cls']).drop_duplicates(['spk','cls'])
t=pd.concat([pd.read_csv(f'data/map_l/tok{i}.csv') for i in (0,1)],ignore_index=True); Z=np.concatenate([np.load(f'data/map_l/emb{i}.npy') for i in (0,1)]); t['score']=mk().fit(X,y).decision_function(Z); print('aligned badly, dropped:',int((t.conf<.3).sum()),'of',len(t)); t=t[t.conf>=.3]
a=pd.concat([t,g[['group','cls','word','spk','district','score','conf']]],ignore_index=True); a['v']=np.where(a.score>.5,'retroflex',np.where(a.score<-.5,'plain','unclear')); a.to_csv('results/map_l_tokens.csv',index=False)
def wil(k,n):
    if n==0: return (np.nan,)*3
    p=k/n; z=1.96; c=(p+z*z/2/n)/(1+z*z/n); h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return p,c-h,c+h
R=[]
for G,q in a.groupby('group'):
    for n,c in (('black+yellow',['black','yellow']),('cloud',['cloud']),('blue',['blue']),('plain words',['plain'])):
        w=q[q.cls.isin(c)]; k=(w.v=='retroflex').sum(); N=(w.v!='unclear').sum(); R.append((G,n,len(w),k,N,*wil(k,N),(w.v=='unclear').mean() if len(w) else np.nan))
R=pd.DataFrame(R,columns=['group','words','n','retro','clear','share','lo','hi','unclear']); R.to_csv('results/map_l.csv',index=False)
R['txt']=[f'{x.retro}/{x.clear} = {x.share:.0%} ({x.lo:.0%}-{x.hi:.0%}), unclear {x.unclear:.0%}' if x.clear else '-' for x in R.itertuples()]; p=R.pivot(index='group',columns='words',values='txt')[['black+yellow','cloud','blue','plain words']]; pd.set_option('display.width',250); print(p.loc[R[R.words=='black+yellow'].sort_values('share',ascending=False).group].to_string())
by=t[t.cls.isin(['black','yellow'])&(t.v if 'v' in t else a.loc[t.index].v).ne('unclear')] if False else a[a.cls.isin(['black','yellow'])&(a.v!='unclear')]; d=by.groupby(['group','district']).v.agg(lambda s:f"{(s=='retroflex').sum()}/{len(s)}"); print('\nblack+yellow by district:'); print({k:v for k,v in d.items() if int(v.split('/')[1])>=4 and k[0] not in('Bengali','Bhojpuri')})
print('\nHaryana, speakers with/without local words:',{k:f"{(x.v=='retroflex').sum()}/{(x.v!='unclear').sum()}" for k,x in a[(a.group=='Haryana')&a.cls.isin(['black','yellow','cloud'])].groupby('local')})
