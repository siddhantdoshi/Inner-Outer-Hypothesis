"""Do outside scores predict which borders late words fail to cross? Rules L1-L9 of note 16. Always run with GRAPH=areas.
Usage: border_late.py scores -> results/border_late_scores.csv (four scores for 75 borders)
       border_late.py real   -> results/border_late_real.txt
       border_late.py null KIND FIRST LAST  -> one line per invented set (KIND: equal, random, smooth, follow, wall)"""
import sys,os; os.environ.setdefault('NODES','results/list_nodes.csv'); os.environ['GRAPH']='areas'; sys.path.insert(0,'code'); import numpy as np,pandas as pd,pickle; from bayes_model import L,E,V,EA; NM=list(L.Name)
if 'scores' not in sys.argv: # worker processes cannot be forked once torch is loaded, so the scores are computed without it and the invented sets run as separate commands
    import torch,bayes_masked as K; from bayes_borders import BB,HH,G,logZ; NB,NH=len(torch.unique(BB)),len(torch.unique(HH))
MID=['Braj','Kannauji','Bundeli','Awadhi','Bagheli','Bhojpuri','Magahi','Maithili','Sadri','Malvi','Nimadi','Marwari','Dhundari','Hindi-Urdu','Haryanvi','Chhattisgarhi']; F4=['same_state','distance','climb','empty']; SIGN=np.array([1,-1,-1,1])
def scores():
    import border_terrain as T,border_people as P,multiprocessing as mp; T.z,T.la,T.lo,sea=T.land(); T.H,T.W=T.z.shape; H,W=T.H,T.W; T.G,T.dx,T.dy=T.graph(T.z,T.la,T.lo,sea); T.PT=[int(np.abs(T.la-a).argmin()*W+np.abs(T.lo-b).argmin()) for a,b in zip(L.lat,L.lon)]; R={}
    with mp.get_context('fork').Pool(5) as Q:
        for o in Q.imap_unordered(T.walk,range(V)): R.update(o)
    def climb(i,j): h,k,r=R[i,j]; z=np.where(sea,0,T.z).ravel()[r]; return np.abs(np.diff(z)).sum()/2/k*100
    g,Y,X,A,geo,pop,_=P.load(); q=P.xyz(Y,X); ix=[np.flatnonzero(g==i) for i in range(V)]; rn=np.random.default_rng(0); d=[]
    for i,j in E: a,b=[ix[k] if len(ix[k])<700 else rn.choice(ix[k],700,replace=False) for k in (i,j)]; d.append((2*6371*np.arcsin(np.sqrt(((q[a][:,None]-q[b][None])**2).sum(-1))/2/6371)).mean())
    s=pd.read_csv('results/border_states_areas.csv'); assert [(NM[i],NM[j]) for i,j in E]==list(zip(s.a,s.b)); pp=pd.read_csv('results/border_people_areas.csv'); e=pp[pp.period=='1525-1750'].set_index(['a','b']).empty_border
    t=pd.DataFrame(dict(a=s.a,b=s.b,same_state=s[['1200-1525','1525-1750','1750-1900']].mean(axis=1).round(3),distance_km=np.round(d),climb_per_100km=[round((climb(i,j)+climb(j,i))/2) for i,j in E],empty_border=[e[NM[i],NM[j]] for i,j in E])); t.to_csv('results/border_late_scores.csv',index=False); print(t.describe().round(2)); print('missing:',t.isna().sum().to_dict()); print(t.iloc[:,2:].corr(method='spearman').round(2))
def Z():
    t=pd.read_csv('results/border_late_scores.csv'); z=np.c_[t.same_state,np.log(t.distance_km),np.log(t.climb_per_100km),np.log(t.empty_border)]; return (z-z.mean(0))/z.std(0)
def wall(): m=np.isin(NM,MID); w=(m[EA[:,0]]!=m[EA[:,1]]).astype(float)[:,None]; return -(w-w.mean())
def words(which='all'):
    t=pd.read_csv('results/late_words.csv'); t=t if which=='all' else t[t.set==which]; x=t[NM].values.astype(int); return (x==1).astype(int),(x>=0).astype(int),list(t.word)
