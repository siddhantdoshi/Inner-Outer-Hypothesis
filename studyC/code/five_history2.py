import duckdb,re,unicodedata
c=duckdb.connect('data/jambu/jambu.db',read_only=True)
OLD="'Ap','As','BHSk','Dhp','KharI','MB','MIA','NiDoc','OA','OAw','OB','OG','OH','OK','OM','OMarw','OMIA','OMth','OOr','OP','OSi','Pa','Pk'"
def na(s): return re.sub('[^a-z]','',''.join(x for x in unicodedata.normalize('NFD',str(s).lower().replace('ʰ','h').replace('ʱ','h')) if not unicodedata.combining(x)))
H=c.sql("select ID,Form,Gloss from forms where Language_ID='Indo-Aryan' and Source like 'CDIAL%'").df(); H['k']=H.Form.map(na)
Q={'11 ghan-':['ghana'],'14 kad-':['kada','kadacit','kadacid','kadapi','kadacana'],'15 bhitar':['abhyantara','abhyantara','bhyantara'],'9 neg':['na','nahi','naaksheti'],'18 gen me':['mama','mahyam','madiya','asmadiya'],'19':['gotta','gota','tanka'],'20':['calati','calyati','chaya','chattra']}
for n,q in Q.items():
    print('\n#####',n)
    for z in q:
        for r in H[H.k==z].itertuples():
            x=c.sql(f"select l.Name n,f.Form form,f.Gloss gloss from edges e join forms f on f.ID=e.Child_ID join languages l on l.ID=f.Language_ID where e.Parent_ID='{r.ID}' and e.Kind='reflex' and f.Language_ID in ({OLD})").df()
            print(f'[{r.ID}] {r.Form} "{r.Gloss}" OLD:','; '.join(dict.fromkeys(f"{a} {b} '{g}'" for a,b,g in zip(x.n,x.form,x.gloss)))[:800])
print('\n##### l-suffix / l-participles / tavya / sigmatic future in old regional stages')
for lang in ('OB','OA','OMth','OAw','OM','OG','OMarw','OOr','MB','OH','OP','Ap'):
    d=c.sql(f"select Form,Gloss from forms where Language_ID='{lang}'").df(); d['k']=d.Form.map(na)
    g=d.Gloss.astype(str)
    print(lang,len(d),'| -l- past:',(d.Form[(d.k.str.contains('l[aeiou]*$'))&g.str.contains(r'\b(?:gone|went|came|done|did|given|seen|said|taken|became|was)\b')].head(6).tolist()),'| o/u masc horse/black:',d[g.str.contains(r'^(?:horse|black|sweet|big|good)\b')].Form.head(5).tolist(),'| -b/v- infin:',d[d.k.str.contains('(?:iva|ivau|iba|ava|abau)$')].Form.head(4).tolist())
