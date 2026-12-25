"""How much do the starting belief and the bar matter? Part 1: the measured odds under each reasonable setting (test_stress_*.txt, plus groups that keep only 60-65% of their words). Part 2: what each starting belief turns into."""
import sys,json,re; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,real_test as RT; from multiprocessing import Pool
if __name__=='__main__':
    runs=('A','AS','C'); J=[(f'{r}|{k}',*RT.data(r)[:2],{},k) for r in runs for k in (.6,.65)]
    with Pool(4) as P: R=P.map(RT.three,J,chunksize=1)
    O={r:{} for r in runs}
    for k,b in R: r,q=k.split('|'); O[r][f'groups keep {float(q):.0%}']=b
    for r in runs:
        for l in open(f'results/test_stress_{r}.txt'):
            m=re.match(rf'{r} (.*): (-?[\d.]+)$',l.strip())
            if m and 'leaving out' not in l: O[r][m.group(1)]=float(m.group(2))
        d=json.load(open(f'results/test_{r}.json')); O[r]['main setting']=float(np.log10({'A':.30,'AS':.24,'C':.23}[r]))
    print('Odds for TWO against ONE (above 1 favours two)')
    for s in sorted({k for r in runs for k in O[r]},key=lambda s:(s!='main setting',s)): print(f'{s[:44]:46}'+'  '.join(f'{r} {10**O[r][s]:5.2f}' if s in O[r] else f'{r}   -  ' for r in runs))
    print('\nBelief in TWO after the test, by starting belief\nstart   '+'  '.join(f'odds {o:<5}' for o in (.12,.24,.30,1.03)))
    for p in (.01,.1,.25,.5,.75,.9): print(f'{p:4.0%}    '+'  '.join(f'{(lambda x:x/(1+x))(p/(1-p)*o):9.0%} ' for o in (.12,.24,.30,1.03)))
    print('\nOdds needed to end at 95% belief: '+', '.join(f'start {p:.0%}: x{19*(1-p)/p:.0f}' for p in (.01,.1,.25,.5,.75,.9)))
    print('What a bar of 100 means: '+', '.join(f'start {p:.0%} ends at {(lambda x:x/(1+x))(100*p/(1-p)):.1%}' for p in (.1,.25,.5)))
