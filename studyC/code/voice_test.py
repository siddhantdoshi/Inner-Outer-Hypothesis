import pandas as pd,numpy as np
from scipy.sparse.csgraph import connected_components
E=np.load('data/voice/emb.npy'); c=pd.read_csv('data/voice/all.csv')
E=E-E[(c['set']=='calib').values].mean(0); E/=np.linalg.norm(E,axis=1,keepdims=True)
def halves(s):
    A,B={},{}
    for k,g in c[c['set']==s].groupby('spk'):
        i=g.index.values
        if len(i)>=4: h=len(i)//2; A[k]=E[i[:h]].mean(0); B[k]=E[i[h:]].mean(0)
    n=lambda D:np.array([D[k]/np.linalg.norm(D[k]) for k in A]); return list(A),n(A)@n(B).T
k,S=halves('calib'); o=~np.eye(len(k),dtype=bool); same,diff=S.diagonal(),S[o]
th=min(np.linspace(-.5,1,301),key=lambda t:abs((same<t).mean()-(diff>=t).mean())); print(f'calibration: {len(k)} speakers | same person median {np.median(same):.2f}, different {np.median(diff):.2f} | threshold {th:.2f}, error rate {(diff>=th).mean():.0%}'); t1=np.quantile(diff,.99)
R=np.random.default_rng(0)
for s in ['control','stock1','stock2']:
    k,S=halves(s); S2=(S+S.T)/2; o=~np.eye(len(k),dtype=bool); f=(S2[o]>=th).mean(); b=[]
    for _ in range(500):
        q=R.integers(len(k),size=len(k)); Q=S2[np.ix_(q,q)]; m=q[:,None]!=q[None]; b.append((Q[m]>=th).mean())
    G=(S2>=t1)&o; nc=connected_components(G)[0]
    print(f'{s}: {len(k)} speakers | same key {np.median(S.diagonal()):.2f} | different keys median {np.median(S2[o]):.2f} | pairs above threshold {f:.0%} (95% {np.quantile(b,.025):.0%}-{np.quantile(b,.975):.0%}) | above strict (1% error) {(S2[o]>=t1).mean():.0%} | distinct voices if strict links merged: {nc}')

# calibration pairs from the SAME district (shared recording conditions)
k,S=halves('calib'); dk=c[c['set']=='calib'].groupby('spk').src.first().loc[k].values; m=(dk[:,None]==dk[None])&~np.eye(len(k),dtype=bool)
print('calibration, different people in same district: n',m.sum(),'median',round(np.median(S[m]),2),'above threshold',round((S[m]>=th).mean(),3),'above strict',round((S[m]>=t1).mean(),3))
K={}
for s in ['control','stock1','stock2']: K[s]=halves(s)
def mean(s):
    n=[];
    for k,g in c[c['set']==s].groupby('spk'): e=E[g.index].mean(0); n.append(e/np.linalg.norm(e))
    return np.array(n)
a,b,d=mean('stock1'),mean('stock2'),mean('control'); print('across sets, share above threshold: stock1-stock2',round((a@b.T>=th).mean(),2),'stock1-control',round((a@d.T>=th).mean(),2),'stock2-control',round((b@d.T>=th).mean(),2))
