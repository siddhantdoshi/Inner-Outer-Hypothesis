import duckdb,pandas as pd,re,unicodedata
pd.set_option('display.width',200); pd.set_option('display.max_colwidth',100); pd.set_option('display.max_rows',300)
c=duckdb.connect('data/jambu/jambu.db',read_only=True)
f=c.sql("select l.Name lang,l.Clade,try_cast(l.Latitude as double) lat,try_cast(l.Longitude as double) lon,f.Form,f.Gloss,f.Source from forms f join languages l on l.ID=f.Language_ID where f.Gloss is not null").df()
def sk(s): return ''.join(x for x in unicodedata.normalize('NFD',str(s).lower().replace('ɛ','e').replace('æ','e').replace('ʈ','ṭ').replace('ɔ','o').replace('ː','')) if x not in '\u0303\u0304\u0301\u0300\u0306\u0310').replace('ʰ','h')
f['k']=f.Form.map(sk); T='t\u0323'
g=f.Gloss.str.lower()
L=g.str.contains(r'leaving|left.?over|remnant|\borts\b|defiled|pollut|impure|unclean|half.?eaten|partly eaten|जूठ|उच्छिष्ट|refuse of|tasted',regex=True)
sh=f.k.str.contains('^(?:[aeio]{1,3})[nmṇ]?(?:n\u0323)?'+T+'h?[aeiou]*$',regex=True)
print('A. right shape AND meaning'); print(f[L&sh][['lang','lat','lon','Form','Gloss','Source']].to_string())
print('\nB. right shape, eat/food-like gloss'); print(f[sh&~L&g.str.contains('food|eat|meal|dish|mouth|saliva|taste')][['lang','Form','Gloss']].head(40).to_string())
print('\nC. any word for leavings/defiled food, by language'); m=f[g.str.contains(r'leavings|leftover|left over|left after eating|defiled|जूठ|जूठा|उच्छिष्ट|remnants? of food',regex=True)&f.Clade.notna()]; print(m.groupby('lang').agg(forms=('Form',lambda x:' / '.join(dict.fromkeys(x))[:110]),clade=('Clade','first')).to_string()[:9000])
gap=f[(f.lat.between(20,30.5))&(f.lon.between(75.5,84))]; print('\nD. in-between area coverage'); print(gap.groupby('lang').size().sort_values(ascending=False).head(40).to_dict())
A=pd.read_parquet('data/clean.parquet',columns=['language','state','district','iso','transcript'])
w=A[A.iso.str.contains(r'(?:^|\s)(?:ē|ai|aiṁ|ēṁ|ēṇ|aĩ|ãi|āṁi|aṁi|aiṇ|ā|āṁ|aĩ|aiṁ)ṭh?(?:u|uṁ|ō|ā|ī|ē|avāḍ\S*|ala?|lā|l)?(?:\s|$)|jūṭh|juṭh|jhūṭh|ucchiṣ|(?:^|\s)uṣṭ',regex=True)]
print('\nE. Vaani hits',len(w)); w=w.assign(m=w.iso.str.findall(r'\S*(?:jūṭh|juṭh|jhūṭh|ucchiṣ|uṣṭ)\S*|(?:(?<=\s)|^)(?:ē|ai|aiṁ|ēṁ|ā|āṁ|āṁi|aṁi)ṭh?\S{0,4}(?=\s|$)').map(lambda x:' '.join(x))); print(w.groupby(['language','m']).size().sort_values(ascending=False).head(60).to_string())
