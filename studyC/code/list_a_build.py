"""List A matrix: one form per meaning, varieties x forms, 1 has it / 0 lacks it / -1 unknown. Chosen by count only."""
import sys,re,numpy as np,pandas as pd,duckdb; sys.path.insert(0,'code'); from list_a_load import load; from list_a_groups import ITEMS,GL,assign,simp; from list_columns import COL
V=list(COL); 
def cells(q,m):
    """per variety: set of native groups, or None if only loans/doubtful/nothing"""
    d={}
    for v,g in q[q.k.isin(ITEMS[m][0])].groupby('v'):
        a=[assign(m,f) for f in g.form]; n={r for r,k in a if k=='n'}; dbt=any(k=='?' for _,k in a); d[v]=(n,dbt)
    return d
def state(d,root,v):
    if v not in d: return -1
    n,dbt=d[v]
    return 1 if root in n else (-1 if dbt or not n else 0)
def build(q,quiet=False):
    rows=[];log=[];used={}
    for m in ITEMS:
        d=cells(q,m); C={}
        for n,_ in d.values():
            for r in n: C[r]=C.get(r,0)+1
        best=[]
        for r in C:
            if r.startswith('alone') : continue
            s=np.array([state(d,r,v) for v in V]); k=(s>=0).sum(); c=(s==1).sum()
            if c>=3 and k-c>=3 and k>=20: best.append((abs(c/k-.5),-c,r,k,s))
        if not best: log.append((m,'no usable word',max(C.items(),key=lambda x:x[1]) if C else '',sum(bool(n) for n,_ in d.values()))); continue
        best.sort(key=lambda x:(x[0],x[1],re.sub(r'[^a-z]','',simp(x[2]).lower()))); _,c,r,k,s=best[0]
        if r in used: log.append((m,f'same word as in "{used[r]}"',r,k)); continue
        used[r]=m; rows.append((m,r,-c,k,s))
    return rows,log
if __name__=='__main__':
    q=load(); rows,log=build(q); print('forms chosen:',len(rows)); print(' | '.join(f'{m}: {r} {c}/{k}' for m,r,c,k,_ in rows)); print('\nnot used:',' | '.join(f'{m}: {w} {x} (known {k})' for m,w,x,k in log))
    M=pd.DataFrame([s for *_,s in rows],columns=V); M.insert(0,'word',[r for _,r,*_ in rows]); M.insert(0,'meaning',[m for m,*_ in rows])
    # test of rule 6's last sentence, by size of record only
    c=duckdb.connect('data/jambu/jambu.db',read_only=True)
    N=pd.read_csv('data/jambu/graph_nodes.csv').set_index('Name').n; f=c.sql("select f.Form form,lower(f.Gloss) gloss,l.Name v from forms f join languages l on l.ID=f.Language_ID where f.Gloss is not null and f.Source not like 'grierson-lsi1928%'").df(); f=f[f.v.isin(V)]
    f=f.assign(g=f.gloss.str.split(r'[,;/]')).explode('g'); f['g']=f.g.str.strip().str.replace(r'^(to|a|an|the) ','',regex=True); out=[]
    for m,r,_,_,s in rows:
        if m not in GL: continue
        t=f[f.g.str.fullmatch(GL[m])]; has=set(t[[assign(m,x)[0]==r for x in t.form]].v)
        for v,x in zip(V,s):
            if x==0: out.append((v,v in has))
    o=pd.DataFrame(out,columns=['v','flip']).groupby('v').flip.agg(['size','sum']); o['record']=N; o['share']=(o['sum']/o['size']).round(2); o=o.dropna().sort_values('record'); h=len(o)//2
    print(f"\nrule 6 test: 'lacks it' cells that would become unknown: {int(o['sum'].sum())} of {int(o['size'].sum())}; thinly recorded half of the varieties {o['sum'][:h].sum()/o['size'][:h].sum():.0%}, well recorded half {o['sum'][h:].sum()/o['size'][h:].sum():.0%}; rank correlation with record size {o.share.corr(o.record,method='spearman'):.2f}")
    M.to_csv('results/list_a_matrix.csv',index=False)
