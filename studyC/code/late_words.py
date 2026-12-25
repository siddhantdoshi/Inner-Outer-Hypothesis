"""Late words: loans from Persian, Arabic and Turkic, which cannot be older than about 1000 CE in these languages. Rules L1-L5 of note 16.
Patterns were written with language names hidden, on the simplified spelling of list_a_groups / list_c_groups. Whole form must match; 'S:' = search anywhere.
Usage: late_words.py show -> what each pattern catches, counts only | late_words.py -> results/late_words.csv (1 has the loan, 0 gives only other words, -1 no answer)"""
import sys,re,numpy as np,pandas as pd; sys.path.insert(0,'code'); from list_columns import COL
V=list(COL)
# Grierson 1928: loan -> (source word, meaning, item numbers, pattern)
G1={'ghulām':('Ar. ghulām','slave',[41],r'gulamu?|golam'),'naukar':('Pers. naukar','slave',[41],r'naukar|nokar'),'cākar':('Pers. chākar','slave',[41],r'cakar'),'xudā':('Pers. khudā','god',[44],r'S:^(x|kh|k)uda'),'shaitān':('Ar. shaitān','devil',[45],r's[aeo]*i?tanu?|soetan'),
'bat̤ak':('Ar. bat̤t̤, Pers. bat̤ak','duck',[60],r'bh?a[td][td]?h?[aeu]?kh?a?|bat|battax|budak'),'murgh':('Pers. murgh','cock',[59],r'm[uo]r[aou]*g.*'),'ādmī':('Ar. ādamī','man',[73],r'y?ad[aei]*mi'),'mard':('Pers. mard','man',[73],r'mar[au]*d[au]?'),'aurat':('Ar. ʿaurat','woman',[74],r'a[uv]rat.*'),
'bacca':('Pers. bachcha','child',[76],r'bac[ac]*[av]*[ao]?'),'nazdīk':('Pers. nazdīk','near',[107],r'na[jgz].*'),'kharāb':('Ar. kharāb','bad',[102,103],r'S:^(kh?arab|kharap|larab)'),'nek':('Pers. nek','good',[98,99,100,101],r'S:^nek'),'khasī':('Ar. khaṣī','he-goat',[92,94],r'S:^khas+i'),'lekin':('Ar. lākin','but',[115],r'l[ei]kin'),'magar':('Pers. magar','but',[115],r'magar')}
# List C sources: loan -> (source word, meaning, pattern)
G2={'khūn':('Pers. khūn','blood',r'kh?un+[ao]?'),'badan':('Ar. badan','body',r'badan.*'),'cehra':('Pers. chehra','face',r'c?h?eh?[ea]?r[aeo]?|cehe?ra.*|ceharo'),'gard':('Pers. gard','dust',r'garda?.*'),'darvāza':('Pers. darvāza','door',r'darv[ae]*[jz].*|darbaj.*|darbaz.*|darujo'),'nāxun':('Pers. nākhun','fingernail',r'na[kx]h?un.*'),'gosht':('Pers. gosht','meat',r'gh?o[sc]h?t?h?[au]?'),
'dil':('Pers. dil','heart',r'dil[au]?'),'xaṣam':('Ar. khaṣam','husband',r'kh?asam.*|xasam'),'barf':('Pers. barf','snow',r'b[ao]r[aou]*(ph?|f)h?.*'),'agar':('Pers. agar','if',r'agar.*'),'ziyāda':('Ar. ziyāda','many',r'[jz]i?y?ada.*|jast[iy]|jasti'),'xūb':('Pers. khūb','many',r'kh?ub'),'mahīna':('Pers. māhīna','month',r'm(?!as|h$|ai$|ei$)[aeihy]*n+[aeiouy]*'),'ṣubḥ':('Ar. ṣubḥ','morning',r'sub(ah?|eh?|hai?)'),
'gardan':('Pers. gardan','neck',r'gard[ae]?n.*'),'namak':('Pers. namak','salt',r'n[aei]?m[aeo]kh?'),'āsmān':('Pers. āsmān','sky',r'a ?s ?[ae]?ma ?n?.*'),'daraxt':('Pers. darakht','tree',r'd[ai]ra?kh?[ae]?t.*|darkhat'),'tez':('Pers. tez','sharp',r'te ?i?[jz].*|tey'),'garm':('Pers. garm','warm',r'g[aeo]r[aeou]?m.*'),'safed':('Pers. safed','white',r's[aeu]?(ph?|f)[aei]*[dt]h?[ao]?'),
'havā':('Ar. havā','wind',r'h[ae]v+a.*|haba'),'sāl':('Pers. sāl','year',r'sal[au]?'),'rāsta':('Pers. rāsta','road',r'rast[aoe].*'),'zamīn':('Pers. zamīn','earth',r'[jz]am+in.*'),'bārish':('Pers. bārish','rain',r'baris.*'),'shikār':('Pers. shikār','hunt',r'S:s[ie]?kar'),'mard ':('Pers. mard','husband',r'mar[au]*d[au]?'),'ādmī ':('Ar. ādamī','person',r'y?ad[aei]*mi.*'),'sard':('Pers. sard','cold',r'sard.*'),'shikār ':('Pers. shikār','meat',r's[ia]k+ar'),'daryā':('Pers. daryā','river',r'dar[iy]+a.*'),'sāda':('Pers. sāda','white',r'sada'),'vazn':('Ar. vazn','heavy',r'[bv]a[jz][ai]?n.*')}
def hit(p,s): return bool(re.search(p[2:],s) if p.startswith('S:') else re.fullmatch(p,s))
def answers():
    from list_a_load import load as la; from list_a_groups import simp as s1; from list_c_groups import simp as s2,assign
    q=la(); q['s']=q.form.map(s1); d=pd.read_pickle('data/listc/raw_all.pkl'); d=d[d.kind.isin(['survey','kogan','wikt'])&~d.form.isin(['?','','-'])].copy(); d['s']=d.form.astype(str).str.lower().map(s2); return q,d
