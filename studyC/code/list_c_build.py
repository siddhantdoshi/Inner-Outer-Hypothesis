"""List C matrix. Rules C1-C5 in note 12. At most two words per variety and meaning; survey words weighted by share of places."""
import sys,re,numpy as np,pandas as pd; sys.path.insert(0,'code'); from list_columns import COL; from list_c_groups import G,DOUBT,assign,simp; from list_c_load import load,MEAN,SURVEY
V=list(COL)
def words(x,m):
    """rows of one variety and meaning -> (set of native groups, doubtful?). Equal shares: a shared word before a one-off, then by alphabet (until 2026-12-25 the order of database rows decided; 2% of cells)"""
    x=x[~x.form.isin(['?','','-'])]; a=[(p,)+assign(m,f,c) for p,f,c in zip(x.place,x.form,x.cog)]; a=[t for t in a if t[2]!='x']
    if not a: return None
    n=len({t[0] for t in a}); sh={}; 
    for i,(p,r,k) in enumerate(a): sh.setdefault((r if not r.startswith('alone') else 'alone '+simp(r[7:]),k),[set(),i])[0].add(p)
    o=sorted(((len(s)/n,i,r,k) for (r,k),(s,i) in sh.items()),key=lambda t:(-t[0],t[2].startswith('alone'),t[2],t[3])); top=[t for j,t in enumerate(o[:2]) if j==0 or t[0]>=1/3]
    return {r for _,_,r,k in top if k=='n'},any(k=='?' for *_,k in top)
def cells(d,kinds=('survey','kogan','wikt')):
    x=d[d.kind.isin(kinds)]; return {m:{v:w for v,g in y.groupby('v') if (w:=words(g,m))} for m,y in x[x.meaning.isin(G)].groupby('meaning')}
def st(c,r): return -1 if c is None else 1 if r in c[0] else -1 if c[1] or not c[0] else 0
def build(C,used):
    rows=[];log=[]
    for m in G:
        d=C.get(m,{}); R={r for w,_ in d.values() for r in w if not r.startswith('alone')}; best=[]; top=None
        for r in R:
            s=np.array([st(d.get(v),r) for v in V]); k=(s>=0).sum(); c=(s==1).sum(); top=max(top or (0,),(c,k,r))
            if c>=3 and k-c>=3 and k>=20: best.append((round(abs(c/k-.5),9),-c,re.sub(r'[^a-z]','',simp(r).lower()),r,k,s))
        if not best: log.append((m,'too even or too few',top)); continue
        *_,r,k,s=min(best,key=lambda t:t[:3])
        if r in used: log.append((m,f'{r} already used for "{used[r]}"',None)); continue
        used[r]=m; rows.append((m,r,int((s==1).sum()),int(k),s))
    return rows,log
if __name__=='__main__':
    d=load(); d.to_pickle('data/listc/raw_all.pkl'); A=pd.read_csv('results/list_a_matrix.csv'); used=dict(zip(A.word,'A: '+A.meaning)); C=cells(d); rows,log=build(C,used)
    print(len(rows),'forms'); print(' | '.join(f'{m}: {r} {c}/{k}' for m,r,c,k,_ in rows)); print('\nnot used:',' | '.join(f'{m}: {w} {t or ""}' for m,w,t in log))
    M=pd.DataFrame([s for *_,s in rows],columns=V); M.insert(0,'word',[r for _,r,*_ in rows]); M.insert(0,'meaning',[m for m,*_ in rows]); M.to_csv('results/list_c_matrix.csv',index=False)
    import collections; T=[]
    for m,r,h,k,_ in rows:
        c=collections.Counter(g for w,_ in C[m].values() for g in w if g!=r and not g.startswith('alone')); T.append((m,r,', '.join(f'{g} {n}' for g,n in c.most_common(3)),h,k))
    pd.DataFrame(T,columns=['meaning','word followed','other words (languages)','has it','known']).to_csv('results/list_c_words.csv',index=False)
