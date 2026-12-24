"""Rule C6(c). Same meanings, same languages: Grierson about 1900 against today's surveys. Has each language moved towards Hindi's word? No distances or places used, language names not printed unless asked."""
import sys,re,numpy as np,pandas as pd; sys.path.insert(0,'code'); from list_columns import COL; from list_a_load import load as la; from list_a_groups import ITEMS,GL,assign as asg; import list_a_build as A; from list_c_sources import *; import duckdb,urllib.parse as U
V=list(COL); M=pd.read_csv('results/list_a_matrix.csv').set_index('meaning'); q=la()
c=duckdb.connect('data/jambu/jambu.db',read_only=True); f=c.sql("select lower(trim(f.Gloss)) g,f.Form form,f.Tags as tags,f.Source as srcs,l.Name v from forms f join languages l on l.ID=f.Language_ID where f.Gloss is not null and f.Source is not null").df()
f['v']=f.v.replace({'Magahi (Nepal survey)':'Magahi'}); f['src']=f.srcs.str.split(r'[\[:;]').str[0].str.strip(); f=f[f.v.isin(SURVEY)]; f['place']=f.tags.fillna('').str.findall(r'dialect:\S+').map(lambda L:[U.unquote(x.split(':')[-1]) for x in L] or ['-']); f=f.explode('place')
f=f[[any(s==a and re.search(b,p) for a,b in SURVEY[v]) for v,s,p in zip(f.v,f.src,f.place)]]; f['g']=f.g.str.replace(r'\s*\(.*?\)','',regex=True).str.replace(r'^(to|a|an|the) ','',regex=True)
out=[]
for m,row in M.iterrows():
    if m not in GL: continue
    t=f[f.g.str.fullmatch(GL[m])]
    for v,x in t.groupby('v'):
        a=[(p,)+asg(m,s.lower()) for p,s in zip(x.place,x.form)]; n=len({p for p,*_ in a}); sh={}
        for p,r,k in a: sh.setdefault((r,k),set()).add(p)
        top=[rk for rk,s in sorted(sh.items(),key=lambda z:-len(z[1]))[:2] if len(s)/n>=1/3]; nat=[r for r,k in top if k=='n']; now=1 if row.word in nat else -1 if not nat else 0
        loan=any(k=='L' for _,k in top); out.append((m,v,row[v],now,loan,row['Hindi-Urdu']))
o=pd.DataFrame(out,columns=['m','v','then','now','loan','hindi']); o.to_csv('data/listc/shift.csv',index=False)
if __name__=='__main__':
    k=o[(o.then>=0)&(o.now>=0)&(o.hindi>=0)&(o.v!='Hindi-Urdu')]; H=o[o.v=='Hindi-Urdu'].set_index('m').now; k=k.assign(hn=k.m.map(H)); k=k[k.hn==k.hindi] # meanings where Hindi itself is stable
    print(f'{k.m.nunique()} meanings, {k.v.nunique()} languages, {len(k)} cells; unchanged {(k.then==k.now).mean():.0%}')
    d=k[k.then!=k.hindi]; s=k[k.then==k.hindi]; print(f'unlike Hindi in 1900: {len(d)} cells, now like Hindi {(d.now==d.hindi).mean():.0%}; like Hindi in 1900: {len(s)}, now unlike {(s.now!=s.hindi).mean():.0%}')
    t=d.assign(x=d.now==d.hindi).groupby('v').x.agg(['mean','size']); t['like1900']=k.assign(x=k.then==k.hindi).groupby('v').x.mean(); t['likenow']=k.assign(x=k.now==k.hindi).groupby('v').x.mean(); print(t.round(2).to_string())
    from scipy.stats import fisher_exact
    other={'Bengali','Odia','Nepali','Kashmiri','Dogri'} # spoken mainly where Hindi is not the main official language; every other survey language is spoken mainly where it is. This grouping was tried AFTER seeing the rates per language
    d=d.assign(hs=~d.v.isin(other),x=d.now==d.hindi); t=pd.crosstab(d.hs,d.x); print('\nHindi is the official state language? rows; moved to Hindi word? columns\n',t,'\nFisher p',round(fisher_exact(t)[1],4),'(treats cells as independent)')
    import itertools; g=d.groupby('v').x.agg(['sum','size']); L=list(g.index); s,n=g['sum'].values,g['size'].values
    def df(I): m=np.isin(np.arange(len(L)),I); return s[~m].sum()/n[~m].sum()-s[m].sum()/n[m].sum()
    ob=df([L.index(v) for v in other]); al=np.array([df(list(c)) for c in itertools.combinations(range(len(L)),len(other))]); print('permutation by language: difference',round(ob,2),'two-sided p',round(np.mean(np.abs(al)>=ob-1e-12),3))
