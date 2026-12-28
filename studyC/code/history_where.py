"""Where does the line run, and which words carry it? Two ways, judged on invented two-migration histories whose line is known.
equation: borders fitted to the border words, then every meaning is a mixture of 'started with this line' and 'did not', for 160 lines.   network: taught to say which pairs of languages were on different sides.
history_where.py judge N      history_where.py freeze NETS  -> data/frozen_line.pt, judged on histories that match the real border words closely (results/frozen_line.csv)"""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch,multiprocessing as mp; D=torch.float64
def bits(W):
    """152 x 31 x 2 words -> share a word?, both known? for the 465 pairs"""
    from history_real import iu; a,b=W[:,iu[0]],W[:,iu[1]]; return ((a[...,0]==b[...,0])|(a[...,0]==b[...,1])|(a[...,1]==b[...,0])|(a[...,1]==b[...,1])),(a[...,0]!=255)&(b[...,0]!=255)
def equation(W,c=25.,it=80):
    torch.set_num_threads(1); import two_models as M,trace_exact as X; from trace_model import EA,V; from history_real import iu; from history_worlds import Z; E,K=bits(W); E=E&K; nb=93; n,s=torch.tensor(K[:nb].sum(0).astype(float)),torch.tensor(E[:nb].sum(0).astype(float)); B0=(Z[:,:,None]!=Z[:,None]).astype(float)
    q=torch.zeros(len(EA),dtype=D,requires_grad=True); b=torch.zeros(6,dtype=D,requires_grad=True); o=torch.optim.Adam([q,b],.12); seen=lambda P,b:(lambda hi,lo:lo+(hi-lo)*P)(torch.sigmoid(2.5+b[4]),.2*torch.sigmoid(b[5]-1)) # some answers differ or agree by accident
    for _ in range(it):
        o.zero_grad(); P=seen(X.grow(M.Crates(q,b),torch.exp(-.6+.45*b[3]),n=6)[0][iu],b).clamp(1e-4,1-1e-4); f=-(s*torch.log(P)+(n-s)*torch.log(1-P)).sum()/8+.5*(q**2).sum()+.5*(b**2).sum(); f.backward(); o.step()
    q,b=q.detach(),b.detach(); C=M.Crates(q,b); L=float(torch.exp(-.6+.45*b[3])); e,k=torch.tensor(E.astype(float)),torch.tensor(K.astype(float)); g=lambda P:(lambda P:e@torch.log(P).T+(k-e)@torch.log(1-P).T)(seen(P,b).clamp(2e-3,1-2e-3)); l0=[];l1=[]
    for r in (.12,.3,.6,1.2): A,Bz=X.grow(C,L*r,B0,n=6); l0.append(g(A[iu][None])[:,0]); l1.append(g((A[None]-Bz)[:,iu[0],iu[1]]))
    a=torch.logsumexp(torch.stack(l0,1)/c,1)-np.log(4); z=torch.logsumexp(torch.stack(l1,1)/c,1)-np.log(4); T=(.1,.25,.45,.65,.85); S=torch.stack([torch.logaddexp(np.log(1-t)+a[:,None],np.log(t)+z).sum(0) for t in T]); p=torch.softmax(S.flatten(),0).reshape(S.shape) # share x line
    side=(p.sum(0)@torch.tensor(B0[:,iu[0],iu[1]])).numpy(); w=sum(p[i]@torch.sigmoid(np.log(t/(1-t))+z-a[:,None]).T for i,t in enumerate(T)).numpy(); return float(torch.logsumexp(S.flatten(),0)-np.log(S.numel())-a.sum()),side,w
def _e(W): return equation(W)
def carry(W,side):
    """how clearly each meaning follows the line: agreement within the sides minus agreement across"""
    E,K=bits(W); a=(E&K)@(1-side)/np.maximum(K@(1-side),1e-9); b=(E&K)@side/np.maximum(K@side,1e-9); return a-b
