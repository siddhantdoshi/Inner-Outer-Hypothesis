import pandas as pd,numpy as np
E=np.load('data/voice/wide.npy'); c=pd.read_csv('data/voice/wide.csv'); E/=np.linalg.norm(E,axis=1,keepdims=True); n=lambda x:x/np.linalg.norm(x,axis=-1,keepdims=True); R=np.random.default_rng(0); out=[]
for g in ['Female','Male']:
    q=(c.gender==g).values; X=E[q]; m=c[q].reset_index(drop=True); X=n(X-X[(m.dist!='KNOWN DUPLICATES').values].mean(0))
    a=[];b=[];k=[]
    for key,i in m.groupby(['dist','spk']).groups.items():
        i=list(i); a.append(X[i[::2]].mean(0)); b.append(X[i[1::2]].mean(0)); k.append((*key,m.rg[i[0]]))
    a,b=n(np.array(a)),n(np.array(b)); S=(a@b.T+b@a.T)/2; k=np.array(k); D=k[:,0]; real=D!='KNOWN DUPLICATES'
    cross=(D[:,None]!=D[None])&real[:,None]&real[None]; th=np.quantile(S[cross],.99); same=S.diagonal()[real]
    print(f'{g}: same key median {np.median(same):.2f}, other-district median {np.median(S[cross]):.2f}, strict cut {th:.2f}, same-key pairs above cut {(same>=th).mean():.0%}')
    for x in np.unique(D):
        i=np.where(D==x)[0]
        if len(i)<8: continue
        s=S[np.ix_(i,i)]; o=~np.eye(len(i),dtype=bool); diffrg=(k[i,2][:,None]!=k[i,2][None])&o; h=(s>=th)&o; B=[]
        for _ in range(300):
            z=R.integers(len(i),size=len(i)); mm=z[:,None]!=z[None]; B.append(h[np.ix_(z,z)][mm].mean())
        out.append(dict(district=x,gender=g,keys=len(i),median=np.median(s[o]),pairs_like_same_person=h[o].mean(),lo=np.quantile(B,.025),hi=np.quantile(B,.975),different_block=h[diffrg].mean() if diffrg.any() else np.nan,keys_with_a_match=h.any(1).mean()))
t=pd.DataFrame(out).sort_values('pairs_like_same_person',ascending=False); t.to_csv('results/voice_wide.csv',index=False); print(t.round(3).to_string(index=False))
