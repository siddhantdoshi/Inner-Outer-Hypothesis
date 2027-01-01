"""Compare classifiers and kinds of evidence on the same invented histories. compare.py methods | evidence | line      -> out of sample: last fifth of the histories"""
import sys,os,glob,time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import numpy as np,pandas as pd,torch; from torch import nn
MODE=sys.argv[1]; sys.argv=['x','none']; import history_worlds as H,history_gains as G; from history_real import V,D2,iu; I,J=iu; DEV='mps'; t0=time.time(); L20=np.log(20)
F=[np.load(f) for f in sorted(glob.glob(f'{HERE}/../out/rich_*.npz'))]; y=np.concatenate([f['y'] for f in F]); z=np.concatenate([f['z'] for f in F]); q=(y[:,3]<=.35)&((y[:,4]==0)|(MODE not in('nob','nob2'))); n0=len(q); get=lambda k:np.concatenate([f[k] for f in F])[q]; y,z=y[q],z[q]; N=len(y); cut=int(N*.8); tr,te=np.arange(cut),np.arange(cut,N)
two,bur=y[:,1]==1,y[:,4]>0; oldb=bur&(y[:,5]<12); TG={'A':two,'C':two|bur,'O':two|oldb}; strong=two&(y[:,2]>.5); print(n0,'histories,',N,'used;',cut,'to learn,',N-cut,'to judge',flush=True)
_P=None
def proposed():
    """the line proposed from outside: the true one, or for a history without an old split another history's true line, drawn as often as such lines occur and from the same part (learning or judging)"""
    R=np.random.default_rng(0); L=z[:,0].copy(); ok=(L.sum(1)>3)&(L.sum(1)<V-3)
    for part in(tr,te): src=part[two[part]&ok[part]]; to=part[~two[part]]; L[to]=z[src[R.integers(len(src),size=len(to))],0]
    return L
def con(A):
    """160 line contrasts beyond distance, as the present classifier uses"""
    d=D2[I,J]/1000; B=np.c_[np.ones(len(d)),d,d**2,np.exp(-d/.3)]; P=np.eye(len(d))-B@np.linalg.pinv(B); S_=(H.Z[:,I]==H.Z[:,J]).astype(float); k=(S_.sum(1)>2)&((1-S_).sum(1)>2); S_=S_[k]; w=S_/S_.sum(1,keepdims=True)-(1-S_)/(1-S_).sum(1,keepdims=True); f=((A@P)@w.T).astype(np.float32); return np.c_[f*3,np.sort(f,1)[:,-5:]*3]
def rate(k,part=(0,)):
    a=get(k).astype(np.float32).reshape(N,3,465); return np.concatenate([np.c_[a[:,i],con(a[:,i])] for i in part],1)
def leave(k):
    a=get(k).astype(np.float32).reshape(N,3,31); w=H.Z/np.maximum(H.Z.sum(1,keepdims=True),1)-(~H.Z.astype(bool))/np.maximum((1-H.Z).sum(1,keepdims=True),1); return np.concatenate([np.c_[a[:,i],a[:,i]@w.T] for i in range(3)],1).astype(np.float32)
def tell(nm,s,tg,store):
    t=TG[tg][te]; from sklearn.linear_model import LogisticRegression as LR; c=np.zeros(len(t)); g=np.arange(len(t))%5
    for k in range(5): c[g==k]=LR(C=10).fit(s[g!=k,None],t[g!=k]).decision_function(s[g==k,None])
    p=t[:].mean(); c=c-np.log(p/(1-p)); r=pd.Series(s).rank().values; auc=(r[t].sum()-t.sum()*(t.sum()+1)/2)/t.sum()/(~t).sum(); th=np.quantile(s[~t],.99); ok=(np.abs(c)>L20)&((c>0)==t); st=strong[te]
    d=dict(what=nm,question=tg,auc=auc,loss=np.log1p(np.exp(np.where(t,-c,c))).mean(),clear_right=.5*(ok[t].mean()+ok[~t].mean()),clear_yes=(c[t]>L20).mean(),clear_no=(c[~t]<-L20).mean(),false_yes=(c[~t]>L20).mean(),false_no=(c[t]<-L20).mean(),found_at_1pc=(s[t]>th).mean(),strong_found=(s[st]>th).mean(),burst_only_yes=(c[(bur&~two)[te]]>L20).mean()); store.append(d); print(' '.join(f'{k}={v if isinstance(v,str) else round(float(v),3)}' for k,v in d.items()),round(time.time()-t0),'s',flush=True); return c
