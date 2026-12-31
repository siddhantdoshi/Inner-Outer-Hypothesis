"""Step 6 of the plan: do ancient texts, with the real gaps, make the answer clearer? Rules and pass marks: note 24, fixed beforehand. Invented histories only (history_layers.py).
history_texts.py try [HOW_MANY]   -> results/texts_try.csv
Best case on purpose: coverage is a generous count from glosses (ancient_cover.py), 80% for Vedic prose and Banaras, 40% for the Gathasaptasati."""
import sys,os,glob,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,history_gains as G,history_words as W; from history_real import V,NM,NEAR,D2
DATE={'700 BCE':2,'300 BCE':3,'1 CE':4,'300 CE':5,'600 CE':6,'800 CE':7,'1100 CE':8,'1300 CE':9}; COV=pd.read_pickle('data/ancient_cover.pkl'); CW=['north-west','Girnar','court','Old Punjabi','Old Marathi','Old Gujarati','Old Marwari','Old Awadhi']
S={'Maitrayani':('700 BCE','Haryanvi',.8),'Taittiriya':('700 BCE','Kannauji',.8),'Shatapatha':('700 BCE','Awadhi',.8),'north-west':('1 CE','Lahnda',None),'Girnar':('300 BCE','Gujarati',None),'court':('300 BCE','Magahi',None),'Gathasaptasati':('300 CE','Marathi',.4),**{k:('1300 CE',k[4:],None) for k in CW[3:]},'Banaras':('1100 CE','Bhojpuri',.8)}
SPAN={'north-west':('300 BCE','1 CE','300 CE'),'Gathasaptasati':('1 CE','300 CE','600 CE'),**{k:('1100 CE','1300 CE') for k in CW[3:]}} # texts whose date is a range: one date is drawn for each history
GRADE={'Banaras':'A','Gathasaptasati':'B/C'}; NOISE={'A':((.05,.15),(.02,.05),0.),'B':((.1,.3),(.02,.1),0.),'B/C':((.15,.45),(.05,.15),1/3)} # by the grades of note 24 (B unless named): share of neighbours' words, share of one-offs, chance that the text really speaks for a nearby place. Ranges, because a grade is not a percentage
SN=list(S); J=np.array([NM.index(S[k][1]) for k in SN]); VED,ASH,MED=[0,1,2],[3,4,5,6],list(range(7,12)); BAN=[12]; NBR=np.argsort(D2,1)[:,1:5]
ALL=list(range(13))
V0={'words of today only':None,'+ medieval':(MED,0),'+ Banaras, 12th century':(BAN,0),'+ medieval and Banaras':(MED+BAN,0),'+ Ashoka, north-west, Deccan':(ASH,0),'+ Vedic prose':(VED,0),'+ Vedic, Ashoka, Deccan':(VED+ASH,0),'+ all texts':(ALL,0),'+ all, without Deccan':([i for i in ALL if i!=6],0),'ceiling: all texts complete and purely local':(ALL,1)}
def cover(full=False,seed=0):
    R=np.random.default_rng(seed); K=np.zeros((152,len(SN)),bool)
    for i,k in enumerate(SN): K[:,i]=np.r_[COV['b'][:,CW.index(k)],COV['t'][:,CW.index(k)]] if S[k][2] is None else R.random(152)<S[k][2]
    return K|full
def read(WW,R,K,perfect=False):
    """what the texts say: histories x meanings x witnesses, 0 = unknown"""
    n=len(WW); when=np.stack([R.choice([DATE[d] for d in SPAN.get(k,(S[k][0],))],n) for k in SN],1); ix=np.arange(n)[:,None],np.arange(152)[None]; G_=[NOISE[GRADE.get(k,'B')] for k in SN]; home=np.stack([np.where((not perfect)&(R.random(n)<g[2]),NBR[j][R.integers(4,size=n)],j) for g,j in zip(G_,J)],1); A=np.stack([WW[ix[0],ix[1],when[:,[i]],home[:,[i]]] for i in range(len(J))],2).astype(np.int16)+1
    if not perfect:
        src=np.array([NM.index(x) for x in ('Haryanvi','Kannauji','Hindi-Urdu','Punjabi')])[R.integers(4,size=n)]; norm=WW[np.arange(n),:,2,src].astype(np.int16)+1 # priestly style: one shared norm, from one place unknown to us, stands in for the local word with an unknown chance. The true line is never consulted
        for i in VED: h=R.uniform(0,.8,n)[:,None]; A[:,:,i]=np.where(R.random((n,152))<h,norm,A[:,:,i])
        for i,f in ((3,.5),(4,1.)): c=R.uniform(0,.8,n)[:,None]*f; A[:,:,i]=np.where(R.random((n,152))<c,A[:,:,5],A[:,:,i]) # Ashoka's versions partly repeat the court's words; about half of the north-western words come from other documents
    for i,g in enumerate(G_): # a text may use a neighbour's word or a one-off
        a,b=(R.uniform(*r,n)[:,None] for r in g[:2]) if not perfect else (.05,.02); q=NBR[home[:,i][:,None],R.integers(4,size=(n,152))]; nb=WW[ix[0],ix[1],when[:,[i]],q].astype(np.int16)+1; u=R.random((n,152)); A[:,:,i]=np.where(u<a,nb,np.where(u<a+b,300+i,A[:,:,i]))
    return np.where(K[None],A,0)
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
    fa,fb=W.feats(X),W.feats(Xv); A,B=read(WW,R,K),read(Wv,R,K); F=cover(True); A1,B1=read(WW,R,F,True),read(Wv,R,F,True); 
    out=[]; L=np.log(20)
    q=lambda y:(y[:,1]==1,(y[:,1]==1)|((y[:,4]>0)&(y[:,5]<12))); (ta,oa),(tb,ob)=q(y),q(yv); th=yv[:,2]; strong=ob&((th>.5)|((yv[:,4]>.5)&(yv[:,5]<12)))
    for nm,u in V0.items():
        a,b=(fa,fb) if u is None else (np.c_[fa,extra(WW,(A,A1)[u[1]],u[0])],np.c_[fb,extra(Wv,(B,B1)[u[1]],u[0])]); mu,sd=a.mean(0),a.std(0)+1e-6; a,b=((a-mu)/sd).astype(np.float32),((b-mu)/sd).astype(np.float32)
        s=even(np.mean([G.teach(a,ta,b,i) for i in range(3)],0),ta); g=even(np.mean([G.teach(a,oa,b,i) for i in range(3)],0),oa); r=dict(texts=nm,right=((s>0)==tb).mean(),surprise=np.log1p(np.exp(np.where(tb,-s,s))).mean(),clear_and_right=((np.abs(s)>L)&((s>0)==tb)).mean(),clear_but_wrong=((np.abs(s)>L)&((s>0)!=tb)).mean(),one_called_two=(s[~tb]>L).mean(),one_settled=(s[~tb]<-L).mean(),two_settled=(s[tb]>L).mean(),strong_two_settled=(s[tb&(th>.5)]>L).mean(),old_line_found=(g[strong]>L).mean(),old_line_false=(g[~ob]>L).mean(),no_old_line_shown=(g[~ob]<-L).mean()); out.append(r); print({k:v if isinstance(v,str) else round(float(v),3) for k,v in r.items()},round(time.time()-t0),'s',flush=True)
    pd.DataFrame(out).round(4).to_csv('results/texts_try.csv',index=False)
