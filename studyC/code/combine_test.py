"""The combined test and its rehearsal (note 28). For each of many possible lines, three separate answers to 'how much better does this line explain you than none?' (words, cultures, ancestry and its dates); multiplied line by line, averaged over the lines; a small network turns the averages into odds.
combine_test.py [LINES] -> results/combined_rehearsal.csv, data/combined.pt"""
import sys,os,glob,time; sys.path.insert(0,'code'); ARG=sys.argv[1:]; sys.argv=['x','none']; import numpy as np,pandas as pd,torch; from torch import nn
import history_frozen as F,history_real as Q,combine_data as X; from history_real import V,iu; from sklearn.linear_model import LogisticRegression as LR
DEV='mps'; I,J=iu; d=Q.D2[iu]/1000; t0=time.time(); say=lambda *a:print(*a,round(time.time()-t0),'s',flush=True); T=lambda a:torch.tensor(np.asarray(a,np.float32)).to(DEV)
B=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=(np.eye(465)-B@np.linalg.pinv(B)).astype(np.float32); NEAR=Q.G[iu]; BANDS=T(np.array([NEAR,~NEAR&(d<.6),(d>=.6)&(d<.9)&~NEAR,(d>=.9)&(d<1.2)&~NEAR,(d>=1.2)&~NEAR]))
def tables(W,c=None):
    """-> pair tables seen in four ways: border and slow words beyond distance, slow words beyond what border words predict, and slow words as they are"""
    b,s=W[:,:465],W[:,465:930]; g=lambda q:np.stack([np.ones_like(q),q,q**2,np.repeat(d[None],len(q),0),np.repeat(np.exp(-d/.3)[None],len(q),0)],2)
    if c is None: c,*_=np.linalg.lstsq(g(b).reshape(-1,5),s.reshape(-1),rcond=None)
    return [T(b@P),T(s@P),T(s-(g(b)@c)),T(s)],c
def weights(L):
    """for lines L (n x 31): the averages over pairs to take, n x 465 x numbers"""
    L=T(L); a,b=L[:,I],L[:,J]; in1=a*b; in0=(1-a)*(1-b); s=in1+in0; x=1-s; av=lambda q:q/q.sum(1,keepdim=True).clamp(min=1); o=[av(s)-av(x),av(in1)-av(x),av(in0)-av(x)]
    for k in BANDS: u,v=s*k,x*k; o.append((av(u)-av(v))*((u.sum(1,keepdim=True)>0)&(v.sum(1,keepdim=True)>0)))
    return torch.stack(o,2),L.sum(1,keepdim=True)/31
def feats(A,fz,w,n,cross):
    """cross: every history with every line; otherwise history i with line i"""
    f=[torch.einsum('hp,lpk->hlk' if cross else 'hp,hpk->hk',a,w)*10 for a in A]; k=len(w)
    if cross: return torch.cat(f+[fz[:,None,None].expand(-1,k,1),n[None].expand(len(fz),-1,-1)],2)
    return torch.cat(f+[fz[:,None],n],1)
