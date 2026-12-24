"""Words marked desi in Sheth's Prakrit dictionary, linked to Turner entries by identical Prakrit form. Counts only: it does not compare who has a word with who lacks it."""
import duckdb,sys,re; sys.path.insert(0,'code'); from bayes_graph import load
c=duckdb.connect('data/jambu/jambu.db',read_only=True); L,_=load(); c.register('N',L[['ID','Name']].rename(columns={'ID':'lid','Name':'nm'}))
c.sql("create temp table ds as select ID,Form,Gloss,Tags,Etymology,(coalesce(Tags,'') like '%Sheth:दे%') cited,(regexp_matches(trim(coalesce(Etymology,'')),'^\\[?(दे|देशी|देश्य)\\.?\\]?$')) marked from forms where Source like 'sheth1923%'")
print('cited from Hemacandra (tag):',c.sql('select count(distinct Form) from ds where cited').fetchone(),'| origin field says desi:',c.sql('select count(distinct Form) from ds where marked').fetchone(),'| both:',c.sql('select count(distinct Form) from ds where marked and cited').fetchone())
print('origin field of tagged words:',c.sql('select Etymology,count(*) n from ds where cited group by 1 order by 2 desc limit 8').fetchall())
c.sql("""create temp table lk as select distinct e.Parent_ID p,h.Form hw,h.Gloss hg,h.Etymology et,f.Form pf,f.Gloss pg,d.Gloss dg from ds d join forms f on f.Form=d.Form and f.Language_ID='Pk' and f.Source like 'CDIAL%' join edges e on e.Child_ID=f.ID and e.Kind='reflex' join forms h on h.ID=e.Parent_ID and h.Language_ID='Indo-Aryan' where d.cited or d.marked""")
print('linked to Turner by same Prakrit form: entries',c.sql('select count(distinct p),count(distinct pf) from lk').fetchone())
c.sql("""create temp table u as with recursive r(root,id) as (select p,p from (select distinct p from lk) union select r.root,e.Child_ID from r join edges e on e.Parent_ID=r.id and e.Kind='reflex') select root,nm,f.Form from r join forms f on f.ID=r.id join N on N.lid=f.Language_ID""")
k=c.sql("select p,any_value(hw) hw,any_value(hg) hg,any_value(pf) pf,any_value(pg) pg,any_value(dg) dg,any_value(et) et,coalesce((select count(distinct nm) from u where root=p),0) k,(select string_agg(distinct nm,', ' order by nm) from u where root=p) who from lk group by p").df()
k['starred']=k.hw.str.startswith('*'); tail=k.et.fillna('').str.extract(r'\[(.*)\]')[0].fillna(''); k['root']=tail.str.contains('√|data-entry=',regex=True); k['foreign']=tail.str.contains('Drav|Austro|Mu\\.|Munda|non-Aryan|Ir\\.|Pers',regex=True)
print('Turner headword in Sanskrit:',int((~k.starred).sum()),'| reconstructed only:',int(k.starred.sum()),'| reconstructed and no source word given:',int((k.starred&~k.root).sum()),'| Dravidian/Munda/Iranian mentioned:',int(k.foreign.sum()))
for n,x in (('all',k),('reconstructed only',k[k.starred]),('reconstructed, no source word',k[k.starred&~k.root])): print(f'{n:32s} recorded in how many of 36:',{f'>={t}':int((x.k>=t).sum()) for t in (1,3,5,8,10,15)})
print('coverage by variety:',c.sql('select nm,count(distinct root) n from u group by 1 order by 2 desc').fetchall())
k.drop(columns='et').to_csv('results/desi_linked.csv',index=False)
s=k.sample(45,random_state=7); print('--- 45 random links, to check meanings agree')
for r in s.itertuples(): print(r.p,'|',r.hw,'|',str(r.hg)[:40],'|',r.pf,'|',str(r.pg)[:35],'|',str(r.dg)[:45])
print('--- 10 random with >=5 varieties'); 
for r in k[(k.k>=5)&k.starred&~k.root].sample(10,random_state=3).itertuples(): print(r.p,r.hw,'|',str(r.hg)[:50],'|',r.k,'|',r.who)
