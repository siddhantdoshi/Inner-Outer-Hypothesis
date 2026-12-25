"""Summary of the invented one-migration worlds of split_total.py against the real odds. Usage: split_worlds.py FOLDER"""
import sys,os,re,numpy as np
R={l.split(':')[0]:float(re.search(r'x([\d.e+]+)',l)[1]) for l in open('results/split_total.txt')}; out=['kind world A C']
for k,(a,c),n in (('own',('A, borders own','C, borders own'),'borders learnt from the list itself (as first published)'),('shared',('A, borders C','C, borders A'),'borders learnt from the OTHER list; both lists truly share their borders'),('apart',('A, borders C','C, borders A'),'borders learnt from the OTHER list; each list truly has its own borders')):
    p=f'{sys.argv[1]}/w_{k}.txt'
    if not os.path.exists(p) or not os.path.getsize(p): continue
    w=[l.split() for l in open(p)]; out+=[' '.join(x) for x in w]; W=np.array([[float(x[2]),float(x[3])] for x in w])
    for q,(nm,r) in enumerate((('A',R[a]),('C',R[c]))): x=np.sort(W[:,q]); print(f'{n}. List {nm}: real x{r:.3g}; {len(x)} worlds: median x{np.median(x):.2f}, 95% below x{np.quantile(x,.95):.2g}, highest x{x[-1]:.3g}, x{x[-2]:.3g}, x{x[-3]:.3g}; above 100: {(x>=100).sum()}, above 20: {(x>=20).sum()}; as high as the real one: {(x>=r).sum()}')
open('results/split_worlds.txt','w').write('\n'.join(out)+'\n')
