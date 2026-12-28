"""Published labels for every meaning in list A, list C and the survey word set. Writes results/meaning_labels.csv.
Sources, all in references/texts/: Concepticon (identity, category, field; Grierson-1928-168 mapping), Pagel & Meade 2018
replacement rates (x1000 = per 1,000 years), WOLD borrowed and age scores. No value is estimated; blank = none published.
Run from studyC. The survey meanings are the set broad_coverage.py's rules give for words recorded in >= 12 survey languages."""
import sys,re,csv,ast,pathlib; sys.path.insert(0,'code')
import pandas as pd
from list_c_groups import G; from list_a_groups import ITEMS
T=str(pathlib.Path(__file__).resolve().parents[2])+'/references/texts/'
tsv=lambda f:list(csv.DictReader(open(T+f,encoding='utf8'),delimiter='\t'))
CON=tsv('concepticon/concepticon.tsv'); BY_ID={c['ID']:c for c in CON}; BY_GL={c['GLOSS']:c for c in CON}
GR={int(x['NUMBER']):x for x in tsv('concepticon/Grierson-1928-168.tsv')}
RATE={x['CONCEPTICON_ID']:float(x['RATE'])*1000 for x in tsv('concepticon/Pagel-2018-200.tsv') if x['CONCEPTICON_ID'] and x['RATE']}
WOLD={}
for w in csv.DictReader(open(T+'wold/parameters.csv',encoding='utf8')):
    if w['Concepticon_ID']: WOLD.setdefault(w['Concepticon_ID'],[]).append(w)

# ---------------- survey meanings (same rules as the coverage count; no word forms are printed) ----------------
def survey_meanings():
    s=open('code/broad_coverage.py',encoding='utf8').read(); ns={}
    exec(s[:s.index('# ---------------- Q1 sources')],ns)
    x=ns['x']; V=ns['V']
    y=x[x.src.str.match(r'^(census|koshy|webster|varghese|vunnamatla|varkey|brightbill|bundeli|kannauji|marwari|dhundari|chattisgarhi|liljegren|schmidt)')&~x.k.map(ns['is_test'])]
    n=y.groupby('v').k.nunique(); SV=[v for v in V if n.get(v,0)>=100]
    M=(pd.crosstab(y.k,y.v)>0).reindex(columns=V,fill_value=False)
    return sorted(M[M[SV].sum(1)>=12].index)

A=[r['meaning'] for r in csv.DictReader(open('results/list_a_matrix.csv',encoding='utf8'))]
A=sorted(set(A)|set(ITEMS),key=lambda m:ITEMS[m][0])
LISTS=[('A',A),('C',list(G)),('survey',survey_meanings())]

# ---------------- grammar / vocabulary ----------------
GRAMMAR={'I','my','we','our','thou','you','he','of a father','to a father','from a father','plural of -ā nouns','up','down','near','before',
 'behind','who','why','and','but','is','was','present: he beats','agent marker: he beat','past: he beat, he went','future',
 'that','this','of this','when','where','here','there','then','how','in','at','between','by','for','from','out','if','so'}
TYPE_NOTE={'far':'adverb of place but not a postposition or deictic','not':'negation particle; the rule does not list it','thus':'manner word; the rule lists only place/time deixis',
 'today':'time word outside the listed deictics','yesterday':'time word outside the listed deictics','tomorrow':'time word outside the listed deictics'}

