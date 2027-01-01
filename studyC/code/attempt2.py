"""The second attempt (note 23): the same rules and the same two kinds of network as real_run.py, taught afresh on histories whose slow words change as the real ones do (slow_words.py, data/v4*).
'frozen kind': one migration or two, assuming no later burst (history_frozen.py's network).   'second': A old split, B later burst, C any line (history_two.py).
attempt2.py teach | judge | prep | rehearse N | real     -> data/a2_main.pt, data/a2_prep.pt, results/attempt2_*.csv, results/real_run_attempt2.json"""
import sys,os,glob,json,time,hashlib; MODE=sys.argv[1]; ARG=sys.argv[2:]; sys.argv=['x','none']; sys.path.insert(0,'code'); import numpy as np,pandas as pd,torch; import real_run as R,history_two as N,history_frozen as F,history_words as W,history_real as Q,history_v2 as H,slow_words as SW; from history_real import iu,NM,V; G=R.G
L20,L3=R.L20,R.L3; MAIN,PREP='data/a2_main.pt','data/a2_prep.pt'; PRINT={'data/a2_main.pt': '7baf36fb81289952', 'data/a2_prep.pt': '2f7dfaf3e4f407a3', 'data/v4_2000000.npz': 'a1aefae6a63f50b5', 'code/real_run.py': '115970152a49e376', 'code/clean_origins.py': 'eb2966b56efafbe8', 'code/sealed_check.py': '7d27a55d1b8ea6ba', 'code/history_two.py': 'e3b1044eb81e4803', 'code/history_frozen.py': 'c1f12f77e527ce15', 'code/history_words.py': 'af66a85891817994', 'results/word_sets.csv': 'f541a6f957614c56', 'results/word_origins.csv': '996289757137699e', 'results/word_origins_second_reader.csv': '2176e28434d1813e'} # frozen 1 January 2027
NEED={MAIN,PREP,'data/v4_2000000.npz','code/real_run.py','code/clean_origins.py','code/sealed_check.py','code/history_two.py','code/history_frozen.py','code/history_words.py','results/word_sets.csv','results/word_origins.csv','results/word_origins_second_reader.csv'}
def bank(lo,hi,kind='v4'):
    D=[np.load(f) for f in sorted(glob.glob(f'data/{kind}_[0-9]*.npz')) if lo<=int(f.split('_')[-1][:-4])<hi]; X,WW,y,Z=(np.concatenate([d[k] for d in D]) for k in 'XWyZ'); q=y[:,3]<=.3; return X[q],WW[q],y[q],Z[q]
def quiet(y): return y[:,4]==0 # no later burst
def both(X,y,Z,nf,ns,seed): q=quiet(y); return dict(frozen=[F.teach(X[q],(y[q,1]==1).astype(np.float32),seed+i) for i in range(nf)],second=R.fresh(X,y,Z,ns,seed))
def learn(): X,_,y,Z=bank(1_000_000,2_000_000); return X,y,Z[:,0]
def teach(): t=time.time(); X,y,Z=learn(); S=both(X,y,Z,10,6,0); torch.save(S,MAIN); print(len(X),'histories,',quiet(y).sum(),'without a burst;',round(time.time()-t),'s; checks',[round(s['check'],3) for s in S['frozen']],[round(s['check'],3) for s in S['second']])
def prep():
    t=time.time(); X,y,Z=learn(); a=[both(X,y,Z,10,6,s) for s in(100,200)]; print('fresh sets',round(time.time()-t),'s',flush=True); b=[both(R.without(X,v),y,Z,3,3,300) for v in range(V)]; torch.save({k:dict(sets=[s[k] for s in a],drop=[s[k] for s in b]) for k in('frozen','second')},PREP); print('one language out',round(time.time()-t),'s')
