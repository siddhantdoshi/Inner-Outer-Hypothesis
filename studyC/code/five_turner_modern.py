import duckdb
c=duckdb.connect('data/jambu/jambu.db',read_only=True)
E={'1 chh-/naikh- akseti':'1031','2 b- vartate':'11352','5 kartavya':'2859','5 grahitavya':'4367','8 nasti':'7091','8b nasti?':'7031-3','11 ghana':'4424','12 acasta':'1067','13 mrttika':'10286','15 abhyantara':'544','16 lagna':'10893','16 lagyati':'10895','16 kalya':'3104-2','17 kala':'3083','17 nila':'7563','19 gotta':'4271','20 calati':'4721'}
for k,i in E.items():
    x=c.sql(f"select l.Name n,l.Clade cl,string_agg(distinct f.Form,'/') f from edges e join forms f on f.ID=e.Child_ID join languages l on l.ID=f.Language_ID where e.Parent_ID='{i}' and e.Kind='reflex' and f.Source like '%CDIAL%' and l.Clade not in ('MIA','OIA') and not regexp_matches(l.Name,'^(Old|Middle|Pali|Prakrit|Ashok|Niya|Gandh|Apabh|Sansk)') group by 1,2 order by cl,n").df()
    print('\n##',k,len(x),'|','; '.join(f'{a}: {b[:38]}' for a,b in zip(x.n,x.f))[:1500])
print(c.sql("select f.ID,f.Form,f.Gloss from forms f where Language_ID='Indo-Aryan' and (Form like 'kad%' or Form like 'kád%' or Form like '%tavyà' or Form in ('iṣyáti','kariṣyáti','bʰaviṣyáti')) and Source like 'CDIAL%' limit 40").df().to_string())
print(c.sql("select l.Name,f.Form,f.Gloss from forms f join languages l on l.ID=f.Language_ID where f.Gloss ilike '%leavings%' or f.Gloss ilike '%leftover%' or f.Gloss ilike '%remnants of food%' limit 60").df().to_string())
