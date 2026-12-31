"""How far do two independent sources for the SAME place agree on the word for a meaning? Used to set how much error a perfectly good text still carries (note 24).
Modern sources: Grierson 1928, field surveys, Kogan 2016, Wiktionary. For each language and meaning, each source gives at most two words (rule C3). Only invariant to who is right: any shared word counts as agreement.
Neighbours: the same comparison with one of the four nearest languages, from the other source, for scale. No line, map or story is looked at. -> results/source_agreement.csv"""
import sys; sys.argv=['x','lib']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,word_sets as S,list_a_load; from history_real import NM,D2
A,C=S.A,S.C; r=pd.read_pickle('data/listc/raw_all.pkl'); print(r.kind.value_counts().to_dict())
K={k:C.cells(r,kinds=(k,)) for k in ('survey','kogan','wikt','kogancheck')}; q=list_a_load.load(); t=pd.read_csv('results/word_sets.csv'); test=set(t[t.set=='test'].meaning); rows=[]
nb={v:[NM[j] for j in np.argsort(D2[i])[1:5]] for i,v in enumerate(NM)}
def add(a,b,x,y):
    for m in set(x)&set(y):
        for v in x[m]:
            w=x[m][v][0]
            if not w: continue
            if v in y[m] and y[m][v][0]: rows.append((a,b,'same place',v,m,bool(w&y[m][v][0])))
            for u in nb.get(v,()):
                if u in y[m] and y[m][u][0]: rows.append((a,b,'near neighbour',v,m,bool(w&y[m][u][0])))
for a,b in (('survey','kogan'),('survey','wikt'),('kogan','wikt'),('survey','kogancheck')): add(a,b,K[a],K[b])
# within the surveys: two villages of one language, the closest thing to two texts from one area
d=r[(r.kind=='survey')&~r.form.isin(['?','','-'])]; g=np.random.default_rng(0)
for (v,m),x in d.groupby(['v','meaning']):
    p=x.place.unique()
    if len(p)<2 or m not in K['survey']: continue
    p=g.choice(p,2,False); w=[C.cells(x[x.place==i],kinds=('survey',)).get(m,{}).get(v,(set(),))[0] for i in p]
    if w[0] and w[1]: rows.append(('survey','survey, another village','same place',v,m,bool(w[0]&w[1])))
d=pd.DataFrame(rows,columns='one other where language meaning agree'.split()); d['kind']=np.where(d.meaning.isin(test),'test (slow)','border (fast)')
o=d.groupby(['one','other','where','kind']).agree.agg(['mean','size']).round(3); o.to_csv('results/source_agreement.csv'); print(o.to_string()); x=d[(d['where']=='same place')].groupby(['one','other','language']).agree.agg(['mean','size']); x=x[x['size']>=20]; print('spread between languages, 10-50-90%:',x['mean'].quantile([.1,.5,.9]).round(2).tolist(),len(x))
