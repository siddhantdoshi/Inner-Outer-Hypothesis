"""How well does the middle learnt from the forms (note 21) match Grierson's and Southworth's groups? Chance: one connected patch of neighbouring languages of the same size, grown at random anywhere or round Braj. Made after the catalogue was known: a description, not a test."""
import re,numpy as np,pandas as pd,sys; sys.argv=['x','none']; sys.path.insert(0,'code'); from history_real import V,D2,NM
src=open('code/real_test.py').read(); OUT=eval(re.search(r'^OUT=(\{.*\})',src,re.M)[1]); OPEN=eval(re.search(r'^OPEN=(\{.*\})',src,re.M)[1])
m=pd.read_csv('results/outer_middle.csv').set_index('language').side; ours=np.array([m[n]=='inner' for n in NM]); k=int(ours.sum()); R=np.random.default_rng(1)
# neighbours: the five nearest languages, both ways
A=np.zeros((V,V),bool); o=np.argsort(D2,1); [A.__setitem__((i,o[i,1:6]),True) for i in range(V)]; A|=A.T
def patch(start):
    s=np.zeros(V,bool); s[start]=True
    while s.sum()<k: e=np.flatnonzero(A[s].any(0)&~s); s[R.choice(e)]=True
    return s
B=NM.index('Braj'); any_=np.array([patch(R.integers(V)) for _ in range(20000)]); mid=np.array([patch(B) for _ in range(20000)]); rows=[]
for g in('Grierson','Southworth'):
    use=np.array([n not in OPEN[g] for n in NM]); inn=np.array([n not in OUT[g] for n in NM]); f=lambda s:((s==inn)[...,use]).sum(-1); a=f(ours)
    rows.append(dict(published=g,languages_compared=int(use.sum()),agree=int(a),random_patch_mean=round(f(any_).mean(),1),random_patch_as_good=round((f(any_)>=a).mean(),3),patch_round_braj_mean=round(f(mid).mean(),1),patch_round_braj_as_good=round((f(mid)>=a).mean(),3),we_say_outer='; '.join(n for n,x,y,u in zip(NM,ours,inn,use) if u and y and not x),we_say_inner='; '.join(n for n,x,y,u in zip(NM,ours,inn,use) if u and x and not y)))
r=pd.DataFrame(rows); r.to_csv('results/published_maps.csv',index=False); print(r.T.to_string())
