"""SUPERSEDED by step_difficulty.py (2026-12-25): here spreading is free in ONE but a leak costs a step in TWO, which is unfair. Kept for its word lists (which words are old) and helper functions.
One migration or two: which tells a shorter story for each map? (Siddhant's idea, 2026-12-25)
Count the steps each story needs, by the same rule:
  a step = one separate patch of neighbours that has a word it did not start with (a new word can arise once and spread to neighbours; to turn up in two separate places it must arise twice).
  ONE: every language starts with the same word (whichever is cheapest).
  TWO: languages inside a boundary start with one word, those outside with another. One extra step, because the two groups had to become different first. The boundary may be any 'middle' shape of form_shapes.py.
  A start word with no old record in this sense costs one more step (someone had to make it). In TWO, the extra step already covers one such word.
  Languages with no data may bridge a patch. One-off words count the same in both stories, so they are left out.
Usage: story_steps.py -> results/story_steps.csv + summary"""
import sys; sys.path.insert(0,'code'); import collections,numpy as np,pandas as pd,numba as nb; import form_facts as F,form_shapes as H; from form_shapes import NM
NB=np.array([sum(1<<int(j) for j in np.flatnonzero(F.AD[i])) for i in range(31)],np.int64); bits=lambda S:sum(1<<int(i) for i in S)
@nb.njit
def comps(S,W):
    """separate patches of S; languages in W may bridge"""
    n=0
    while S:
        f=S&-S; seen=f
        while f:
            i=0; b=f&-f; f^=b; x=b
            while x>1: x>>=1; i+=1
            g=NB[i]&(S|W)&~seen; seen|=g; f|=g
        S&=~seen; n+=1
    return n
@nb.njit
def split(words,W,Z,full):
    """for every boundary (Z = outside) and word: patches outside, patches inside"""
    A=np.zeros((len(Z),len(words),2),np.int64)
    for i in range(len(Z)):
        for k in range(len(words)): A[i,k,0]=comps(words[k]&Z[i],W); A[i,k,1]=comps(words[k]&~Z[i]&full,W)
    return A
# words with an old record IN THIS SENSE that the plain rule (no star = old) gets wrong
OLD={('C','here','*ittha'),('C','here','*yahā̃'),('C','where','*kahā̃'),('A','son','*bēṭṭa'),('A','woman','māug'),('A','woman','mehar-'),('C','pull','*khiñc-'),('A','future','-iṣya-'),('A','come','āvai'),('C','mountain','*ḍuṅgara'),('A','he','ō/vah')}
NEW={'silver':['*cāndī'],'when':['kṣaṇa'],'ant':['makkōṭaka'],'wife':['gr̥há','mehar-','lugāī','bāī','jōĕ','jōru','lāḍ-','baiyar','māug'],'husband':['gr̥há','dhanín'],'woman':['lugāī','bāī','baiyar'],'bite':['khā́dati','carv-'],'near':['lagna','kárṇa'],'before':['*prathilla'],'forest':['jaṅgala'],'tree':['gaccha','vána'],'green':['śyāvá'],'white':['ujjvala','ácchā'],'rotten':['galita'],'pull':['tānayati'],'stand':[],'down':['khāl'],'bull':['dāntá','ḍhagg-'],'shepherd':['gaḍḍara','car-','gōpāla'],'cultivator':['kṣḗtra','khēḍ-','cāṣa'],'future':['-b-','-lā','-gā','-nd-'],'come':['ās-'],'fire':['bāsde'],'our':['asmá+kara','k- with we','asmá+ḍa','jo with we','c- with we'],'why':['kāh-','kyõ'],'agent marker: he beat':['nē','lē'],'bad':['nāgā'],'child':['chō-','laṛ-'],'boy':['chō-','laṛ-'],'son':['chō-','laṛ-','dīkarō','cēlō'],'daughter':['chō-','laṛ-'],'skin':[],'ashes':['suāh','mārj-'],'here':['idhar','kṣaṇa'],'heart':['kālēya'],'sharp':['paina','dhār'],'left side':[],'yellow':['haridrā'],'was':['h- (bhū/as)','*rahati'],'is':['hai/āhē','hekē'],'I':['asmá pl. as sg.'],'past: he beat, he went':['-l-'],'present: he beats':['-t- participle']}
def isold(l,m,w):
    if (l,m,w) in OLD: return True
    if w.startswith('*') or w in NEW.get(m,[]) or m in ('of a father','to a father','from a father'): return False
    return True
KEEP={'final vowel','cluster r'} # sound patterns where "has it" is the OLD state
def forms():
    D,q,r=F.cells(); T=[]
    for (l,m),d in D.items():
        g=collections.defaultdict(set)
        for i,v in enumerate(NM):
            for k in (d[v][0] if v in d else ()):
                if not k.startswith('alone'): g[k].add(i)
        u=[i for i,v in enumerate(NM) if v not in d or not d[v][0]]
        if g: T.append((l,m,list(g),[bits(s) for s in g.values()],bits(u),[isold(l,m,w) for w in g]))
    s=pd.read_csv('results/list_s_matrix.csv')
    for t in s.itertuples(index=False): x=np.array(t[2:],int); T.append(('S',t[0],['has it','does not'],[bits(np.flatnonzero(x==1)),bits(np.flatnonzero(x==0))],bits(np.flatnonzero(x<0)),[t[0] in KEEP,t[0] not in KEEP]))
    return T
