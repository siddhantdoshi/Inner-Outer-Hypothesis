"""Step 6 of the plan: do ancient texts, with the real gaps, make the answer clearer? Rules and pass marks: note 24, fixed beforehand. Invented histories only (history_layers.py).
history_texts.py try [HOW_MANY]   -> results/texts_try.csv
Best case on purpose: coverage is a generous count from glosses (ancient_cover.py), 80% for Vedic prose and Banaras, 40% for the Gathasaptasati."""
import sys,os,glob,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,history_gains as G,history_words as W; from history_real import V,NM,NEAR,D2
DATE={'700 BCE':2,'300 BCE':3,'1 CE':4,'300 CE':5,'600 CE':6,'800 CE':7,'1100 CE':8,'1300 CE':9}; COV=pd.read_pickle('data/ancient_cover.pkl'); CW=['north-west','Girnar','court','Old Punjabi','Old Marathi','Old Gujarati','Old Marwari','Old Awadhi']
S={'Maitrayani':('700 BCE','Haryanvi',.8),'Taittiriya':('700 BCE','Kannauji',.8),'Shatapatha':('700 BCE','Awadhi',.8),'north-west':('1 CE','Lahnda',None),'Girnar':('300 BCE','Gujarati',None),'court':('300 BCE','Magahi',None),'Gathasaptasati':('300 CE','Marathi',.4),**{k:('1300 CE',k[4:],None) for k in CW[3:] if k!='Old Marathi'},'Banaras':('1100 CE','Bhojpuri',.8)}
SN=list(S); J=np.array([NM.index(S[k][1]) for k in SN]); ID=lambda *n:[SN.index(k) for k in n]; VED,ASH,MED,BAN=ID('Maitrayani','Taittiriya','Shatapatha'),ID('north-west','Girnar','court','Gathasaptasati'),ID('Old Punjabi','Old Gujarati','Old Marwari','Old Awadhi'),ID('Banaras') # Old Marathi is left out: its dictionary skips words that are unchanged today, which would invent differences
NBR=np.argsort(D2,1)[:,1:5]
ALL=list(range(len(SN)))
V0={'words of today only':None,'+ medieval':(MED,'usual'),'+ Banaras, 12th century':(BAN,'usual'),'+ medieval and Banaras':(MED+BAN,'usual'),'+ Ashoka, north-west, Deccan':(ASH,'usual'),'+ Vedic prose':(VED,'usual'),'+ Vedic, Ashoka, Deccan':(VED+ASH,'usual'),'+ all texts':(ALL,'usual'),'+ all, without Deccan':([i for i in ALL if SN[i]!='Gathasaptasati'],'usual'),'+ all, Banaras phrases only':(ALL,'phrases'),'+ all, every error at its worst':(ALL,'worst'),'ceiling: all texts complete and purely local':(ALL,'ceiling')}
def cover(full=False,phrases=False,seed=0):
    """which meanings each witness covers. Banaras: the real list (banaras_words.csv); phrases=True leaves out words found only in its verb list"""
    R=np.random.default_rng(seed); K=np.zeros((152,len(SN)),bool); t=pd.read_csv('results/word_sets.csv'); b=pd.read_csv('results/banaras_words.csv'); b=b[(b.status=='found')&(b.learned=='no')]; b=b[b.verb_list_only=='no'] if phrases else b; b=set(zip(b.list,b.meaning)); key=[k for s in ('borders','test') for k in zip(t[t.set==s].list,t[t.set==s].meaning)]
    for i,k in enumerate(SN): K[:,i]=[x in b for x in key] if k=='Banaras' else np.r_[COV['b'][:,CW.index(k)],COV['t'][:,CW.index(k)]] if S[k][2] is None else R.random(152)<S[k][2]
    return K|full
def read(WW,R,K,perfect=False,worst=False):
    """what the texts say: histories x meanings x witnesses, 0 = unknown. Errors follow the graders' scores (text_quality.py); worst=True puts every range at its bad end"""
    n=len(WW); Qt=quality(); ix=np.arange(n)[:,None],np.arange(152)[None]; far=np.argsort(D2,1)[:,1:9]; A=np.zeros((n,152,len(SN)),np.int16); draw=lambda k,q:np.full(n,Qt[k][q+'_hi']) if worst else R.uniform(Qt[k][q+'_lo'],Qt[k][q+'_hi'],n)
    base=np.r_[np.full(93,.12),np.full(59,.05)][None]; norm=None; said={}
    for i,k in enumerate(SN):
        ys=[v for d,v in DATE.items() if Qt[k]['from']-50<=YEAR[d]<=Qt[k]['to']+50] or [min(DATE.values(),key=lambda v:abs(YEAR[{b:a for a,b in DATE.items()}[v]]-(Qt[k]['from']+Qt[k]['to'])/2))]; w=R.choice(ys,n)[:,None]; at=lambda j:WW[ix[0],ix[1],w,j].astype(np.int16)+1; near=far[J[i]]
        if perfect: A[:,:,i]=at(np.full((n,1),J[i])); continue
        home=np.where(R.random(n)<draw(k,'P'),near[R.integers(4,size=n)],J[i])[:,None]; a=at(home) # it may really speak for a nearby place
        if i in VED: # the priestly norm: one place, the same for all three Vedic texts, unknown to us
            if norm is None: norm=np.array([NM.index(x) for x in ('Haryanvi','Kannauji','Hindi-Urdu','Punjabi')])[R.integers(4,size=n)][:,None]
            other=at(norm)
        else: other=at(near[R.integers(8,size=n)][:,None]) # a wider standard language: one other area for the whole text
        a=np.where(R.random((n,152))<draw(k,'S')[:,None],other,a)
        if k in ('Girnar','north-west'): said[k]=i # may repeat the court's words; filled in below
        e=base+draw(k,'T')[:,None]+draw(k,'M')[:,None]; u=R.random((n,152)); a=np.where(u<e/2,at(home*0+near[R.integers(4,size=(n,152))]),np.where(u<e,300+i,a)); A[:,:,i]=a # half of the plain errors give a neighbour's word, half a word found nowhere else
    for k,i in said.items(): c=(np.full(n,.8) if worst else R.uniform(0,.8,n))[:,None]*(.5 if k=='north-west' else 1); A[:,:,i]=np.where(R.random((n,152))<c,A[:,:,SN.index('court')],A[:,:,i])
    return np.where(K[None],A,'usual')