NL=None
def teach(net,X,t,seed,ep=12,bs=256,lr=2e-3,wd=3e-2,batch=500):
    """net: module; X: list of tensors indexed by history"""
    torch.manual_seed(seed); m=net.to(DEV); g=np.random.default_rng(7).permutation(cut)[:NL or cut]; g=np.random.default_rng(seed).permutation(g); nv=len(g)//12; v,u=torch.tensor(g[:nv]).to(DEV),torch.tensor(g[nv:]).to(DEV); Y=torch.tensor(t.astype(np.float32)).to(DEV); o=torch.optim.AdamW(m.parameters(),lr/2,weight_decay=wd); sch=torch.optim.lr_scheduler.OneCycleLR(o,lr,total_steps=ep*(len(u)//bs+1),pct_start=.15); L=nn.functional.binary_cross_entropy_with_logits; best=(9,)
    f=lambda i:m(*[x[i] for x in X]); E=torch.tensor(te).to(DEV)
    for e in range(ep):
        m.train()
        for i in u[torch.randperm(len(u)).to(DEV)].split(bs): o.zero_grad(); L(f(i),Y[i]).backward(); nn.utils.clip_grad_norm_(m.parameters(),1.); o.step(); sch.step()
        m.eval()
        with torch.no_grad():
            l=float(sum(L(f(i),Y[i],reduction='sum') for i in v.split(batch))/len(v))
            if l<best[0]: best=(l,torch.cat([f(i) for i in E.split(batch)]).cpu().numpy())
    return best[1]
