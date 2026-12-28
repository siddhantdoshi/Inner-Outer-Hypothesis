"""Corrections to the modern word list, used only by the catalogue (note 21) and the new model. The lists behind notes 13-17 stay as they were.
Source: a check of all the modern forms by a second reader (an AI) who was not told the hypothesis (28 December 2026). Every correction marked 'sure' or 'probable' is used, whichever way it pushes the result; the 'unsure' ones are not.
Rule for one word or two: Turner's own headings. The form-by-form file (data/listc/group_check.csv) stays on this computer; results/list_fixes.csv says what moved where.
V_WORDS: extra test words for "old v- became b-": every inherited List C word whose ancestor begins with v- before a vowel or r. That rule was fixed before any language was looked at."""
import sys; sys.path.insert(0,'code'); import re,numpy as np,pandas as pd
import list_c_build as C,list_c_groups as LG,list_s as S
_d=pd.read_csv('data/listc/group_check.csv').fillna(''); _no={(r.meaning,r.language,r.form) for r in _d[_d.confidence=='unsure'].itertuples()}; _d=_d[_d.confidence!='unsure']
def _to(m,f,p):
    p=p.replace(' (new group)','').strip()
    if p=='EXCLUDE': return 'x','x'
    if p=='ALONE': return 'alone: '+f,'n'
    if p.endswith(' ?'): return p[:-2],'?'
    return (p[:-2],'L') if p.endswith(' L') else (p,'n')
FIX={(r.meaning,r.language,r.form):_to(r.meaning,r.form,r.proposed_group) for r in _d.itertuples()}
_by={}
for (m,v,f),q in FIX.items(): _by.setdefault((m,f),set()).add(q)
def fixed(m,v,f):
    """the correction for this form; the same spelling of the same meaning is corrected in every language (13 had been missed, found by the second audit)"""
    k=(m,v,f); return FIX.get(k) or (next(iter(_by[m,f])) if k not in _no and len(_by.get((m,f),()))==1 else None)
UNSURE={'here','where','how','that'}   # endings the second reader could not match securely: weak at best
V_WORDS=[(m,g) for m,L in LG.G.items() for g,k,_ in L if k=='n' and re.match(r'\*?v(?!y)',g) and '(learned)' not in g]
_assign,_cells=LG.assign,C.cells
def root(m,v,f,cog=0): return fixed(m,v,f) or _assign(m,f,cog)
def assign(m,f,cog=0):
    if f.startswith('§'): _,r,k=f.split('§'); return r,k
    return _assign(m,f,cog)
def cells(d,*a,**k):
    z=[fixed(*t) for t in zip(d.meaning,d.v,d.form)]; return _cells(d.assign(form=[f if q is None else f'§{q[0]}§{q[1]}' for f,q in zip(d.form,z)]),*a,**k)
def old_v(q,raw):
    """1 = v- became b-, 0 = v- kept, -1 = fewer than two test words or mixed; per language, with the number of words"""
    d=raw[raw.kind!='kogancheck']; W={}; [W.setdefault(m,[]).append(g) for m,g in V_WORDS]; o={}; n={}
    for v in S.V:
        s=[]
        for k,a,b in S.T['v>b'][1]:
            y=[1 if re.search(a,f) else 0 for f in q[(q.v==v)&(q.k==k)].form.map(S.norm) if re.search(a,f) or re.search(b,f)]
            if y: s.append(np.mean(y))
        for m,gs in W.items():
            x=d[(d.v==v)&(d.meaning==m)]
            for g in gs:
                y=[1 if re.match(r'[bɓ]',f) else 0 for f,c in zip(x.form,x.cog) if re.match(r'[bɓvwʋβ]',f) and root(m,v,f,c)[0]==g]
                if y: s.append(np.mean(y))
        z=np.mean(s) if len(s)>=2 else np.nan; o[v]=-1 if np.isnan(z) else 1 if z>=2/3-1e-9 else 0 if z<=1/3+1e-9 else -1; n[v]=(len(s),None if np.isnan(z) else round(float(z),2))
    return o,n
def use():
    """switch the corrections on for the calling program"""
    C.assign=assign; C.cells=cells; old=S.score_all
    def f(q):
        M,W,D=old(q); o,n=old_v(q,pd.read_pickle('data/listc/raw_all.pkl')); 
        for v in S.V: M.loc['v>b',v]=o[v]; W.loc['v>b',v]=n[v][0]
        return M,W,D
    S.score_all=f
if __name__=='__main__':
    s=_d.groupby(['meaning','current_group','proposed_group']).agg(forms=('form','size'),languages=('language','nunique'),confidence=('confidence',lambda x:'/'.join(sorted(set(x))))).reset_index(); s.to_csv('results/list_fixes.csv',index=False); print(len(FIX),'forms corrected;',len(s),'kinds of change')
    raw=pd.read_pickle('data/listc/raw_all.pkl'); a,b=_cells(raw),cells(raw); n=ch=0
    for m in a:
        for v in set(a[m])|set(b.get(m,{})): n+=1; ch+=a[m].get(v,(None,))[0]!=b.get(m,{}).get(v,(None,))[0]
    print(f'answers changed: {ch} of {n} (language, meaning) cells'); from list_a_load import load; o,k=old_v(load(),raw); print('v-:',' '.join(f'{v} {o[v]} ({k[v][0]})' for v in S.V))
