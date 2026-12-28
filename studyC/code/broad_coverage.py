"""Feasibility count for a broad "how hard is this border" word set. Counts only: no model, nothing on who shares which word.
Run from studyC. Writes results/broad_coverage.csv (table, item, measure, value)."""
import sys,re,duckdb,numpy as np,pandas as pd; sys.path.insert(0,'code')
from list_c_groups import G; from list_a_groups import ITEMS,simp
c=duckdb.connect('data/jambu/jambu.db',read_only=True)
N=pd.read_csv('results/list_nodes.csv'); V=list(N.Name); E=pd.read_csv('results/list_edges_areas.csv'); OUT=[]
def put(t,i,m,v): OUT.append((t,i,m,v))

# ---------------- meaning matching rule ----------------
# 1 lower case, drop bracketed text; 2 split a gloss at , ; / "or"; 3 drop leading to/a/an/the; 4 rename synonyms (SYN);
# 5 a sense is a test meaning if it is in TEST, or is a phrase containing a TEST word (phrases: "husband's sister", "i beat").
SYN={}
for line in '''older brother=brother elder,elder brother
younger brother=brother younger
older sister=sister elder,elder sister
younger sister=sister younger
ancestor=ancester
chili=chilly
moustache=mustache
maternal uncle=mother's brother
cow=cows
lung=lungs
gum=gums
entrails=entrail
excrement=feces
quick=fast
die=dies
learn=learns
teach=teaches
send=sends
ask=asks,ask for
do=does
sew=sews
weep=weeps,weeping
shiver=shivers,tremble,trembles,trembling
fart=farts
spin=spins
urinate=urinates
mare=mares
horse=horses
fly=flies
copulate=cohabit
hundred=one hundred
tortoise=turtle
look=look at
bed=bedstead,cot'''.split('\n'):
    k,v=line.split('=')
    for x in v.split(','): SYN[x]=k
def senses(g):
    g=g.lower().replace('side/hand','side')
    if g.startswith('sister /'): return []
    g=re.sub(r'\([^()]*\)|\[[^\]]*\]','',g); g=re.sub(r'[(\[].*$','',g); out=[]
    for s in re.split(r'[,;/]| or ',g):
        s=re.sub(r'\s+',' ',s).strip(' .!?\'"‘’-'); s=re.sub(r'^(to|a|an|the) ','',s)
        if s and not re.fullmatch(r'[\d\s]+|&amp|c',s): out.append(SYN.get(s,s))
    return out
# the 189 test meanings plus their everyday synonyms
TEST=set(G)|{k.lower() for k in ITEMS if ':' not in k and ' ' not in k}|set('''twenty score i me mine my we us our thou thy thee you your ye he she it him her his its they them their that those these
foot leg feet eye mouth face hair head belly stomach abdomen back iron silver cultivator farmer peasant ploughman shepherd herdsman goatherd cowherd moon moonlight fire ass donkey dog bitch bitches dogs cat bird sparrow cock rooster chicken
father fathers mother man male woman wife child baby infant boy son daughter daughters girl bull bulls bullock ox goat goats deer antelope good excellent bad ugly evil wicked
up above over top down below under near close before front behind after afterwards who whom whose what which why and but however go gone goes eat eats sit sits star water house home high tall lofty far distant distance
come comes stand stands erect upright give gives given run runs flee is be are am was beat
every large great ash claw nail ground soil land clay blossom bind tie catch seize drag shove speak tell talk listen look-out lie cord wood fuel jungle woods hill path way chest teat
flesh-not-listed wing hot coldness cool fill burning burnt clothes brinjal egg-plant daytime little much damp moist human being lean dense ancient quarrel games saliva spittle vomiting laughter
smells stink swelling swollen rot dirt inside horns barks knows hears sitting standing air drinks burns walks sleeps falls udder'''.split())
TEST-={'way','being','human','flesh-not-listed','look-out'}
TEST|={'human being','piece of cloth','in front','left','right','left side','right side','dry up','standing erect','sit down','sits down','be burnt','it burns','it burned'}
FUNC=set('in and up down how is be was are am but who why it that here some when where few over top front before behind after under near back on'.split()) # not used for the phrase rule
def is_test(s): return s in TEST or any(w in TEST and w not in FUNC for w in re.findall(r'[a-z]+',s)) or bool(re.match(r'(i|he|we|you|they|thou) ',s))
extra=[l.split(';')[0].strip() for l in open('code/list_c_meanings.txt',encoding='utf8') if l.strip() and l[0]!='#']
EXTRA={SYN.get(x,x) for x in extra}|{'there','month','sky','body','river','meat','flesh','snow','ice','hunt','if','blow','hit','think','smooth','scratch','this'} # ever considered for the test lists