class Fit:
    """maps X with known cells M; reuse for several sets of predictors"""
    def __init__(s,X,M): s.X,s.M=X*M,M; s.fill=K.direct(X*M,M); s.base=None
    def run(s,z=None,sd=.5,steps=14,full=False):
        k=0 if z is None else z.shape[1]; w=torch.zeros(k,dtype=torch.double,requires_grad=True); wb=torch.zeros(NB,dtype=torch.double,requires_grad=True); wh=torch.zeros(NH,dtype=torch.double,requires_grad=True); T=None if z is None else torch.tensor(z).double(); one=torch.ones(len(EA),dtype=torch.double)
        if s.base is not None: wb.data=s.base[0].clone(); wh.data=s.base[1].clone()
        if k==0 or s.base is None: c1=s.fill(one)-logZ(one)[None]
        def ll(): c=c1 if k==0 else s.fill(torch.exp(T@w))-logZ(torch.exp(T@w))[None]; return torch.logsumexp(c+(torch.log_softmax(wb,0)[:,None]+torch.log_softmax(wh,0)[None]).reshape(-1)[None],1)
        pen=lambda:(w**2).sum()/(2*sd**2)-torch.log_softmax(wb,0).sum()-torch.log_softmax(wh,0).sum(); P=[wb,wh]+([w] if k else []); opt=torch.optim.LBFGS(P,lr=1,max_iter=60 if k==0 else steps,line_search_fn='strong_wolfe',tolerance_change=1e-5)
        def f(): opt.zero_grad(); l=-ll().sum()+pen(); l.backward(); return l
        opt.step(f)
        with torch.no_grad():
            v=float(-ll().sum()+pen()); 
            if k==0: s.base=(wb.detach().clone(),wh.detach().clone()); s.v0=v; s.Q=torch.softmax(c1+(torch.log_softmax(wb,0)[:,None]+torch.log_softmax(wh,0)[None]).reshape(-1)[None],1).numpy()
            return ((s.v0-v)/np.log(10),w.detach().numpy().copy(),ll().numpy()/np.log(10)) if s.base is not None else None
def predictors():
    z=Z(); P={'four':z}; P.update({n:z[:,[k]] for k,n in enumerate(F4)}); P['wall']=wall(); j=np.log(pd.read_csv('results/border_late_ease_A.csv').ease.values)[:,None]; P['list_A']=(j-j.mean())/j.std(); return P
def invent(X,M,Q,J,seed,anneal=6000,steps=9000):
    """one invented set of maps with borders J: same count of 'has it' among known cells, same gaps (swap sampler of real_test.worlds)"""
    R=np.random.default_rng(seed); C=len(X); g=np.array([R.choice(G,p=q/q.sum()) for q in Q]); b=BB.numpy()[g]; h=HH.numpy()[g]; W=np.zeros((V,V)); W[EA[:,0],EA[:,1]]=J; W=W+W.T; r=np.arange(C); nk=M.sum(1); od=np.argsort(-M,1,kind='stable'); x=np.zeros((C,V)); k=(X*M).sum(1)
    for c in range(C): x[c,R.choice(od[c,:nk[c]],k[c],replace=False)]=1
    un=np.flatnonzero(nk<V)
    for t in range(anneal+steps):
        bt=b*min(1,t/anneal); i=od[r,(R.random(C)*nk).astype(int)]; j=od[r,(R.random(C)*nk).astype(int)]; q=np.flatnonzero(x[r,i]>x[r,j]); iq,jq=i[q],j[q]; s=2*x[q]-1; d=-bt[q]*(((W[iq]-W[jq])*s).sum(1)+2*W[iq,jq]); a=q[np.log(R.random(len(q)))<d]; x[a,i[a]]=0; x[a,j[a]]=1
        if t%3==0 and len(un): p=od[un,(nk[un]+R.random(len(un))*(V-nk[un])).astype(int)]; s=2*x[un]-1; l=h[un]+bt[un]*(W[p]*s).sum(1); x[un,p]=R.random(len(un))<1/(1+np.exp(-l))
    return x.astype(int)
def borders(kind,seed,sd=.5):
    R=np.random.default_rng(10**6+seed); n=len(EA)
    if kind=='equal': return np.ones(n)
    if kind=='random': return np.exp(R.normal(0,sd,n))
    if kind=='smooth': P=np.c_[L.lon*.906,L.lat]*111; m=(P[EA[:,0]]+P[EA[:,1]])/2; D=np.sqrt(((m[:,None]-m[None])**2).sum(-1)); return np.exp(sd*np.linalg.cholesky(np.exp(-D/400)+1e-6*np.eye(n))@R.normal(size=n))
    if kind=='follow': a=Z()@SIGN; return np.exp(sd*(a-a.mean())/a.std())
    if kind=='wall': a=wall()[:,0]; return np.exp(sd*a/a.std())
def one(a):
    kind,seed,which=a; X,M,_=words(which); f=Fit(X,M); f.run(); Y=invent(X,M,f.Q,borders(kind,seed),seed); g=Fit(Y,M); g.run(); o=[kind,which,seed]
    for n,z in predictors().items(): v,w,_=g.run(z); o+=[round(v,4)]+([round(float(q),3) for q in w])
    return o
if __name__=='__main__':
    m=sys.argv[1]
    if m=='scores': scores()
    if m=='easeA': import real_test as T; X,M=T.data('A')[:2]; O,J=K.ordinary(X,M); pd.DataFrame(dict(a=[NM[i] for i,j in E],b=[NM[j] for i,j in E],ease=J.round(4))).to_csv('results/border_late_ease_A.csv',index=False)
    if m=='real':
        for w in ('all','Grierson','modern'):
            X,M,n=words(w); f=Fit(X,M); f.run()
            for k,z in predictors().items(): v,q,l=f.run(z,steps=60); print('real',w,k,round(v,4),*[round(float(a),3) for a in q],flush=True)
    if m=='null':
        for k in sys.argv[2].split(','):
            for s in range(int(sys.argv[3]),int(sys.argv[4])): print(*one((k,s,os.environ.get('SET','all'))),flush=True)
