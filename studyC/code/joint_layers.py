"""Genes and archaeology for an invented history of joint_words.py: same arrivals, kingdoms, borders and languages, stepped together from 2500 BCE (note 29).
Genes are dye in water: arrivals pour it in, marriage spreads it, walls only slow it. Customs are copied between neighbours and carried by arrivals.
joint_layers.py make TAG FILE..   -> data/jl_TAG_FILE.npz: the whole outcome of every history. What of it is seen, all or only what has been dug and sampled, is decided in joint_learn.py
K2 figures, listed before they were compared. Genes, at the places of the real groups: average steppe share of high, middle/low and tribal groups; fall-off of the steppe share per 1,000 km from the north-west; scatter left after class and distance; average share of older Indian ancestry and its fall-off.
Archaeology, where real digs exist: average share of traits found; likeness of neighbouring areas; likeness of areas over 1,000 km apart; likeness of one period to the next; share of cells that are all-or-nothing."""
import sys,os,time; A_=sys.argv[:]; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
from numba import njit
import history_v2 as N,genes_jump as J; from history_real import V,EA,NM,D2; from combine_data import GEN,LA,LO
T0=-2500; NS=45; NW=J.km(LA,LO,33.,72.).astype(float); iu=np.triu_indices(V,1); DE=D2[EA[:,0],EA[:,1]]
WEST=np.isin(np.arange(V),[NM.index(x) for x in 'Sindhi Kutchi Gujarati Braj Kannauji Haryanvi Hindi-Urdu Punjabi Lahnda Dogri Awadhi Bundeli Marwari Dhundari Malvi'.split()])
TR='P1 P2 P3 P4 P5 P6 P7 P8 B1 B2 B3 B4 B5 M1 M2 M9 A1 A3 C1 C2 C3 H1 H2 H3'.split(); KT=len(TR); SEEN=np.array([dict(P=.65,B=.78,M=.83,A=.5,C=.72,H=.78)[t[0]] for t in TR]) # how often a dig reports a trait that is there
PER=[(0,5),(5,9),(9,13),(13,17),(17,21),(21,25)]; YB=11 # male lines: three sub-branches brought by arrivals, then eight others
CLS=dict(high=0,middle=1,low=1,other=1,unknown=1,tribal=2); gs=GEN['side']; gc=np.array([CLS[c] for c in GEN['d'].cls]); far=NW[gs]/1000; AREA=D2+1e9*np.eye(V)
L_=lambda R,a,b:float(np.exp(R.uniform(np.log(a),np.log(b))))
_gp={}
def smooth(R,n,reach):
    """n random maps that change gradually over about `reach` km"""
    r=max(round(reach,-2),100)
    if r not in _gp:
        M=np.exp(-(D2/r)**1.5)
        for j in(1e-6,1e-3,1e-2,.05):
            try: _gp[r]=np.linalg.cholesky(M+j*np.eye(V)); break
            except np.linalg.LinAlgError: pass
    return _gp[r]@R.standard_normal((V,n))
