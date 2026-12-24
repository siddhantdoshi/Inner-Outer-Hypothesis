"""Drop links whose meanings disagree (read by Claude 2026-12-24 with language names hidden; doubtful = dropped). Then counts, and a Gujarat-bias check."""
import duckdb,re,pandas as pd,numpy as np
BAD='10215 12091 1340-2 13417 1423-2 248-2 2578 3276 3734 4236-3 8398-4 8399-3 9539-2 9865-2 9904-2 10994 11072 12042 13765 3519 3981 4457 4789 4968 5395 5750 8041 8413 861 8860'.split()
k=pd.read_csv('results/desi_core_raw.csv',dtype={'p':str}); assert set(BAD)<=set(k.p); k['ok']=~k.p.isin(BAD); print('read',len(k),'| meaning agrees',int(k.ok.sum()))
c=duckdb.connect('data/jambu/jambu.db',read_only=True); der={r[0] for r in c.sql("select distinct Child_ID from edges where Kind in ('derived','component','reflex')").fetchall()}
k['opaque']=~k.root&~k.p.isin(der); g=k[k.ok]; print('of those, no source word given and not built from another entry:',int(g.opaque.sum())); 
for n,x in (('all agreed',g),('opaque',g[g.opaque])): print(n,{f'>={t}':int((x.k>=t).sum()) for t in (3,5,8,10,15)})
print('opaque words:',', '.join(f"{r.hw} {str(r.hg)[:22] if str(r.hg)!='nan' else r.tg.split('/')[0].strip()[:30]}" for r in g[g.opaque].itertuples()))
k.to_csv('results/desi_core.csv',index=False)
from sys import path; path.insert(0,'code'); from bayes_graph import load
L,_=load(); c.register('N',L[['ID','Name']].rename(columns={'ID':'lid','Name':'nm'}))
u=c.sql("""with recursive r(root,id) as (select ID,ID from forms where Language_ID='Indo-Aryan' and Form like '*%' union select r.root,e.Child_ID from r join edges e on e.Parent_ID=r.id and e.Kind='reflex') select root,nm from r join forms f on f.ID=r.id join N on N.lid=f.Language_ID group by 1,2""").df()
w=u.groupby('root').nm.agg(set); d=pd.DataFrame({'root':w.index,'rest':[len(s-{'Gujarati'}) for s in w],'guj':['Gujarati' in s for s in w]}); d['desi']=d.root.isin(set(g.p)); allk=set(pd.read_csv('results/desi_linked.csv',dtype={'p':str}).p)
o=d[~d.root.isin(allk)]; e=d[d.desi]; b=lambda s:s.clip(upper=14); base=o.groupby(b(o.rest)).guj.mean(); x=e[e.rest>=3]; exp=b(x.rest).map(base); print(f'has a Gujarati descendant: desi {x.guj.mean():.0%} (n={len(x)}) vs {exp.mean():.0%} expected from other reconstructed Turner entries recorded equally widely; z={(x.guj.sum()-exp.sum())/np.sqrt((exp*(1-exp)).sum()):.1f}')
