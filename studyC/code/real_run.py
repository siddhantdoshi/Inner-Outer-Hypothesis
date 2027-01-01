"""Step 9: the one real run, by the nine rules of note 23. Both versions side by side: the frozen classifier, and the second version with its three questions.
real_run.py prep           teaches the extra networks the rules ask for (two fresh sets; one set without each language). Invented histories only.  -> data/real_prep_frozen.pt, data/real_prep_two.pt
real_run.py rehearse N     the whole procedure on N invented histories, whose answers are known  -> results/real_rehearsal.csv
real_run.py real           once: refuses if results/real_run.json exists"""
import sys,os,json,time,hashlib; sys.path.insert(0,'code'); MODE=sys.argv[1]; ARG=sys.argv[2:]; import numpy as np,pandas as pd,torch; import history_real as Q,history_frozen as F,history_words as W,history_two as N,history_texts as T,history_gains as G; from history_real import iu,NM,V
L20,L3=np.log(20),np.log(3); PRINT={'data/frozen_net.pt':'7b206450a14c55ac','data/frozen_line.pt':'f66abd1c38a5f0fb','data/two_net_today.pt':'69c1c21f61a1467c','data/real_prep_frozen.pt':'ed87268c5a8d3478','data/real_prep_two.pt':'9175cc5e1708bb42'}; TWO='data/two_net_today.pt'
READ=['supports no','leans no',"can't tell",'leans yes','supports yes']; step=lambda s:0 if s<-L20 else 1 if s<-L3 else 2 if s<=L3 else 3 if s<=L20 else 4
def rates(E,K): return ((E&K).sum(0)/np.maximum(K.sum(0),1)).astype(np.float32)
def without(X,v): """blind to one language: its pairs become a constant"""; X=X.copy(); p=(iu[0]==v)|(iu[1]==v); X[:,np.r_[p,p]]=.5; return X
def old_bank(lo,hi): X,y=W.load(lo,hi,keys='Xy',kind='w5'); q=y[:,15]<=.3; return X[q],y[q]
def fresh(X,y,Z,n,seed): return [N.teach(W.feats(X),y,Z,seed+i) for i in range(n)]
def prep():
    t=time.time(); only=ARG[:1]==['second']; X,WW,y,Z=N.bank(1_000_000,2_000_000); Z=Z[:,0]; o=dict(sets=[fresh(X,y,Z,6,s) for s in (100,200)],drop=[fresh(without(X,v),y,Z,3,300) for v in range(V)]); torch.save(o,'data/real_prep_two.pt'); print('second version',round(time.time()-t),'s',flush=True)
    if only: return
    X,y=old_bank(1_000_000,2_000_000); o=dict(sets=[[F.teach(X,y[:,1],s+i) for i in range(10)] for s in (100,200)]); print('frozen, fresh sets',round(time.time()-t),'s',flush=True); g=np.random.default_rng(0).permutation(len(X))[:60000]; o['drop']=[[F.teach(without(X[g],v),y[g,1],300+i) for i in range(3)] for v in range(V)]; torch.save(o,'data/real_prep_frozen.pt'); print('frozen, one language out',round(time.time()-t),'s')
def figs(E,Kp,n): return Q.figures(E,Kp,n)
def count(X,K): return Q._count(X.astype(np.int64),K)
def judged():
    """the 12 figures of the TEST words in the histories each version was judged on"""
    X,WW,y=W.load(2_000_000,3_000_000,kind='w5'); a=[]
    for w in WW[y[:,15]<=.3]: w=w[93:]; K=w[...,0]!=255; a.append(figs(Q.same(w.astype(np.int64)),K[:,iu[0]]&K[:,iu[1]],count(w,K)))
    X,WW,y,_=N.bank(2_000_000,3_000_000); K=G.masks()['t']; b=[]
    for w in WW: w=w[93:,:2].transpose(0,2,1).astype(np.int64); b.append(figs(Q.same(w),K[:,iu[0]]&K[:,iu[1]],count(w,K)))
    return np.array(a),np.array(b)