def unpack(f,i): return {k:f[k][i] for k in('X','y','z','wz','kz','kn','u','A','when1','when2')}
def shared(R,w,more=1.,rho=None):
    """everything that genes and customs have in common with words: who arrived when and where, kingdoms, and how closely marriage and trade follow the borders of the words"""
    y=w['y']; story=int(y[1]); same=R.random()<.75 or story in(2,5); s=dict(story=story,t1=float(y[6]),t2=float(y[7]),T=float(y[10]),z=w['z'] if same else ~w['z'],same=same,when1=w['when1'].astype(float),when2=w['when2'].astype(float)); # three times in four the newcomers settle where the new words are, otherwise on the other side
    s['rho']=rho=R.uniform(0,.95) if rho is None else rho; s['carry']=R.uniform(0,.5,2) # L9, L10
    s['link']=[rho+(1-rho)*c for c in s['carry']]; s['edge']=[l*w['u']+np.sqrt(1-l*l)*R.standard_normal(len(EA)) for l in s['link']]; K=[(w['kz'][i],*w['kn'][i][:3]) for i in range(len(w['kz'])) if w['kn'][i][3]>0]
    s['kings']=[(z,int(a)+10,int(l),[(b if R.random()<k else -R.uniform(0,2.))*1.15 for k in s['link']]) for z,a,l,b in K]
    def area():
        u=R.random()
        if K and u<.3: return K[R.integers(len(K))][0]
        if y[4]>0 and u<.5: return w['wz']
        z=N.line(R,{})[0]; return z if R.random()<.5 else ~z
    s['moves']=[dict(z=area(),when=R.uniform(-1500,1500),f=L_(R,.02,.8),out=R.random()<.5) for _ in range(R.poisson(.8*more))]; s['regions']=[(area(),R.uniform(-2000,-200)) for _ in range(R.poisson(1.*more))]
    A=w['A'].astype(np.float32)/255; B=np.ones((7,V,V),np.float32); B[:,iu[0],iu[1]]=A; B[:,iu[1],iu[0]]=A; s['A']=B; return s
def walls(s,which,sd,k):
    """multiplier on contact across each edge at century k: lasting ease of the border, and kingdoms while they last"""
    m=sd*s['edge'][which]-sd*sd/2
    for z,a,l,b in s['kings']:
        if a<=k<a+l: m=m+np.where(z[EA[:,0]]!=z[EA[:,1]],b[which],0.)
    return np.exp(m)
def wallall(s,which,sd):
    m=np.repeat((sd*s['edge'][which]-sd*sd/2)[None],NS,0)
    for z,a,l,b in s['kings']: m[a:a+l]+=np.where(z[EA[:,0]]!=z[EA[:,1]],b[which],0.)
    return np.exp(m)
def sym(e,cap=.8): M=np.zeros((V,V)); M[EA[:,0],EA[:,1]]=e; M=M+M.T; return M/np.maximum(M.sum(1).max()/cap,1.)
class Blocks(dict):
    """random numbers in named groups, each with its own seed, so that one group can be redrawn while the rest stay"""
    def __init__(b,R): b.R=R
    def __missing__(b,k): b[k]=int(b.R.integers(2**62)); return b[k]
    def of(b,k): return np.random.Generator(np.random.PCG64(b[k]))
    def keep(b,name,needs,make):
        """make() again only when one of the groups it needs has been redrawn"""
        if not hasattr(b,'mem'): b.mem={}
        at=tuple(b[k] for k in needs); old=b.mem.get(name,())
        for a,v in old:
            if a==at: return v
        v=make(); b.mem[name]=((at,v),*old[:1]); return v
def spread(r,z,d,cap=1000):
    """S4: the one shape of every arrival, movement and regional culture: uneven, fading with distance from where it starts, later further away, stronger in some classes. d: km from the start. -> relative strength by area and class, delay in years"""
    lam=L_(r,500,4000); b,b2=r.uniform(0,1.5),r.uniform(0,1.); lag=np.minimum(d/L_(r,.5,5),cap); h=z*np.exp(-d/lam)*np.exp(.3*np.random.default_rng(int(r.integers(2**62))).standard_normal(V)); return h[:,None]*np.array([1+b,1,1-b2]),lag
