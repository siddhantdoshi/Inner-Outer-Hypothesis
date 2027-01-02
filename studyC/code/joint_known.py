"""K1 (note 29): does the joint model reproduce cases whose answer is known?
1 the jump in steppe ancestry at the border with Dravidian speakers: 7 southern areas are added to fitted one-migration histories, behind a language border, and the jump is measured as on the real groups
2 steppe ancestry in the far north-west (Swat): present by 1200-800 BCE, and the mixing dated
3 Munda speakers: about 65% of male lines but 25-29% of the genome from outside
joint_known.py -> results/joint_known.csv"""
import sys; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp,joint_layers as L,genes_jump as J,history_v2 as N
V0=31; iu=np.triu_indices
PL=np.array([(17.4,78.5),(16.5,80.6),(15.5,75.),(12.3,76.6),(13.,80.2),(10.,78.1),(10.,76.3)]); la,lo=np.r_[L.LA,PL[:,0]],np.r_[L.LO,PL[:,1]]; V=len(la); D2=np.stack([J.km(la,lo,a,b) for a,b in zip(la,lo)]); np.fill_diagonal(D2,0); D2[:31,:31]=L.D2
new=[(i,j) for i in range(V) for j in range(max(i+1,V0),V) if D2[i,j]<520]; EA=np.r_[L.EA,np.array(new)]; fam=np.arange(V)>=V0
a=pd.read_csv('data/genetics/genetics_ancestry.csv'); a=a[(a.source==J.SRC)&(a.family=='Dravidian')&a.steppe.notna()&a.lat.notna()]; near=np.array([J.km(la[V0:],lo[V0:],x,y) for x,y in zip(a.lat,a.lon)]); a=a[near.min(1)<330]; near=near[near.min(1)<330]
cl=a.social_class.fillna('unknown').map(L.CLS).values; side=np.r_[L.gs,V0+near.argmin(1)]; cls=np.r_[L.gc,cl]; val=np.r_[L.GEN['d'].v.values,a.steppe.values*100]; dr=np.r_[np.zeros(len(L.gs)),np.ones(len(a))]
NW=np.r_[L.NW,J.km(PL[:,0],PL[:,1],33.,72.)]; f=NW[side]/1000; H=np.c_[np.eye(3)[cls],f,f*f,dr]; PI=np.linalg.pinv(H); jump=lambda v:-(PI@v)[-1]; r=val-H@(PI@val); se=np.sqrt((r@r)/(len(r)-6)*np.linalg.inv(H.T@H)[-1,-1])
def widen():
    L.V,L.D2,L.EA,L.NW=V,D2,EA,NW; L.DE=D2[EA[:,0],EA[:,1]]; L.WEST=np.r_[L.WEST,np.zeros(V-V0,bool)]; L.INC=np.zeros((len(EA),V)); L.INC[np.arange(len(EA)),EA[:,0]]=1; L.INC[np.arange(len(EA)),EA[:,1]]=1; L._gp.clear()
    o=N.line; N.line=lambda R,c:(np.r_[o(R,c)[0],np.zeros(V-V0,bool)],None)
def fitted(w):
    R=np.random.default_rng([5,int(w['y'][0])]); r=L.fitgenes(R,w); return None if r is None else (r[6],dict(r[7]),w)
