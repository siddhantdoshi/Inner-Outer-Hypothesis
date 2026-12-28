"""How many meanings in Grierson's list and our lists have a published replacement rate or borrowing score. Needs the files listed in references/README.md. Does not open any map result."""
import csv,statistics as st
import pathlib; r=str(pathlib.Path(__file__).resolve().parents[2])+'/'; b=r+'references/texts/'
P=list(csv.DictReader(open(b+'concepticon/Pagel-2018-200.tsv'),delimiter='\t')); print(P[0].keys())
R={x['CONCEPTICON_ID']:(float(x['RATE'])*1000,x['ENGLISH']) for x in P if x['CONCEPTICON_ID'].strip()}
rate={k:v[0] for k,v in R.items()}
print('linked',len(R),'of',len(P))
o=sorted(R.values()); print('slowest',[(a,round(v,2)) for v,a in o[:10]]); print('fastest',[(a,round(v,2)) for v,a in o[-10:]])
G=[x for x in csv.DictReader(open(b+'concepticon/Grierson-1928-168.tsv'),delimiter='\t') if x['CONCEPTICON_ID'].strip()]
W={x['Concepticon_ID']:x for x in csv.DictReader(open(b+'wold/parameters.csv')) if x['Concepticon_ID'] and x['Borrowed_score']}
g=[(R[x['CONCEPTICON_ID']][0],x['ENGLISH']) for x in G if x['CONCEPTICON_ID'] in R]
print('Grierson with rate',len(g),'median',round(st.median(v for v,_ in g),3),'all 200 median',round(st.median(rate.values()),3))
print('bands Grierson <.1 .1-.3 .3-.5 >.5:',[sum(lo<=v<hi for v,_ in g) for lo,hi in((0,.1),(.1,.3),(.3,.5),(.5,9))],'all200',[sum(lo<=v<hi for v in rate.values()) for lo,hi in((0,.1),(.1,.3),(.3,.5),(.5,9))])
both=[k for k in R if k in W]
def rk(a):
    s=sorted(range(len(a)),key=a.__getitem__); r=[0]*len(a)
    for i,j in enumerate(s): r[j]=i
    return r
print('rate vs borrowing rank corr',round(st.correlation(rk([R[k][0] for k in both]),rk([float(W[k]['Borrowed_score']) for k in both])),2),len(both))
gl={x['ENGLISH'].lower().replace('?','').replace(' (male)',''):x['CONCEPTICON_ID'] for x in G}
A=list(csv.DictReader(open(r+'studyC/results/list_a_matrix.csv')))
C=list(csv.DictReader(open(r+'studyC/results/list_c_matrix.csv')))
pe={v[1].lower().replace('to ',''):k for k,v in R.items()}
import re
def f(m):
    m=m.lower(); return gl.get(m) or pe.get(m)
for nm,L in(('A',A),('C',C)):
    k=list(L[0])[0]; h=[(x[k],f(x[k])) for x in L]
    print(nm,len(L),'name-matched',sum(bool(c) for _,c in h),'with rate',sum(c in R for _,c in h),'with borrowing',sum(c in W for _,c in h),'neither',[m for m,c in h if c not in R and c not in W])
    v=[R[c][0] for _,c in h if c in R]; print('   median rate',round(st.median(v),3),'over .5:',sum(x>.5 for x in v),'over .3:',sum(x>.3 for x in v))
