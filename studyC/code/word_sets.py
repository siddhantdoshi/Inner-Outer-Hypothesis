"""Which meanings teach the borders and which test the two stories (stage 3). Decided from published labels and coverage only; no map is looked at.
W1 a meaning needs 20 of the 31 languages known.   W2 published replacement rate below the median of our rated meanings -> TEST. At or above it, or vocabulary without a published rate -> BORDERS.
W3 grammar without a published rate (endings, phrases) and the sound patterns -> SECOND TEST, reported separately.   W4 no meaning is in two sets; late loans are already marked as loans and count as unknown."""
import sys; sys.argv=['x','lib']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,outer_catalogue as O; from outer_catalogue import C,A,NM
def answers():
    """(list, meaning) -> {language: set of words}, corrected groupings"""
    import list_a_load; q=list_a_load.load(); D={('A',m):A.cells(q,m) for m in A.ITEMS}; c=C.cells(pd.read_pickle('data/listc/raw_all.pkl')); D.update({('C',m):c[m] for m in c}); return {k:{v:w[0] for v,w in d.items() if w[0]} for k,d in D.items()}
def sets():
    D=answers(); L=pd.read_csv('results/meaning_labels.csv').set_index(['list','meaning']); r=[]
    for (l,m),d in D.items():
        n=sum(v in d for v in NM)
        if n<20: continue
        x=L.loc[(l,m)] if (l,m) in L.index else None; r.append((l,m,n,x.type if x is not None else 'grammar',x.replacement_rate if x is not None else np.nan))
    t=pd.DataFrame(r,columns='list meaning known type rate'.split()); md=t.rate.median(); t['set']=np.where(t.rate<md,'test',np.where(t.rate>=md,'borders',np.where(t.type=='grammar','second test','borders'))); return t,md,D
if __name__=='__main__':
    t,md,D=sets(); t.to_csv('results/word_sets.csv',index=False); print('median rate',round(md,3)); print(t.groupby(['set','list']).size().unstack(fill_value=0)); print(t.groupby('set').known.describe().round(1).to_string())
    for s in ('test','borders','second test'): print(s,':',', '.join(t[t.set==s].meaning))
    K={s:np.array([[v in D[l,m] for v in NM] for l,m in zip(t[t.set==s].list,t[t.set==s].meaning)]) for s in ('test','borders','second test')}; pd.to_pickle(K,'data/word_masks.pkl')
