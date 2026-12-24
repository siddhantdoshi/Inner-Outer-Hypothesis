"""Core desi list for reading: Turner headword reconstructed only, >=3 of the 36 varieties. Prints meanings WITHOUT languages."""
import duckdb,pandas as pd
c=duckdb.connect('data/jambu/jambu.db',read_only=True); k=pd.read_csv('results/desi_linked.csv'); k=k[k.starred&(((~k.root)&(k.k>=3))|(k.k>=5))].copy(); c.register('K',k[['p']].astype(str))
d=c.sql("""select K.p,string_agg(distinct f.Form||' '||coalesce(f.Gloss,''),' / ') tg,string_agg(distinct left(d.Gloss,40),' / ') dg from K join edges e on e.Parent_ID=K.p and e.Kind='reflex' join forms f on f.ID=e.Child_ID and f.Language_ID='Pk' and f.Source like 'CDIAL%' join forms d on d.Form=f.Form and d.Source like 'sheth1923%' and (coalesce(d.Tags,'') like '%Sheth:दे%' or regexp_matches(trim(coalesce(d.Etymology,'')),'^\\[?(दे|देशी|देश्य)\\.?\\]?$')) group by 1""").df()
k['p']=k.p.astype(str); k=k.drop(columns=['dg']).merge(d,on='p').sort_values(['root','p']); k.to_csv('results/desi_core_raw.csv',index=False); print(len(k),'entries')
for r in k.itertuples(): print(f"{r.p}|{'S' if r.root else '-'}|{r.hw}|{str(r.hg)[:28]}|{r.tg[:60]}|{str(r.dg)[:75]}")
