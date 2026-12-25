"""The test that matters for a second migration: is there a NEW word shared by languages on OPPOSITE edges and missing in the middle? Lists every word shared by 3+ outside languages of a middle-shaped form, who has it, and whether they lie on opposite sides."""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,re,collections; from form_shapes import NM,XY; import list_a_build as A,list_c_build as Cc; from list_a_load import load as la
s=pd.read_csv('results/form_shapes.csv'); s=s[s.middle>=.5]; q=la(); D={('A',m):A.cells(q,m) for m in A.ITEMS}; dc=Cc.cells(pd.read_pickle('data/listc/raw_all.pkl')); D.update({('C',m):v for m,v in dc.items()})
def inside_hull(edge,mid): # do these outside languages surround the form's own middle? widest empty angle seen from the middle's centre
    c=XY[mid].mean(0); d=XY[edge]-c; g=np.sort(np.degrees(np.arctan2(d[:,1],d[:,0]))); return np.diff(np.r_[g,g[0]+360]).max()
o=[]
for _,r in s.iterrows():
    l,rest=r.form.split(': ',1); m=re.sub(r' \([^()]*(\([^()]*\))?[^()]*\)$','',rest)
    if (l,m) not in D: continue
    d=D[l,m]; p=r[NM].values.astype(float); edge=[i for i in range(len(NM)) if p[i]>=.5]; mid=[i for i in range(len(NM)) if p[i]<.5]; c=collections.defaultdict(list); w=collections.Counter(); kn=0
    for i in edge:
        if NM[i] in d and d[NM[i]][0]: kn+=1; [c[g].append(i) for g in set(d[NM[i]][0]) if not g.startswith('alone')]
    for i in mid:
        if NM[i] in d: w.update(set(d[NM[i]][0]))
    for g,v in c.items():
        if len(v)>=3: a=inside_hull(v,mid); o.append((l,m,g,len(v),kn,w[g],len(mid),round(a),a<180,', '.join(NM[i] for i in v)))
o=pd.DataFrame(o,columns='list meaning word outside_with outside_known middle_with middle_size widest_gap both_sides outside_languages'.split()); o.to_csv('results/edge_words.csv',index=False)
for r in o[o.both_sides&(o.outside_with/o.outside_known>.25)].itertuples(): print(f'{r.list} {r.meaning}: {r.word} {r.outside_with}/{r.outside_known} outside, {r.middle_with}/{r.middle_size} in the middle, gap {r.widest_gap} | {r.outside_languages}')
print(o.both_sides.sum(),'of',len(o),'surround the middle')
print(o[~o.both_sides][['meaning','word','outside_with','middle_with','widest_gap','outside_languages']].to_string(index=False)[:3500])