YEAR={'700 BCE':-700,'300 BCE':-300,'1 CE':1,'300 CE':300,'600 CE':600,'800 CE':800,'1100 CE':1100,'1300 CE':1300}; _Q={}
def quality():
    if not _Q: import text_quality as X; _Q.update({r['witness']:r for r in X.table().to_dict('records')})
    return _Q
def extra(WW,A,use):
    """agreement of each witness with each language today, and of the witnesses with each other, border and test meanings apart"""
    a=A[:,:,use]; o=[]
    for s in (slice(0,93),slice(93,152)):
        k=a[:,s]>0; m=np.maximum(k.sum(1),1); N=WW[:,s,0].astype(np.int16)+1; f=np.stack([((a[:,s,i][:,:,None]==N)&k[:,:,i][:,:,None]).sum(1)/m[:,[i]] for i in range(len(use))],1).reshape(len(a),-1); I=np.repeat(J[use],V); Q=np.tile(np.arange(V),len(use)); o.append(G.lines(f,I,Q))
        for i in range(len(use)):
            for j in range(i): b=k[:,:,i]&k[:,:,j]; o.append((((a[:,s,i]==a[:,s,j])&b).sum(1)/np.maximum(b.sum(1),1))[:,None])
    return np.concatenate(o,1).astype(np.float32)
def load(lo,hi,most=10**9):
    F=[np.load(f) for f in sorted(glob.glob('data/v2_[0-9]*.npz')) if lo<=int(f.split('_')[-1][:-4])<hi]; o=[np.concatenate([f[k] for f in F])[:most] for k in 'XWyZ']; y=o[2]; sd,ix,n=np.unique(y[:,0],return_inverse=True,return_counts=True); q=(y[:,3]<=.3)&(n[ix]==4); return [x[q] for x in o]
def even(s,o): return s-np.log(o.mean()/(1-o.mean()))
if __name__=='__main__':
    t0=time.time(); X,WW,y,Z=load(1_000_000,2_000_000,int(sys.argv[2]) if len(sys.argv)>2 else 10**9); Xv,Wv,yv,Zv=load(2_000_000,3_000_000); print(len(X),'to learn from,',len(Xv),'to judge on',flush=True); R=np.random.default_rng(5); K=cover(); print('meanings known, border/test:',{k:(int(K[:93,i].sum()),int(K[93:,i].sum())) for i,k in enumerate(SN)})
    fa,fb=W.feats(X),W.feats(Xv); C=dict(usual=(K,False,False),phrases=(cover(phrases=True),False,False),worst=(K,False,True),ceiling=(cover(True),True,False)); got={k:(read(WW,R,*c),read(Wv,R,*c)) for k,c in C.items()}
    out=[]; L=np.log(20)
    q=lambda y:(y[:,1]==1,(y[:,1]==1)|((y[:,4]>0)&(y[:,5]<12))); (ta,oa),(tb,ob)=q(y),q(yv); th=yv[:,2]; strong=ob&((th>.5)|((yv[:,4]>.5)&(yv[:,5]<12)))
    for nm,u in V0.items():
        a,b=(fa,fb) if u is None else (np.c_[fa,extra(WW,got[u[1]][0],u[0])],np.c_[fb,extra(Wv,got[u[1]][1],u[0])]); mu,sd=a.mean(0),a.std(0)+1e-6; a,b=((a-mu)/sd).astype(np.float32),((b-mu)/sd).astype(np.float32)
        s=even(np.mean([G.teach(a,ta,b,i) for i in range(3)],'usual'),ta); g=even(np.mean([G.teach(a,oa,b,i) for i in range(3)],'usual'),oa); r=dict(texts=nm,right=((s>0)==tb).mean(),surprise=np.log1p(np.exp(np.where(tb,-s,s))).mean(),clear_and_right=((np.abs(s)>L)&((s>0)==tb)).mean(),clear_but_wrong=((np.abs(s)>L)&((s>0)!=tb)).mean(),one_called_two=(s[~tb]>L).mean(),one_settled=(s[~tb]<-L).mean(),two_settled=(s[tb]>L).mean(),strong_two_settled=(s[tb&(th>.5)]>L).mean(),old_line_found=(g[strong]>L).mean(),old_line_false=(g[~ob]>L).mean(),no_old_line_shown=(g[~ob]<-L).mean()); out.append(r); print({k:v if isinstance(v,str) else round(float(v),3) for k,v in r.items()},round(time.time()-t0),'s',flush=True)
    pd.DataFrame(out).round(4).to_csv('results/texts_try.csv',index=False)
