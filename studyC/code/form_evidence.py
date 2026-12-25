"""For every form whose own boundary looks like middle against edges (chance >= 50%): who shares it, what the other side says, whether the other side agrees with itself, and the oldest records of each word in Turner (via Jambu)."""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,re,collections,duckdb; from form_shapes import NM,XY,L; import list_a_build as A,list_c_build as Cc; from list_a_load import load as la
s=pd.read_csv('results/form_shapes.csv'); s=s[s.middle>=.5].reset_index(drop=True); q=la(); da={m:A.cells(q,m) for m in A.ITEMS}; dc=Cc.cells(pd.read_pickle('data/listc/raw_all.pkl')); MA=pd.read_csv('results/list_a_matrix.csv').set_index('meaning'); MC=pd.read_csv('results/list_c_matrix.csv').set_index('meaning')
def around(ix): # widest empty angle seen from the centre of the map's languages, in degrees; under 180 = on opposite sides
    d=XY[ix]-XY.mean(0); g=np.sort(np.degrees(np.arctan2(d[:,1],d[:,0]))); return np.diff(np.r_[g,g[0]+360]).max() if len(g)>1 else 360
out=[]
for r in s.itertuples(index=False):
    l,rest=r.form.split(': ',1); m=re.sub(r' \([^()]*(\([^()]*\))?[^()]*\)$','',rest); o=np.array([getattr(r,'_'.join(n.split('-')),np.nan) if hasattr(r,n) else np.nan for n in NM]); o=s[s.form==r.form][NM].values[0].astype(float); D=da.get(m) if l=='A' else dc.get(m) if l=='C' else None
    if D is None: out.append(dict(form=r.form,middle=r.middle,note='sound pattern')); print(f'\n## {r.form} middle {r.middle} edges have it {r.outside_has}'); continue
    row=(MA if l=='A' else MC).loc[m]; root=row.word; edge=[v for v,p in zip(NM,o) if p>=.5]; mid=[v for v,p in zip(NM,o) if p<.5]
    def tell(vs): c=collections.Counter(g if not g.startswith('alone') else '(own word)' for v in vs if v in D for g in D[v][0]); return ', '.join(f'{g} {n}' for g,n in c.most_common(6))
    known=[v for v in edge if v in D and D[v][0]]; c=collections.Counter(g for v in known for g in D[v][0] if not g.startswith('alone')); share=''
    if c: g,n=c.most_common(1)[0]; w=[NM.index(v) for v in known if g in D[v][0]]; share=f'edges\' commonest word {g}: {n} of {len(known)}, widest empty angle {around(w):.0f}°'
    print(f'\n## {l} {m} | followed: {root} | middle-shape {r.middle:.2f} | {"EDGES" if r.outside_has>=.5 else "MIDDLE"} share it\n   middle ({len(mid)}): {tell(mid)}\n   edges ({len(edge)}): {tell(edge)}\n   {share}\n   inside: {", ".join(mid)}'); out.append(dict(form=r.form,middle=r.middle,share=share))
