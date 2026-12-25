"""Tougher comparison for form_shapes.py. Every real form gets 100 invented partners with the same number of 'has it', the same unknown cells AND the same clumpiness (share of neighbours that agree, within 0.04). They are smooth random patches with no centre: a random surface whose likeness fades with distance (range 60 to 3,000 km), cut at the level that gives the right count.
Counts are split by who shares the form: the middle, or the edges. Usage: form_shapes_null.py RUN"""
import sys; sys.path.insert(0,'code'); import numpy as np,form_shapes as F; from bayes_model import E; from form_shapes import XY,V,NM,fit,matrix
EA=np.array(E); D=np.sqrt(((XY[:,None]-XY[None])**2).sum(2)); R=np.random.default_rng(11); CH=[np.linalg.cholesky(np.exp(-D/l)+1e-6*np.eye(V)) for l in (60,120,250,500,1000,3000)]+[np.linalg.cholesky(np.exp(-(D/l)**2)+.02*np.eye(V)) for l in (200,400,800)]
def agree(x,m): a=(m[EA[:,0]]*m[EA[:,1]])==1; return (x[:,EA[a,0]]==x[:,EA[a,1]]).mean(1)
def partners(x,m,n=100,tol=.04):
    k=int((x*m).sum()); real=agree(x[None],m)[0]; kn=np.flatnonzero(m); got=[]; c=0
    for t in range(60):
        for C in CH:
            y=np.where(m==1,R.standard_normal((400,V))@C.T,-np.inf); z=np.zeros((400,V),int); np.put_along_axis(z,np.argpartition(-y,k-1,1)[:,:k],1,1); a=agree(z,m); got.append(z[np.abs(a-real)<=tol])
        c=sum(map(len,got))
        if c>=n: break
    g=np.concatenate(got); return (g[R.permutation(len(g))[:n]] if c>=n else np.r_[g,g[R.integers(0,len(g),n-c)]] if c else np.repeat(x[None],n,0)),c
if __name__=='__main__':
    run=sys.argv[1]; X,M,names=matrix(run); W=[];few=[]
    for x,m,f in zip(X,M,names):
        p,c=partners(x,m); W.append(p); 
        if c<100: few.append((f,c))
    W=np.array(W); P,out,oh=fit(X,M); w=[fit(W[:,i],M) for i in range(100)]; pm=np.array([a[0][:,2] for a in w]); po=np.array([a[2] for a in w])
    print(run,len(X),'forms; fewer than 100 different partners:',few)
    for t in (.5,.8):
        for nm,s,sr in (('either',np.ones_like(po),np.ones(len(X))),('MIDDLE shares the form',po<.5,oh<.5),('EDGES share the form',po>=.5,oh>=.5)):
            r=int(((P[:,2]>=t)*sr).sum()); c=((pm>=t)*s).sum(1); print(f'  chance of a middle shape at least {t:.0%}, {nm}: real {r}, clumpy random forms median {np.median(c):.0f} (90%: {np.quantile(c,.05):.0f} to {np.quantile(c,.95):.0f}), as many or more in {(c>=r).sum()} of 100')
    inside=1-out; w1=P[:,2]*(oh<.5); w2=P[:,2]*(oh>=.5); g=lambda w:', '.join(f'{NM[i]} {v:.2f}' for i,v in sorted(enumerate((w[:,None]*inside).sum(0)/w.sum()),key=lambda t:-t[1])); print('  how often each language falls inside the middle, forms the MIDDLE shares:',g(w1)); print('  same, forms the EDGES share:',g(w2)); s=inside.sum(1); print('  size of the middle (languages), forms >=50%:',np.round(np.quantile(s[P[:,2]>=.5],[0,.25,.5,.75,1]),1))
    ov=lambda P,out:(lambda I,w:((w[:,None]*w[None])*np.corrcoef(I))[np.triu_indices(len(w),1)].sum()/((w[:,None]*w[None])[np.triu_indices(len(w),1)].sum()))(1-out+1e-9*np.arange(V),P[:,2]); a=ov(P,out); b=np.array([ov(x[0],x[1]) for x in w]); print(f'  do the forms agree on which languages are the middle? mean correlation {a:.2f}; random forms {np.median(b):.2f} (90%: {np.quantile(b,.05):.2f} to {np.quantile(b,.95):.2f}), as high in {(b>=a).sum()} of 100')