class Pairs(nn.Module):
    def __init__(s,n,h=256,p=.4): super().__init__(); s.m=nn.Sequential(nn.Linear(n,h),nn.GELU(),nn.Dropout(p),nn.Linear(h,h//2),nn.GELU(),nn.Dropout(p),nn.Linear(h//2,1))
    def forward(s,x): return s.m(x)[:,0]
std=lambda X:((X-X[tr].mean(0))/(X[tr].std(0)+1e-6)).astype(np.float32); ten=lambda X:torch.tensor(X).to(DEV)
def pairs(X,t,n=4,**k): Q=ten(std(X)); return np.mean([teach(Pairs(Q.shape[1]),[Q],t,i,**k) for i in range(n)],0)
class Words(nn.Module):
    """reads every word's own map; attention lets words agree on a common line"""
    def __init__(s,n,nc,h=128,c=64,att=0,nw=2):
        super().__init__(); s.ctx=nn.Sequential(nn.Linear(n,256),nn.GELU(),nn.LayerNorm(256),nn.Dropout(.35),nn.Linear(256,c)); s.w=nn.Linear(465*nc,h); s.c=nn.Linear(c,h); s.t=nn.Embedding(3,h); s.att=att
        s.e=nn.TransformerEncoder(nn.TransformerEncoderLayer(h,4,2*h,.15,'gelu',batch_first=True,norm_first=True),att,enable_nested_tensor=False) if att else nn.Sequential(nn.LayerNorm(h),nn.Linear(h,2*h),nn.GELU(),nn.Dropout(.15),nn.Linear(2*h,h),nn.GELU())
        s.out=nn.Sequential(nn.Linear(nw*2*h+c,192),nn.GELU(),nn.Dropout(.3),nn.Linear(192,1)); s.nw=nw; s.nc=nc
    def forward(s,x,W,O):
        a,b=W[:,:,AI],W[:,:,BJ]; kn=(a[...,0]!=255)&(b[...,0]!=255); sm=(a[...,0]==b[...,0])|(a[...,0]==b[...,1])|(a[...,1]==b[...,0])|(a[...,1]==b[...,1]); ch=[torch.where(kn,torch.where(sm,1.,-1.),0.)]
        if s.nc>1: oa,ob=O[:,:,AI],O[:,:,BJ]; ch+=[(kn&sm&oa).float(),(kn&~sm&oa&ob).float()]
        c=s.ctx(x); ty=TYPE[:W.shape[1]]; u=s.e(s.w(torch.cat(ch,2))/12+s.c(c)[:,None]+s.t(ty)[None]); p=[]
        for k in range(s.nw): v=u[:,ty==k]; p+=[v.mean(1),torch.logsumexp(2*v,1)/2]
        return s.out(torch.cat(p+[c],1))[:,0]
def maps(nw):
    W=get('W'); O=np.unpackbits(np.concatenate([f['O'] for f in F])[q],axis=1)[:,:332*31*2].reshape(N,332,31,2).any(3); return W[:,:nw],O[:,:nw]
AI,BJ=torch.tensor(I).to(DEV),torch.tensor(J).to(DEV); TYPE=torch.tensor(np.r_[np.zeros(93),np.ones(59),np.full(180,1)]).long().to(DEV)
out=[]
if MODE=='methods':
    base=np.c_[rate('b'),rate('s')]; raw=np.c_[get('b')[:,:465],get('s')[:,:465]].astype(np.float32); W,O=maps(152); WT=torch.tensor(W).to(DEV); OT=torch.tensor(O).to(DEV); Q=ten(std(base))
    # how words vary together: after removing each pair's average, do many words share the same divide?
    def joint():
        o=[]
        for i in range(0,N,400):
            w=WT[i:i+400]; a,b=w[:,:,AI],w[:,:,BJ]; kn=(a[...,0]!=255)&(b[...,0]!=255); sm=((a[...,0]==b[...,0])|(a[...,0]==b[...,1])|(a[...,1]==b[...,0])|(a[...,1]==b[...,1])).float(); r=[]
            for s_ in(slice(0,93),slice(93,152)):
                e,k=sm[:,s_],kn[:,s_].float(); m=(e*k).sum(1,keepdim=True)/k.sum(1,keepdim=True).clamp(min=1); g=(e-m)*k/(m*(1-m)+.03).sqrt(); g=g-g.mean(2,keepdim=True); K=(g@g.transpose(1,2))/465; l,v=torch.linalg.eigh(K.cpu()); l,v=l.flip(1),v.flip(2); top=(v[:,:,:3].transpose(1,2).to(DEV)@g)/465**.5; sg=torch.sign((top**3).sum(2,keepdim=True)); r+=[l[:,:12],(top*sg).reshape(len(w),-1).cpu(),(v[:,:,:3]**4).sum(1)]
            o.append(torch.cat(r,1).numpy())
        return np.concatenate(o).astype(np.float32)
    JX=joint(); print('joint figures',JX.shape,round(time.time()-t0),'s',flush=True)
    from sklearn.linear_model import LogisticRegression as LR; from sklearn.ensemble import HistGradientBoostingClassifier as HG,ExtraTreesClassifier as ET; from sklearn.decomposition import PCA; from sklearn.svm import SVC
    sb=std(base); pc=PCA(60,random_state=0).fit(sb[tr]); Z_=pc.transform(sb); Z_=Z_/Z_[tr].std(0)
    for tg in('A',):
        t=TG[tg]; S={}
        S['present: network on averages']=pairs(base,t); S['simple linear rule']=LR(C=.0005,max_iter=300).fit(sb[tr],t[tr]).decision_function(sb[te]); S['boosted trees']=HG(max_iter=250,learning_rate=.05,max_leaf_nodes=12,l2_regularization=5).fit(Z_[tr],t[tr]).decision_function(Z_[te]); S['many random trees']=(lambda p:np.log((p+.002)/(1.002-p)))(ET(600,min_samples_leaf=4,n_jobs=2,random_state=0).fit(Z_[tr],t[tr]).predict_proba(Z_[te])[:,1]); S['nearest-shape kernel (SVM)']=SVC(C=1.,gamma=.3/60).fit(Z_[tr],t[tr]).decision_function(Z_[te])
        S['averages + how words vary together']=pairs(np.c_[base,JX],t); S['reads each word by itself']=np.mean([teach(Words(Q.shape[1],1),[Q,WT,OT],t,i,ep=10,lr=1.5e-3) for i in range(2)],0); S['words compared with each other (attention)']=np.mean([teach(Words(Q.shape[1],1,att=2),[Q,WT,OT],t,i,ep=10,lr=1e-3) for i in range(2)],0)
        for k,s in S.items(): tell(k,s,tg,out)
        tell('all of these together',sum((s-s.mean())/s.std() for s in S.values()),tg,out)
if MODE=='evidence':
    B=dict(base=np.c_[rate('b'),rate('s')],age=np.c_[rate('b',(1,2)),rate('s',(1,2))],leave=np.c_[leave('bl'),leave('sl')],s180=rate('s180'),s480=rate('s480'),age480=rate('s480',(1,2)),leave480=leave('sl480'),f400=rate('f400'),v20=rate('v20'),v120=rate('v120'))
    SETS={'today: 93 + 59 words':['base'],'+ age of forms':['base','age'],'+ early leavers':['base','leave'],'+ age and early leavers':['base','age','leave'],'+ 180 slow words':['base','s180'],'+ 480 slow words':['base','s480'],'+ 400 fast words':['base','f400'],'+ 20 very slow items':['base','v20'],'+ 120 very slow items':['base','v120'],'+ 480 slow, with ages':['base','age','s480','age480'],'+ 480 slow, ages and leavers':['base','age','leave','s480','age480','leave480'],'everything':list(B)}
    for tg in('A','C'):
        for nm,k in SETS.items(): tell(nm,pairs(np.concatenate([B[i] for i in k],1),TG[tg]),tg,out)
if MODE=='line':
    # a line proposed from outside the words; in histories without an old split it is one that was true somewhere else. It may misplace some languages
    told=proposed(); AG=dict(base=['b','s'],s480=['s480'])
    d=D2[I,J]/1000; Bd=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-Bd@np.linalg.pinv(Bd)
    def given(k,sd,parts,lv):
        r=np.random.default_rng(sd); g=told.copy(); w=np.argsort(r.random((N,V)),1)<(k if np.isscalar(k) else k)[...,None] if not np.isscalar(k) else np.argsort(np.argsort(r.random((N,V)),1),1)<k; g=g^w; S_=np.where(g[:,I]==g[:,J],1.,-1.); S_=S_-S_.mean(1,keepdims=True); o=[g*2.-1]
        for nm,ch in parts:
            a=get(nm).astype(np.float32).reshape(N,3,465)
            for c in ch: u=(a[:,c]@P)*S_/465**.5; o.append(u.sum(1)[:,None]*10); o.append(np.stack([(u*(d<t_)).sum(1) for t_ in(.3,.6,1.)],1)*10)
        for nm in lv:
            a=get(nm).astype(np.float32).reshape(N,3,31); a=a-a.mean(2,keepdims=True); gg=g*2.-1; gg=gg-gg.mean(1,keepdims=True); o.append((a*gg[:,None]).mean(2)*20)
        return np.concatenate(o,1).astype(np.float32)
    BB={'today':(np.c_[rate('b'),rate('s')],[('b',(0,)),('s',(0,))],[]),'today, ages, early leavers':(np.c_[rate('b'),rate('s'),rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl')],[('b',(0,1,2)),('s',(0,1,2))],['bl','sl']),'the same with 480 more slow words':(np.c_[rate('b'),rate('s'),rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl'),rate('s480',(0,1,2)),leave('sl480')],[('b',(0,1,2)),('s',(0,1,2)),('s480',(0,1,2))],['bl','sl','sl480'])}
    for nm,(X0,pt,lv) in BB.items():
        for k in(0,3,6): tell(f'{nm}; line given, {k} of 31 wrong',pairs(np.c_[X0,given(k,k+1,pt,lv)],two),'A',out)
if MODE=='trap':
    # a line proposed from outside the words; in histories without an old split it is one that was true somewhere else. It may misplace some languages
    told=proposed(); AG=dict(base=['b','s'],s480=['s480'])
    d=D2[I,J]/1000; Bd=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-Bd@np.linalg.pinv(Bd)
    def given(k,sd,parts,lv):
        r=np.random.default_rng(sd); g=told.copy(); w=np.argsort(r.random((N,V)),1)<(k if np.isscalar(k) else k)[...,None] if not np.isscalar(k) else np.argsort(np.argsort(r.random((N,V)),1),1)<k; g=g^w; S_=np.where(g[:,I]==g[:,J],1.,-1.); S_=S_-S_.mean(1,keepdims=True); o=[g*2.-1]
        for nm,ch in parts:
            a=get(nm).astype(np.float32).reshape(N,3,465)
            for c in ch: u=(a[:,c]@P)*S_/465**.5; o.append(u.sum(1)[:,None]*10); o.append(np.stack([(u*(d<t_)).sum(1) for t_ in(.3,.6,1.)],1)*10)
        for nm in lv:
            a=get(nm).astype(np.float32).reshape(N,3,31); a=a-a.mean(2,keepdims=True); gg=g*2.-1; gg=gg-gg.mean(1,keepdims=True); o.append((a*gg[:,None]).mean(2)*20)
        return np.concatenate(o,1).astype(np.float32)
    BB={'today':(np.c_[rate('b'),rate('s')],[('b',(0,)),('s',(0,))],[]),'today, ages, early leavers':(np.c_[rate('b'),rate('s'),rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl')],[('b',(0,1,2)),('s',(0,1,2))],['bl','sl']),'the same with 480 more slow words':(np.c_[rate('b'),rate('s'),rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl'),rate('s480',(0,1,2)),leave('sl480')],[('b',(0,1,2)),('s',(0,1,2)),('s480',(0,1,2))],['bl','sl','sl480'])}
    for nm,(X0,pt,lv) in BB.items():
        for lab,share in(('never met in teaching',0.),('met in teaching',.5)):
            r=np.random.default_rng(9); tp=(bur&~two)&(z[:,1].sum(1)>3)&(z[:,1].sum(1)<V-3); sw=tp&(r.random(N)<share); keep=told.copy(); base_told=told.copy(); tt=told.copy(); tt[sw]=z[sw,1]; ev=te[tp[te]]
            # judge: every burst-only history is asked about its own burst area; the others as before
            tt[ev]=z[ev,1]; told=tt; s=pairs(np.c_[X0,given(3,4,pt,lv)],two); told=keep; c=tell(f'{nm}; burst lines {lab}',s,'A',out); g=(~two&~bur)[te]; h=tp[te]; w=two[te]; yes=(c>L20); print('     over 20 to 1: true old line',yes[w].mean().round(3),'| no line, no burst',yes[g].mean().round(3),'| line traces a later burst',yes[h].mean().round(3),'| burst before 300 BCE',yes[h&(y[te,5]<12)].mean().round(3),'after',yes[h&(y[te,5]>=12)].mean().round(3),flush=True)
