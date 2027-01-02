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
    s=dict(s,z=pad(s['z']),edge=[np.r_[e,R.standard_normal(m)-2*cross*l] for e,l in zip(s['edge'],s['link'])],kings=[(pad(z),*k) for z,*k in s['kings']],moves=[dict(q,z=pad(q['z'])) for q in s['moves']]); A=np.full((7,V,V),.05); A[:,:V0,:V0]=s['A']; A[:,V0:,V0:]=.6; s['A']=A
    for cut in(1.,R.uniform(0,1)):
        B=L.Blocks(np.random.default_rng(1)); B.update(keys); arr=L.arrivals(B,s)
        for q in arr: q['h']=np.where(fam[:,None],cut*q['h'],q['h'])
        st,ar,p=L.drawgenes(B,s,arr,False); X,Q,_=L.play(st,ar,False); out.append(jump(X[side,cls,0]*100+p['scatter']*R.standard_normal(len(side))))
    nw=[L.NM.index(n) for n in('Lahnda','Kashmiri')]; T=-Q[nw,1]/np.maximum(X[nw,1,0],1e-6); return out+[X[nw,1,0].mean()*100,T.mean()]
if __name__=='__main__':
    z=np.load('data/j_1000000.npz'); D={k:z[k] for k in z.files}; ids=[i for i in range(600) if D['y'][i,1]<2]
    with mp.Pool(4) as p: F=[x for x in p.map(fitted,[L.unpack(D,i) for i in ids],chunksize=5) if x]
    widen(); O=np.array([replay(x) for x in F]); print(len(O),'histories; real jump, measured the same way:',jump(val).round(1),'+-',se.round(1),'from',len(a),'Dravidian groups')
    q=lambda x:np.quantile(x,[.05,.25,.5,.75,.95]).round(1); rows=[dict(case='Dravidian jump, same newcomers on both sides',real=jump(val),**dict(zip(('q05','q25','q50','q75','q95'),q(O[:,0]))))]; rows.append(dict(case='Dravidian jump, fewer newcomers beyond the border',real=jump(val),**dict(zip(('q05','q25','q50','q75','q95'),q(O[:,1]))))); rows.append(dict(case='average date of steppe mixing in the far north-west (BCE)',real=np.nan,**dict(zip(('q05','q25','q50','q75','q95'),q(O[:,3])))))
    R=np.random.default_rng(3); n=200000; h=R.uniform(.25,.29,n); men=R.uniform(.1,1,n); F=np.exp(R.uniform(np.log(.02),np.log(.4),n)); m=np.minimum(2*h*men,.97); male=R.beta(m*(1-F)/F,(1-m)*(1-F)/F)*100; rows.append(dict(case='Munda male lines from outside, given 25-29% of the genome',real=65,**dict(zip(('q05','q25','q50','q75','q95'),q(male))))); d=pd.DataFrame(rows).round(1); print(d.to_string(index=False)); d.to_csv('results/joint_known.csv',index=False)