def spill(r,z): return np.where(z>0,1.,0. if r.random()<.5 else r.uniform(0,.5)) # in half the cases some people or customs also reach the other side
def males(r,st=1.): r1=st*r.uniform(.3,.95); return np.r_[r1*r.dirichlet(np.full(3,.6)),(1-r1)*r.dirichlet(np.full(8,.7))]
NWA=np.flatnonzero(NW<750)
def arrival(B,n,s):
    """S2: the same ranges for both groups. The first spreads from the far north-west. Who comes second depends on the story: another wave along the same path (1), or a group with its own region (3, 4).
    The longer two groups had been apart, the more their ancestry, male lines and customs MAY differ; they may also hardly differ at all"""
    f=L_(B.of(f'size{n}'),.02,.8); r=B.of(f'reach{n}'); st=s['story']
    if n==1 or st==1: h,_=spread(r,np.ones(V),NW); when=s['when1'] if n==1 else s['when2']
    else: z=s['z']; h,lag=spread(r,spill(r,z),np.where(z,NW-NW[z].min(),NW),500); when=np.where(z&s['same'],np.nan_to_num(s['when2'],nan=s['t2']),s['t2']+lag)
    if n==1 and st==2: h=h*np.where(s['z'],r.uniform(0,.7),1.)[:,None] # fewer newcomers reach the region that kept its own language for a while
    m=[B.keep(f'who{q}',[f'mix{q}',f'men{q}',f'traits{q}'],lambda:people(B,q)) for q in range(1,n+1)]; men=m[-1][3]
    mix,yb,tr,_=m[-1]
    if n==2: r=B.of('apart'); g=min(1,s['T']/1.5)*r.uniform(0,1); mix=(1-g)*m[0][0]+g*mix; yb=(1-g)*m[0][1]+g*yb; tr=mingle(r,m[0][2],tr,g)
    return dict(h=np.clip(f*h,0,.95),men=men,mix=mix,yb=yb,when=when,traits=tr,src=int(B.of('from').choice(NWA)) if n==2 and st==4 else -1)
def people(B,q): r=B.of(f'mix{q}'); x=r.uniform(.2,1); aa=(1-x)*r.uniform(0,.3); r=B.of(f'men{q}'); men=r.uniform(.1,1); return np.array([x,1-x-aa,aa]),males(r),bundle(B.of(f'traits{q}')),men
def mingle(r,a,b,g): return [t for t in a if r.random()>g]+[t for t in b if r.random()<g and t not in a]
def bundle(R): return [] if R.random()<R.uniform(.3,.6) else list(R.choice(KT,R.integers(1,6),False))
@njit(cache=True)
def flow(X,Q,Y,I,K,ek,eh,emix,eyb,emen,edate,esrc,mx,mt,wa,wy,withY):
    """45 centuries of pouring in, marrying within a place, and marrying across borders"""
    V,Gn=Q.shape; P=np.array([.15,.55,.3]); nc=3; H=Y.shape[2]
    for k in range(mx.shape[0]):
        for e in range(len(ek)):
            if ek[e]!=k: continue
            j=esrc[e]
            if j>=0: sx=X[j].copy(); sq=Q[j].copy(); sy=Y[j].copy()
            for i in range(V):
                for g in range(Gn):
                    h=eh[e,i,g]
                    if h<=0: continue
                    for c in range(nc): X[i,g,c]=X[i,g,c]*(1-h)+h*(sx[g,c] if j>=0 else emix[e,c])
                    Q[i,g]=Q[i,g]*(1-h)+h*(sq[g] if j>=0 else emix[e,0]*edate[e])
                    if withY:
                        hm=min(2*h*emen[e],.97)
                        for c in range(H): Y[i,g,c]=Y[i,g,c]*(1-hm)+hm*(sy[g,c] if j>=0 else eyb[e,c])
        for step in range(2): # high and other settled groups first, then forest groups with both
            m=mx[k] if step==0 else mt[k]; G=2 if step==0 else 3; ws=P[:G].sum()
            for i in range(V):
                for c in range(nc):
                    a=0.
                    for g in range(G): a+=P[g]*X[i,g,c]/ws
                    for g in range(G): X[i,g,c]+=m*(a-X[i,g,c])
                a=0.
                for g in range(G): a+=P[g]*Q[i,g]/ws
                for g in range(G): Q[i,g]+=m*(a-Q[i,g])
                if withY:
                    for c in range(H):
                        a=0.
                        for g in range(G): a+=P[g]*Y[i,g,c]/ws
                        for g in range(G): Y[i,g,c]+=.7*m*(a-Y[i,g,c])
        dX=np.zeros_like(X); dQ=np.zeros_like(Q)
        for e in range(len(I)):
            i,j=I[e],K[e]
            for g in range(Gn):
                r=wa[k,e,g]
                for c in range(nc): d=r*(X[j,g,c]-X[i,g,c]); dX[i,g,c]+=d; dX[j,g,c]-=d
                d=r*(Q[j,g]-Q[i,g]); dQ[i,g]+=d; dQ[j,g]-=d
        X+=dX; Q+=dQ
        if withY:
            dY=np.zeros_like(Y)
            for e in range(len(I)):
                i,j=I[e],K[e]
                for g in range(Gn):
                    r=wy[k,e,g]
                    for c in range(H): d=r*(Y[j,g,c]-Y[i,g,c]); dY[i,g,c]+=d; dY[j,g,c]-=d
            Y+=dY
