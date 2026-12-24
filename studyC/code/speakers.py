"""Label-free speaker grouping. RULES FIXED BEFORE RESULTS (2026-12-23):
speakers: >=10 transcribed utterances (cap 60, random). units: words and word-final 1-3 letter strings used by >=5% of speakers and
image-general (found with >=100 images; no image holds >3% of its uses). Rates -> arcsine sqrt -> centre -> PCA (10 PCs).
Q1 any groups? dip test for >1 peak on PC1-5 (Holm). Q2 how many? GMM BIC k=1..10. Q3 is each split real? axis between two neighbouring groups
is learnt on half the speakers and dip-tested on the other half. Q4 stable? ARI over 40 resamples of speakers(80%) and units(50%).
Labels are only read after the fit, for description."""
import sys,numpy as np,pandas as pd,diptest,warnings,collections
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score as ARI
from scipy import sparse
warnings.filterwarnings('ignore'); R=np.random.default_rng(1); reg=sys.argv[1]; TAG='_'.join(sys.argv[1:])
d=pd.read_parquet('data/clean.parquet',columns=['language','state','district','iso','speakerID','referenceImage','lon','lat'])
d=d[d.state.isin({'raj':['Rajasthan'],'rajguj':['Rajasthan','Gujarat']}[reg])&~d.language.isin(['Urdu'])]
d=d[~d.language.isin(['Hindi'])] if 'local' in sys.argv else d; d=d.sample(frac=1,random_state=1); d['key']=d.speakerID+'|'+d.language; F=d.iso.str.contains(r'raṁga .*najara|najara ā').groupby(d.key).transform('mean'); print('stock-phrase speakers dropped' if 'noformula' in sys.argv else 'kept', d.key[F>.2].nunique()); d=d[F<=.2] if 'noformula' in sys.argv else d; d=d[d.groupby('key').cumcount()<60]
d=d[d.groupby('key').key.transform('size')>=10].reset_index(drop=True)
def an(t):
    s=set()
    for w in t.split():
        s.add(w); s.update('-'+w[-k:] for k in (1,2,3) if len(w)>k)
    return list(s)
cv=CountVectorizer(analyzer=an,binary=True,min_df=50); X=cv.fit_transform(d.iso).tocsr().astype(float); V=np.array(cv.get_feature_names_out())
im,_=pd.factorize(d.referenceImage); I=sparse.csr_matrix((np.ones(len(d)),(im,range(len(d))))); IX=(I@X).tocsc(); tot=np.asarray(X.sum(0)).ravel()
sp,names=pd.factorize(d.key); n=np.bincount(sp); S=sparse.csr_matrix((1/n[sp],(sp,range(len(d))))); P=np.asarray((S@X).todense())
ok=(np.diff(IX.indptr)>=100)&(np.asarray(IX.max(0).todense()).ravel()/tot<=.03)&((P>0).mean(0)>=.05)
P,V=P[:,ok],V[ok]; T=np.arcsin(np.sqrt(np.clip(P,0,1))); print(f'{reg}: speakers {len(P)}, units {len(V)}')
def pcs(T,k=10):
    C=T-T.mean(0); U,s,W=np.linalg.svd(C,full_matrices=False); return U[:,:k]*s[:k],s**2/(s**2).sum(),W
Z,ev,W=pcs(T); print('variance PC1-5',ev[:5].round(3))
pv=[diptest.diptest(Z[:,i])[1] for i in range(5)]; print('Q1 dip p (Holm x5) PC1-5',[round(min(1,p*5),4) for p in pv])
for i in range(3):
    o=np.argsort(W[i]); print(f' PC{i+1} -:',' '.join(V[o[:14]]),'| +:',' '.join(V[o[::-1][:14]]))
gm=lambda Z,k:GaussianMixture(k,covariance_type='full',reg_covar=1e-3,n_init=4,random_state=0).fit(Z[:,:5])
b=[gm(Z,k).bic(Z[:,:5]) for k in range(1,11)]; K=int(np.argmin(b))+1; print('Q2 BIC minus min',{k+1:int(x-min(b)) for k,x in enumerate(b)},'-> k',K)
G=gm(Z,K); c=G.predict(Z[:,:5]); pr=G.predict_proba(Z[:,:5]).max(1)
print('Q3 held-out dip p per pair (small = real gap)')
h=R.random(len(Z))<.5
for i in range(K):
    for j in range(i+1,K):
        a,bm=[(c==q)&h for q in (i,j)]; t=((c==i)|(c==j))&~h
        if min(a.sum(),bm.sum())<8 or t.sum()<20: continue
        w=np.linalg.pinv(np.cov(Z[a].T)*.5+np.cov(Z[bm].T)*.5+np.eye(10)*1e-3)@(Z[a].mean(0)-Z[bm].mean(0)); print(f'  {i}-{j}: {diptest.diptest(Z[t]@w)[1]:.3f}',end='')
A=[]
for _ in range(40):
    s=R.random(len(T))<.8; u=R.random(len(V))<.5; z=pcs(T[s][:,u])[0]; A.append(ARI(c[s],gm(z,K).predict(z[:,:5])))
print(f'\nQ4 ARI median {np.median(A):.2f} (10-90%: {np.quantile(A,.1):.2f}-{np.quantile(A,.9):.2f}); speakers with membership <90%: {(pr<.9).mean():.0%}')
m=d.groupby(sp).agg(language=('language','first'),district=('district','first'),lon=('lon','first')); m['c']=c
look=['hai','chē','chai','rō','kō','nō','kā','kōnī','mēṁ','māṁ','thā','chōrō','ghaṇā','-yō','-ēṛō','-ēṛā','-ḍā','-ō']
for k in range(K):
    q=c==k; z=(T[q].mean(0)-T[~q].mean(0))/(T.std(0)+.02); top=[V[i] for i in np.argsort(-z)[:16]]
    print(f'\n[{k}] n={q.sum()} | {dict(collections.Counter(m.district[q]).most_common(5))} | {dict(collections.Counter(m.language[q]).most_common(4))}\n  typical:',' '.join(top),'\n  rates:',{x:round(float(P[q][:,V==x].mean()),2) for x in look if (V==x).any()})
pd.DataFrame(dict(speaker=names,cluster=c,prob=pr,language=m.language,district=m.district)).to_csv(f'results/speaker_groups_{TAG}.csv',index=False)
np.savez(f'results/speaker_groups_{TAG}.npz',Z=Z,c=c)
