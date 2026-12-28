"""Fairer comparisons for the catalogue (note 21), added after the audit of 28 December. Usage: outer_robust.py random | rings | smooth | power | planted
random  the real words judged with 300 other splits into 12 'outer' and 19 'inner' languages, as patchy as the real split: is ours special?
rings   the same with every compact middle that leaves 10 to 14 languages outside (thinned to 300)
smooth  invented worlds of smooth random patches, with no middle, judged by the same rules
power   invented words two far-apart outer clusters share: how many does the test find?
planted invented words that a given share of outer and of inner languages have: how many are found?"""
import os,sys; MODE=os.environ.setdefault('ROBUST',sys.argv[1]); sys.argv=['x','lib']; sys.path.insert(0,'code'); import outer_catalogue as O,numpy as np,multiprocessing as mp; from outer_catalogue import NM,XY
O.load_middle(); ALL=np.zeros(len(O.Q[0]),bool)
def job(z):
    o=np.array(z); st=(~o,o,None,None,None); S=[t for r in B if (t:=O.score(r,sets=st))]; f=lambda a,b,h,t:(sum(x[a] and x[b]<=t for x in S),np.sum([x[h][t] for x in S],0).mean()); return [v for t in (.01,.05,.2) for v in f('outer','chance','hits',t)]+[v for t in (.05,) for v in f('inner','chance_in','hits2',t)]
def thin(b): b=dict(b); b['Z']=b['Z'][:300]; return b
def split():
    inn,out,*_=O.middle(ALL); O.R=700; Z=O.shuffle(('P','p',['p'],np.arange(31),out.astype(int)[:,None],178))[3]; return np.unique(Z[:,0]==1,axis=0)
def cluster(a):
    size,loss,leak,seed=a; g=np.random.default_rng(seed); x=np.zeros(31,int); O.R=300
    while 1:
        i,j=g.choice(OU,2,replace=False)
        if TH[i,j]>=90: break
    a1=(size+g.integers(0,2))//2; A=list(OU[np.argsort(D[i,OU])])[:a1]; x[A]=1; x[[c for c in OU[np.argsort(D[j,OU])] if c not in A][:size-a1]]=1
    x=np.where(x==1,g.random(31)>=loss,np.where(inn,g.random(31)<leak,0)).astype(int); pos=np.flatnonzero(g.random(31)>=.12)
    if x[pos].sum()<3: return False,1.
    Z=O.shuffle(('P','p',['p'],pos,x[pos][:,None],seed))[3]; y=-np.ones(31,np.int8); y[pos]=x[pos]; s=O.score(dict(list='P',meaning='p',word='p',x=y,Z=Z[:,0]),sets=(inn,out,None,None,None)); return (s['outer'],s['chance']) if s else (False,1.)
def plant(a):
    po,pi,seed=a; g=np.random.default_rng(seed); O.R=300; x=(g.random(31)<np.where(out,po,np.where(inn,pi,(po+pi)/2))).astype(int); pos=np.flatnonzero(g.random(31)>=.12)
    if x[pos].sum()<3 or (1-x[pos]).sum()<3: return False,1.
    Z=O.shuffle(('P','p',['p'],pos,x[pos][:,None],seed))[3]; y=-np.ones(31,np.int8); y[pos]=x[pos]; s=O.score(dict(list='P',meaning='p',word='p',x=y,Z=Z[:,0]),sets=(inn,out,None,None,None)); return (s['outer'],s['chance']) if s else (False,1.)
