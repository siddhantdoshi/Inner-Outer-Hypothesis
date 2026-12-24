"""List C checks (rule C6). (a) groups against Kogan's and Turner's links; (b) source effect: nine languages in both kinds of source; (c) Hindi shift: Grierson 1900 against today's surveys, same meanings."""
import sys,itertools,numpy as np,pandas as pd,duckdb; sys.path.insert(0,'code'); from list_c_build import *; from list_c_sources import *
d=pd.read_pickle('data/listc/raw_all.pkl'); M=pd.read_csv('results/list_c_matrix.csv'); K=dict(zip(M.meaning,M.word))
def pairs(rows): # rows: (meaning, group, link)
    a=b=0
    for m,g in itertools.groupby(sorted(set(rows)),key=lambda t:t[0]):
        for x,y in itertools.combinations(list(g),2):
            b+=1; a+=(x[1]==y[1])==(x[2]==y[2])
    return a,b
R=[(m,assign(m,f,c)[0],c,f) for m,f,c,k in zip(d.meaning,d.form,d.cog,d.kind) if m in G and k=='kogancheck' and c>0]; R=[t for t in R if assign(t[0],t[3])[1]=='n']; a,b=pairs(R); print(f'(a) Kogan, his nine other languages: {a} of {b} pairs agree, {a/b:.1%}')
c=duckdb.connect('data/jambu/jambu.db',read_only=True); e=c.sql("select e.Child_ID id,e.Parent_ID p from edges e where e.Kind in ('reflex','variant','derived')").df().drop_duplicates('id').set_index('id').p
s=d[(d.kind=='survey')&d.meaning.isin(G)&d.id.isin(e.index)]; R=[(m,assign(m,f)[0],str(e[i]).split('-')[0],f) for m,f,i in zip(s.meaning,s.form,s.id)]; R=[t for t in R if assign(t[0],t[3])[1]=='n' and not t[1].startswith('alone')]; a,b=pairs([t[:4] for t in R]); kept={m for m in K}; R=[t for t in R if t[0] in kept]; a,b=pairs(R); print(f'    Turner links on survey words (his sub-entries joined, chosen meanings): {len(set(R))} words, {a} of {b} pairs agree, {a/b:.1%}')
bad={}
for m,g in itertools.groupby(sorted(set(R)),key=lambda t:t[0]):
    g=list(g); 
    for x,y in itertools.combinations(g,2):
        if (x[1]==y[1])!=(x[2]==y[2]): bad[m]=bad.get(m,0)+1
print('    most disagreements:',sorted(bad.items(),key=lambda t:-t[1])[:12])
S=cells(d,('survey',)); Q=cells(d,('kogancheck',)); out=[]
for m,r in K.items():
    for v in KOGAN_CHECK: out.append((v,m,st(S.get(m,{}).get(v),r),st(Q.get(m,{}).get(v),r)))
o=pd.DataFrame(out,columns=['v','m','survey','kogan']); o=o[(o.survey>=0)&(o.kogan>=0)]; print(f"(b) same cell from both kinds of source: {len(o)} cells, same answer {(o.survey==o.kogan).mean():.0%}; survey has / Kogan lacks {((o.survey==1)&(o.kogan==0)).sum()}, survey lacks / Kogan has {((o.survey==0)&(o.kogan==1)).sum()}"); print('    per language, same answer:',o.assign(e=o.survey==o.kogan).groupby('v').e.agg(['mean','size']).round(2).T.to_dict())
X=M.set_index('meaning')[V]; share=(X==1).sum()/(X>=0).sum(); n=d[(d.kind!='kogancheck')&d.meaning.isin(G)].groupby('v').size(); pl=d[(d.kind!='kogancheck')].groupby('v').place.nunique(); print(f"    share 'has it' against number of recorded words: rank corr {share.corr(n.reindex(V),method='spearman'):.2f}; against places {share.corr(pl.reindex(V),method='spearman'):.2f}"); src=pd.Series(['survey' if v in SURVEY else 'list' for v in V],V); print('    mean share by kind of source:',share.groupby(src).mean().round(2).to_dict())
h=X.columns.get_loc('Hindi-Urdu'); print('    agreement with Hindi by source kind:',{k:round(np.mean([((X[v]==X['Hindi-Urdu'])[(X[v]>=0)&(X['Hindi-Urdu']>=0)]).mean() for v in V if src[v]==k and v!='Hindi-Urdu']),2) for k in ('survey','list')})