def closeness(side,z):
    """share of languages put on the right side, for the listed line that fits best what the method says"""
    from history_real import iu; from history_worlds import Z; B=Z[:,iu[0]]!=Z[:,iu[1]]; f=B@np.log(np.clip(side,1e-3,1))+(~B)@np.log(np.clip(1-side,1e-3,1)); b=Z[f.argmax()]; m=(b==z).mean(); return max(m,1-m)
def auc(s,y): r=pd.Series(s).rank().values; n=y.sum(); return (r[y].sum()-n*(n+1)/2)/(n*(~y).sum()) if 0<n<len(y) else np.nan
def load(lo,hi,most,big=.3):
    import history_words as H; W,y,Z,S=H.load(lo,hi,most,'WyZS','w5'); m=(y[:,2]>big)&(y[:,15]<=.3); return W[m],y[m],Z[m],S[m]
def table(nm,side,w,Z,S,y):
    o=np.array([(closeness(a,z),auc(c[93:],s[93:]),auc(c[:93],s[:93]),s[93:][np.argsort(-c[93:])[:10]].mean(),s[93:].mean()) for a,c,z,s in zip(side,w,Z,S)]); r=[]
    for a,b in ((.3,.5),(.5,.7),(.7,.91)): m=(y[:,2]>a)&(y[:,2]<=b); r.append(dict(method=nm,share=f'{a}-{b}',histories=m.sum(),languages_on_right_side=o[m,0].mean(),test_words_ranked=np.nanmean(o[m,1]),border_words_ranked=np.nanmean(o[m,2]),top10_really_carry=o[m,3].mean(),any_word_carries=o[m,4].mean()))
    return r
def shape(n): from torch import nn; return nn.Sequential(nn.Linear(n,384),nn.GELU(),nn.Dropout(.4),nn.Linear(384,256),nn.GELU(),nn.Dropout(.3),nn.Linear(256,465))
def sides(S,X):
    """frozen networks -> for each pair of languages, how likely they were on different sides"""
    import history_words as H; o=[]
    for s in S:
        m=shape(len(s['mu'])).to(H.DEV); m.load_state_dict(s['w']); m.eval()
        with torch.no_grad(): o.append(torch.sigmoid(m(torch.tensor((H.feats(X)-s['mu'])/s['sd']).to(H.DEV))).cpu().numpy())
    return np.mean(o,0)
