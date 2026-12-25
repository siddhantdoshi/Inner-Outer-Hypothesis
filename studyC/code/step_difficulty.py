"""Steps are not equally hard (Siddhant, 2026-12-25). story_steps.py let a word spread to any number of neighbours for free in the one-migration story, but charged a full step when a word leaked over the boundary in the two-migration story. Here both stories pay the same prices:
  a word arises: 1;  a word crosses one border into a neighbour: r (0 = free, 1 = as hard as arising again).
  ONE: all start with one word; every other word pays for arising in each separate patch and for each language it spread to.
  TWO: the same, but the inside starts with one word and the outside with another (1, for the groups having become different). A patch across the boundary may have leaked in from its neighbour (r per language) instead of arising again.
Usage: step_difficulty.py -> results/step_difficulty.txt, results/step_difficulty_48.csv"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,numba as nb,story_steps as S,form_shapes as H; from form_shapes import NM; from story_steps import NB,bits
@nb.njit
def count(S,W,near):
    """languages in S; separate patches; patches with no neighbour in 'near' (unknown languages may bridge)"""
    n=0; p=0; far=0; x=S
    while x: x&=x-1; n+=1
    while S:
        f=S&-S; seen=f; tn=0
        while f:
            i=0; b=f&-f; f^=b; x=b
            while x>1: x>>=1; i+=1
            tn|=NB[i]; g=NB[i]&(S|W)&~seen; seen|=g; f|=g
        S&=~seen; p+=1; far+=(tn&near)==0
    return n,p,far
@nb.njit
def cross(words,W,Z,full):
    A=np.zeros((len(Z),len(words),4),np.int64) # outside: languages, patches that must arise again; inside: same
    for i in range(len(Z)):
        for k in range(len(words)):
            o=words[k]&Z[i]; n=words[k]&~Z[i]&full; a=count(o,W,n); b=count(n,W,o); A[i,k,0]=a[0]; A[i,k,1]=a[2]; A[i,k,2]=b[0]; A[i,k,3]=b[2]
    return A
def prices(t,Z,rs):
    """cost of ONE [r] and of TWO [r, boundary]"""
    l,m,w,X,u,old=t; X=np.array(X,np.int64); k=len(w); new=~np.array(old); c=np.array([count(x,int(u),0) for x in X]); one=np.zeros(len(rs)); two=np.full((len(rs),len(Z)),99.)
    A=cross(X,int(u),Z,(1<<31)-1); a,b=np.array([(i,j) for i in range(k) for j in range(k) if i!=j]).T if k>1 else (None,None)
    for q,r in enumerate(rs):
        base=c[:,1]+r*(c[:,0]-c[:,1]); one[q]=min((base.sum()-base+new).min(),base.sum())
        if k>1: go=A[:,:,1]+r*(A[:,:,0]-A[:,:,1]); gi=A[:,:,3]+r*(A[:,:,2]-A[:,:,3]); two[q]=(base.sum()-base[a]-base[b]+go[:,a]+gi[:,b]+1+(new[a]&new[b])).min(1)
    return one,two
if __name__=='__main__':
    rs=[0,.02,.05,.1,.15,.2,.3,.5,1.]; T=S.forms(); sh=pd.read_csv('results/form_shapes.csv'); rows=[]; f=open('results/step_difficulty.txt','w')
    def say(*x): print(*x); print(*x,file=f)
    for g in sh[sh.middle>=.5].itertuples():
        l,rest=g.form.split(': ',1); t=next(t for t in T if t[0]==l and rest.startswith(t[1]+' (')); z=np.array([bits(i for i,v in enumerate(NM) if sh.loc[g.Index,v]>=.5)],np.int64); o,w=prices(t,z,rs); rows.append([g.form,*(np.round(w[:,0]-o,3) if w[0,0]<90 else [np.nan]*len(rs))])
    d=pd.DataFrame(rows,columns=['form']+[f'r={r}' for r in rs]); d.to_csv('results/step_difficulty_48.csv',index=False); say('48 middle-shaped forms, each on its OWN boundary. Price of crossing one border (arising again = 1): one cheaper / tie / two cheaper')
    for r in rs: x=d[f'r={r}'].fillna(9); say(f'   {r:<4}: {(x>1e-9).sum():2d} / {(abs(x)<1e-9).sum():2d} / {(x<-1e-9).sum():2d}')
    ZM=np.array([bits(np.flatnonzero(z)) for z in H.ZM],np.int64); ZS=np.array([bits(np.flatnonzero(z)) for z in H.ZS],np.int64); L=np.array([t[0] for t in T]); G={n:np.array([(lambda o,w:np.maximum(o[:,None]-w,0))(*prices(t,Z,rs)) for t in T if t[0]!='S']) for n,Z in (('ring',ZM),('line',ZS))}; La=L[L!='S']
    say(f'\nONE shared boundary for all {len(La)} meanings of the word lists: total saved by the best ring and the best line; then a ring or line chosen on one list and tried on the other (share of rings or lines OF THE SAME SIZE, give or take one language, that do at least as well there)')
    for q,r in enumerate(rs):
        o=[]
        for n in ('ring','line'):
            g=G[n][:,q]; s=g.sum(0); y=[]
            for a,b in (('A','C'),('C','A')): sa,sb=g[La==a].sum(0),g[La==b].sum(0); top=np.flatnonzero(sa>=sa.max()-1e-9); k=(H.ZM if n=='ring' else H.ZS).sum(1); k=np.minimum(k,31-k); same=abs(k-np.median(k[top]))<=1; y.append(f'{a}->{b} {(sb[same]>=sb[top].mean()-1e-9).mean():.0%}')
            o.append(f'{n} saves {s.max():.1f} in {(g[:,s.argmax()]>1e-9).sum()} forms ({", ".join(y)})')
        say(f'   {r:<4}: '+'; '.join(o))
    for n,Z in (('ring',H.ZM),('line',H.ZS)):
        for r in (.1,.3): g=G[n][:,rs.index(r)].sum(0); say(f'best {n} at {r}, outside:',', '.join(NM[i] for i in np.flatnonzero(Z[g.argmax()])))