def auc(s,y): r=pd.Series(s).rank().values; n=y.sum(); return (r[y].sum()-n*(n+1)/2)/(n*(~y).sum())
def scores(M,X): return np.c_[F.score(M['frozen'],X),N.score(M['second'],W.feats(X))[0]]
def judge():
    M=torch.load(MAIN,weights_only=False); X,_,y,Z=bank(2_000_000,3_000_000); s=scores(M,X); two,bur=y[:,1]==1,y[:,4]>0; nm=['frozen kind','A old split','B later burst','C any line']; o=[]
    for q in range(4):
        for h,g in {'neither':~two&~bur,'burst only':~two&bur,'split only':two&~bur,'both':two&bur}.items(): o.append(dict(question=nm[q],histories=h,n=int(g.sum()),**{k:round(v[g].mean(),4) for k,v in {'yes at 20 to 1':s[:,q]>L20,'yes at 3 to 1':s[:,q]>L3,'no at 3 to 1':s[:,q]<-L3,'no at 20 to 1':s[:,q]<-L20}.items()}))
    o=pd.DataFrame(o); o.to_csv('results/attempt2_judge.csv',index=False); print(o.to_string(index=False)); c=[]
    for q,(t,g) in enumerate(((two,~bur),(two,two|True),(bur,two|True),(two|bur,two|True))): z=s[g,q]; u=t[g]; p=1/(1+np.exp(-z-np.log(u.mean()/(1-u.mean())))); c.append(pd.DataFrame(dict(b=pd.cut(z,[-40,-L20,-L3,0,L3,L20,40],labels=['under 1:20','1:20 to 1:3','1:3 to even','even to 3','3 to 20','over 20']),true=u,said=p)).groupby('b',observed=True).agg(n=('true','size'),true=('true','mean'),said=('said','mean')).round(3).assign(question=nm[q])); print(nm[q],'tells true from false:',auc(z,u).round(3))
    c=pd.concat(c); c.to_csv('results/attempt2_calibration.csv'); print(c.to_string()); z=N.score(M['second'],W.feats(X))[1]; hit=np.maximum(((z>.5)==Z[:,0]).mean(1),((z<=.5)==Z[:,0]).mean(1)); print('languages on the right side of a true old line',hit[two].mean().round(3))
    X,_,y,Z=bank(5_000_000,6_000_000,'v4s'); s=scores(M,X); o=[]; old=F.score(torch.load(F.OUT,weights_only=False),X)
    for k,nme in enumerate([*H.CASES,'second words travel together']):
        for w in(0,1): g=(y[:,10]==k)&(y[:,1]==w); o.append(dict(case=nme,line='yes' if w else 'no',n=int(g.sum()),**{f'{a} over {b}':(v[g]>l).mean() for a,v in(('frozen kind',s[:,0]),('C',s[:,3])) for b,l in((20,L20),(3,L3))}))
    o=pd.DataFrame(o).round(3); o.to_csv('results/attempt2_stress.csv',index=False); print(o.to_string(index=False)); t=y[:,1]==1; g=y[:,10]<8; print('cases 1-8, telling line from no line: frozen kind',auc(s[g,0],t[g]).round(3),'C',auc(s[g,3],t[g]).round(3),'first frozen version',auc(old[g],t[g]).round(3))
def figures_of(WW):
    K=G.masks()['t']; k=K[:,iu[0]]&K[:,iu[1]]; b=[]
    for w in WW: w=w[93:,:2].transpose(0,2,1).astype(np.int64); b.append(R.figs(Q.same(w),k,R.count(w,K)))
    return np.array(b)
def parts():
    for f,h in PRINT.items(): assert hashlib.sha256(open(f,'rb').read()).hexdigest().startswith(h),f
    M,P=(torch.load(f,weights_only=False) for f in(MAIN,PREP)); X,WW,y,_=bank(2_000_000,3_000_000); f=figures_of(WW); return {k:dict(main=M[k],**P[k]) for k in M},{'frozen':f[quiet(y)],'second':f}