if MODE in('random','rings'): B=[thin(b) for b in O.rows()]
if MODE in('power','planted'): inn,out,*_=O.middle(ALL); TH,_=O.bearings(inn); D=np.sqrt(((XY[:,None]-XY[None])**2).sum(2)); OU=np.flatnonzero(out)
if __name__=='__main__':
    if MODE in('random','rings'):
        inn,out,*_=O.middle(ALL); g=np.random.default_rng(3)
        if MODE=='random': W=split()
        else: import form_shapes as F; W=np.unique(~F.ZM.astype(bool),axis=0) if False else F.ZM.astype(bool); W=W[(W.sum(1)>=10)&(W.sum(1)<=14)]
        W=W[g.choice(len(W),min(300,len(W)),False)]; me=job(out)
        with mp.Pool(3) as p: a=np.array(p.map(job,[tuple(z) for z in W],chunksize=5))
        print(f'{MODE}: {len(W)} splits, sharing {np.median((W&out).sum(1)):.0f} of the 12 outer languages')
        for k,nm in enumerate(('outer 1%','outer 5%','outer 20%','inner 5%')): e=a[:,2*k]-a[:,2*k+1]; m=me[2*k]-me[2*k+1]; print(f'  {nm}: ours {me[2*k]} (luck {me[2*k+1]:.1f}); other splits median {np.median(a[:,2*k]):.0f} (90%: {np.quantile(a[:,2*k],.05):.0f} to {np.quantile(a[:,2*k],.95):.0f}); as far above luck as ours: {(e>=m-1e-9).mean():.1%}')
    if MODE=='smooth':
        import form_shapes_null as N; N.R=np.random.default_rng(21); K=[(r,s) for r in O.rows() if (s:=O.score(r))]; n=100; H=np.zeros((n,6))
        for r,s in K:
            m=(r['x']>=0).astype(int)
            if (r['x']==1).sum()==m.sum(): continue
            p,_=N.partners((r['x']==1).astype(int),m,n=n); Y=np.where(m==1,p,-1).astype(np.int8); TH,_=O.bearings(s['inn']); a,b=(O.judge(q,s['inn'],s['out'],TH) for q in (Y,r['Z'])); f=lambda t:(t[0]/np.maximum(t[1],1),t[2]/np.maximum(t[3],1)); (po,pi),(qo,qi)=f(a),f(b)
            v=np.sort(np.where((b[0]>=3)&(b[4]>=90),qo-qi,-9)); c=(1+len(v)-np.searchsorted(v,po-pi-1e-9))/(1+len(v)); i1=(a[0]>=3)&(a[4]>=90)&(pi<=.25+1e-9)&(po>pi); v=np.sort(np.where(b[2]>=3,qi-qo,-9)); d=(1+len(v)-np.searchsorted(v,pi-po-1e-9))/(1+len(v)); i2=(a[2]>=3)&(po<=.25+1e-9)&(po<pi)
            for j,t in enumerate((.01,.05,.2)): H[:,j]+=i1&(c<=t); H[:,3+j]+=i2&(d<=t)
        for j,(a,c,t) in enumerate([(a,c,t) for a,c in (('outer','chance'),('inner','chance_in')) for t in (.01,.05,.2)]): real=sum(s[a] and s[c]<=t for _,s in K); print(f'smooth worlds, {a} {t:.0%}: real {real}; worlds {np.median(H[:,j]):.0f} (90%: {np.quantile(H[:,j],.05):.0f} to {np.quantile(H[:,j],.95):.0f}); as many in {(H[:,j]>=real).mean():.0%}')
    if MODE=='power':
        with mp.Pool(3) as p:
            for j in ((5,0,0),(5,.2,.05),(7,.1,.05),(7,.2,.1),(9,0,.05)): r=p.map(cluster,[(*j,5000+i) for i in range(60)]); a=np.array(r,float); print(f'two far-apart clusters, {j[0]} of 12 outer languages, {j[1]:.0%} lost, {j[2]:.0%} leaked inside: found at 5% {((a[:,0]==1)&(a[:,1]<=.05)).mean():.0%}, at 20% {((a[:,0]==1)&(a[:,1]<=.2)).mean():.0%}',flush=True)
    if MODE=='planted':
        with mp.Pool(3) as p:
            for po,pi in ((.8,.1),(.65,.1),(.5,.1),(.5,0),(.35,0)): a=np.array(p.map(plant,[(po,pi,1000+i) for i in range(60)]),float); f=lambda t:((a[:,0]==1)&(a[:,1]<=t)).mean(); print(f'planted in {po:.0%} of outer and {pi:.0%} of inner languages: found at 1% {f(.01):.0%}, at 5% {f(.05):.0%}, at 20% {f(.2):.0%}',flush=True)