if MODE=='old':
    # a line proposed from outside the words; in histories without an old split it is one that was true somewhere else. It may misplace some languages
    told=proposed(); AG=dict(base=['b','s'],s480=['s480'])
    d=D2[I,J]/1000; Bd=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-Bd@np.linalg.pinv(Bd)
    def given(k,sd,parts,lv):
        r=np.random.default_rng(sd); g=told.copy(); w=np.argsort(r.random((N,V)),1)<(k if np.isscalar(k) else k)[...,None] if not np.isscalar(k) else np.argsort(np.argsort(r.random((N,V)),1),1)<k; g=g^w; S_=np.where(g[:,I]==g[:,J],1.,-1.); S_=S_-S_.mean(1,keepdims=True); o=[g*2.-1]
        for nm,ch in parts:
            a=get(nm).astype(np.float32).reshape(N,3,465)
            for c in ch: u=(a[:,c]@P)*S_/465**.5; o.append(u.sum(1)[:,None]*10); o.append(np.stack([(u*(d<t_)).sum(1) for t_ in(.3,.6,1.)],1)*10)
        for nm in lv:
            a=get(nm).astype(np.float32).reshape(N,3,31); a=a-a.mean(2,keepdims=True); gg=g*2.-1; gg=gg-gg.mean(1,keepdims=True); o.append((a*gg[:,None]).mean(2)*20)
        return np.concatenate(o,1).astype(np.float32)
    BB={'today':(np.c_[rate('b'),rate('s')],[('b',(0,)),('s',(0,))],[]),'today, ages, early leavers':(np.c_[rate('b'),rate('s'),rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl')],[('b',(0,1,2)),('s',(0,1,2))],['bl','sl']),'the same with 480 more slow words':(np.c_[rate('b'),rate('s'),rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl'),rate('s480',(0,1,2)),leave('sl480')],[('b',(0,1,2)),('s',(0,1,2)),('s480',(0,1,2))],['bl','sl','sl480'])}
    for nm,(X0,pt,lv) in BB.items():
        # the line proposed: the true old line; or, with only a burst, half the time the burst's own area; else a random one. Question: does this history hold a line older than 300 BCE?
        r=np.random.default_rng(9); tp=(bur&~two)&(z[:,1].sum(1)>3)&(z[:,1].sum(1)<V-3); sw=tp&(r.random(N)<.5); keep=told.copy(); told=told.copy(); told[sw]=z[sw,1]; late=(bur&~two&~oldb)[te]; none=(~two&~bur)[te]; ob=(oldb&~two)[te]
        for lab,X1 in(('no line proposed',X0),('line proposed, 3 of 31 wrong',np.c_[X0,given(3,4,pt,lv)])):
            c=tell(f'{nm}; {lab}',pairs(X1,TG['O']),'O',out); yes=c>L20; print('     over 20 to 1: old split',yes[two[te]].mean().round(3),'strong',yes[strong[te]].mean().round(3),'| burst before 300 BCE',yes[ob].mean().round(3),'| FALSE: later burst',yes[late].mean().round(4),'and when the line traces it',yes[late&sw[te]].mean().round(4),', nothing',yes[none].mean().round(4),'| clear no: nothing',(c<-L20)[none].mean().round(3),'later burst',(c<-L20)[late].mean().round(3),'| 3 to 1: split',(c>np.log(3))[two[te]].mean().round(3),'nothing or later burst',(c>np.log(3))[none|late].mean().round(3),flush=True)
        told=keep
