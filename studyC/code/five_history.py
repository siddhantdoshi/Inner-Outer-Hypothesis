import duckdb,pandas as pd,re,unicodedata,sys
c=duckdb.connect('data/jambu/jambu.db',read_only=True); L=c.sql("select ID,Name,Clade,try_cast(Latitude as double) lat,try_cast(Longitude as double) lon from languages").df()
old=L[L.Name.str.contains(r'^(?:Old |Middle |Early |Pali|Prakrit|A[śs]ok|Apabh|Gandh|Gāndh|Niya|Māg|Ardham|Mah[āa]r|[SŚ]aur|Pai|Sanskrit|Vedic|Avaha|Buddh|Ashok|Kharo)',regex=True,na=False)]
if len(sys.argv)<2: print(old[['ID','Name']].to_string()); sys.exit()
def na(s): return re.sub('[^a-z]','',''.join(x for x in unicodedata.normalize('NFD',str(s).lower()) if not unicodedata.combining(x)))
H=c.sql("select ID,Form,Gloss,Etymology from forms where Language_ID='Indo-Aryan' and Source like 'CDIAL%'").df(); H['k']=H.Form.map(na)
F={1:['aksheti'],}
Q={'1 chh- is':['1031'],'2 b- is':'vartate','3 -l- participle':['?illa','lagna','labdha','gata','rakta'],'5 -tavya':['kartavya','?tavya'],'8 nath-':['nasti','asti'],'9 naikh-':['1031'],'11 ghan-':['ghana'],'12 eth-':['1067'],'13 maati':['mrttika'],'14 kad-':['kada','kadacit','kadapi'],'15 bhitar':['abhyantara','abhyantarastha'],'16 laag/kaal':['lagna','lagyati','kalya','lagati'],'17 l':['kala','nila','pitala','milati','phala'],'19 counting':['ekka','eka','gotta','gota','vrtta','goda']}
for n,q in Q.items():
    print('\n#####',n)
    q=[q] if isinstance(q,str) else q
    for z in q:
        m=H[H.ID==z] if z.isdigit() else H[H.k.str.endswith(z[1:])].head(5) if z[0]=='?' else H[H.k==z]
        for r in m.itertuples():
            x=c.sql(f"select f.Language_ID lang,f.Form form,f.Gloss gloss from edges e join forms f on f.ID=e.Child_ID where e.Parent_ID='{r.ID}' and e.Kind='reflex'").df().merge(L[['ID','Name']],left_on='lang',right_on='ID'); o=x[x.lang.isin(old.ID)]
            print(f'[{r.ID}] {r.Form} "{r.Gloss}" | descendants {len(x)} | OLD:','; '.join(f"{a} {b}"+(f" '{g}'" if g else '') for a,b,g in zip(o.Name,o.form,o.gloss))[:900])
