"""Rule O7 of note 21: forms picked because they looked striking. Mapped, never counted against luck. States: 1 has it, 0 does not, ~ some speakers, ? unknown.
Vaani shares per speaker (15 speakers or more): two thirds or more = has, a tenth or less = does not, between = some. HAND adds sources named beside each form (notes 08, 10, 11; Turner through Jambu)."""
import sys; sys.path.insert(0,'code'); import pandas as pd; from form_shapes import NM
VAANI={'Hindi':'Hindi-Urdu'}
# key: (title, Vaani (form, variants) or None, hand-coded states, who noticed, once in the middle?, known before?, remark)
S=lambda s,v:{x.strip():v for x in s.split(',')}
F={
'leftovers':('eṭho, ẽṭo "leftover, polluted food"',None,{**S('Sindhi,Gujarati,Odia,Bengali,Maithili,Magahi,Malvi','1'),**S('Marathi,Haryanvi,Kannauji,Bundeli,Braj,Awadhi,Chhattisgarhi','0'),'Bhojpuri':'~','Marwari':'~'},'you','not found: searched in Awadhi, Braj, Bundeli, Kannauji, Haryanvi, Chhattisgarhi','Turner 1067 groups the words. No use as Inner-Outer evidence was found','Bhojpuri keeps only the opposite, niraiṭh. Marwari: Mewari and Dhatki have it. Edge languages also have jūṭh-'),
'ḷ':('ḷ: l between vowels is retroflex',None,{**S('Gujarati,Marathi,Konkani,Odia,Marwari,Dhundari','1'),**S('Punjabi,Haryanvi','~'),**S('Bengali,Assamese,Bhojpuri,Maithili,Magahi,Awadhi,Bagheli,Chhattisgarhi,Bundeli,Braj,Kannauji,Hindi-Urdu,Nepali,Sadri,Sindhi,Kutchi,Dogri,Kumaoni','0')},'you (Marwari and Haryanvi)','not found for Braj or Awadhi','a well-known feature of the area','measured from audio (note 08) and Grierson. Marwari and Punjabi were under-recorded in writing'),
'māṭī':('māṭī "soil", where Hindi has miṭṭī',('13 soil',['māṭ']),S('Bundeli,Awadhi','~'),'you','yes: Awadhi and Bundeli māṭī, older Hindi māṭī','known: one of Southworth\'s examples',''),
'lāg-':('lāg- with a long vowel, where Hindi has lag-',('16 touch',['lāg']),{},'you','yes: Old Awadhi lāgai','known sound change','Punjabi and Hindi are the exceptions'),
'chh-':('chh- "is" (chhe, āchhe, achhi)',('1/2 is',['chh']),{**S('Kashmiri,Dhundari','1'),**S('Sindhi,Kutchi,Lahnda,Dogri,Braj,Kannauji,Bagheli,Malvi','0'),'Nimadi':'~'},'you','yes: Old Awadhi āchai','known: Turner 1031',''),
'bhītar':('bhītar "inside" as the everyday word',('15 inside',['bhītar']),{},'you','yes: Awadhi, Bhojpuri, Bundeli, Hindi; replaced by Persian andar','known word',''),
'-tavya':('-b-/-v- ending: Gujarati karvũ, Bengali korbo',('5 infinitive/future',['b/v']),{},'you','yes: general in Prakrit; Awadhi has the -b- future','known: Turner 2859','an infinitive in the west, a future in the east: same ending, different job'),
'masc -o':('masculine -o (kāḷo)',('10 masc -o',['ō']),{**S('Sindhi,Kutchi,Braj,Kannauji','1'),**S('Lahnda,Dogri,Bengali,Odia','0')},'you','yes: general in Prakrit; Braj -au','known','Bengali and Odia written -o is another vowel'),
'-ṭā counting':('counting word -ṭā or -gō (ekṭā, ego)',('19 counting',['-ṭā/-gō']),{},'the data','no early record found','known: a feature of the east','one eastern block, so not a link between far-apart edges'),
'ghaṇo':('ghaṇo "much"',('11 much',['ghaṇ']),{},'you','yes: Sanskrit ghana','known','one western block'),
'nathī':('nathī "is not"',('8/9 not',['nath']),{'Gujarati':'1'},'you','yes: Ashokan and Prakrit natthi','known: Turner 7091','Gujarati only in speech today'),
'naikhe':('naikhe "is not"',('8/9 not',['naikh']),{},'you','no early record found','known','one eastern block'),
'-ṛ- participle':('participle in -ṛ- (likhyoṛo)',('3/4 participle',['ṛ']),{},'you','no early record found','known','Rajasthan only'),
'b- is':('bā, bāṭe "is"',('1/2 is',['b']),{},'the data','unclear','known','one eastern block'),
'genitive me':('"me" in the my-form with feelings and duties (āmār, māre)',None,{**S('Bengali,Assamese','1'),**S('Gujarati,Odia','~'),**S('Hindi-Urdu,Punjabi,Marathi','0')},'you','not searched','Bengali well studied. No west-east comparison was found','Gujarati māre may be an old "by me" and not a genitive (Khokhlova), so this may be two things'),
'ā as aw':('long ā said like "aw" (pauṇī for pāṇī)',None,{**S('Gujarati,Marwari','~'),**S('Hindi-Urdu','0')},'you','not searched','the western half is known: Grierson listed it in 1908 among traces of the Outer languages in Western Rajasthani','an eastern match (pāl > Paul) is unproven. It needs audio'),
}
def table():
    d=pd.read_parquet('results/five_map_speakers.parquet'); d['language']=d.language.replace(VAANI); g=d.groupby(['language','form','variant']).share.agg(['mean','size']); o=[]
    for k,(t,v,h,who,mid,known,rem) in F.items():
        x={}; sh={}
        if v:
            f,vs=v
            for l in NM:
                y=[g.loc[l,f,u] for u in vs if (l,f,u) in g.index]
                if y and y[0]['size']>=15: p=sum(z['mean'] for z in y); sh[l]=round(100*p); x[l]='1' if p>=2/3 else '0' if p<=.1 else '~'
        x.update(h)
        o.append(dict(key=k,form=t,map=''.join(x.get(l,'?') for l in NM),vaani=', '.join(f'{l} {p}' for l,p in sorted(sh.items(),key=lambda z:-z[1])),noticed_by=who,once_middle=mid,known=known,remark=rem))
    return pd.DataFrame(o)
if __name__=='__main__':
    t=table(); t.to_csv('results/outer_extras.csv',index=False); m=pd.read_csv('results/outer_middle.csv').set_index('language').side.reindex(NM)
    for r in t.itertuples():
        c=lambda s,q:[NM[i] for i in range(31) if m.iloc[i]==s and r.map[i] in q]; print(f"{r.form}\n   outer: has {len(c('outer','1'))}, some {len(c('outer','~'))}, no {len(c('outer','0'))} | inner: has {len(c('inner','1'))} {c('inner','1')}, some {len(c('inner','~'))} {c('inner','~')}, no {len(c('inner','0'))}\n   outer with: {c('outer','1')} {c('outer','~')}")