if MODE=='stain':
    # worse age records: a share of the forms NOT marked old are marked old all the same (an old word that took on this meaning late), and some old marks are lost
    from numba import njit
    W=get('W')[:,:152]; O=np.unpackbits(np.concatenate([f['O'] for f in F])[q],axis=1)[:,:332*62].reshape(N,332,31,2)[:,:152].astype(bool)
    @njit(cache=True)
    def remark(seed,W,O,fa,lo,I,J):
        np.random.seed(seed); N_,n,V_,_=W.shape; P=len(I); o=np.zeros((N_,2,2,P),np.float32); g=np.zeros(64,np.int8)
        for h in range(N_):
            k=np.zeros((2,P))
            for w in range(n):
                g[:]=-1; s_=0 if w<93 else 1
                for v in range(V_):
                    for e in range(2):
                        a=W[h,w,v,e]
                        if a<64 and g[a]<0: t=O[h,w,v,e]; g[a]=(np.random.random()>=lo[h]) if t else (np.random.random()<fa[h])
                for p in range(P):
                    i,j=I[p],J[p]; a,b,c,d_=W[h,w,i,0],W[h,w,i,1],W[h,w,j,0],W[h,w,j,1]
                    if a==255 or c==255: continue
                    k[s_,p]+=1; x=(a==c) or (a==d_); y_=(b==c) or (b==d_); ga,gb,gc,gd=g[a]==1,g[b]==1,g[c]==1,g[d_]==1
                    if x or y_: o[h,s_,0,p]+=(x and ga) or (y_ and gb)
                    elif (ga or gb) and (gc or gd): o[h,s_,1,p]+=1
            for s_ in range(2):
                for p in range(P): o[h,s_,0,p]/=max(k[s_,p],1); o[h,s_,1,p]/=max(k[s_,p],1)
        return o
    R=np.random.default_rng(4); base=np.c_[rate('b'),rate('s')]; lv=np.c_[leave('bl'),leave('sl')]; none=(~two&~bur)[te]; late=(bur&~two&~oldb)[te]
    def go(nm,X):
        c=tell(nm,pairs(X,TG['O']),'O',out); yes=c>L20; print('     over 20 to 1: old split',yes[two[te]].mean().round(3),'strong',yes[strong[te]].mean().round(3),'| FALSE: later burst',yes[late].mean().round(4),', nothing',yes[none].mean().round(4),'| 3 to 1: split',(c>np.log(3))[two[te]].mean().round(3),'false',(c>np.log(3))[none|late].mean().round(3),flush=True)
    go('early leavers only',np.c_[base,lv])
    for nm,a,b in(('ages as assumed (about 5% late forms marked old)',0.,0.),('10-30% of late forms marked old',(.1,.3),.1),('30-50%',(.3,.5),.1),('50-70%',(.5,.7),.1),('anything from 0 to 70%, rate unknown',(0.,.7),.1)):
        fa=R.uniform(*a,N) if a else np.zeros(N); lo=R.uniform(0,2*b,N) if b else np.zeros(N); r=remark(1,W,O,fa,lo,I,J); X=np.concatenate([base]+[np.c_[r[:,s_,c_],con(r[:,s_,c_])] for s_ in(0,1) for c_ in(0,1)],1); go('ages only: '+nm,X)
        if a and a[0]>0: go('with leavers: '+nm,np.c_[X,lv])