INC=np.zeros((len(EA),V)); INC[np.arange(len(EA)),EA[:,0]]=1; INC[np.arange(len(EA)),EA[:,1]]=1
def capped(w,cap=.5):
    """no place may exchange more than cap of its people with its neighbours in a century"""
    return w/np.maximum((w@INC).max(1)/cap,1.)[:,None]
def _move(B):
    r=B.of('move'); sf=np.where(WEST,L_(r,12,50),L_(r,3,20)); sm=L_(r,2,25); far2=r.uniform(0,.05)*200**2/2; e=lambda q:(q[EA[:,0]]+q[EA[:,1]])/2; return (e(sf**2)+sm**2)/2+far2,sm**2+far2*r.random()
def _start(B):
    r=B.of('start'); a0,a1=r.uniform(.1,.5),r.uniform(.5,1); w0=L_(r,200,1500); c=r.uniform(300,1600); g=1/(1+np.exp(-(NW-c)/w0*2)); aasi=a0+(a1-a0)*g+.06*smooth(B.of('bumps'),1,500)[:,0]; r=B.of('step')
    if r.random()<.4: q=N.line(r,{})[0]; aasi=aasi+np.where(q,r.uniform(-.15,.15),0) # the starting map may have a sharp step
    b=B.of('start class').uniform(0,.2); aasi=np.clip(aasi[:,None]+np.array([-b,0,b]),.02,.99); return np.stack([np.zeros((V,3)),1-aasi,aasi],2)
