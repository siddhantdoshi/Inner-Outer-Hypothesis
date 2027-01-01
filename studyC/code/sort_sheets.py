"""Blind sorting sheets for step 1A (note 26): languages relabelled at random for every item. sort_sheets.py SHEET_DIR KEY_DIR"""
import sys,os,json,random,duckdb; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); from grammar_slots import SLOTS,WORDS
FAM={'dravidian':dict(Tamil='TAMIL',Irula='IRULA',Malayalam='MALAYALAM',Kannada='KANARESE',Badaga='BADAGA',Kodagu='KODAGU',Kota='KOTA',Toda='TODA',Tulu='TULU',Telugu='TELUGU',Gondi='GONDI',Kui='KUIKANDHIORKHOND',Kolami='KOLAMI',Kurukh='KURUXORORAO',Malto='MALTOORMALER',Brahui='BRAHUI'),
'iranian':dict(Persian='PERSIAN',BalochiMakrani='BALOCHIMAKRANI',BalochiEastern='EASTERNBALOCHI',PashtoKandahar='PASHTOOFKANDAHAR',PashtoPeshawar='PASHTOOFPESHAWAR',PashtoWaziri='WAZIRI',Ormuri='ORMURI',Ishkashimi='ISHKASHMIZEBAKI',Munji='MUNJANIORMUNGI',Sarikoli='SARIKOLI',Shughni='SHIYNI',Wakhi='WAXI',Yidgha='YUDYA',Avestan='AVESTAN',OldPersian='OLDPERSIAN',Pahlavi='PAHLAVI'),
'munda':dict(Santali='KHERWARISANTHALI',Mundari='MUNDARI',Korku='KURKU',Kharia='KHARIA',Juang='JUANG',Sora='SAVARA',Gutob='GADABA')}
def forms():
    c=duckdb.connect(os.path.join(HERE,'..','data/jambu/jambu.db'),read_only=True); d={}
    for k,n,col,f in c.sql("select regexp_extract(Source,'concept (\\d+)_',1)::int k,regexp_extract(Source,'concept \\d+_(\\w+)',1) n,regexp_extract(Source,'form ([^\\]]*?)-\\d+_',1) col,Form from forms where Source like 'grierson-lsi1928%' and regexp_matches(Source,'concept \\d+_') order by ID").fetchall(): d.setdefault((col,k),[]).append(f); NAME[k]=n
    return d
NAME={}
if __name__=='__main__':
    D=forms(); S,K=sys.argv[1:3]
    for fam,L in FAM.items():
        for reader in(1,2):
            R=random.Random(f'{fam}{reader}'); items=[(s,c,h) for s,(t,c,h) in SLOTS.items()]+[(f'word {k}',[k],'the word') for k in WORDS]; R.shuffle(items); key={}; o=[]
            for n,(s,c,h) in enumerate(items,1):
                have=[l for l,col in L.items() if all((col,k) in D for k in c)]; R.shuffle(have); key[n]=dict(slot=s,who={f'{i+1}':l for i,l in enumerate(have)}); o.append(f"\n## {n}. {' -> '.join(NAME[k] for k in c)}   COMPARE: {h}")
                for i,l in enumerate(have): o.append(f"{i+1}: "+'  ->  '.join(' / '.join(dict.fromkeys(D[L[l],k])) for k in c))
            open(f'{S}/{fam}_{reader}.txt','w').write('\n'.join(o)); json.dump(key,open(f'{K}/{fam}_{reader}.json','w')); print(fam,reader,len(items),'items',len('\n'.join(o)),'characters')
