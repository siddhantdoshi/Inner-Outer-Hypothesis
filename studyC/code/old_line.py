"""Rule D5: was the line round the middle already there in the older stages? For forms that split middle from edges today (leaving out the language in question), does the older record stand on the side its region has today?
If the line is ancient: the older stage agrees with its region about as often as the modern language does. If it is recent: about as often as chance."""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd; from old_change import records,MID
S=records(); a=pd.read_csv('results/list_a_matrix.csv').set_index('meaning'); L=list(a.columns[1:]); R=np.random.default_rng(1)
def share(m,ls): v=[a.loc[m,l] for l in ls if a.loc[m,l]>=0]; return np.mean(v) if v else np.nan
rows=[]
for x in S[(S.now>=0)].itertuples():
    mid=share(x.meaning,[l for l in L if l in MID and l!=x.language]); edge=share(x.meaning,[l for l in L if l not in MID and l!=x.language]); d=mid-edge; e=int((d>0)==x.middle); other=mid if not x.middle else edge
    rows.append((x.meaning,x.language,x.middle,abs(d),e,x.now,x.then,edge if not x.middle else mid,other,x.stage))
T=pd.DataFrame(rows,columns='meaning language middle contrast expected now then region other stage'.split()); T.to_csv('results/old_line.csv',index=False)
for cut in (.3,.4,.5):
    u=T[(T.contrast>=cut)]; o=u[u.then!='both']; t=(o.then=='tracked').astype(int); print(f'\ncontrast >= {cut}: {u.meaning.nunique()} forms, {len(u)} records ({(u.then=="both").sum()} with both words)')
    for n,k in (('all',o.index),('middle',o[o.middle].index),('edges',o[~o.middle].index)):
        q=o.loc[k]; tt=t.loc[k]; b=(tt==q.expected).mean(); m=(q.now==q.expected).mean()
        base=np.array([(R.permutation(tt.values)==q.expected.values).mean() for _ in range(4000)]); print(f'  {n:7s} {len(q):3d} records: on its region\'s side today {m:.0%}, in the older stage {b:.0%}; shuffled {base.mean():.0%} (95% up to {np.quantile(base,.95):.0%}), chance {(base>=b).mean():.3f}')
u=T[(T.contrast>=.4)&(T.then!='both')]; t=(u.then=='tracked').astype(int)
print('\nolder stage on the OTHER region\'s side:'); [print(f"  {'middle' if x.middle else 'edge  '} {x.language}: {x.meaning} ({x.stage}); today {'with its region' if x.now==x.expected else 'also against it'}") for x in u[t!=u.expected].itertuples()]