def top(x,p):
    """List C, rule C3: at most two words per language, the commonest and a second if a third of places give it. The loan counts as one word."""
    x=x.assign(w=[('LOAN' if hit(p,s) else s) for s in x.s]); n=x.place.nunique(); c=x.groupby('w').place.nunique().sort_values(ascending=False,kind='stable'); return 'LOAN' in c.index and c['LOAN']>=min(n/3,c.iloc[0]) and (c>c['LOAN']).sum()<2
def table():
    q,d=answers(); R=[]
    for w,(src,m,it,p) in G1.items(): g=q[q.k.isin(it)].groupby('v').s; h=g.apply(lambda x:any(hit(p,s) for s in x)); R.append(('Grierson',w,src,m,[int(h[v]) if v in h.index else -1 for v in V]))
    for w,(src,m,p) in G2.items():
        h={v:int(top(x,p)) for v,x in d[d.meaning==m].groupby('v')}
        if m not in set(d.meaning): print('no such meaning:',m); continue
        R.append(('modern',w.strip(),src,m,[h.get(v,-1) for v in V]))
    return R,q,d
def chosen():
    """rule L4: 3+ languages with the loan, 3+ without, 20+ answers; each loanword once (more answers first, then nearest to half)"""
    R,_,_=table(); k=[(w,s,src,m,np.array(x)) for s,w,src,m,x in R if (np.array(x)==1).sum()>=3 and (np.array(x)==0).sum()>=3 and (np.array(x)>=0).sum()>=20]; k.sort(key=lambda t:(t[1]!='Grierson',-(t[4]>=0).sum(),abs((t[4]==1).sum()/(t[4]>=0).sum()-.5))); u={}
    for t in k: u.setdefault(t[0],t)
    return list(u.values())
if __name__=='__main__':
    R,q,d=table(); C=chosen(); pd.DataFrame([dict(word=w,set=s,source=src,meaning=m,**dict(zip(V,x))) for w,s,src,m,x in C]).to_csv('results/late_words.csv',index=False); print(len(C),'late words:',sum(t[1]=='Grierson' for t in C),'Grierson,',sum(t[1]!='Grierson' for t in C),'modern |',', '.join(f'{w} "{m}" {(x==1).sum()}/{(x>=0).sum()}' for w,s,src,m,x in C)); print('left out:',', '.join(f'{w.strip()} "{m}" {sum(v==1 for v in x)}/{sum(v>=0 for v in x)}' for s,w,src,m,x in R if (w.strip(),m) not in {(t[0],t[3]) for t in C}))
    if 'show' in sys.argv:
        for s,w,src,m,x in R:
            x=np.array(x); p=G1[w][3] if s=='Grierson' else (G2[w] if w in G2 and G2[w][1]==m else G2[w+' '])[2]; F=q[q.k.isin(G1[w][2])].s if s=='Grierson' else d[d.meaning==m].s; c=F[[hit(p,a) for a in F]].value_counts(); r=F[[not hit(p,a) for a in F]].value_counts()
            print(f"{s} {m}: {w} has {(x==1).sum()} of {(x>=0).sum()} | caught: {' '.join(c.index[:14])} | others: {' '.join(r.index[:26])}")