def scorer(which,nets): return (lambda X:F.score(nets,X)[:,None]) if which=='frozen' else (lambda X:N.score(nets,W.feats(X))[0])
def verdict(which,P,Eb,Kb,Et,Kt,seed=1):
    """rules 4-6 for one data set. Kb, Kt: pairs of languages known, meaning by meaning"""
    x=np.r_[rates(Eb,Kb),rates(Et,Kt)][None]; fold=np.random.default_rng(seed).permutation(len(Et))%10; cut=np.concatenate([np.r_[rates(Eb,Kb),rates(Et[fold!=k],Kt[fold!=k])][None] for k in range(10)]); f=scorer(which,P['main']); s=f(x)[0]; c=f(cut); again=np.array([scorer(which,n)(x)[0] for n in P['sets']]); drop=np.array([scorer(which,n)(without(x,v))[0] for v,n in enumerate(P['drop'])]); o=[]
    for q,nm in enumerate(['old split or any line'] if which=='frozen' else ['A old split','B later burst','C any line']):
        r=step(s[q]); weak=lambda t:abs(step(t)-2)<abs(r-2) or (step(t)-2)*(r-2)<0; why=[]
        if r!=2:
            n=sum(weak(t) for t in c[:,q])
            if n>=3: why.append(f'{n} of 10 leave-outs weaker')
            if not all(step(t)==r for t in again[:,q]): why.append('fresh networks differ')
            sg=np.sign(r-2); d=[NM[v] for v in range(V) if sg*drop[v,q]<L3]
            if d: why.append('below 3 to 1 without '+', '.join(d))
        final=r-int(np.sign(r-2)) if why else r; o.append(dict(version=which,question=nm,odds_for_yes=float(np.exp(s[q])),low=float(np.exp(c[:,q].min())),high=float(np.exp(c[:,q].max())),fresh=[float(np.exp(t)) for t in again[:,q]],without_one_language=[float(np.exp(drop[:,q].min())),float(np.exp(drop[:,q].max()))],lowest_without=NM[int(drop[:,q].argmin())],highest_without=NM[int(drop[:,q].argmax())],raw_reading=READ[r],stepped_down_because=why,reading=READ[final]))
    return o
def parts():
    for f,h in PRINT.items(): assert hashlib.sha256(open(f,'rb').read()).hexdigest().startswith(h),f
    a=torch.load('data/real_prep_frozen.pt',weights_only=False); b=torch.load('data/real_prep_two.pt',weights_only=False); return {'frozen':dict(main=torch.load(F.OUT,weights_only=False),**a),'second':dict(main=torch.load(TWO,weights_only=False)['nets'],**b)}
def outside(f,H): lo,hi=np.quantile(H,[.005,.995],0); return [w for w,x,a,b in zip(Q.WHAT,f,lo,hi) if not a<=x<=b]
# ---- the real words
def mend(D):
    """clear slips found without looking at languages or results (note 24): one spelling filed as two words. (Misfiled forms of 'wet' and 'burn' were checked too: they never reach the data, since each language keeps only its commonest words)"""
    import clean_origins as O; from list_a_groups import simp as s1; from list_c_groups import simp as s2; Fm=O.forms(); first={}; new={k:{v:set(w) for v,w in d.items()} for k,d in D.items()}; log=[]
    for (l,m),d in D.items():
        for v,w in d.items():
            for g in w:
                fs=[(s1 if l=='A' else s2)(a) for a,b in Fm.get((l,m,v),{}).items() if b==g]; h=g
                if g.startswith('alone') and len(set(fs))==1: h=first.setdefault((l,m,fs[0]),g)
                if h!=g: new[l,m][v].discard(g); new[l,m][v].add(h); log.append((l,m,v,g,h))
    return new,log
def words(kind='main'):
    """main: loans and book words removed where both readers agree, slips mended | either: removed if either reader says so | uncleaned: slips mended only | raw: as filed"""
    import clean_origins as O
    if kind in('main','either'): t,D,_=O.clean(kind=='either')
    else: import word_sets as S; t,_,D=S.sets()
    log=[]
    if kind!='raw': D,log=mend(D)
    return t,D,log
def table(t,D,which):
    b=t[t.set==which]; A=[[D[l,m].get(v) or None for v in NM] for l,m in zip(b.list,b.meaning)]; E=np.array([[bool(a[i] and a[j] and a[i]&a[j]) for i,j in zip(*iu)] for a in A]); K=np.array([[bool(a[i] and a[j]) for i,j in zip(*iu)] for a in A]); u=[[w for x in a if x for w in x] for a in A]; return E,K,(np.mean([len(set(a)) for a in u]),np.mean([sum(a.count(w)==1 for w in set(a)) for a in u]))
def loans():
    d=pd.read_csv('results/late_words.csv'); S=d[NM].values==1; return S[:,iu[0]]&S[:,iu[1]],S[:,iu[0]]|S[:,iu[1]] # two languages agree if both have the loan, differ if only one has; if neither has, their words are unknown