def replay(x):
    s,keys,w=x; out=[]; pad=lambda z:np.r_[z,np.zeros(V-V0,bool)]; R=np.random.default_rng(int(w['y'][0])); m=len(new); cross=fam[[i for i,_ in new]]!=fam[[j for _,j in new]]
    v=(NW[:V0]/np.maximum(s['when1']-s['t1'],1)).max(); more=lambda t:t+np.minimum(NW[V0:]/max(v,.5),1500); s=dict(s,z=pad(s['z']),when1=np.r_[s['when1'],more(s['t1'])],when2=np.r_[s['when2'],more(s['t2'] if s['story'] else 0.)],edge=[np.r_[e,R.standard_normal(m)-2*cross*l] for e,l in zip(s['edge'],s['link'])],kings=[(pad(z),*k) for z,*k in s['kings']],moves=[dict(q,z=pad(q['z'])) for q in s['moves']]); A=np.full((7,V,V),.05); A[:,:V0,:V0]=s['A']; A[:,V0:,V0:]=.6; s['A']=A
    for cut in(1.,R.uniform(0,1)):
        B=L.Blocks(np.random.default_rng(1)); B.update(keys); arr=L.arrivals(B,s)
        for q in arr: q['h']=np.where(fam[:,None],cut*q['h'],q['h'])
        st,ar,p=L.drawgenes(B,s,arr,False); X,Q,_=L.play(st,ar,False); out.append(jump(X[side,cls,0]*100+p['scatter']*R.standard_normal(len(side))))
    nw=[L.NM.index(n) for n in('Lahnda','Kashmiri')]; cutoff=[ar[i][:16] if i in(9,10,11,12) else ar[i] for i in range(len(ar))]; X,Q,_=L.play(st,cutoff,False); T=-Q[nw,1]/np.maximum(X[nw,1,0],1e-6) # the far north-west as it stood about 1000 BCE
    return out+[X[nw,1,0].mean()*100,T.mean()]
def munda(w):
    """newcomers settle among forest groups of the east about 1500 BCE and are followed through the whole gene engine, then one tribe drifts on its own"""
    R=np.random.default_rng([8,int(w['y'][0])]); r=L.fitgenes(R,w,after=0)
    if r is None: return []
    B,s=r[7],r[6]; st,ar,p=L.drawgenes(B,s,r[4]); o=[]; at=L.NM.index('Sadri')
    for q in range(60):
        men,f=R.uniform(.1,1),L.L_(R,.1,.9); h=np.zeros((1,31,3)); d=L.D2[at]; h[0,:,2]=f*(d<350); X=np.zeros((31,3,3)); Y=np.zeros((31,3,11)); Y[...,5]=1; yb=np.zeros((1,11)); yb[0,0]=1
        e=[np.array([10]),h,np.array([[1.,0,0]]),yb,np.array([men]),np.array([0.]),np.array([-1])]; X,_,Y=L.play([X,np.zeros((31,3)),Y],[ar[0],ar[1],*e,*ar[9:]],True); g=X[at,2,0]; m=Y[at,2,0]
        if .25<=g<=.29: F=p['F']; o.append((m,R.beta(m*(1-F)/F+1e-6,(1-m)*(1-F)/F+1e-6)))
    return o
if __name__=='__main__':
    z=np.load('data/k_1200.npz'); D={k:z[k] for k in z.files}; ids=[i for i in range(480) if D['y'][i,1]<2]
    with mp.Pool(4) as p: F=[x for x in p.map(fitted,[L.unpack(D,i) for i in ids],chunksize=5) if x]; MU=p.map(munda,[L.unpack(D,i) for i in ids],chunksize=4)
    widen(); O=np.array([replay(x) for x in F]); print(len(O),'histories; real jump, measured the same way:',jump(val).round(1),'+-',se.round(1),'from',len(a),'Dravidian groups')
    q=lambda x:np.quantile(x,[.05,.25,.5,.75,.95]).round(1); rows=[dict(case='Dravidian jump, same newcomers on both sides',real=jump(val),**dict(zip(('q05','q25','q50','q75','q95'),q(O[:,0]))))]; rows.append(dict(case='Dravidian jump, fewer newcomers beyond the border',real=jump(val),**dict(zip(('q05','q25','q50','q75','q95'),q(O[:,1]))))); rows.append(dict(case='date of steppe mixing in people living there about 1000 BCE',real=np.nan,**dict(zip(('q05','q25','q50','q75','q95'),q(O[:,3])))))
    rows.append(dict(case='steppe share in the far north-west about 1000 BCE',real=np.nan,**dict(zip(('q05','q25','q50','q75','q95'),q(O[:,2]))))); M=np.array([y for x in MU for y in x])*100
    rows.append(dict(case='Munda male lines from outside, all tribes together',real=65,**dict(zip(('q05','q25','q50','q75','q95'),q(M[:,0]))))); rows.append(dict(case='the same, one tribe after its own drift',real=65,**dict(zip(('q05','q25','q50','q75','q95'),q(M[:,1]))))); d=pd.DataFrame(rows).round(1); print(d.to_string(index=False)); d.to_csv('results/joint_known.csv',index=False)
