"""Invented cultures and ancestry for an invented history (note 28, rules C2 to C5). Hidden and scattered like the real ones. No real culture map, ancestry value or word is compared with anything here."""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,genes_jump as J
V=31; PLACE=dict(Hyderabad=(25.4,68.4),Bhuj=(23.2,69.7),Ahmedabad=(23.0,72.6),Pune=(18.5,73.9),Panaji=(15.5,73.8),Cuttack=(20.5,85.9),Krishnanagar=(23.4,88.5),Sibsagar=(27.0,94.6),Darbhanga=(26.2,85.9),Gaya=(24.8,85.0),Arrah=(25.6,84.7),Lucknow=(26.8,80.9),Rewa=(24.5,81.3),Raipur=(21.25,81.6),Jhansi=(25.45,78.6),Mathura=(27.5,77.7),Kannauj=(27.05,79.9),Rohtak=(28.9,76.6),Meerut=(29.0,77.7),Amritsar=(31.6,74.9),Sargodha=(32.1,72.7),Jammu=(32.7,74.9),Srinagar=(34.1,74.8),Pauri=(30.15,78.8),Almora=(29.6,79.7),Gorkha=(28.0,84.6),Jodhpur=(26.3,73.0),Jaipur=(26.9,75.8),Ujjain=(23.2,75.8),Khargone=(21.8,75.6),Ranchi=(23.35,85.3)) # in the order of the 31 languages
LA,LO=np.array(list(PLACE.values())).T
def groups(f,val,se):
    d=J.load(f,val,se); d=d[d.group!='Pathan'].reset_index(drop=True); side=np.array([J.km(LA,LO,a,o).argmin() for a,o in zip(d.lat,d.lon)]); far=J.km(d.lat,d.lon,34.8,72.4).values/1000; B=np.c_[pd.get_dummies(d.cls).values.astype(float),far,far**2]; M=np.eye(len(d))-B@np.linalg.pinv(B); r=M@d.v.values; D=np.array([J.km(d.lat,d.lon,a,o) for a,o in zip(d.lat,d.lon)]); return dict(d=d,side=side,M=M,r=r,sd=r.std(),chol=np.linalg.cholesky(np.exp(-D/250)+1e-6*np.eye(len(d))),cls=[np.flatnonzero(d.cls.values==c) for c in np.unique(d.cls)])
GEN=groups('genetics_ancestry.csv','steppe','steppe_se'); DAT=groups('genetics_dates.csv','date_generations','se')
def masks(least=12):
    """where both researchers could place a culture on the same side; the sides themselves are returned only for the one real run"""
    import contextlib,io
    with contextlib.redirect_stdout(io.StringIO()):
        keep=pd.read_csv('results/archaeology_line_rule.csv'); import archaeology_line as A
    f={'P':1,'E':1,'A':-1}; o,c_=[],[]
    for c in keep[(keep.reading=='stray counts as present')&(keep.places_agreed>=least)].culture:
        x=A.a[c].reindex(list(PLACE)).map(f); y=A.b[A.M.get(c,c)].reindex(list(PLACE)).map(f); o.append(np.where((x==y)&x.notna(),x,0).astype(int)); c_.append(c)
    return c_,np.array(o)
NAMES,REAL=masks(); MASK=REAL!=0; NC=len(NAMES)
#            jump chance, size, scatter | date size, scatter | culture chance, share of its places wrong
GUESS=dict(poor=(1/3,2.,1.,6.,4.,.25,.25),fair=(2/3,3.3,1.3,12.,6.,.5,.15),hopeful=(1.,6.,1.5,20.,6.,1.,.05))
def mix(R):
    """for teaching: anything from poorer than 'poor' to 'hopeful'"""
    u=R.random(3); return (R.uniform(.2,1),1.5+5*u[0],1.3,4+18*u[1],5.,R.uniform(.15,1),.05+.22*u[2])
def extra(R,z,two,kings,pool,g,look=1.):
    """-> cultures (1 inside, -1 outside, 0 unknown), ancestry, dates of mixing. kings: areas of this history's kingdoms; pool: unrelated areas; look: how common and strong look-alikes are"""
    pj,mj,sj,md,sd,pc,ec=g; p=lambda q:R.random()<min(q*look,1); follow=[]; gene=np.zeros(V); date=np.zeros(V); sg=lambda:R.choice([-1,1])
    if two:
        if R.random()<pj: gene+=z*sg()*max(R.normal(mj,sj),0); date+=z*sg()*max(R.normal(md,sd),0)
        if R.random()<pc: follow.append((z,ec))
    if len(kings) and p(.3): follow.append((kings[R.integers(len(kings))],.15))
    for k in kings:
        if p(1/3): gene+=k*R.normal(0,2*look); date+=k*R.normal(0,8*look)
    if p(.3): u=pool[R.integers(len(pool))]; follow.append((u,.15)); gene+=u*sg()*max(R.normal(3.3,1.3),0)*look; date+=u*R.normal(0,10*look) # culture and ancestry agree, language knows nothing of it
    if p(.5): gene+=pool[R.integers(len(pool))]*R.normal(0,3*look)
    C=pool[R.integers(len(pool),size=NC)].copy(); flip=R.random((NC,V))<.05
    for i,(a,e) in zip(R.permutation(NC),follow): C[i]=a if R.random()<.5 else ~a; flip[i]=R.random(V)<e
    C=np.where(MASK,np.where(C^flip,1,-1),0).astype(np.int8); o=[]
    for G,x in((GEN,gene),(DAT,date)):
        q=G['r'].copy()
        for i in G['cls']: q[i]=G['r'][R.permutation(i)]
        o.append((np.sqrt(.85)*q+np.sqrt(.15)*G['sd']*(G['chol']@R.standard_normal(len(q)))+x[G['side']]).astype(np.float32))
    return C,o[0],o[1]
if __name__=='__main__':
    print(NC,'cultures; places known',MASK.sum(1).tolist()); print(len(GEN['r']),'groups, scatter',GEN['sd'].round(2),'in',len(set(GEN['side'])),'language areas;',len(DAT['r']),'dates, scatter',DAT['sd'].round(1),'in',len(set(DAT['side'])))
    import collections; print({list(PLACE)[k]:n for k,n in collections.Counter(GEN['side']).items()})
