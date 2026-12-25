"""List C raw answers: load() -> variety, meaning, form, place, kind (survey / kogan / wikt), cog (Kogan's number). Meanings = standard 207- and 210-word lists minus everything Grierson asked."""
import sys,re,json,duckdb,pandas as pd,urllib.parse as U; sys.path.insert(0,'code'); from list_columns import COL; from list_c_sources import *
V=list(COL)
MEAN={} # meaning -> (regex on survey gloss, Wiktionary row, Kogan name)
def m(n,g=None,w=None,k=None): MEAN[n]=((g or re.escape(n)).replace('\\\\','\\'),w,k)
for l in open('code/list_c_meanings.txt',encoding='utf8'):
    if l.strip() and l[0]!='#': a=[x.strip() for x in l.rstrip('\n').split(';')]; a=a if len(a)==4 else [a[0],';'.join(a[1:-2]),a[-2],a[-1]]; m(a[0],a[1] or None,int(a[2]) if a[2] else None,a[3] or None)
def kogan():
    t=open('data/listc/kogan2016.txt',encoding='utf8').read(); t=t[t.index('1. ALL: HND'):t.index('Abbreviations for languages and dialects')]; t=re.sub(r'\n=== PAGE \d+\n[^\n]*\n','\n',t); t=re.sub(r'\n\d{3}\n','\n',t); t=re.sub(r'\s+',' ',t); R=[]
    H=list(re.finditer(r'(?<![\d(–-])(\d{1,3})(a?)\. ?([A-Z][A-Z .’\'()]+?):? (?=[A-Z]{3} )',t))
    for h,n in zip(H,H[1:]+[None]):
        b=t[h.end():n.start() if n else len(t)]
        for x in re.finditer(r'\b([A-Z]{3}) ([^()]*?(?:\([a-z]+\)[^()]*?)*)\(([–-]?\d+)\)',b): R.append((int(h[1]),h[3].strip(),x[1],x[2].strip(' ,'),int(x[3].replace('–','-'))))
    return pd.DataFrame(R,columns=['no','name','code','form','cog'])
def load():
    c=duckdb.connect('data/jambu/jambu.db',read_only=True)
    f=c.sql("select f.ID id,lower(trim(f.Gloss)) g,f.Form form,f.Tags as tags,f.Source as srcs,l.Name v from forms f join languages l on l.ID=f.Language_ID where f.Gloss is not null and f.Source is not null order by f.ID").df()
    f['v']=f.v.replace({'Magahi (Nepal survey)':'Magahi'}); f['src']=f.srcs.str.split(r'[\[:;]').str[0].str.strip(); f=f[f.v.isin(SURVEY)]
    f['place']=f.tags.fillna('').str.findall(r'dialect:\S+').map(lambda L:[U.unquote(x.split(':')[-1]) for x in L] or ['-']); f=f.explode('place')
    keep=[any(s==a and re.search(b,p) for a,b in SURVEY[v]) for v,s,p in zip(f.v,f.src,f.place)]; f=f[keep]; f['g']=f.g.str.replace(r'\s*\(.*?\)','',regex=True).str.replace(r'^(to|a|an|the) ','',regex=True).str.strip()
    out=[]
    for n,(g,w,k) in MEAN.items(): x=f[f.g.str.fullmatch(g)]; out.append(x.assign(meaning=n,kind='survey',cog=0)[['v','meaning','form','place','kind','cog','id']])
    K=kogan(); W=json.load(open('data/listc/wiktionary_swadesh.json'))
    for n,(g,w,k) in MEAN.items():
        for table,flag in ((KOGAN,'kogan'),(KOGAN_CHECK,'kogancheck')):
            for v,cd in table.items():
                if k: x=K[(K.name==k)&(K.code==cd)]; out.append(pd.DataFrame(dict(v=v,meaning=n,form=x.form,place='kogan',kind=flag,cog=x.cog,id='')))
        have={v for o in out[-19:] for v in o.v} if k else set()
        for v,p in WIKT.items():
            if w is None or v in have: continue
            for r in W[p]:
                if r[0].strip('.')==str(w) and len(r)>2 and r[2] and 'Appendix' not in r[2]:
                    z=[a for a in re.findall(r'\(([^()]*)\)',r[2]) if not re.search(r'masc|femin|formal|respect|trans|dialect|polite|casual|familiar|distal|prox|object|people|noun|adj|^of |figur|liter|archaic|rare|plural|singul',a)]; z=z or [re.sub(r'\(.*?\)','',r[2])]
                    out+=[pd.DataFrame(dict(v=[v],meaning=n,form=[a.strip()],place='wikt',kind='wikt',cog=0,id='')) for a in z[:2]]
    d=pd.concat(out,ignore_index=True); d['form']=d.form.str.strip().str.lower(); return d.drop_duplicates(['v','meaning','form','place','kind'])
