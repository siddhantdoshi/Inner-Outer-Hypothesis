"""Independent check of List A groups against Turner. A Grierson form gets a Turner entry if another source in Jambu has the same variety, same meaning and same simplified spelling, linked to that entry.
Then, inside each meaning, every pair of forms with entries: do my groups and Turner agree on same word / different word?"""
import duckdb,sys,re,pandas as pd; sys.path.insert(0,'code'); from list_a_load import load; from list_a_groups import ITEMS,GL,assign,simp
from itertools import combinations
c=duckdb.connect('data/jambu/jambu.db',read_only=True)
q=load(); f=c.sql("""with recursive e as (select Child_ID,Parent_ID from edges where Kind='reflex'), r(id,root) as (select f.ID,e.Parent_ID from forms f join e on e.Child_ID=f.ID union select r.id,e.Parent_ID from r join e on e.Child_ID=r.root)
 select f.Form form,lower(f.Gloss) gloss,l.Name v,r.root,t.Form head from r join forms t on t.ID=r.root and t.Language_ID='Indo-Aryan' join forms f on f.ID=r.id join languages l on l.ID=f.Language_ID where f.Gloss is not null""").df(); f['s']=f.form.map(simp); print('linked forms available',len(f))
rows=[]
for m,(it,gs) in ITEMS.items():
    if m not in GL: continue
    g=q[q.k.isin(it)]; t=f[f.gloss.str.contains(rf'\b(?:{GL[m]})\b',regex=True)]
    for r in g.itertuples():
        x=t[(t.v==r.v)&(t.s==simp(r.form))] if m!='good' else t[(t.v==r.v)&(t.s==simp(r.form).split(' ')[0])]
        if len(x): rows.append((m,r.v,r.form,assign(m,r.form)[0],x.root.value_counts().index[0],x['head'].iloc[0]))
d=pd.DataFrame(rows,columns='m v form mine root head'.split()); print('Grierson forms with a Turner entry:',len(d),'of',int(q[q.k.isin([i for m in GL for i in ITEMS[m][0]])].shape[0]),'| meanings',d.m.nunique())
sm=sd=ds=dd=0; bad={}
for m,g in d.groupby('m'):
    u=g.drop_duplicates(['form','mine','root'])
    for a,b in combinations(u.itertuples(),2):
        x,y=a.mine==b.mine,a.root==b.root
        if x and y: sm+=1
        elif x: sd+=1; bad.setdefault((m,'I join, Turner splits',a.mine,' / '.join(sorted({a.head,b.head}))),set()).update({a.form,b.form})
        elif y: ds+=1; bad.setdefault((m,'I split, Turner joins',' / '.join(sorted({a.mine,b.mine})),a.head),set()).update({a.form,b.form})
        else: dd+=1
n=sm+sd+ds+dd; print(f'pairs {n}: both same {sm}, both different {dd}, I join/Turner splits {sd}, I split/Turner joins {ds} -> disagreement {100*(sd+ds)/n:.1f}%')
for k,v in sorted(bad.items()): print(k,sorted(v)[:9])
d.to_csv('results/list_a_turner_check.csv',index=False)

# chosen forms only: cells where Turner points to a different entry than the group's usual one
from list_a_build import build
rows,_=build(q); ch={m:r for m,r,*_ in rows}; print('\nCHOSEN FORMS, by group and Turner entry:')
for m,r in ch.items():
    x=d[d.m==m]
    if x.empty: print(f'  {m}: {r}: no Turner link available'); continue
    ins=x[x.mine==r].groupby('head').form.agg(lambda v:', '.join(sorted(set(v)))); rt=set(x[x.mine==r].root); out=x[(x.mine!=r)&x.root.isin(rt)]
    if len(ins)>1 or len(out): print(f'  {m}: {r}: IN ',dict(ins),'| OUT but same entry:',sorted(set(zip(out.form,out.mine,out['head']))))