# ---------------- concept choice: meaning -> (Concepticon gloss or None, quality, note). Default: the upper-cased meaning, exact ----------------
def c(g,note=''): return (g,'close' if note else 'exact',note)
def no(note): return (None,'none',note)
M={
 'taste':c('TASTE','noun or verb not specified; noun concept chosen'),
 'pick':c('PICK','glosses include "pick (sorting)"; concept is picking fruit or produce off a plant'),
 'garland':no('no Concepticon concept for "garland"; NECKLACE differs'),
 'eggplant':c('AUBERGINE'),
 'ass':c('DONKEY'),'cock':c('ROOSTER'),'cultivator':c('FARMER'),'boy':c('BOY','taken from the phrase "bad boy", not a Grierson concept item'),
 'good':c('GOOD','taken from phrases (good man, good woman), not a Grierson concept item'),'bad':c('BAD','taken from phrases (bad boy, bad girl), not a Grierson concept item'),
 'is':no('inflected copula "he is"; no published mapping'),'was':no('inflected copula "he was"; no published mapping'),
 'of a father':no('inflected phrase'),'to a father':no('inflected phrase'),'from a father':no('inflected phrase'),'plural of -ā nouns':no('ending'),
 'present: he beats':no('inflected form'),'agent marker: he beat':no('case marking'),'past: he beat, he went':no('inflected forms'),'future':no('inflected forms'),
 'ashes':c('ASH'),'breast':c('BREAST','answers include "chest"; concept is the female breast'),
 'burn':c('BURN','answers mix "be on fire" and "set fire to"; borrowing score is for intransitive BURNING'),
 'earth':c('EARTH (SOIL)'),'horn':c('HORN (ANATOMY)'),'know':c('KNOW (SOMETHING)'),'person':c('PERSON'),'rain':c('RAIN (PRECIPITATION)'),
 'smoke':c('SMOKE (EXHAUST)'),'walk':c('WALK'),'day':c('DAY (NOT NIGHT)','elicited "day" may also mean the 24 hours'),
 'left side':c('LEFT','concept is the property "left", not the noun "left side"'),'right side':c('RIGHT','concept is the property "right" (not "correct"), not the noun "right side"'),
 'fear':c('FEAR (BE AFRAID)','elicited word may be the noun "fear"'),'smell':c('SMELL','perceive/emit, verb/noun not separated'),
 'think':c('THINK','reflect and believe not separated'),'turn':c('TURN','turn oneself and turn something not separated'),
 'count':c('COUNT'),'swell':c('SWELL'),'stick':c('STICK'),'mountain':c('MOUNTAIN'),'stone':c('STONE'),
 'ancestor':c('ANCESTORS'),'annoy':no('no Concepticon concept found'),'ascend':c('GO UP (ASCEND)'),'ask':c('ASK (INQUIRE)','"inquire" assumed; "request" is a separate concept'),
 'blow':c('BLOW (WITH MOUTH)','survey answers mix blowing with mouth, nose and wind'),'break':c('BREAK (DESTROY OR GET DESTROYED)'),'by':no('no Concepticon concept for this "by"'),
 'call':c('CALL'),'change':c('CHANGE','glosses include changing money; transitivity not separated'),'chili':c('CHILI PEPPER'),'clean':c('CLEAN','property; some answers may be the verb'),
 'cook':c('COOK (SOMETHING)'),'creeper':no('no concept for a climbing plant found'),'daily':no('no Concepticon concept found'),
 'drip':c('DRIP (EMIT LIQUID)','two "drip" concepts'),'dull':c('DULL','gloss does not say blunt, dim or stupid; concept is "blunt"'),
 'end':c('END (OF SPACE)','end of space or of time not specified; space chosen'),
 'fat':c('FAT (ORGANIC SUBSTANCE)','glosses mix the substance (fat, oil) and possibly "obese"'),'fly':c('FLY (MOVE THROUGH AIR)'),
 'get up':c('STAND UP','or rise from bed'),'graze':no('no "graze" concept found; only PASTURE (land)'),'gum':c('GUMS','gloss "gum" could also be the sticky substance'),
 'hide':c('HIDE (CONCEAL)','conceal something or hide oneself not specified'),'hungry':c('BE HUNGRY','elicited adjective/noun; concept is the state verb'),
 'labourer':c('WORKER','concept is any worker, not specifically a hired labourer'),'late':c('LATE','"late" and "be late" not separated'),
 'light':c('LIGHT (WEIGHT)','most glosses are bare "light"; only "opposite to heavy" shows the sense, lamp/radiation not excluded'),
 'lime':no('gloss does not say fruit or mineral lime'),'live':c('DWELL (LIVE, RESIDE)','glosses "live (at)"; some may mean "be alive"'),
 'make':c('MAKE'),'maternal uncle':c("MATERNAL UNCLE (MOTHER'S BROTHER)"),'mix':c('MIX'),'money lender':no('no Concepticon concept found'),
 'mouse':c('MOUSE','glosses include "mouse, rat"'),'move':c('MOVE','glosses include "move (tram)"; transitivity unclear'),
 'net':c('NET','includes fishing net and tea strainer'),'of this':no('inflected pronoun'),'older brother':c('OLDER BROTHER'),
 'open':c('OPEN','verb/state not separated'),'out':c('OUTSIDE'),'paddy':c('RICE','concept is rice seed; Concepticon PADDY is the flooded field'),
 'plant':c('PLANT (SOMETHING)','noun or verb not specified; verb chosen'),'plough':c('PLOUGH','noun (instrument) or verb not specified; verb concept chosen'),
 'quick':c('FAST'),'reap':no('no "reap" concept found'),'repay':no('no "repay" concept found'),'ridicule':no('no concept found; JOKE is a different sense'),
 'saw':no('gloss mixes the tool and past tense of "see"'),'sink':c('SINK (DESCEND)'),'sister':c('SISTER'),'so':c('IN THIS WAY','gloss "so/thus"; conjunction "so" (therefore) not covered'),
 'thus':c('IN THIS WAY'),'sow':c('SOW SEEDS'),'sprinkle':no('no Concepticon concept found'),'stop':c('STOP DOING','could also be "stop moving"'),
 'strength':c('STRENGTH'),'student':c('PUPIL (STUDENT)'),'swing':c('SWING','noun or verb not specified; concept is the seat'),
 'tear':c('TEAR (OF EYE)','gloss "tear" could also mean rip'),'vegetable':c('VEGETABLES'),'vice':no('no concept for "vice" found; SIN differs'),
 'virtue':no('no concept found'),'wall':c('WALL (OF HOUSE)'),'wear':c('WEAR'),'wild':no('no general "wild" concept found'),
 'wish':c('DESIRE','noun or verb not specified'),'work':c('WORK (LABOUR)','noun/verb not specified; noun chosen'),
 'marriage':c('MARRIAGE'),'shut':c('SHUT'),'arrive':c('ARRIVE'),'harvest':c('HARVEST','noun or verb not specified; concept is the crop'),
 'comb':c('COMB','noun or verb not specified; noun chosen'),'cry':c('CRY'),'bitter':c('BITTER'),'dry':c('DRY','property; verb "dry up" may be mixed in'),
 'ear':c('EAR'),'finger':c('FINGER'),'true':c('TRUE'),'hit':c('HIT'),
}
# list A man/he etc. come from the published mapping; notes where that concept differs from the meaning
ANOTE={'man':'published mapping gives PERSON; Grierson "man" is probably the male (MAN)','he':'published concept HE OR SHE; rate and scores are for HE',
 'you':'plural "you" (YOU covers either number)'}
