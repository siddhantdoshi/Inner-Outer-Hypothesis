"""Checks on border_states.py: (1) the scores again by brute force, drawing random pairs of points; (2) which well-known states are absent from the source, by name."""
import sys; sys.path.insert(0,'code'); import json,pickle,re,numpy as np,pandas as pd,border_states as S
x,y,g,NM,o=pickle.load(open('data/cliopatria/india.pkl','rb')); n=len(x); R=np.random.default_rng(5); t=pd.read_csv('results/border_states.csv'); worst=0; k=0
T=[]
for p in S.PERIODS[1:]:
    q={}
    for yr in [v for v in range(-1500,1901,10) if p[0]<=v<p[1]+(p[1]==1900)]: # the same years as the scores
        s=S.states(o,yr,n) if yr else np.zeros((0,n),bool)
        if not len(s): continue
        held=s.any(0); pick=[]
        for i in range(len(NM)): z=np.flatnonzero(g==i); w=z[held[z]]; pick.append(R.choice(w,2000) if len(w)>=.5*len(z) else None)
        for r,(a,b) in enumerate(zip(t.a,t.b)):
            i,j=pick[NM.index(a)],pick[NM.index(b)]
            if i is not None and j is not None: q.setdefault(r,[]).append((s[:,i]&s[:,j]).any(0).mean())
    T+=[abs(np.mean(q[r])-t[S.lab(p)][r]) for r in q if not np.isnan(t[S.lab(p)][r])]
print(f'brute force, all {len(T)} scored border-periods: largest difference {max(T):.3f}, average {np.mean(T):.4f}')
A=sorted({f['properties']['Name'] for f in json.load(open('data/cliopatria/unpacked/cliopatria.geojson'))['features']})
for w in ('Ahom','Gujarat','Malwa','Mewar','Marwar','Rathore','Amber','Jaipur','Khandesh','Gond','Gajapati','Kalachuri','Harsha|Vardhana|Pushyabhuti','Jaunpur','Kachwaha','Garhwal','Kumaon|Katyuri|Chand','Tomara','Langah|Multan','Koch|Kamata','Mithila|Karnat','Nanda','Ror|Jat|Bharatpur','Maukhari','Gauda','Soma|Bhauma'): print(f'{w}:',[a for a in A if re.search(w,a)] or 'ABSENT')
