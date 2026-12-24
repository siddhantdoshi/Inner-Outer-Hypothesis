"""Pass marks from 07-audio-pilot.md. Listening-kit tokens are never used for learning."""
import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler; from sklearn.pipeline import make_pipeline; from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupKFold; from sklearn.metrics import roc_auc_score as AUC
R=np.random.default_rng(0); o=pd.read_csv('data/audio_l/tokens.csv'); E=np.load('data/audio_l/emb.npy'); AC=[c for c in o if c[0]=='F' or c in('gap_prev','gap_next','dip')]
o['i']=range(len(o)); r=o[(o.set=='ref')&(o.conf>=.3)]; r=r[r.groupby(['spk','word']).cumcount()<3]; r['v']=r.word.str.extract(r'(.)[lḷ]')[0]+'_'+r.word.str.extract(r'[lḷ](.)')[0]
X={'acoustic':o[AC].values,'model':E}; mk=lambda k:make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(C=.3 if k=='acoustic' else .002,max_iter=3000,class_weight='balanced'))
y=(o.y=='ḷ').values.astype(int); print(r.groupby(['language','y']).agg(n=('t','size'),spk=('spk','nunique'),words=('word','nunique')).to_string())
def ci(t,s,g):
    u=np.unique(g); b=[]
    for _ in range(300):
        q=np.concatenate([np.where(g==a)[0] for a in R.choice(u,len(u))]); 
        if 0<t[q].mean()<1: b.append(AUC(t[q],s[q]))
    return f'{AUC(t,s):.2f} ({np.quantile(b,.025):.2f}-{np.quantile(b,.975):.2f})'
def matched(q):  # same vowels on both sides, so vowels cannot give the answer away
    k=q.groupby(['v','y']).size().unstack(fill_value=0); n=k.min(axis=1); return pd.concat([g.sample(n[v],random_state=1) for (v,_),g in q.groupby(['v','y']) if n[v]>0])
P={}
for k in X:
    print(f'\n== {k}')
    for L in ('Marathi','Gujarati'):
        q=r[r.language==L]; s=np.zeros(len(q)); I=q.i.values
        for a,b in GroupKFold(5).split(I,groups=q.spk): s[b]=mk(k).fit(X[k][I[a]],y[I[a]]).decision_function(X[k][I[b]])
        s2=np.zeros(len(q)); wd=q.word.values
        for a,b in GroupKFold(5).split(I,groups=wd): s2[b]=mk(k).fit(X[k][I[a]],y[I[a]]).decision_function(X[k][I[b]])
        z=pd.Series(s,index=q.index); mm=matched(q); M2=r[r.language!=L]; M=mk(k).fit(X[k][M2.i],y[M2.i]); c=M.decision_function(X[k][I])
        print(f' {L}: new speakers {ci(y[I],s,q.spk.values)} | new speakers, vowels matched {AUC(y[mm.i],z[mm.index]):.2f} (n={len(mm)}) | new WORDS {ci(y[I],s2,wd)} | learnt on the other language {ci(y[I],c,q.spk.values)}')
    P[k]=mk(k).fit(X[k][r.i],y[r.i])
a=pd.read_csv('audio_check/listening_answers.csv',encoding='utf-8-sig').rename(columns={'id':'uid','l':'heard'}); u=o[o.set=='user'].merge(a[['uid','heard','sure','exclude']],on='uid'); u['h']=u.heard.str.contains('retroflex').astype(int); ok=(u.sure!='guess')&u.exclude.isna()&(u.conf>=.3)
print(f'\n== listening kit 1: {len(u)} located, {int(ok.sum())} usable ({int(u.h[ok].sum())} retroflex)')
for k in X:
    s=P[k].decision_function(X[k][u.i]); u[k]=s; t=u.h[ok].values; v=s[ok]; au=AUC(t,v); p=np.mean([AUC(R.permutation(t),v)>=au for _ in range(4000)]); print(f' {k}: AUC {ci(t,v,np.arange(len(t)))} chance p={p:.3f}')
print(u[['uid','word','heard','sure','conf','acoustic','model']].round(2).sort_values('model').to_string(index=False))
c=P['acoustic'][-1].coef_[0]; print('\nacoustic cues, strongest:',', '.join(f'{AC[i]} {c[i]:+.2f}' for i in np.argsort(-abs(c))[:8]))
