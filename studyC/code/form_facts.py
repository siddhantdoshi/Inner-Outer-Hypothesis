"""The plain facts behind each middle-shaped form, straight from the answers: every word group, who has it, how many separate patches it forms on the neighbour map, and what was actually said. For checking the explanations by eye. Usage: form_facts.py [first last]"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,re,collections; from form_shapes import NM; from bayes_model import E; import list_a_build as A,list_c_build as Cc; from list_a_load import load as la
AD=np.zeros((31,31),bool)
for i,j in E: AD[i,j]=AD[j,i]=1
def patches(S,W=()):
    """separate patches of languages S; unknown languages W may bridge"""
    S=set(S); W=set(W); left=set(S); out=[]
    while left:
        st=[left.pop()]; seen={st[0]}; 
        while st:
            i=st.pop()
            for j in np.flatnonzero(AD[i]):
                if j not in seen and (j in S or j in W): seen.add(j); st.append(j)
        out.append(sorted(seen&S)); left-=seen
    return sorted(out,key=lambda p:-len(p))
SHORT={'Hindi-Urdu':'Hindi','Chhattisgarhi':'Chhatt'}
def cells():
    q=la(); r=pd.read_pickle('data/listc/raw_all.pkl'); D={('A',m):A.cells(q,m) for m in A.ITEMS}; D.update({('C',m):v for m,v in Cc.cells(r).items()}); return D,q,r
if __name__=='__main__':
    D,q,r=cells(); s=pd.read_csv('results/form_shapes.csv'); s=s[s.middle>=.5].sort_values('middle',ascending=False); print(q.columns.tolist() if '--cols' in sys.argv else '')
    words=pd.concat([pd.read_csv('results/list_a_matrix.csv').assign(l='A'),pd.read_csv('results/list_c_matrix.csv').assign(l='C')]).set_index(['l','meaning']).word; a,b=(int(x) for x in sys.argv[1:3]) if len(sys.argv)>2 else (0,99)
    sh=pd.read_csv('results/form_shapes.csv').set_index('form')
    for f in s.form[a:b]:
        l,rest=f.split(': ',1); m=next((x for (y,x) in D if y==l and rest.startswith(x+' (')),None)
        if m is None: continue
        d=D[l,m]; w=words[l,m]; o=sh.loc[f,NM].astype(float); unk=[i for i,v in enumerate(NM) if v not in d or not d[v][0]]; g=collections.defaultdict(list)
        for i,v in enumerate(NM):
            if v in d:
                for k in d[v][0]: g[k if not k.startswith('alone') else '~own'].append(i)
        print(f'\n## {l} {m} | followed {w} | sure {sh.loc[f,"middle"]:.2f} | inside: {", ".join(SHORT.get(v,v) for v in NM if o[v]<.5)}')
        for k,S in sorted(g.items(),key=lambda t:-len(t[1])):
            if k=='~own': print('   own:','; '.join(f'{SHORT.get(NM[i],NM[i])} '+'/'.join(x.replace('alone: ','').replace('alone ','') for x in d[NM[i]][0] if x.startswith('alone')) for i in S)[:420]); continue
            print(f'   {k} [{len(S)}, {len(patches(S,unk))} patches]: '+' | '.join(', '.join(SHORT.get(NM[i],NM[i]) for i in p) for p in patches(S,unk)))
        if unk: print('   unknown:',', '.join(SHORT.get(NM[i],NM[i]) for i in unk))
