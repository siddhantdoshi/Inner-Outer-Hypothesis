"""After the second attempt: how often would a real line of a given strength have given an answer as weak as the one we got? Invented judging histories only, plus the published odds.   -> results/what_is_left.csv"""
import sys; sys.argv=['x','none']; sys.path.insert(0,'code'); import json,numpy as np,pandas as pd,torch,attempt2 as A
v=json.load(open('results/real_run_attempt2.json'))['verdicts']; obs={r['question'][0]:np.log(r['odds_for_yes']) for r in v if r['words']=='main'}; M=torch.load(A.MAIN,weights_only=False); X,_,y,_=A.bank(2_000_000,3_000_000); s=A.scores(M,X); two,bur=y[:,1]==1,y[:,4]>0; rows=[]; g0=np.random.default_rng(0)
for nm,q,o,base,line,size in (('old split, assuming no burst',0,obs['o'],~two&~bur,two&~bur,y[:,2]),('any line',3,obs['C'],~two&~bur,two|bur,np.maximum(y[:,2],y[:,4]))):
    w=.35; near=lambda g:np.exp(-.5*((s[g,q]-o)/w)**2); b=near(base)
    for a,c in((.1,.91),(.1,.3),(.3,.5),(.5,.7),(.7,.91)):
        g=line&(size>=a)&(size<c); k=near(g); bt=[k[g0.integers(len(k),size=len(k))].mean()/b[g0.integers(len(b),size=len(b))].mean() for _ in range(2000)]; rows.append(dict(question=nm,share_of_words_carrying_it=f'{a}-{c}',n=int(g.sum()),as_weak_or_weaker=(s[g,q]<=o).mean(),no_line_as_weak_or_weaker=(s[base,q]<=o).mean(),how_well_it_fits_against_no_line=k.mean()/b.mean(),low=np.quantile(bt,.025),high=np.quantile(bt,.975)))
o=pd.DataFrame(rows).round(3); o.to_csv('results/what_is_left.csv',index=False); print(o.to_string(index=False))