# ---------------- forms of the 31 languages ----------------
f=c.sql("""select f.ID id,l.Name v,f.Gloss g,f.Form form,regexp_extract(f.Source,'^[^\\[:;]+') src,
 exists(select 1 from edges e where e.Child_ID=f.ID and e.Kind='reflex') reflex,
 exists(select 1 from edges e where e.Child_ID=f.ID and e.Kind='borrowed') borr
 from forms f join languages l on l.ID=f.Language_ID order by f.ID""").df()
f['v']=f.v.replace({'Magahi (Nepal survey)':'Magahi'}); f=f[f.v.isin(V)&~(f.borr&~f.reflex)].copy()
# head = first Turner headword above a form (through reflex/variant links)
par=c.sql("select Child_ID a,Parent_ID b from edges where Kind in ('reflex','variant') order by Child_ID,Kind,Rank,Parent_ID").df()
up={}
for a,b in zip(par.a,par.b): up.setdefault(a,[]).append(b)
H=c.sql("select ID,Gloss from forms where Language_ID='Indo-Aryan'").df(); HG=dict(zip(H.ID,H.Gloss))
def heads(i,d=0):
    out=set()
    for p in up.get(i,()):
        if p in HG: out.add(p)
        elif d<4: out|=heads(p,d+1)
    return out
f['heads']=[heads(i) for i in f.id]; f['linked']=f['heads'].map(bool)
x=f[f.g.notna()&(f.g!='')].assign(k=lambda d:d.g.map(senses)).explode('k').dropna(subset=['k'])

# ---------------- Q1 sources ----------------
FIELD=r'^(census|koshy|webster|varghese|vunnamatla|varkey|brightbill|kim-kim|beine|behera|regmi|ghatage|bundeli|kannauji|marwari|dhundari|mewari|chattisgarhi|bagri|liljegren|niranjan|sdml|nihali)'
def kind(s): return 'dictionary (Turner)' if s=='CDIAL' else 'field survey' if re.match(FIELD,s) else 'published list or study'
tot=f.groupby('v').size(); gl=x.groupby('v').k.nunique()
for v in V:
    put('language',v,'forms in jambu',int(tot[v])); put('language',v,'forms linked to a Turner headword',int(f[f.v==v].linked.sum())); put('language',v,'distinct meanings (all sources)',int(gl[v]))
    for kd,y in x[x.v==v].assign(kd=lambda d:d.src.map(kind)).groupby('kd'): put('language',v,f'distinct meanings: {kd}',int(y.k.nunique()))
    for s,n in x[x.v==v].groupby('src').k.nunique().items():
        if n>=30: put('source',v,f'{s} | {kind(s)}',int(n))

# ---------------- Q2/Q3 meanings ----------------
def matrix(df,items):  # items x languages, True where recorded
    t=df[['k','v']].drop_duplicates(); t=t[t.k.isin(items)]
    return pd.crosstab(t.k,t.v).reindex(index=sorted(items),columns=V,fill_value=0).astype(bool)
allk=set(x.k); rest={k for k in allk if not is_test(k)}; nl=x[x.k.isin(rest)].groupby('k').v.nunique()
S={t:set(nl[nl>=t].index) for t in (15,20,25)}
strict={t:{k for k in S[t] if k not in EXTRA and not any(w in EXTRA for w in k.split())} for t in S}
def pairs(M,table,measure):
    vals=[]
    for a,b in zip(E.a,E.b):
        n=int((M[a]&M[b]).sum()); put(table,f'{a} - {b}',measure,n); vals.append(n)
    a=np.array(vals); put('summary',measure,'pair min',int(a.min())); put('summary',measure,'pair median',float(np.median(a))); put('summary',measure,'pairs under 50',int((a<50).sum()))
