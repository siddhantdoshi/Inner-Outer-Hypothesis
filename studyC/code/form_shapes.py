"""Every form gets its own boundary. No centre, no grouping and no published map is given: thousands of possible boundaries are tried for each form and weighted by how well they fit.
Shapes: 'none' (no boundary, the form is scattered), 'side' (one line across the map, or a block at the rim), 'middle' (a closed middle with the other languages around it on opposite sides). Each shape starts with 1/3.
'middle' = an ellipse of any centre, size, stretch and tilt, kept only if languages outside it lie all round: the widest empty angle seen from its centre is under 180 degrees. Ellipses that fail this are blocks at the rim and count as 'side'.
Languages on the has-it side are expected to have the form 80% of the time, the others 20% (Beta 8,2 / 2,8, as in the main model).
Usage: form_shapes.py fit | worlds RUN"""
import os,sys; os.environ.setdefault('NODES','results/list_nodes.csv'); sys.path.insert(0,'code')
import json,numpy as np,pandas as pd,bayes_model as B; from bayes_model import L; from scipy.special import logsumexp,betaln
V=len(L); NM=list(L.Name); XY=np.c_[L.lon.values*np.cos(np.radians(25)),L.lat.values]*111 # km
def shapes(minside=3):
    side={};mid={}; key=lambda z:tuple(z.astype(int))
    for a in np.linspace(0,np.pi,180,endpoint=False):
        p=XY@[np.cos(a),np.sin(a)]; o=np.linspace(p.min(),p.max(),80)
        for c in o:
            z=p>c; k=min(z.sum(),V-z.sum())
            if k>=minside: z=z if not z[HI] else ~z; side[key(z)]=side.get(key(z),0)+1
    tl=sum(side.values()); block={}
    for cx in np.arange(XY[:,0].min(),XY[:,0].max()+1,75):
        for cy in np.arange(XY[:,1].min(),XY[:,1].max()+1,75):
            d=XY-[cx,cy]; g=np.degrees(np.arctan2(d[:,1],d[:,0]))
            for r in np.geomspace(150,1100,10):
                for q in (1,.7,.5,.35):
                    for t in ([0] if q==1 else np.arange(0,180,22.5)):
                        c,s=np.cos(np.radians(t)),np.sin(np.radians(t)); z=((d@[c,s])/r)**2+((d@[-s,c])/(q*r))**2<1
                        if min(z.sum(),V-z.sum())<minside: continue
                        o=np.sort(g[~z]); gap=np.diff(np.r_[o,o[0]+360]).max(); D=mid if gap<180 else block; D[key(~z)]=D.get(key(~z),0)+1
    tb=sum(block.values()); 
    for k,n in side.items(): side[k]=n/tl/2
    for k,n in block.items(): side[k]=side.get(k,0)+n/tb/2
    tm=sum(mid.values()); f=lambda D,t:(np.array(list(D),float),np.log(np.array(list(D.values()))/t)); return f(side,1),f(mid,tm)
HI=NM.index('Hindi-Urdu'); (ZS,WS),(ZM,WM)=shapes()
def lk(Z,W,X,M):
    """log weight of [shape, direction, form]; Z=1 means outside (or the far side)"""
    k1=np.rint(Z@X.T).astype(int); n1=np.rint(Z@M.T).astype(int); S=X.sum(1); n=M.sum(1); n0=n-n1; k0=S-k1; a=B.T1[n1,k1]+B.T0[n0,k0]; b=B.T1[n1,n1-k1]+B.T0[n0,n0-k0]; return np.stack([a,b],1)+W[:,None,None]-np.log(2)
def fit(X,M):
    X=X*M; S=X.sum(1); n=M.sum(1); none=betaln(1+S,1+n-S); s=lk(ZS,WS,X,M); m=lk(ZM,WM,X,M); ls=logsumexp(s,(0,1)); lm=logsumexp(m,(0,1)); T=logsumexp([none,ls,lm],0); P=np.exp([none-T,ls-T,lm-T]).T
    q=np.exp(m-lm); out=np.einsum('zdf,zv->fv',q,ZM); outhas=q[:,0].sum(0); return P,out,outhas # P: none, side, middle; out: chance each language is outside, if the shape is 'middle'; outhas: chance that the outside is the side with the form
def matrix(run):
    import real_test as T; return T.data(run)
if __name__=='__main__':
    print(f'{len(ZS)} different side splits, {len(ZM)} different middle splits')
    if sys.argv[1]=='fit':
        R=[]
        for run in ('AS','C'):
            X,M,n=matrix(run); P,out,oh=fit(X,M)
            for i,f in enumerate(n): R.append(dict(form=f,none=P[i,0].round(3),side=P[i,1].round(3),middle=P[i,2].round(3),outside_has=oh[i].round(2),has=int((X[i]*M[i]).sum()),known=int(M[i].sum()),**dict(zip(NM,out[i].round(2)))))
        d=pd.DataFrame(R); d.to_csv('results/form_shapes.csv',index=False)
        for l,g in (('A',d[d.form.str[0]=='A']),('S',d[d.form.str[0]=='S']),('C',d[d.form.str[0]=='C'])): print(l,len(g),'forms; most likely shape:',g[['none','side','middle']].idxmax(axis=1).value_counts().to_dict())
        x=d[d.middle>=.33].sort_values('middle',ascending=False); print(x[['form','none','side','middle','outside_has','has','known']].to_string(index=False))
    if sys.argv[1]=='worlds':
        import real_test as T; run=sys.argv[2]; X,M,n=matrix(run); W=T.worlds(run,100,seed=5); g=lambda P,t:(P[:,2]>=t).sum(); r=fit(X,M)[0]; w=[fit(x,m)[0] for x,m in W]
        for t in (.33,.5,.8): c=np.array([g(p,t) for p in w]); print(f'{run}: forms whose chance of a middle shape is at least {t:.0%}: real {g(r,t)}, matched one-migration worlds median {np.median(c):.0f} (middle 90%: {np.quantile(c,.05):.0f} to {np.quantile(c,.95):.0f}); worlds with as many or more: {(c>=g(r,t)).sum()} of 100')
        c=np.array([p[:,2].sum() for p in w]); print(f'   summed chance: real {r[:,2].sum():.1f}, worlds {np.median(c):.1f}, as many or more {(c>=r[:,2].sum()).sum()} of 100')