def stories(t,Z):
    l,m,w,S,u,old=t; S=np.array(S,np.int64); c=np.array([comps(int(s),int(u)) for s in S]); new=~np.array(old); k=len(w); tot=c.sum(); one=np.r_[tot-c+new,tot]; A=split(S,int(u),Z,(1<<31)-1)
    if k<2: return int(one.min()),(w+['a lost word'])[int(one.argmin())],np.full(len(Z),99),np.zeros((len(Z),2),int),tot
    # inside starts with a, outside with b: a must be paid for where it sits outside, b where it sits inside
    a,b=np.array([(i,j) for i in range(k) for j in range(k) if i!=j]).T; two=tot-c[a]-c[b]+A[:,a,0]+A[:,b,1]+1+(new[a]&new[b]); i=two.argmin(1); return int(one.min()),(w+['a lost word'])[int(one.argmin())],two.min(1),np.c_[a[i],b[i]],tot
if __name__=='__main__':
    ZM=np.array([bits(np.flatnonzero(z)) for z in H.ZM],np.int64); ZS=np.array([bits(np.flatnonzero(z)) for z in H.ZS],np.int64); T=forms(); R=[]; GM=[]; GS=[]
    for t in T:
        one,sw,tm,ab,tot=stories(t,ZM); _,_,ts,_,_=stories(t,ZS); i=int(tm.argmin()); two=int(tm[i]); GM.append(np.maximum(one-tm,0)); GS.append(np.maximum(one-ts,0)); w=t[2]
        R.append(dict(list=t[0],meaning=t[1],one=one,two=two if two<99 else None,saved=one-two if two<99 else None,one_starts_with=sw,inside=w[ab[i,0]] if two<99 else '',outside=w[ab[i,1]] if two<99 else '',side_saved=int(max(one-ts.min(),-9))))
    d=pd.DataFrame(R); d.to_csv('results/story_steps.csv',index=False); GM=np.array(GM); GS=np.array(GS); L=np.array([t[0] for t in T]); x=d[d.two.notna()]
    sh=pd.read_csv('results/form_shapes.csv'); own=[] # the 48 middle-shaped forms, each with the boundary drawn on its own map
    for f in sh[sh.middle>=.5].sort_values('middle',ascending=False).itertuples():
        l,rest=f.form.split(': ',1); t=next(t for t in T if t[0]==l and rest.startswith(t[1]+' (')); z=np.array([bits(i for i,v in enumerate(NM) if getattr(f,v.replace('-','_'),sh.loc[f.Index,v])>=.5)],np.int64); one,sw,tm,ab,_=stories(t,z); two=int(tm[0]); ok=two<99
        own.append(dict(form=f.form,sure=f.middle,one=one,two=two if ok else None,shorter='one' if not ok or one<two else 'two' if two<one else 'same',one_starts_with=sw,inside=t[2][ab[0,0]] if ok else '',outside=t[2][ab[0,1]] if ok else ''))
    o=pd.DataFrame(own); o.to_csv('results/story_steps_48.csv',index=False); print(o.to_string(index=False)); print('shorter story, own boundary, 48 forms:',o.shorter.value_counts().to_dict())
    print(len(d),'forms;',len(x),'with two or more shared words')
    print('each form with its OWN best boundary:',{k:int(v) for k,v in x.saved.clip(-3,3).value_counts().sort_index().items()},'(saved steps: + two is shorter, 0 tie, - one is shorter)')
    print(x[x.saved>0].sort_values('saved',ascending=False).to_string(index=False))
    # one real migration = ONE boundary for all forms
    for n,G,Z in (('ring',GM,H.ZM),('line',GS,H.ZS)):
        W=np.isin(L,['A','C']); s=G[W].sum(0); b=int(s.argmax()); print(f'\none common {n} for all words (A, C): best saves {s[b]} steps in {(G[W][:,b]>0).sum()} forms (average {n}: {s.mean():.1f}); outside:',', '.join(NM[i] for i in np.flatnonzero(Z[b])),'\n   forms:',', '.join(f'{d.meaning[i]} {G[i,b]}' for i in np.flatnonzero(G[:,b]*W)))
        for p,q in (('A','C'),('C','A')): sp,sq=G[L==p].sum(0),G[L==q].sum(0); top=np.flatnonzero(sp==sp.max()); print(f'   boundary chosen on {p} (saves {sp.max()} there), tried on {q}: saves {sq[top].mean():.1f}; average {n} saves {sq.mean():.1f}, best possible {sq.max()}, share of {n}s doing at least as well {(sq>=sq[top].mean()).mean():.0%}')