for t in S:
    M=matrix(x,S[t]); L=matrix(x[x.linked],S[t])
    put('summary',f'meanings in >={t} languages','count',len(S[t])); put('summary',f'meanings in >={t} languages','count after also removing every dropped candidate',len(strict[t]))
    for v in V: put('language',v,f'meanings known (set >={t})',int(M[v].sum())); put('language',v,f'meanings known with a Turner link (set >={t})',int(L[v].sum()))
    pairs(M,'pair',f'meanings both known (set >={t})'); pairs(L,'pair',f'meanings both linked (set >={t})')
    pairs(matrix(x,strict[t]),'pair',f'meanings both known, strict removal (set >={t})')
    y=x[x.k.isin(S[t])]; cell=y.groupby(['k','v']).linked.agg(['any','all']); w=y.drop_duplicates(['k','v','form'])
    per=cell.groupby('k')['any'].mean()
    sp={(v,simp(a)) for v,a,l in zip(f.v,f.form,f.linked) if l}
    un=w[~w.linked]; rec=sum((v,simp(a)) in sp for v,a in zip(un.v,un.form))
    for m,val in [('language-meaning cells',len(cell)),('cells with a linked word',int(cell['any'].sum())),('cells with all words linked',int(cell['all'].sum())),
        ('word records (language, meaning, spelling)',len(w)),('word records linked',int(w.linked.sum())),('word records needing hand grouping',len(un)),('... of which same spelling as a linked form in that language',int(rec)),
        ('meanings with every cell linked',int((per==1).sum())),('meanings with >=80% of cells linked',int((per>=.8).sum())),('meanings with 50-80% linked',int(((per>=.5)&(per<.8)).sum())),('meanings with under 50% linked',int((per<.5).sum())),('meanings with under 25% linked',int((per<.25).sum()))]:
        put('summary',f'links (set >={t})',m,val)
    if t==15:
        for k in sorted(S[t]): put('meaning',k,'languages',int(nl[k])); put('meaning',k,'share of cells linked',round(float(per[k]),2))

# ---------------- Q4 Turner descent sets ----------------
h=f[f.linked].explode('heads')[['heads','v','id']].rename(columns={'heads':'h'})
sense_by_id=x.groupby('id').k.agg(set).to_dict()
h['tst']=[any(is_test(k) for k in sense_by_id.get(i,())) for i in h.id]
hs={i:set(senses(g)) if isinstance(g,str) else set() for i,g in HG.items()}
lang=h.groupby(['h','v']).tst.any().groupby('h').mean()          # share of the set's languages that use it in a test meaning
ht=pd.Series({i:any(is_test(k) for k in hs.get(i,())) for i in lang.index})
size=h.drop_duplicates(['h','v']).h.value_counts()
have=pd.crosstab(h.h,h.v).reindex(columns=V,fill_value=0)>0
byk=x[x.linked].groupby('k').v.agg(set).to_dict()  # only a linked word can show replacement: an unlinked one may be the descendant
for rule,keep in [('headword gloss and under 25% of languages touch a test meaning',(~ht)&(lang.reindex(ht.index)<.25)),('no descendant at all touches a test meaning',(~ht)&(lang.reindex(ht.index)==0))]:
    ok=set(keep[keep].index)
    for t in (15,20,25):
        ids=sorted(i for i in ok if size.get(i,0)>=t); put('summary',f'descent sets in >={t} languages',rule,len(ids))
        if rule.startswith('no '): continue
        P=have.loc[ids]
        # known = has a descendant, or has a word traced to ANOTHER headword for a sense of this one (so absence means something)
        K=P.copy()
        for i in ids:
            for k in hs.get(i,()):
                for v in byk.get(k,()): K.loc[i,v]=True
        for v in V: put('language',v,f'descent sets present (set >={t})',int(P[v].sum())); put('language',v,f'descent sets known, present or replaced (set >={t})',int(K[v].sum()))
        pairs(K,'pair',f'descent sets both known (set >={t})')
        put('summary',f'descent sets (>={t})','sets where 3 or more languages have another word instead (can tell languages apart)',int(((K&~P).sum(1)>=3).sum()))
        for name,vec in [('all forms',tot),('linked forms',f[f.linked].groupby('v').size())]:
            put('summary',f'descent sets (>={t})',f'rank correlation of sets present with {name}',round(float(pd.Series({v:P[v].sum() for v in V}).rank().corr(vec.reindex(V).rank())),2))