def teach(X,Z,seed,ep=14,bs=256,keep=False):
    """a network that says, for each pair of languages, how likely they were on different sides"""
    import history_words as H; from torch import nn; from history_real import iu; torch.manual_seed(seed); Q=H.feats(X); mu,sd=Q.mean(0),Q.std(0)+1e-6; Q=torch.tensor((Q-mu)/sd).to(H.DEV); Y=torch.tensor((Z[:,iu[0]]!=Z[:,iu[1]]).astype(np.float32)).to(H.DEV); m=shape(Q.shape[1]).to(H.DEV); o=torch.optim.AdamW(m.parameters(),1e-3,weight_decay=3e-2); sch=torch.optim.lr_scheduler.OneCycleLR(o,2e-3,total_steps=ep*(len(Q)//bs+1)); L=nn.BCEWithLogitsLoss()
    for e in range(ep):
        for i in torch.randperm(len(Q)).to(H.DEV).split(bs): o.zero_grad(); L(m(Q[i]),Y[i]).backward(); o.step(); sch.step()
    m.eval()
    if keep: return dict(w={q:w.detach().cpu().clone() for q,w in m.state_dict().items()},mu=mu,sd=sd,n=len(X))
    def f(X):
        with torch.no_grad(): return torch.sigmoid(m(torch.tensor((H.feats(X)-mu)/sd).to(H.DEV))).cpu().numpy()
    return f
if __name__=='__main__' and sys.argv[1]=='freeze':
    import history_words as H; t0=time.time(); X,y,Z=H.load(1_020_000,2_000_000,keys='XyZ',kind='w5'); m=(y[:,1]==1)&(y[:,15]<=.3); S=[teach(X[m],Z[m],s,keep=True) for s in range(int(sys.argv[2]))]; torch.save(S,'data/frozen_line.pt'); print(m.sum(),'two-migration histories taught,',round(time.time()-t0),'s'); X,y,Z=H.load(2_002_000,3_000_000,keys='XyZ',kind='w5'); m=(y[:,1]==1)&(y[:,15]<=.3); X,y,Z=X[m],y[m],Z[m]; a=sides(S,X); import history_frozen as F; s=F.score(torch.load(F.OUT,weights_only=False),X); g=np.random.default_rng(0); from history_worlds import Z as Z0; from history_real import iu; T=Z[:,iu[0]]!=Z[:,iu[1]]; ok=np.array([closeness(q,z) for q,z in zip(a,Z)]); rnd=np.array([(lambda v:max(v,1-v))((Z0[g.integers(160)]==z).mean()) for z in Z]); o=[]
    for nm,q in (('all',s>-99),('share .1-.3',y[:,2]<.3),('share .3-.5',(y[:,2]>=.3)&(y[:,2]<.5)),('share .5-.7',(y[:,2]>=.5)&(y[:,2]<.7)),('share .7-.9',y[:,2]>=.7),('odds over 20 to 1',s>np.log(20)),('odds under 3 to 1',s<np.log(3))): o.append(dict(which=nm,histories=q.sum(),languages_on_right_side=ok[q].mean(),worst_tenth=np.quantile(ok[q],.1),random_line=rnd[q].mean()))
    o=pd.DataFrame(o).round(3); o.to_csv('results/frozen_line.csv',index=False); print(o.to_string(index=False)); b=pd.cut(a.ravel(),[0,.1,.25,.5,.75,.9,1]); print(pd.DataFrame(dict(b=b,t=T.ravel(),p=a.ravel())).groupby('b',observed=True).agg(pairs=('t','size'),really_apart=('t','mean'),said=('p','mean')).round(3))
elif __name__=='__main__':
    t0=time.time(); g=np.random.default_rng(0); from history_worlds import Z as Z0
    W,y,Z,S=load(1_020_000,1_040_000,int(sys.argv[2]) if len(sys.argv)>2 else 600); print(len(W),'two-migration histories'); 
    with mp.Pool(int(os.environ.get('CORES','2'))) as p: r=p.map(_e,list(W),chunksize=2)
    import history_words as H; from history_real import rates,iu; A,ya,Za=H.load(1_040_000,1_900_000,keys='XyZ',kind='w5'); m=ya[:,1]==1; F=[teach(A[m],Za[m],s) for s in range(3)]; X0,y0=H.load(1_020_000,1_040_000,int(sys.argv[2]) if len(sys.argv)>2 else 600,'Xy','w5'); X0=X0[(y0[:,2]>.3)&(y0[:,15]<=.3)]; ns=np.mean([f(X0) for f in F],0); print(m.sum(),'histories taught the network'); nw=np.array([carry(a,b) for a,b in zip(W,ns)])
    side,w=np.array([x[1] for x in r]),np.array([x[2] for x in r]); T=table('equation',side,w,Z,S,y)+table('network',ns,nw,Z,S,y)+table('network line, equation words',ns,w,Z,S,y)+table('line guessed at random',[(lambda b:np.clip((b[np.triu_indices(31,1)[0]]!=b[np.triu_indices(31,1)[1]]).astype(float),.01,.99))(Z0[g.integers(160)]) for _ in W],g.random(w.shape),Z,S,y)+table('true line known',Z[:,np.triu_indices(31,1)[0]]!=Z[:,np.triu_indices(31,1)[1]],np.array([carry(a,(z[np.triu_indices(31,1)[0]]!=z[np.triu_indices(31,1)[1]]).astype(float)) for a,z in zip(W,Z)]),Z,S,y); pd.DataFrame(T).round(3).to_csv('results/history_where.csv',index=False); print(pd.DataFrame(T).round(2).to_string(index=False)); print(round(time.time()-t0),'s')