def real():
    assert not os.path.exists('results/real_run.json'),'already run; rule 9'; P=parts(); Ha,Hb=judged(); out=dict(rule3={},verdicts=[],beside={})
    for kind in ('main','either','uncleaned','raw'):
        t,D,log=words(kind); Eb,Kb,nb=table(t,D,'borders'); Et,Kt,nt=table(t,D,'test'); f=figs(Et,Kt,nt)
        out['rule3'][kind]=dict(figures={w:float(x) for w,x in zip(Q.WHAT,f)},outside_frozen=outside(f,Ha),outside_second=outside(f,Hb))
        if kind=='main': out['mended']=log
        stop={'frozen':len(out['rule3'][kind]['outside_frozen'])>=2,'second':len(out['rule3'][kind]['outside_second'])>=2}
        for w in P: out['verdicts']+=[dict(words=kind,version=w,question='all',reading='no odds reported: outside what was tested (rule 3)')] if stop[w] else [dict(words=kind,**r) for r in verdict(w,P[w],Eb,Kb,Et,Kt)]
        if kind=='main' and not any(stop.values()):
            Ee,Ke,_=table(t,D,'second test'); El,Kl=loans()
            for nm,(e,k) in dict(endings=(Ee,Ke),late_loans=(El,Kl)).items(): x=np.r_[rates(Eb,Kb),rates(e,k)][None]; out['beside'][nm]=dict(meanings=len(e),frozen=float(np.exp(F.score(P['frozen']['main'],x)[0])),second=[float(q) for q in np.exp(scorer('second',P['second']['main'])(x)[0])])
            x=np.r_[rates(Eb,Kb),rates(Et,Kt)][None]; import history_where as HW; out['line']=dict(frozen_apart=HW.sides(torch.load('data/frozen_line.pt',weights_only=False),x)[0].tolist(),second_side=dict(zip(NM,N.score(P['second']['main'],W.feats(x))[1][0].round(3).tolist())))
    json.dump(out,open('results/real_run.tmp','w'),indent=1,ensure_ascii=False); os.replace('results/real_run.tmp','results/real_run.json'); v=pd.DataFrame(out['verdicts']); v.to_csv('results/real_run.csv',index=False); print(json.dumps({k:{a:(b['outside_frozen'],b['outside_second']) for a,b in out['rule3'].items()} for k in ['rule3']},ensure_ascii=False)); print(v.to_string()); print(json.dumps(out['beside'],indent=1))
def rehearse(n):
    P=parts(); Ha,Hb=judged(); X,WW,y=W.load(2_000_000,3_000_000,kind='w5'); q=y[:,15]<=.3; X,WW,y=X[q],WW[q],y[q]; Xv,Wv,yv,_=N.bank(2_000_000,3_000_000); R=np.random.default_rng(3); o=[]; Mb,Mt=G.masks()['b'],G.masks()['t']
    for w,H in (('frozen',Ha),('second',Hb)): z=np.array([len(outside(f,H)) for f in H]); print(w,': histories with two or more figures outside',(z>=2).mean().round(3))
    for i in R.choice(len(X),n,False):
        w=WW[i].astype(np.int64); K=w[...,0]!=255; k=K[:,iu[0]]&K[:,iu[1]]; E=Q.same(w)&k; x=np.r_[rates(E[:93],k[:93]),rates(E[93:],k[93:])]; assert np.abs(x-X[i]).max()<1e-5; o+=[dict(history='frozen judging',two=y[i,1],share=y[i,2],burst=0,**r) for r in verdict('frozen',P['frozen'],E[:93],k[:93],E[93:],k[93:])]
    for i in R.choice(len(Xv),n,False):
        w=Wv[i][:,:2].transpose(0,2,1).astype(np.int64); K=np.r_[Mb,Mt]; k=K[:,iu[0]]&K[:,iu[1]]; E=Q.same(w)&k; x=np.r_[rates(E[:93],k[:93]),rates(E[93:],k[93:])]; assert np.abs(x-Xv[i]).max()<1e-5
        for v in P: o+=[dict(history='second judging',two=yv[i,1],share=yv[i,2],burst=yv[i,4],**r) for r in verdict(v,P[v],E[:93],k[:93],E[93:],k[93:])]
    o=pd.DataFrame(o); o.to_csv('results/real_rehearsal.csv',index=False); o['any']=(o.two==1)|(o.burst>0); print(o.groupby(['history','version','question','two','any']).reading.value_counts().unstack(fill_value=0).to_string())
if __name__=='__main__': dict(prep=prep,real=real,rehearse=lambda:rehearse(int(ARG[0])))[MODE]()