def _males(B): r=B.of('male start'); q=np.exp(r.uniform(.4,1.2)*smooth(r,YB,r.uniform(300,1200))+r.normal(0,1,YB)); q[:,:3]*=.03; return np.repeat((q/q.sum(1,keepdims=True))[:,None],3,1)
def _slices(h,when,mix,yb,men,src=-1):
    ks=np.clip((when-T0)//100,0,NS-1).astype(int); return [(k,h*(ks==k)[:,None],mix,yb,men,T0+100*k+50,src) for k in np.unique(ks)]
def _enter(arr): return [e for a in arr for e in _slices(a['h'],a['when'],a['mix'],a['yb'],a['men'],a['src'])]
def _movers(B,s):
    """movements that are not the two arrivals, in every story, with the same shape and ranges"""
    r=B.of('movers'); ev=[]
    for m in s['moves']+([dict(z=s['z'],when=s['t2'],f=L_(r,.02,.8),out=False,own=True)] if s['story']==5 and r.random()<.5 else []):
        at=int(r.choice(np.flatnonzero(m['z']))); src=-1 if m['out'] else at if m.get('own') else int(r.integers(V)); d=D2[at]; h,lag=spread(r,spill(r,m['z']),d); st=r.uniform(0,.7) if m['when']>-800 and r.random()<.6 else 0.; x=r.dirichlet([1,1]); ev+=_slices(np.clip(m['f']*h,0,.95),m['when']+lag,np.r_[st,(1-st)*x],males(r,st),r.uniform(.1,1),src)
    return ev
YR=T0+100*np.arange(NS)+50
def _close(B): r=B.of('close'); mid,wid=r.uniform(-1000,1000),L_(r,100,1000); return mid,1/(1+np.exp(-(YR-mid)/(wid/4)))
def _walls(B,s,shut): r=B.of('walls'); sd=r.uniform(.2,1.); r0,r1=r.uniform(.4,1),L_(r,.05,.5); al=s['A'][np.clip((YR+1500)//500,0,6).astype(int)][:,EA[:,0],EA[:,1]]; gap=np.clip((1-al)/.5,0,1); return np.exp(gap*((1-shut)*np.log(r0)+shut*np.log(r1))[:,None])*wallall(s,0,sd),r1
def _rank(B): r=B.of('rank'); return np.array([L_(r,1,6),1.,L_(r,.1,1)])
def _mix(B,shut): r=B.of('castes'); m0,m1=r.uniform(.1,.5),L_(r,.002,.05); r=B.of('forest'); f0,f1=L_(r,.002,.2),L_(r,.0005,.01); c=lambda a,b:1-(1-np.exp((1-shut)*np.log(a)+shut*np.log(b)))**4; return c(m0,m1),c(f0,f1)
def drawgenes(B,s,arr,male=True):
    """every number the gene layer needs, drawn from the published ranges"""
    va,vy=B.keep('m',['move'],lambda:_move(B)); mid,shut=B.keep('c',['close'],lambda:_close(B)); wl,r1=B.keep('w',['walls','close','shared'],lambda:_walls(B,s,shut)); mv=B.keep('r',['rank'],lambda:_rank(B)); mx,mt=B.keep('x',['castes','forest','close'],lambda:_mix(B,shut)); X=B.keep('s',['start','bumps','step','start class'],lambda:_start(B)).copy()
    Y=_males(B).copy() if male else np.zeros((V,3,YB)); ev=_enter(arr)+B.keep('v',['movers','shared'],lambda:_movers(B,s)); E=[np.array([x[i] for x in ev],dtype=(np.int64 if i in(0,6) else float)) for i in range(7)]; by=lambda v:np.stack([capped(np.minimum(4*v/2/DE**2*4/4.84*wl*q,.3)) for q in mv],2)
    r=B.of('scatter'); return [X,np.zeros((V,3)),Y],[EA[:,0].astype(np.int64),EA[:,1].astype(np.int64),*E,mx,mt,B.keep('b',['move','rank','walls','close','shared'],lambda:by(va)),by(vy) if male else np.zeros((1,1,1))],dict(scatter=r.uniform(1.5,4.5),lag=r.uniform(0,900),F=L_(r,.01,.55),groups=L_(r,3,30),shut=mid,r1=r1)
def play(st,ar,withY): a=[q.copy() for q in st]; flow(*a,*ar,withY); return a
def realgenes(): d=GEN['d']; return d.v.values,d.aasi.values.astype(float)*100
B_=np.c_[pd.get_dummies(gc).values.astype(float),far]; PI_=np.linalg.pinv(B_)
def gfig(v,a): c=PI_@v; return np.array([*[v[gc==i].mean() for i in range(3)],c[3],(v-B_@c).std(),a.mean(),(PI_@a)[3]])
GW='steppe high|steppe middle and low|steppe tribal|steppe fall per 1,000 km|scatter left|older Indian share|its rise per 1,000 km'.split('|'); GT=np.array([3.5,3.,3.,3.,1.2,8.,8.]); GR=gfig(*realgenes())
AK='size reach'.split(); AM=['mix1','men1','traits1','mix2','men2','traits2','apart','from']
def arrivals(B,s): return [B.keep(f'a{n}',[f'{k}{n}' for k in AK]+AM[:3 if n==1 else 8]+['shared'],lambda:arrival(B,n,s)) for n in ((1,2) if s['story'] in(1,3,4) else (1,))]
def shared_(B,w,more,rho):
    k=B['shared'] # worked out anew only when its numbers change
    if getattr(B,'at',None)!=k: B.at,B.s=k,shared(B.of('shared'),w,more,rho)
    return B.s
def tryit(B,w,more,rho,male=False):
    s=shared_(B,w,more,rho); arr=arrivals(B,s); st,ar,p=drawgenes(B,s,arr,male); X,Q,_=play(st,ar,False); r=B.of('noise'); v=X[gs,gc,0]*100+p['scatter']*r.standard_normal(len(gs)); a=X[gs,gc,2]*100+1.3*p['scatter']*r.standard_normal(len(gs)); d=np.abs(gfig(v,a)-GR)/GT; return (np.maximum(d-1,0)**2).sum(),s,arr,st,ar,p
SET='shared size1 reach1 mix1 men1 traits1 size2 reach2 mix2 men2 traits2 apart from move walls close castes forest rank start bumps step movers scatter noise'.split()+['start class','male start']
def fitgenes(R,w,more=1.,rho=None,most=1500,after=100,hard=2.,start=None):
    """conditions whose genes resemble the real ones in the overall figures. The story stays fixed. One group of numbers is redrawn at a time; a worse match is kept with a falling chance. After the first match it goes on for `after` more tries.
    start: the settings of an earlier history that fitted (Siddhant's idea). It saves the search, and the longer walk afterwards takes the new history away from the old one"""
    B=Blocks(R)
    if start is not None: B.update(start)
    now=tryit(B,w,more,rho); free=[k for k in B if not k.startswith(('male','men','traits'))]; left=None
    for n in range(most):
        if now[0]==0 and left is None: left=n+after
        if left is not None and n>=left and now[0]==0: break
        k=free[R.integers(len(free))]; old=B[k]; B[k]=int(R.integers(2**62)); new=tryit(B,w,more,rho)
        if R.random()<np.exp(min(hard*(now[0]-new[0]),0)): now=new
        else: B[k]=old
    if now[0]>0: return None
    for k in list(B):
        if k.startswith(('male','men','traits')): B[k]=int(R.integers(2**62)) # what the match doesn't use is drawn afresh
    _,s,arr,st,ar,p=tryit(B,w,more,rho,True); return (*play(st,ar,True),p,arr,n+1,s,B)
def customs(R,s,arr):
    """share of a place's sites with each trait, every century from 2500 to 1 BCE"""
    e=np.arange(KT); old=R.random(KT)<R.uniform(.4,.9); lim=1/(1+np.exp(-(R.normal(R.uniform(-1,1.),R.uniform(1,3),KT)+R.uniform(.5,5)*smooth(R,KT,R.uniform(300,2000))))); sp=np.exp(R.uniform(np.log(.3),np.log(10),KT)); take=1-np.exp(-sp*100/250*.5); life=np.where(e<8,np.exp(R.uniform(np.log(200),np.log(1000),KT)),np.exp(R.uniform(np.log(500),np.log(6000),KT))); lose=1-np.exp(-100/life)
    born=R.uniform(-2500,-300,KT); home=R.integers(V,size=KT); p=np.zeros((V,KT)); g=smooth(R,KT,R.uniform(300,2000)); p[:,old]=(lim*(g>R.normal(R.uniform(-1,.2),.6,KT)))[:,old]; fade=np.where(R.random(KT)<R.uniform(0,.4),R.uniform(-2300,0,KT),9e9) # some traits go out of use everywhere
    G=[(a['h'][:,1]/max(a['h'].max(),1e-9),a['when'],a['traits'],R.uniform(.3,1)) for a in arr]; 
    for z,t in s['regions']+([(s['z'],s['t2'])] if s['story']==5 else []): at=int(R.choice(np.flatnonzero(z))); h,lag=spread(R,spill(R,z),D2[at]); G.append((h[:,1]/h[:,1].max(),t+lag,bundle(R),R.uniform(.3,1))) # a regional culture, or the customs of the people who split off
    for h,w,tr,l in G:
        for t in tr: lim[:,t]=np.maximum(lim[:,t],np.where(h>.05,R.uniform(.3,.95),0))
    sd=R.uniform(.2,1.2); O=np.zeros((25,V,KT)); out=R.uniform(0,.15)
    for k in range(25):
        yr=T0+100*k
        b=(born>=yr)&(born<yr+100)&~old
        for t in np.flatnonzero(b): p[home[t],t]=max(p[home[t],t],.5); lim[home[t],t]=max(lim[home[t],t],.5)
        for h,w,tr,l in G:
            on=(w>=yr)&(w<yr+100)
            if len(tr) and on.any(): i=np.ix_(on,tr); p[i]=np.maximum(p[i],(h[on]**.5*l)[:,None])
        M=sym(walls(s,1,sd,k),9.); M=M/np.maximum(M.sum(1).mean(),1e-9); near=M@p; near=near/(near+.25); p=p+take*near*np.clip(lim-p,0,1); p=p-lose*p*np.where(near>.4,.25,1)-np.where(yr>fade,.3,0)*p; p=np.clip(p,0,1); O[k]=p
    return np.stack([O[a:b].mean(0) for a,b in PER],1) # area x period x trait
def realdigs():
    """-> sites that say anything about a trait, and sites that have it: area x period x trait"""
    d=pd.read_csv('results/digs_table_v3.csv'); d=d[d.area.isin(NM)&d.trait.isin(TR)]; n=np.zeros((V,6,KT),int); k=n.copy(); ix=([NM.index(a) for a in d.area],d.period.str[1].astype(int)-1,[TR.index(t) for t in d.trait]); np.add.at(n,ix,1); np.add.at(k,ix,(d.status=='P').values.astype(int)); st=pd.factorize(d.site+d.lat.astype(str)+d.trait)[0]; return n,k,[np.array(q) for q in ix]+[st]
NREAL,KREAL,ROWS=realdigs();
def dig(R,C):
    """invented digs at the real sites: a site whose periods were reported together tends to say the same thing for each"""
    a,p,t,st=ROWS; u=R.random(st.max()+1)[st]; v=R.random(len(st)); u=np.where(R.random(st.max()+1)[st]<.8,u,v); k=np.zeros((V,6,KT),int); np.add.at(k,(a,p,t),(u<(C*SEEN)[a,p,t]).astype(int)); return k
 
_ne=(D2>0)&(D2<350); _fr=D2>1000
def dfig(k,n):
    """overall figures of the digs that point to no line"""
    ok=n>=3; p=np.where(ok,k/np.maximum(n,1),np.nan); o=[np.nansum(k*ok)/np.sum(n*ok)]; a=np.nan_to_num(p); W=ok.astype(float); m=np.nansum(p,0)/np.maximum(W.sum(0),1); r=(a-m)*W; v=(r**2).sum()/W.sum()
    for S in(_ne,_fr): w=np.einsum('ipt,ij,jpt->',W,S*1.,W); o.append(np.einsum('ipt,ij,jpt->',r,S*1.,r)/max(w,1)/v) # how alike neighbours and far-apart areas are, as a share of the spread
    w=W[:,1:]*W[:,:-1]; o.append((r[:,1:]*r[:,:-1]).sum()/w.sum()/v); o.append(v**.5); q=n>=5; o.append(((k==0)|(k==n))[q].mean()); return np.array(o)
DW='share of traits found|neighbours alike|far areas alike|one period like the next|spread between areas|all or nothing'.split('|'); DT=np.array([.08,.15,.1,.15,.05,.12]); DR=dfig(KREAL,NREAL)
def fitcustoms(R,s,arr,tries=400):
    for q in range(tries):
        t=[bundle(R) for a in arr]; g=min(1,s['T']/1.5)*R.uniform(0,1); B=[dict(a,traits=t[0] if k==0 else mingle(R,t[0],t[1],g)) for k,a in enumerate(arr)]; C=customs(R,s,B); d=dfig(dig(R,C),NREAL)
        if (np.abs(d-DR)<=DT).all(): return C,B,q+1
    return None
def drift(R,Y,F):
    """L8: male lines wander by chance. Communities drift separately, so the average of an area's communities drifts less"""
    c=(1-F)/F; g=R.gamma(np.maximum(Y,1e-4)*c+1e-3)+1e-12; return g/g.sum(-1,keepdims=True)
def one(a,start=None):
    """-> the truth of one history (ancestry, mixing date, male lines, customs), the genes seen at the real groups, its settings, and what happened"""
    w,seed,more,rho=a; R=np.random.default_rng([seed,int(w['y'][0]),77]); r=fitgenes(R,w,more,rho,start=start)
    if r is None: return None
    X,Q,Yb,p,arr,n,s,B=r; R=np.random.default_rng([seed,int(w['y'][0]),78]); c=fitcustoms(R,s,arr) # a fresh start, so that customs can be replayed from the history's number and its saved settings
    if c is None: return None
    C,arr,m=c; b=arr[1] if len(arr)>1 else None; z=s['z'] if s['story']>1 else np.ones(V,bool); rr=B.of('noise'); v=X[gs,gc,0]*100+p['scatter']*rr.standard_normal(len(gs)); aa=X[gs,gc,2]*100+1.3*p['scatter']*rr.standard_normal(len(gs)); dt=np.where(X[...,0]>.01,Q/np.maximum(X[...,0],1e-6),0); Yb=drift(R,Yb,p['F']/p['groups']); f=lambda q:q.astype(np.float16)
    return dict(X=f(X[...,[0,2]]*100),T=f(dt/100),Y=f(Yb*100),C=f(C),K=dig(R,C).astype(np.uint8),v=f(v),a=f(aa),y=np.array([w['y'][0],s['story'],n,s['rho'],*s['link'],s['t1'],s['t2'],*((b['h'][z].mean(),b['mix'][0],arr[0]['mix'][0],len(set(b['traits'])-set(arr[0]['traits']))) if b else (0,)*4),p['scatter'],p['lag'],p['F'],p['shut'],len(s['moves']),s['z'].sum(),m,s['T'],s['same'],*w['y'][11:13]],np.float32),z=w['z'],zg=s['z'],settings=np.array([B.get(k,-1) for k in SET],np.int64))
def batch(a):
    f,rows,seed,more,rho=a; Z=np.load(f); D={k:Z[k] for k in('X','W','y','z','wz','kz','kn','u','A','when1','when2')}; pool={}; out=[]; bad=[]; R=np.random.default_rng([seed,int(rows[0]),5])
    for i in rows:
        w=unpack(D,i); q=pool.setdefault(int(w['y'][1]),[]); x=one((w,seed,more,rho),q[R.integers(len(q))] if len(q)>1 else None)
        if x is None: bad.append(int(w['y'][1])); continue
        q.append({k:int(v) for k,v in zip(SET,x['settings']) if v>=0}); out.append(dict(x,W=D['X'][i],words=D['W'][i]))
    return out,bad
def make(tag,files,more=1.,rho=None,cores=6,seed=0,step=4,rows=None):
    """one file per batch of words, so that a stopped run can go on"""
    t0=time.time(); bad=np.zeros(6,int)
    for f in files:
        to=f"data/jl_{tag}_{os.path.basename(f)[2:-4]}.npz"
        if os.path.exists(to): continue
        n=len(np.load(f)['y']); n=min(n,rows or n); F=[]
        with mp.Pool(cores) as p:
            for o,b in p.imap(batch,[(f,np.arange(a,min(a+120,n)),seed,more,rho) for a in range(0,n,120)]): F+=o; bad+=np.bincount(b,minlength=6)
        np.savez(to,**{k:np.stack([x[k] for x in F]) for k in F[0]}); print(to,len(F),'kept; never fitted so far, by story',bad,round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    E=os.environ; 
    if A_[1]=='make': make(A_[2],A_[3:],cores=int(E.get('CORES','6')),more=float(E.get('MORE','1')),rho=float(E['RHO']) if 'RHO' in E else None,rows=int(E['ROWS']) if 'ROWS' in E else None)
