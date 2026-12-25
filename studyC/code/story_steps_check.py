"""How far does the step count depend on Claude's choices? Reruns the 48 forms on their own boundaries with (a) no charge for having a second group, (b) every word treated as old, or as new, (c) one-off words and gaps as they are. Usage: story_steps_check.py"""
import sys; sys.path.insert(0,'code'); import collections,numpy as np,pandas as pd,story_steps as Q; from form_shapes import NM
sh=pd.read_csv('results/form_shapes.csv'); sh=sh[sh.middle>=.5]; T=Q.forms(); R=collections.defaultdict(list); names=[]
for i in sh.index:
    l,rest=sh.form[i].split(': ',1); t=next(t for t in T if t[0]==l and rest.startswith(t[1]+' (')); z=np.array([Q.bits(k for k,v in enumerate(NM) if sh.at[i,v]>=.5)],np.int64); names.append(sh.form[i])
    for k,old in (('main',t[5]),('every word old',[True]*len(t[5])),('every word new',[False]*len(t[5]))):
        one,_,two,_,_=Q.stories(t[:5]+(old,),z); R[k].append(one-int(two[0]) if two[0]<99 else -9)
R['no charge for a second group']=[x+1 if x>-9 else -9 for x in R['main']]
for k,v in R.items(): v=np.array(v); print(f'{k}: one shorter {(v<0).sum()}, same {(v==0).sum()}, two shorter {(v>0).sum()}'+(' ('+', '.join(n for n,x in zip(names,v) if x>0)+')' if 0<(v>0).sum()<6 else ''))
