"""List S checks (rule S6): the same patterns scored from Turner's dictionary spellings, and ḷ against the audio map."""
import sys; sys.path.insert(0,'code'); from list_s import *; import duckdb
GLS={2:'two',3:'three',4:'four',5:'five',7:'seven',8:'eight',9:'nine',10:'ten',11:'twenty',12:'fifty',13:'hundred|a hundred',26:'hand',28:'nose',29:'eye',30:'mouth',31:'tooth',32:'ear',33:'hair',35:'tongue',37:'back',38:'iron',39:'gold',40:'silver',47:'moon',49:'fire',50:'water',51:'house',52:'horse',53:'ass|donkey',55:'cow',59:'cock',71:'brother',72:'sister',73:'man',75:'wife|son\'s wife|daughter-in-law',84:'bull|ox',95:'deer|antelope',104:'high',106:'below|down',107:'near',108:'far',111:'who|who\\?',118:'to go|go|goes',120:'to sit|sit|sits',124:'to give|give|gives',125:'to run|run|runs'}
c=duckdb.connect('data/jambu/jambu.db',read_only=True); f=c.sql("select lower(trim(f.Gloss)) g,lower(f.Form) form,l.Name v from forms f join languages l on l.ID=f.Language_ID where f.Gloss is not null and f.Source like '%CDIAL%'").df(); f=f[f.v.isin(V)]
f['g']=f.g.str.split(r'[,;]'); f=f.explode('g'); f['g']=f.g.str.strip(); R=[]
for k,g in GLS.items(): x=f[f.g.str.fullmatch(g)]; R.append(x.assign(k=k)[['v','k','form']])
t=pd.concat(R).drop_duplicates(); M=pd.read_csv('results/list_s_matrix.csv').set_index('pattern')[V]; G,_=score(t); tot=ag=0; line=[]
for p in M.index:
    a=M.loc[p]; b=G.loc[p]; k=(a>=0)&(b>=0); n=k.sum(); e=(a==b)[k].sum(); tot+=n; ag+=e; line.append(f'{p} {e}/{n}')
print(f'against Turner: {ag} of {tot} cells agree ({ag/tot:.0%});',' | '.join(line))
A={'Gujarati':1,'Konkani':1,'Odia':1,'Marathi':1,'Marwari':1,'Haryanvi':1,'Bhojpuri':0,'Bengali':0,'Chhattisgarhi':0}; print('ḷ against audio (Punjabi mixed, left out; Haryanvi rests on 3 speakers):',{v:(int(M.loc['ḷ',v]),a) for v,a in A.items()} if 'ḷ' in M.index else 'not kept')