def rehearse(n):
    P,Ha=parts(); X,WW,y,_=bank(2_000_000,3_000_000); M=G.masks(); K=np.r_[M['b'],M['t']]; k=K[:,iu[0]]&K[:,iu[1]]; o=[]
    for h,f in Ha.items(): print(h,'two or more figures outside:',np.mean([len(R.outside(x,f))>=2 for x in f]).round(3))
    for i in np.random.default_rng(3).choice(len(X),n,False):
        E=Q.same(WW[i][:,:2].transpose(0,2,1).astype(np.int64))&k; assert np.abs(np.r_[R.rates(E[:93],k[:93]),R.rates(E[93:],k[93:])]-X[i]).max()<1e-5
        for v in P: o+=[dict(two=y[i,1],share=y[i,2],burst=y[i,4],**r) for r in R.verdict(v,P[v],E[:93],k[:93],E[93:],k[93:])]
    o=pd.DataFrame(o); o.to_csv('results/attempt2_rehearsal.csv',index=False); o['any']=(o.two==1)|(o.burst>0); print(o.groupby(['version','question','two','any']).reading.value_counts().unstack(fill_value=0).to_string())
def real():
    OUT='results/real_run_attempt2.json'; assert set(PRINT)==NEED,'not frozen yet'; assert not os.path.exists(OUT),'already run'; P,Ha=parts(); out=dict(rule3={},sealed={},verdicts=[],beside={}); import sealed_check as SC; _,WW,yj,_=bank(2_000_000,3_000_000); HS=SC.invented(WW); HS={'frozen':HS[quiet(yj)],'second':HS}
    for kind in('main','either','uncleaned','raw'):
        t,D,log=R.words(kind); Eb,Kb,nb=R.table(t,D,'borders'); Et,Kt,nt=R.table(t,D,'test'); f=R.figs(Et,Kt,nt); bad={v:R.outside(f,h) for v,h in Ha.items()}; out['rule3'][kind]=bad; t_=t[t.set=='test']; pr=SC.properties(Eb,Kb,Et,Kt,[[D[l,m].get(v) or None for v in NM] for l,m in zip(t_.list,t_.meaning)]); halt={v:len(bad[v])>=2 or SC.stop(pr,HS[v]) for v in P}; out['sealed'][kind]={v:'stop' if SC.stop(pr,HS[v]) else 'pass' for v in P}; del pr
        for v in P: out['verdicts']+=[dict(words=kind,version=v,question='all',reading='no odds reported: outside what was tested (rule 3 or the sealed check)')] if halt[v] else [dict(words=kind,**r) for r in R.verdict(v,P[v],Eb,Kb,Et,Kt)]
        if kind=='main' and not any(halt.values()):
            Ee,Ke,_=R.table(t,D,'second test'); El,Kl=R.loans()
            for nm,(e,k) in dict(endings=(Ee,Ke),late_loans=(El,Kl)).items(): out['beside'][nm]=dict(meanings=len(e),warning='outside what was tested: a rough look only',odds=dict(zip(['frozen kind','A','B','C'],np.exp(scores({v:P[v]['main'] for v in P},np.r_[R.rates(Eb,Kb),R.rates(e,k)][None])[0]).round(3).tolist())))
            x=np.r_[R.rates(Eb,Kb),R.rates(Et,Kt)][None]; out['side']=dict(zip(NM,N.score(P['second']['main'],W.feats(x))[1][0].round(3).tolist()))
    json.dump(out,open(OUT+'.tmp','w'),indent=1,ensure_ascii=False); os.replace(OUT+'.tmp',OUT); v=pd.DataFrame(out['verdicts']); v.to_csv('results/real_run_attempt2.csv',index=False); print(json.dumps(out['rule3'],ensure_ascii=False),out['sealed']); print(v.to_string()); print(json.dumps(out['beside'],indent=1))
if __name__=='__main__': dict(teach=teach,judge=judge,prep=prep,rehearse=lambda:rehearse(int(ARG[0])),real=real)[MODE]()