# values taken from a closely related concept when the chosen one has none: meaning concept -> related concept
ALT_RATE={'HE OR SHE':'HE','CHILD (YOUNG HUMAN)':'CHILD','RAIN (PRECIPITATION)':'RAINING OR RAIN','KNOW (SOMETHING)':'KNOW'}
ALT_WOLD={'HE OR SHE':'HE','MOUNTAIN':'MOUNTAIN OR HILL','STONE':'STONE OR ROCK','RIVER':'FLOWING BODY OF WATER','HAIR':'HAIR (HEAD)',
 'HIT':'STRIKE OR BEAT','BURN':'BURNING'}

def pick(lst,m):
    if lst=='A' and len(ITEMS[m][0])==1:
        g=GR[ITEMS[m][0][0]]
        if g['CONCEPTICON_ID']:
            n=ANOTE.get(m,'')
            return g['CONCEPTICON_ID'],'close' if n else 'exact',n
    gl,q,n=M.get(m,(m.upper(),'exact',''))
    if gl and gl not in BY_GL: print("MISSING",m,gl); gl=None
    return (BY_GL[gl]['ID'] if gl else ''),q,n

out=[]
for lst,ms in LISTS:
    for m in ms:
        i,q,note=pick(lst,m); con=BY_ID.get(i,{}); gl=con.get('GLOSS','')
        typ='grammar' if m in GRAMMAR else 'vocabulary'
        cat,field=con.get('ONTOLOGICAL_CATEGORY',''),con.get('SEMANTICFIELD','')
        func=cat=='Other' and field in('Miscellaneous function words','Kinship','Possession','Spatial relations','Cognition','Quantity','Time')
        func=func or field=='Miscellaneous function words'
        dis=''
        if i and typ=='grammar' and not func: dis=f'Concepticon has {cat} / {field}'
        if i and typ=='vocabulary' and func: dis=f'Concepticon has {cat} / {field}'
        rate,rf=RATE.get(i),''
        if rate is None and gl in ALT_RATE: rf=ALT_RATE[gl]; rate=RATE.get(BY_GL[rf]['ID']); rf=rf if rate is not None else ''
        w,wf=WOLD.get(i),''
        if not w and gl in ALT_WOLD: wf=ALT_WOLD[gl]; w=WOLD.get(BY_GL[wf]['ID']); wf=wf if w else ''
        assert not w or len(w)==1,(m,w)
        if (rf or wf) and q=='exact': q='close'
        if rf or wf:
            note='; '.join(filter(None,[note,f'rate from {rf}' if rf else '',f'borrowing/age from {wf}' if wf else '']))
        out.append(dict(list=lst,meaning=m,concepticon_id=i,concepticon_gloss=gl,match_quality=q,match_note=note,type=typ,type_note=TYPE_NOTE.get(m,''),
          ontological_category=cat,semantic_field=field,concepticon_disagrees=dis,
          replacement_rate='' if rate is None else f'{rate:.6g}',rate_concept=rf,
          borrowed_score=w[0]['Borrowed_score'] if w else '',age_score=w[0]['Age_score'] if w else '',wold_concept=wf))
D=pd.DataFrame(out); D.to_csv('results/meaning_labels.csv',index=False)

for lst,g in D.groupby('list',sort=False):
    n=lambda col:int((g[col]!='').sum())
    print(lst,len(g),'concept',n('concepticon_id'),'rate',n('replacement_rate'),'borrowed',n('borrowed_score'),'age',n('age_score'),
          dict(g.match_quality.value_counts()),dict(g.type.value_counts()),'disagree',n('concepticon_disagrees'))
    for label,h in (('all',g),('exact concept, no substitute values',g[(g.rate_concept=='')&(g.wold_concept=='')&(g.match_quality=='exact')])):
        b=h[(h.replacement_rate!='')&(h.borrowed_score!='')]
        print('   rate~borrowed Spearman, %s: %.2f (n=%d)'%(label,b.replacement_rate.astype(float).rank().corr(b.borrowed_score.astype(float).rank()),len(b)))