def net(k,h=96,drop=.2): return nn.Sequential(nn.Linear(k,h),nn.GELU(),nn.Dropout(drop),nn.Linear(h,h//2),nn.GELU(),nn.Dropout(drop),nn.Linear(h//2,1)).to(DEV)
def teach(A,Y,W,n=4,ep=14,**k):
    mu,sd=A.mean(0),A.std(0)+1e-6; A=(A-mu)/sd; o=[]; bce=nn.functional.binary_cross_entropy_with_logits
    for s in range(n):
        torch.manual_seed(s); m=net(A.shape[1],**k); g=torch.randperm(len(A),generator=torch.Generator().manual_seed(s)).to(DEV); v,u=g[:len(g)//12],g[len(g)//12:]; op=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=2e-2); sch=torch.optim.lr_scheduler.OneCycleLR(op,2e-3,total_steps=ep*(len(u)//512+1),pct_start=.15); best=(9,)
        for e in range(ep):
            m.train()
            for i in u[torch.randperm(len(u)).to(DEV)].split(512): op.zero_grad(); bce(m(A[i])[:,0],Y[i],weight=W[i]).backward(); op.step(); sch.step()
            m.eval()
            with torch.no_grad(): l=float((bce(m(A[v])[:,0],Y[v],weight=W[v])))
            if l<best[0]: best=(l,{a:b.clone() for a,b in m.state_dict().items()})
        m.load_state_dict(best[1]); o.append(m)
    def f(x):
        with torch.no_grad(): x=(x-mu)/sd; return sum(m(x)[...,0] for m in o)/len(o)
    return f
lse=lambda a:torch.logsumexp(a,1)-np.log(a.shape[1])
class Outside:
    """how much better each line explains the cultures, the ancestry and its dates than no line, or than some unrelated region"""
    def __init__(s,Lb):
        s.S=T(Lb*2-1.); s.n=Lb.shape[0]; s.g=[]
        for G,taus in((X.GEN,(2.,4.,6.)),(X.DAT,(8.,16.,24.))): Zg=(Lb[:,G['side']].astype(float))@G['M']; n=(Zg**2).sum(1); s.g.append((T(Zg/np.maximum(n,1e-9)[:,None]),T(n),n>1.,G['sd']**2*1.3,taus,T(G['M'])))
    def jump(s,y,k):
        Zg,n,ok,v,taus,M=s.g[k]; b=(y@M)@Zg.T; o=[]
        for tau in taus: c=tau**2/(tau**2+v/n.clamp(min=1e-3)); o.append(.5*torch.log(1-c)+.5*b**2*n/v*c)
        l=torch.logsumexp(torch.stack(o),0)-np.log(len(taus)); l=torch.where(torch.tensor(ok).to(DEV),l,torch.zeros_like(l)); h=torch.log(torch.tensor(.5,device=DEV)); return torch.logaddexp(h,h+l)-torch.logaddexp(h,h+lse(l)[:,None])
    def culture(s,C):
        C=C.reshape(-1,V); n=(C!=0).sum(1,keepdim=True); a=C@s.S.T; r=(n+a)/2; w=n-r; o=[]
        for e in (.05,.15,.25): p,q=np.log(1-e),np.log(e); o+=[r*p+w*q,w*p+r*q]
        l=torch.logsumexp(torch.stack(o),0); l=l-torch.logsumexp(l,1,keepdim=True)+np.log(s.n); l=torch.logsumexp(l.reshape(-1,X.NC,s.n),1)-np.log(X.NC); return torch.logaddexp(torch.full_like(l,np.log(.4)),l+np.log(.6)) # one of the cultures, nobody knows which, may follow the line
def summary(fz,w,g,t,c):
    """-> numbers for each set of sources; w, g, t, c: history x line"""
    f=lambda *a:lse(sum(a)); W=[fz,lse(w),w.max(1)[0]]; post=torch.softmax(w,1); m=lambda a:(post*a).sum(1)
    return {'words':W,'words + cultures':W+[f(c),f(w,c),m(c)],'words + ancestry':W+[f(g),f(t),f(w,g),f(w,t),f(w,g,t),m(g),m(t)],'all three':W+[f(c),f(g),f(t),f(w,c),f(w,g),f(w,t),f(w,g,t),f(w,c,g),f(w,c,g,t),f(c,g,t),m(c),m(g),m(t)],'cultures + ancestry, no words':[f(c),f(g),f(t),f(c,g),f(c,g,t)]}
def load():
    D=[np.load(f) for f in sorted(glob.glob('data/v6_*.npz'))]; return [np.concatenate([q[k] for q in D]) for k in ('X','y','Z','K')]
def invent(ix,y,Z,K,pool,guess,look,seed):
    o=[]
    for i in ix:
        R=np.random.default_rng([seed,int(y[i,0])]); g=X.mix(R) if guess=='mix' else X.GUESS[guess]; l=np.exp(R.uniform(np.log(.5),np.log(2.5))) if look is None else look; k=K[i][K[i].any(1)]; o.append(X.extra(R,Z[i],y[i,1]==1,k,pool,g,l))
    return [np.stack([a[j] for a in o]) for j in range(3)]
def main(M):
    W,y,Z,K=load(); Z,K=Z.astype(bool),K.astype(bool); two=y[:,1]==1; strict=y[:,0]>=7_500_000; te=np.flatnonzero(strict); al=np.random.default_rng(1).permutation(np.flatnonzero(~strict)); cut=int(len(al)*.6); wd,cb=al[:cut],al[cut:]; say(len(wd),'teach the words,',len(cb),'teach the combination,',len(te),'to judge')
    R=np.random.default_rng(2); src=Z[wd][two[wd]]; Lb=src[R.integers(len(src),size=M)]; pool=src[R.integers(len(src),size=4000)]; small=[]
    import history_v2 as N
    while len(small)<4000: small.append(N.grow(R,int(R.integers(2,16))))
    pool=np.concatenate([pool[:1500],np.array(small)]) # unrelated areas: mostly compact and of any size, some shaped like the lines themselves
    fz=T(F.score(torch.load('data/a2_main.pt',weights_only=False)['frozen'],W)); A,c=tables(W[wd][:3000][~two[wd][:3000]]); A,_=tables(W,c)
    p=wd[two[wd]]; n=np.repeat(wd[~two[wd]],6); h=np.r_[p,n]; L=np.r_[Z[p],src[R.integers(len(src),size=len(n))]]; f=[]
    for a in range(0,len(h),2000): i=torch.tensor(h[a:a+2000]).to(DEV); w,k=weights(L[a:a+2000]); f.append(feats([q[i] for q in A],fz[i],w,k,False))
    word=teach(torch.cat(f),T(two[h]),T(np.where(two[h],1,1/6)*1.)); say('words taught'); wl=[weights(Lb[a:a+300]) for a in range(0,M,300)]
    def words(ix):
        o=[]
        for a in range(0,len(ix),100): i=torch.tensor(ix[a:a+100]).to(DEV); o.append(torch.cat([word(feats([q[i] for q in A],fz[i],w,k,True)) for w,k in wl],1))
        return torch.cat(o)
    out=Outside(Lb)
    def nums(ix,w,E,swap=None):
        o=None; e=np.arange(len(ix)) if swap is None else swap
        for a in range(0,len(ix),250):
            s=slice(a,a+250); C,g,t=[T(q[e[s]]) for q in E]; r=summary(fz[torch.tensor(ix[s]).to(DEV)],w[s],out.jump(g,0),out.jump(t,1),out.culture(C)); o=o or {k:[] for k in r}
            for k,v in r.items(): o[k].append(torch.stack(v,1))
        return {k:torch.cat(v) for k,v in o.items()}
    wc=words(cb); wt=words(te); say('every line read in the words'); N1=[nums(cb,wc,invent(cb,y,Z,K,pool,'mix',None,s)) for s in (11,12,13)]; say('combination material ready'); Yc=T(np.tile(two[cb],3)); mine={g:teach(torch.cat([nums(cb,wc,invent(cb,y,Z,K,pool,g,1.,s))['all three'] for s in (41,42,43)]),Yc,torch.ones_like(Yc),n=4,ep=8,h=48,drop=.1) for g in X.GUESS}; fin={k:teach(torch.cat([q[k] for q in N1]),Yc,torch.ones_like(Yc),n=4,ep=8,h=48,drop=.1) for k in N1[0]}; say('combination taught'); t=two[te]; rows=[]; L20=np.log(20)
    def tell(what,guess,look,S):
        """S: draws x histories"""
        o=[]
        for s in S: r=pd.Series(s).rank().values; n=t.sum(); o.append([(r[t].sum()-n*(n+1)/2)/n/(~t).sum(),(s[t]>L20).mean(),(s[~t]>L20).mean(),(s[~t]<-L20).mean(),(s[t]<-L20).mean()])
        rows.append(dict(sources=what,guess=guess,look_alikes=look,**dict(zip(('tells_apart','clear_yes_when_true','false_yes','clear_no_when_true','false_no'),np.round(np.mean(o,0),4))))); print('  '.join(f'{v}' for v in rows[-1].values()),flush=True)
    # ceiling: the exact line is given (for a history without a split, another history's line), and the test has been taught on the very guess it is judged on
    def given(ix,seed): r=np.random.default_rng(seed); G=Z[ix].copy(); n=np.flatnonzero(~two[ix]); G[n]=src[r.integers(len(src),size=len(n))]; return G
    def told(ix,E,G):
        o=[]
        for a in range(0,len(ix),500):
            s=slice(a,a+500); i=torch.tensor(ix[s]).to(DEV); w,k=weights(G[s]); ow=Outside(G[s]); n=len(ix[s]); e=torch.arange(n).to(DEV); C,g,t=[T(q[s]) for q in E]; ws=word(feats([q[i] for q in A],fz[i],w,k,False))
            sg=T(G[s]*2-1.); ag=torch.einsum('hcv,hv->hc',C,sg).abs(); nn_=(C!=0).sum(2); z=ag/nn_.clamp(min=1)**.5; top=z.sort(1,descending=True)[0][:,:3]
            J_=[]
            for y_,kk in((g,0),(t,1)):
                Zg,n_,ok,v,taus,M_=ow.g[kk]; b=((y_@M_)*Zg).sum(1); J_+=[(b*(n_/v)**.5).abs().clamp(max=8),torch.log(n_.clamp(min=.1))]
            o.append(torch.stack([fz[i],ws,*J_,*top.T,z.mean(1)],1))
        return torch.cat(o)
    gc,gt=given(cb,21),given(te,22); ceil={}
    for guess in X.GUESS:
        q=torch.cat([told(cb,invent(cb,y,Z,K,pool,guess,1.,30+s),gc) for s in (0,1)]); ceil[guess]=(teach(q,Yc[:2*len(cb)],torch.ones(2*len(cb),device=DEV),n=4,ep=8,h=48,drop=.1),teach(q[:,:2],Yc[:2*len(cb)],torch.ones(2*len(cb),device=DEV),n=4,ep=8,h=48,drop=.1))
    say('ceilings taught'); D=5; r=np.random.default_rng(4); within=np.arange(len(te))
    for v in (0,1): i=np.flatnonzero(t==v); within[i]=r.permutation(i)
    other=r.permutation(len(te))
    for guess in X.GUESS:
        for look in (1.,2.):
            S={k:[] for k in fin}; sw,sm,ce,cw,me=[],[],[],[],[]
            for s in range(D):
                E=invent(te,y,Z,K,pool,guess,look,100+s); q=nums(te,wt,E)
                u=told(te,E,gt); ce.append(ceil[guess][0](u).cpu().numpy()); cw.append(ceil[guess][1](u[:,:2]).cpu().numpy())
                me.append(mine[guess](q['all three']).cpu().numpy())
                for k in fin: S[k].append(fin[k](q[k]).cpu().numpy())
                sw.append(fin['all three'](nums(te,wt,E,other)['all three']).cpu().numpy()); sm.append(fin['all three'](nums(te,wt,E,within)['all three']).cpu().numpy())
            for k in fin:
                if k!='words' or (guess=='poor' and look==1): tell(k,guess,look,S[k])
            tell('all three, told which guess is true',guess,look,me); tell('CEILING: all three, told the exact line and the guess',guess,look,ce)
            if look==1: tell('words alone, told the exact line',guess,look,cw)
            tell("all three, with another history's cultures and ancestry",guess,look,sw); tell("all three, swapped only between histories with the same answer",guess,look,sm); say('')
    pd.DataFrame(rows).to_csv('results/combined_rehearsal.csv',index=False)
if __name__=='__main__': main(int(ARG[0]) if ARG else 1500)
