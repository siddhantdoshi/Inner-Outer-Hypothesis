"""Planted answers: does grammar_keeps.py return the ratio that was put in? Prints the share of trials that fail rule G5"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import numpy as np,json,grammar_keeps as K
S=K.slow(); R=np.random.default_rng(1)
def plant(fam,m,keep):
    """m, keep: kind -> chance that the split marked the item, chance a language still has its branch's form"""
    key=json.load(open(f'{sys.argv[1]}/{fam}_1.json')); o={}
    br={l:('N' if l in K.SPLIT[next(s for s in K.SPLIT if K.SPLIT[s][0]==fam)][1].split() else 'S2' if l in('Telugu','Gondi','Kui') else 'S') for v in key.values() for l in map(K.UNIT,v['who'].values())}
    for v in key.values():
        c=K.kind(v['slot'],S); c='g' if c in('ending','small word') else 'w'; a={'S':'a','N':'n' if R.random()<m[c] else 'a'}; a['S2']='t' if R.random()<m[c] else a['S']
        o[v['slot']]={l:({a[br[K.UNIT(l)]]} if R.random()<keep[c] else {chr(0x4e00+R.integers(9000))}) for l in v['who'].values()}
    return o
if __name__=='__main__':
    for nm,mg,kg in(('grammar as good as words',.5,.8),('marked half as often',.25,.8),('marked half as often, but slower',.25,.93),('marked a fifth as often',.1,.8)):
        r=[];fail=0
        for _ in range(40):
            P={f:plant(f,dict(w=.5,g=mg),dict(w=.8,g=kg)) for f in('dravidian','iranian','munda')}; K.read=lambda d,k,f,q:P[f]; T=K.table('','',(1,)); v=K.ratio(T)[0]['all grammar','slow words']; lo,hi=K.boot(T,150)['all grammar','slow words']; r.append(v); fail+=v<.6 or hi<1
        print(f'{nm:36s} R average {np.mean(r):.2f}, 90% of trials {np.quantile(r,.05):.2f} to {np.quantile(r,.95):.2f}; fails rule G5 in {fail/40:.0%}',flush=True)
