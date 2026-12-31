"""Do the ancient texts still help if none of them shows the local speech of the middle? Ashoka's inscriptions there are in the eastern court language, so only the north-west, west and east speak for themselves.
Strong old lines (a second migration that marked over half the words) are split by where the places with texts fall. Uses the ge histories of history_gains.py.   -> results/gains_witness.csv"""
import sys; sys.path.insert(0,'code'); import glob,numpy as np,pandas as pd,history_gains as G
def load(lo,hi): F=[np.load(f) for f in sorted(glob.glob('data/ge_[0-9]*.npz')) if lo<=int(f.split('_')[-1][:-4])<hi]; return [np.concatenate([f[k] for f in F]) for k in 'XyZ']
X,y,_=load(1_000_000,2_000_000); V,z,Z=load(2_000_000,3_000_000); q=y[:,3]<=.3; X,y=X[q],y[q]; q=z[:,3]<=.3; V,z,Z=V[q],z[q],Z[q]
old=lambda y:(y[:,1]==1)|((y[:,4]>0)&(y[:,5]==-1)); a0,o0=old(y),old(z); A,B=G.inputs(G.split(X)),G.inputs(G.split(V)); L=np.log(20); two=(z[:,1]==1)&(z[:,2]>.5)
T3=Z[:,G.THREE]; same3=(T3.sum(1)==0)|(T3.sum(1)==3); braj=Z[:,G.NM.index('Braj')].astype(bool); apart=(T3!=braj[:,None]).all(1) # all three on the other side from Braj
g={'all strong lines':two,'the three places on different sides':two&~same3,'the three on the same side':two&same3,'Braj on one side, all three on the other':two&apart}
print({k:int(v.sum()) for k,v in g.items()})
out=[]
for k in ('as now: 59 test words, today','ancient texts, 3 places, thin and partly copied','ancient texts, only 3 places','ancient texts, 6 places','both kinds of text'):
    a,b=A[k](),B[k](); mu,sd=a.mean(0),a.std(0)+1e-6; s=np.mean([G.teach(((a-mu)/sd).astype(np.float32),a0,((b-mu)/sd).astype(np.float32),i) for i in range(3)],0)-np.log(a0.mean()/(1-a0.mean())); out.append(dict(what=k,**{n:(s[m]>L).mean() for n,m in g.items()},not_old=(s[~o0]>L).mean()))
out=pd.DataFrame(out).round(3); out.to_csv('results/gains_witness.csv',index=False); print(out.to_string(index=False))