if MODE=='cheap':
    from sklearn.linear_model import LogisticRegression as LR; from sklearn.ensemble import HistGradientBoostingClassifier as HG,ExtraTreesClassifier as ET; from sklearn.decomposition import PCA; from sklearn.svm import SVC
    base=np.c_[rate('b'),rate('s')]; full=np.c_[base,rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl')]
    for tg,X in(('A',base),('C',base),('O',full)):
        t=TG[tg]; sb=std(X); pc=PCA(80,random_state=0,svd_solver='randomized').fit(sb[tr]); Z_=pc.transform(sb); Z_=Z_/Z_[tr].std(0); S={}; S['present: network on averages']=pairs(X,t)
        S['simple linear rule']=LR(C=.0005,max_iter=300).fit(sb[tr],t[tr]).decision_function(sb[te]); S['boosted trees']=HG(max_iter=300,learning_rate=.05,max_leaf_nodes=12,l2_regularization=5).fit(Z_[tr],t[tr]).decision_function(Z_[te]); S['many random trees']=(lambda p:np.log((p+.002)/(1.002-p)))(ET(300,min_samples_leaf=4,n_jobs=2,random_state=0).fit(Z_[tr],t[tr]).predict_proba(Z_[te])[:,1]); S['nearest-shape kernel']=SVC(C=1.,gamma=.3/80,cache_size=1000).fit(Z_[tr],t[tr]).decision_function(Z_[te])
        for k,c in S.items(): tell(k,c,tg,out)
        tell('all together',sum((c-c.mean())/c.std() for c in S.values()),tg,out)
if MODE=='heavy':
    from former3 import Former; W,O=maps(152); WT=torch.tensor(W).to(DEV); OT=torch.tensor(O).to(DEV); base=np.c_[rate('b'),rate('s')]; full=np.c_[base,rate('b',(1,2)),rate('s',(1,2))]
    for tg,X,o in(('O',full,OT),('A',base,torch.zeros_like(OT))):
        Q=ten(std(X))
        for NL in((4000,12000) if tg=='O' else (12000,)):
            a=pairs(X,TG[tg]); tell(f'present, {NL} histories',a,tg,out); b=teach(Former(Q.shape[1],D2,TYPE[:152],words=(40,40)),[Q,WT,o],TG[tg],0,ep=8,bs=48,lr=1e-3,batch=48); tell(f'transformer, {NL} histories',b,tg,out); tell(f'both together, {NL}',a+b,tg,out)
if MODE=='nob':
    # worse age records: a share of the forms NOT marked old are marked old all the same (an old word that took on this meaning late), and some old marks are lost
    from numba import njit
    W=get('W')[:,:152]; O=np.unpackbits(np.concatenate([f['O'] for f in F])[q],axis=1)[:,:332*62].reshape(N,332,31,2)[:,:152].astype(bool)
    @njit(cache=True)
    def remark(seed,W,O,fa,lo,I,J):
        np.random.seed(seed); N_,n,V_,_=W.shape; P=len(I); o=np.zeros((N_,2,2,P),np.float32); g=np.zeros(64,np.int8)
        for h in range(N_):
            k=np.zeros((2,P))
            for w in range(n):
                g[:]=-1; s_=0 if w<93 else 1
                for v in range(V_):
                    for e in range(2):
                        a=W[h,w,v,e]
                        if a<64 and g[a]<0: t=O[h,w,v,e]; g[a]=(np.random.random()>=lo[h]) if t else (np.random.random()<fa[h])
                for p in range(P):
                    i,j=I[p],J[p]; a,b,c,d_=W[h,w,i,0],W[h,w,i,1],W[h,w,j,0],W[h,w,j,1]
                    if a==255 or c==255: continue
                    k[s_,p]+=1; x=(a==c) or (a==d_); y_=(b==c) or (b==d_); ga,gb,gc,gd=g[a]==1,g[b]==1,g[c]==1,g[d_]==1
                    if x or y_: o[h,s_,0,p]+=(x and ga) or (y_ and gb)
                    elif (ga or gb) and (gc or gd): o[h,s_,1,p]+=1
            for s_ in range(2):
                for p in range(P): o[h,s_,0,p]/=max(k[s_,p],1); o[h,s_,1,p]/=max(k[s_,p],1)
        return o
    # a line proposed from outside the words; in histories without an old split it is one that was true somewhere else. It may misplace some languages
    told=proposed(); AG=dict(base=['b','s'],s480=['s480'])
    d=D2[I,J]/1000; Bd=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-Bd@np.linalg.pinv(Bd)
    def given(k,sd,parts,lv):
        r=np.random.default_rng(sd); g=told.copy(); w=np.argsort(r.random((N,V)),1)<(k if np.isscalar(k) else k)[...,None] if not np.isscalar(k) else np.argsort(np.argsort(r.random((N,V)),1),1)<k; g=g^w; S_=np.where(g[:,I]==g[:,J],1.,-1.); S_=S_-S_.mean(1,keepdims=True); o=[g*2.-1]
        for nm,ch in parts:
            a=get(nm).astype(np.float32).reshape(N,3,465)
            for c in ch: u=(a[:,c]@P)*S_/465**.5; o.append(u.sum(1)[:,None]*10); o.append(np.stack([(u*(d<t_)).sum(1) for t_ in(.3,.6,1.)],1)*10)
        for nm in lv:
            a=get(nm).astype(np.float32).reshape(N,3,31); a=a-a.mean(2,keepdims=True); gg=g*2.-1; gg=gg-gg.mean(1,keepdims=True); o.append((a*gg[:,None]).mean(2)*20)
        return np.concatenate(o,1).astype(np.float32)
    R=np.random.default_rng(4); base=np.c_[rate('b'),rate('s')]; lv=np.c_[leave('bl'),leave('sl')]; ag=np.c_[rate('b',(1,2)),rate('s',(1,2))]
    def go(nm,X):
        c=tell(nm,pairs(X,two),'A',out); w=two[te]; yes=c>L20; B_=np.random.default_rng(1); v=yes[w]; lo,hi=np.quantile([v[B_.integers(len(v),size=len(v))].mean() for _ in range(500)],[.025,.975]); print(f'     REAL SPLIT at 20 to 1: {v.mean():.1%} ({lo:.1%}-{hi:.1%}), strong {yes[strong[te]].mean():.1%}, at 3 to 1 {(c>np.log(3))[w].mean():.1%} | NO SPLIT: false yes {yes[~w].mean():.2%}, at 3 to 1 {(c>np.log(3))[~w].mean():.1%}, clear no {(c<-L20)[~w].mean():.1%}',flush=True)
    go('today (as in the real run)',base); go('+ early leavers',np.c_[base,lv]); go('+ ages, good records',np.c_[base,ag]); go('+ ages good, leavers',np.c_[base,ag,lv])
    r=remark(1,W,O,R.uniform(.3,.5,N),R.uniform(0,.2,N),I,J); bad=np.concatenate([np.c_[r[:,s_,c_],con(r[:,s_,c_])] for s_ in(0,1) for c_ in(0,1)],1); go('+ ages with 30-50% wrong, leavers',np.c_[base,bad,lv])
    go('+ 20 very slow items',np.c_[base,rate('v20')]); go('+ 120 very slow items',np.c_[base,rate('v120')]); go('+ 480 slow words',np.c_[base,rate('s480')]); go('+ 480 slow, ages, leavers',np.c_[base,ag,lv,rate('s480'),rate('s480',(1,2)),leave('sl480')])
    for k in(0,3,6): go(f'line given, {k} wrong',np.c_[base,given(k,k+1,[('b',(0,)),('s',(0,))],[])])
    go('line given, 3 wrong, ages good, leavers',np.c_[base,ag,lv,given(3,4,[('b',(0,1,2)),('s',(0,1,2))],['bl','sl'])])
    u_=given(3,4,[('b',(0,)),('s',(0,))],['bl','sl']); go('line given, 3 wrong, ages 30-50% wrong, leavers',np.c_[base,bad,lv,u_])
if MODE in('nob2','oldplus'):
    # a line proposed from outside the words; in histories without an old split it is one that was true somewhere else. It may misplace some languages
    told=proposed(); AG=dict(base=['b','s'],s480=['s480'])
    d=D2[I,J]/1000; Bd=np.c_[np.ones(465),d,d**2,np.exp(-d/.3)]; P=np.eye(465)-Bd@np.linalg.pinv(Bd)
    def given(k,sd,parts,lv):
        r=np.random.default_rng(sd); g=told.copy(); w=np.argsort(r.random((N,V)),1)<(k if np.isscalar(k) else k)[...,None] if not np.isscalar(k) else np.argsort(np.argsort(r.random((N,V)),1),1)<k; g=g^w; S_=np.where(g[:,I]==g[:,J],1.,-1.); S_=S_-S_.mean(1,keepdims=True); o=[g*2.-1]
        for nm,ch in parts:
            a=get(nm).astype(np.float32).reshape(N,3,465)
            for c in ch: u=(a[:,c]@P)*S_/465**.5; o.append(u.sum(1)[:,None]*10); o.append(np.stack([(u*(d<t_)).sum(1) for t_ in(.3,.6,1.)],1)*10)
        for nm in lv:
            a=get(nm).astype(np.float32).reshape(N,3,31); a=a-a.mean(2,keepdims=True); gg=g*2.-1; gg=gg-gg.mean(1,keepdims=True); o.append((a*gg[:,None]).mean(2)*20)
        return np.concatenate(o,1).astype(np.float32)
    base=np.c_[rate('b'),rate('s')]; T_='A' if MODE=='nob2' else 'O'; r=np.random.default_rng(9); tp=(bur&~two)&(z[:,1].sum(1)>3)&(z[:,1].sum(1)<V-3); sw=tp&(r.random(N)<.5); told[sw]=z[sw,1]; neg=~TG[T_][te]; lt=(bur&~two&~oldb)[te]
    def go(nm,X):
        c=tell(nm,pairs(X,TG[T_]),T_,out); yes=c>L20; print(f'     {nm}: REAL SPLIT at 20 to 1: {yes[two[te]].mean():.1%}, strong {yes[strong[te]].mean():.1%}, at 3 to 1 {(c>np.log(3))[two[te]].mean():.1%} | false yes {yes[neg].mean():.2%}, later burst {yes[lt].mean() if lt.any() else 0:.2%}, at 3 to 1 {(c>np.log(3))[neg].mean():.1%}, clear no {(c<-L20)[neg].mean():.1%}',flush=True)
    G3=lambda parts,lv:given(3,4,parts,lv); ags=[('b',(0,1,2)),('s',(0,1,2))]; full=np.c_[base,rate('b',(1,2)),rate('s',(1,2)),leave('bl'),leave('sl')]; X0=base if MODE=='nob2' else full; p0=[('b',(0,)),('s',(0,))] if MODE=='nob2' else ags; l0=[] if MODE=='nob2' else ['bl','sl']
    vs=lambda k:rate(k) if MODE=='nob2' else rate(k,(0,1,2)); vp=lambda k:(k,(0,)) if MODE=='nob2' else (k,(0,1,2))
    go('20 very slow',np.c_[X0,vs('v20')]); go('120 very slow',np.c_[X0,vs('v120')]); go('20 very slow, line 3 wrong',np.c_[X0,vs('v20'),G3(p0+[vp('v20')],l0)]); go('120 very slow, line 3 wrong',np.c_[X0,vs('v120'),G3(p0+[vp('v120')],l0)]); go('120 very slow, 480 slow, line 3 wrong',np.c_[X0,vs('v120'),vs('s480'),G3(p0+[vp('v120'),vp('s480')],l0)])
if MODE=='former':
    from former2 import Former; base=np.c_[rate('b'),rate('s')]; W,O=maps(152); WT=torch.tensor(W).to(DEV); OT=torch.tensor(O).to(DEV); Q=ten(std(base)); none=torch.zeros_like(OT)
    for tg in('A',):
        S=[pairs(base,TG[tg])]; tell('present: network on averages',S[0],tg,out)
        for nm,o in(('full transformer, words only',none),('full transformer, with ages',OT)): S.append(np.mean([teach(Former(Q.shape[1],D2,TYPE[:152]),[Q,WT,o],TG[tg],i,ep=8,bs=48,lr=8e-4) for i in range(2)],0)); tell(nm,S[-1],tg,out)
        tell('averages and transformer (words only) together',S[0]+S[1],tg,out)
if MODE in('methods','evidence','line','former','trap','old','stain','cheap','heavy','nob','nob2','oldplus'): pd.DataFrame(out).round(4).to_csv(f'{HERE}/../{MODE}.csv',index=False)
