"""List B (desi words): 1 = a Turner descendant is recorded there; 0 = no descendant, and a different word is recorded there for the same meaning; -1 = unknown (nothing for that meaning, or an unlinked word that sounds similar)."""
import duckdb,sys,re,numpy as np,pandas as pd; sys.path.insert(0,'code'); from list_columns import COL; from list_a_groups import simp
from difflib import SequenceMatcher as SM
V=list(COL); c=duckdb.connect('data/jambu/jambu.db',read_only=True)
k=pd.read_csv('results/desi_core.csv',dtype={'p':str}); k=k[k.ok].reset_index(drop=True); c.register('K',k[['p']])
u=c.sql("with recursive r(root,id) as (select p,p from K union select r.root,e.Child_ID from r join edges e on e.Parent_ID=r.id and e.Kind='reflex') select r.root,f.ID id,l.Name v,l.Clade cl,f.Form form,lower(f.Gloss) gloss from r join forms f on f.ID=r.id join languages l on l.ID=f.Language_ID").df()
f=c.sql("select f.ID id,f.Form form,lower(f.Gloss) gloss,l.Name v from forms f join languages l on l.ID=f.Language_ID where f.Gloss is not null").df(); f=f[f.v.isin(V)|f.v.isin(['Magahi (Nepal survey)'])]; f['v']=f.v.replace({'Magahi (Nepal survey)':'Magahi'})
def senses(g): return [re.sub(r'^(to|a|an|the|to be) ','',x.strip()) for x in re.split(r'[,;/()]',g or '') if x.strip()]
f=f.assign(g=f.gloss.map(senses)).explode('g').dropna(subset=['g']); F={(v,g):x.form.tolist() for (v,g),x in f.groupby(['v','g'])}
def skel(s): 
    s=simp(s).lower(); s=re.sub(r'[^a-z]','',s); s=re.sub(r'(an|na|no|nu|na|vu|nem)$','',s) if len(s)>5 else s
    return re.sub(r'(.)\1+',r'\1',re.sub(r'[aeiouyh]','',s).translate(str.maketrans('vwdrlzcqx','bbrrrjjks')))
def main():
    rows=[]; det=[]
    for r in k.itertuples():
        x=u[u.root==r.p]; has=set(x.v)&set(V); g=x.assign(g=x.gloss.map(senses)).explode('g').dropna(subset=['g']).groupby('g').v.nunique().sort_values(ascending=False)
        core=[a for a,n in g.items() if n>=max(2,.34*g.iloc[0])][:4] or list(g.index[:1]); S={skel(t) for t in x.form}-{''}; st=[]
        for v in V:
            if v in has: st.append(1); continue
            w=sum((F.get((v,a),[]) for a in core),[])
            if not w: st.append(-1); continue
            sim=[t for t in w if any(SM(None,skel(t),s).ratio()>=.75 for s in S)]; st.append(-1 if sim else 0); det.append((r.p,r.hw,v,';'.join(core),', '.join(sorted(set(w))[:5]),bool(sim)))
        rows.append((r.p,r.hw,'; '.join(core),r.opaque,*st))
    M=pd.DataFrame(rows,columns=['entry','word','meaning','opaque',*V]); D=pd.DataFrame(det,columns='entry word v meaning recorded similar'.split()); return M,D
if __name__=='__main__':
    M,D=main(); S=M[V].values; kn=(S>=0).sum(1); h=(S==1).sum(1); z=(S==0).sum(1); print('words',len(M)); print('known varieties per word: median',np.median(kn),{t:int((kn>=t).sum()) for t in (8,10,12,15,20,25)})
    for t in (8,10,12,15,20): ok=(kn>=t)&(h>=3)&(z>=3); print(f'known in >={t}, at least 3 with and 3 without: {ok.sum()} words, {int((ok&M.opaque).sum())} opaque')
    p=pd.DataFrame({'has':(S==1).sum(0),'lacks':(S==0).sum(0),'unknown':(S<0).sum(0)},index=V); p['has share of known']=(p.has/(p.has+p.lacks)).round(2); print(p.sort_values('unknown').to_string())
    # limit to the 13 languages Turner recorded in depth (rule 7, 2026-12-24)
    z=c.sql("select l.Name v,count(distinct f.ID) n from forms f join languages l on l.ID=f.Language_ID where f.Source like '%CDIAL%' group by 1").df().set_index('v').n; W=[v for v in V if z.get(v,0)>=2000]; T=M[W].values; kn=(T>=0).sum(1); h=(T==1).sum(1); ok=(kn>=9)&(h>=3)&(kn-h>=3)
    N=M.loc[ok,['entry','word','meaning','opaque',*W]].copy(); N.insert(4,'foreign_link',N.entry.map(k.set_index('p').foreign)); N.to_csv('results/list_b_matrix_13.csv',index=False)
    sh=pd.Series([(M[v]==1).sum()/(M[v]>=0).sum() for v in W],W); print(f"limited to {len(W)} languages: {len(N)} words ({int(N.opaque.sum())} with no source word, {int(N.foreign_link.sum())} with a possible Dravidian/Munda/other link); share present vs record size among the 13: {sh.corr(z.reindex(W),method='spearman'):.2f}")
    M.to_csv('results/list_b_matrix.csv',index=False); D.to_csv('results/list_b_absent_evidence.csv',index=False)
