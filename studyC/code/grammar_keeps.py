"""Step 1A (note 26): does grammar show known branches as well as slow words do? grammar_keeps.py SORT_DIR KEY_DIR [plant RATIO]"""
import sys,os,json,csv; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import numpy as np; from itertools import combinations; from grammar_slots import SLOTS,WORDS
UNIT=lambda l:'Pashto' if l.startswith('Pashto') else 'Balochi' if l.startswith('Balochi') else l
SPLIT={'Dravidian: north against the rest':('dravidian','Kurukh Malto Brahui','Tamil Irula Malayalam Kannada Badaga Kodagu Kota Toda Tulu Telugu Gondi Kui Kolami'),
'Dravidian: Telugu group against Tamil group':('dravidian','Telugu Gondi Kui','Tamil Irula Malayalam Kannada Badaga Kodagu Kota Toda Tulu'),
'Iranian: west against east':('iranian','Persian Balochi','Pashto Ishkashimi Munji Sarikoli Shughni Wakhi Yidgha'),
'Munda: north against south':('munda','Santali Mundari Korku','Kharia Juang Sora Gutob')}
def slow():
    """Grierson items whose published replacement rate is below the median used for our test words (0.185 per 1,000 years)"""
    b=os.path.join(HERE,'../../references/texts/concepticon/'); r={x['CONCEPTICON_ID']:float(x['RATE'])*1000 for x in csv.DictReader(open(b+'Pagel-2018-200.tsv'),delimiter='\t') if x['CONCEPTICON_ID'].strip()}
    return {int(x['NUMBER']) for x in csv.DictReader(open(b+'Grierson-1928-168.tsv'),delimiter='\t') if r.get(x['CONCEPTICON_ID'].strip(),9)<.185}
def kind(s,S): return ('ending' if SLOTS[s][0]=='ending' else 'small word') if s in SLOTS else 'slow word' if int(s[5:]) in S else 'other word'
def read(d,k,fam,r):
    a=json.load(open(f'{d}/{fam}_{r}.answer.json')); key=json.load(open(f'{k}/{fam}_{r}.json')); return {v['slot']:{l:set(a[n][i])-set('L?') for i,l in v['who'].items()} for n,v in key.items()}
def scores(x,A,B):
    """one item -> agreement inside the branches, agreement across them"""
    u={}
    for l,g in x.items():
        if g: u.setdefault(UNIT(l),[]).append(g)
    same=lambda p,q:np.mean([bool(a&b) for a in u[p] for b in u[q]]); A,B=[[l for l in S if l in u] for S in(A,B)]; ins=[np.mean([same(p,q) for p,q in combinations(S,2)]) for S in(A,B) if len(S)>1]
    return (np.mean(ins),np.mean([same(p,q) for p in A for q in B])) if ins and A and B else None
def table(d,k,readers=(1,2)):
    S=slow(); T=[]
    for sp,(fam,A,B) in SPLIT.items():
        for r in readers:
            for s,x in read(d,k,fam,r).items():
                z=scores(x,A.split(),B.split())
                if z: T.append((sp,fam,r,s,kind(s,S),*z))
    return T
GROUPS={'all grammar':('ending','small word'),'endings only':('ending',),'small words only':('small word',)}; BASE={'slow words':('slow word',),'all words':('slow word','other word')}
def ratio(T,w=None):
    """w: (family,item) -> how many times drawn"""
    o={}
    for nm,K in {**GROUPS,**BASE}.items():
        D=[]
        for sp in SPLIT:
            q=[(t[5]-t[6],1 if w is None else w.get((t[1],t[3]),0)) for t in T if t[0]==sp and t[4] in K]; n=sum(b for _,b in q); D.append(sum(a*b for a,b in q)/n if n else np.nan)
        o[nm]=np.nanmean(D)
    return {(g,b):o[g]/o[b] for g in GROUPS for b in BASE},o
def boot(T,n=2000,seed=0):
    R=np.random.default_rng(seed); K=sorted({(t[1],t[4],t[3]) for t in T}); G={}
    for f,c,s in K: G.setdefault((f,c),[]).append((f,s))
    o=[]
    for _ in range(n):
        w={}
        for v in G.values():
            for i in R.integers(len(v),size=len(v)): w[v[i]]=w.get(v[i],0)+1
        o.append(ratio(T,w)[0])
    return {k:np.quantile([x[k] for x in o],(.05,.95)) for k in o[0]}
if __name__=='__main__':
    T=table(*sys.argv[1:3]); R,D=ratio(T); B=boot(T,1000); print({k:round(v,3) for k,v in D.items()}); out=[]
    for k,v in R.items(): print(f'{k[0]:18s} against {k[1]:11s} R = {v:.2f} ({B[k][0]:.2f} to {B[k][1]:.2f})'); out.append(['ratio',*k,round(v,3),*B[k].round(3)])
    for sp in SPLIT:
        for c in('ending','small word','slow word','other word'):
            q=np.array([t[5:7] for t in T if t[0]==sp and t[4]==c]); w,b=q.mean(0); out.append(['split',sp,c,len(q)//2,round(w,3),round(b,3)]); print(f'{sp:46s} {c:11s} items {len(q)/2:4.0f}  inside {w:.2f}  across {b:.2f}  gap {w-b:.2f}  marked by the split {1-b/w:.2f}')
    for r in(1,2): print('reader',r,{k[0]+'/'+k[1]:round(v,2) for k,v in ratio([t for t in T if t[2]==r])[0].items()})
    agree=[]
    for fam in('dravidian','iranian','munda'):
        x,y=read(*sys.argv[1:3],fam,1),read(*sys.argv[1:3],fam,2); S=slow()
        for c in('ending','small word','slow word','other word'):
            a=[bool(x[s][p]&x[s][q])==bool(y[s][p]&y[s][q]) for s in x if kind(s,S)==c for p,q in combinations(x[s],2) if x[s][p] and x[s][q] and y[s][p] and y[s][q]]; agree.append((fam,c,round(np.mean(a),2)))
    print('readers agree on pairs:',agree)
    if len(sys.argv)<4: csv.writer(open(os.path.join(HERE,'../results/grammar_keeps.csv'),'w')).writerows(out)