# ---------------- Q5 split the 189 test meanings ----------------
from list_a_load import load as la; from list_a_build import cells as acells; from list_c_load import load as lc; from list_c_build import cells as ccells
qa=la(); ca=ccells(lc()); K=[]
for m in ITEMS:
    d=acells(qa,m); K.append([bool(d.get(v,(set(),0))[0]) for v in V])
for m in G: K.append([v in ca.get(m,{}) and bool(ca[m][v][0]) for v in V])
K=np.array(K); ia=[V.index(a) for a in E.a]; ib=[V.index(b) for b in E.b]; B=(K[:,ia]&K[:,ib]).astype(int)
rng=np.random.default_rng(1); half=len(K)//2
draws=np.array([B[rng.permutation(len(K))[:half]].sum(0) for _ in range(2000)])
put('summary','split of 189','meanings in border half',half)
for j,(a,b) in enumerate(zip(E.a,E.b)):
    put('pair',f'{a} - {b}','both known, all 189',int(B[:,j].sum())); put('pair',f'{a} - {b}','both known, border half (median)',float(np.median(draws[:,j]))); put('pair',f'{a} - {b}','both known, border half (5th percentile)',float(np.percentile(draws[:,j],5)))
for lab,val in [('median',np.median(draws,0)),('5th percentile',np.percentile(draws,5,axis=0))]:
    put('summary','split of 189',f'pair min ({lab})',float(val.min())); put('summary','split of 189',f'pair median ({lab})',float(np.median(val))); put('summary','split of 189',f'pairs under 50 ({lab})',int((val<50).sum()))
for v in V: put('language',v,'test meanings with a native word (of 189)',int(K[:,V.index(v)].sum()))

# ---------------- second way: recount the >=15 meanings in SQL for three languages ----------------
t15=pd.DataFrame({'k':sorted(S[15])}); syn=pd.DataFrame(list(SYN.items()),columns=['a','b']); c.register('t15',t15); c.register('syn',syn)
for v in ['Kannauji','Sindhi','Marathi']:
    n=c.sql(f"""with g as (select replace(lower(f.Gloss),'side/hand','side') g from forms f join languages l on l.ID=f.Language_ID
      where l.Name='{v}' and f.Gloss<>'' and not (exists(select 1 from edges e where e.Child_ID=f.ID and e.Kind='borrowed') and not exists(select 1 from edges e where e.Child_ID=f.ID and e.Kind='reflex'))),
      h as (select regexp_replace(regexp_replace(g,'\\([^()]*\\)|\\[[^\\]]*\\]','','g'),'[(\\[].*$','') g from g where g not like 'sister /%'),
      p as (select unnest(regexp_split_to_array(g,'[,;/]| or ')) s from h),
      q as (select regexp_replace(trim(regexp_replace(s,'\\s+',' ','g'),' .!?''"‘’-'),'^(to|a|an|the) ','') s from p)
      select count(distinct t.k) from q left join syn on syn.a=q.s join t15 t on t.k=coalesce(syn.b,q.s)""").fetchone()[0]
    first=int(matrix(x,S[15])[v].sum()); put('check',v,'meanings >=15, pandas',first); put('check',v,'meanings >=15, SQL',int(n))

for v in ['Kannauji','Sindhi']:
    n=c.sql(f"""with recursive s as (select f.ID from forms f join languages l on l.ID=f.Language_ID where l.Name='{v}'),
      w(o,id,d) as (select ID,ID,0 from s union select w.o,e.Parent_ID,w.d+1 from w join edges e on e.Child_ID=w.id and e.Kind in ('reflex','variant') left join forms p on p.ID=w.id
        where w.d<5 and (w.d=0 or p.Language_ID<>'Indo-Aryan'))
      select count(distinct o) from w join forms h on h.ID=w.id where w.d>0 and h.Language_ID='Indo-Aryan'""").fetchone()[0]
    put('check',v,'linked forms, pandas',int(f[f.v==v].linked.sum())); put('check',v,'linked forms, SQL',int(n))

R=pd.DataFrame(OUT,columns=['table','item','measure','value']); R.to_csv('results/broad_coverage.csv',index=False)
print(R[R.table.isin(['summary','check'])].to_string(index=False))
