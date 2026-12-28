"""Catalogue of what the outer languages share and the middle lacks. Rules O1-O8 of note 21.
Steps:  outer_catalogue.py maps    invented maps: each meaning's answers shuffled among the same languages, keeping how many use each word, who is unknown and how often neighbours differ
        outer_catalogue.py more 5000   more invented maps, until every meaning has 5,000 (the count at 5% moved by one when 1,000 were redrawn)
        outer_catalogue.py middle  own boundary of each of the 146 forms, real and in 100 invented sets
        outer_catalogue.py table   the middle (leaving out the word judged), then every word: shares, sides, chance   -> results/outer_all.csv, results/outer_middle.csv
        outer_catalogue.py checks  planted patterns, planted nothing, other choices of rule"""
import os,sys; os.environ.setdefault('NODES','results/list_nodes.csv'); os.environ['GRAPH']='areas'; sys.path.insert(0,'code')
import numpy as np,pandas as pd,re,collections,multiprocessing as mp
import form_shapes as F; from form_shapes import NM,XY,V; from bayes_model import E as EDGES
import list_a_build as A,list_c_build as C,list_s as S,list_fixes; from list_a_load import load
list_fixes.use() # corrections found by the audits; the lists of notes 13-17 are untouched
ED=np.array(EDGES); R=1000; STORE='data/outer_maps.pkl'
def meanings():
    """-> list of (list, meaning, words, positions known, H[answer, word]) ; H: 1 has, 0 lacks, -1 cannot tell"""
    q=load(); D=[('A',m,A.cells(q,m)) for m in A.ITEMS]; dc=C.cells(pd.read_pickle('data/listc/raw_all.pkl')); D+=[('C',m,dc[m]) for m in dc]; out=[]
    for l,m,d in D:
        c=collections.Counter(g for s,_ in d.values() for g in s if not g.startswith('alone')); w=sorted([g for g,n in c.items() if n>=3],key=lambda g:-c[g])
        if not w: continue
        pos=[i for i,v in enumerate(NM) if v in d and d[v][0]]; H=np.array([[1 if g in d[NM[i]][0] else -1 if d[NM[i]][1] else 0 for g in w] for i in pos]); out.append((l,m,w,np.array(pos),H))
    M,W,_=S.score_all(q)
    for p in M.index:
        x=M.loc[p,NM].values.astype(int); pos=np.flatnonzero(x>=0); out.append(('S',p,[S.T[p][0]],pos,x[pos][:,None]))
    return out
def differ(X,e0,e1): a,b=X[:,e0],X[:,e1]; return ((a!=b)&(a>=0)&(b>=0)).sum(1)
def shuffle(a):
    """R invented maps of one meaning. Random swaps of two languages' answers, steered until neighbours differ as often as in the real map (within one pair, for every word)."""
    l,m,w,pos,H,seed=a; g=np.random.default_rng(seed); K=len(pos); ix=-np.ones(V,int); ix[pos]=np.arange(K); e=np.array([(ix[i],ix[j]) for i,j in ED if ix[i]>=0 and ix[j]>=0]); e0,e1=e.T; t=differ(H[None],e0,e1)[0]
    P=np.argsort(g.random((R,K)),1); X=H[P]; done=np.zeros(R,bool); rounds=0
    while rounds<8:
        k=np.flatnonzero(~done)
        if not len(k): break
        Y=X[k]; d=differ(Y,e0,e1); r=np.arange(len(k)); n=2500 if rounds==0 else 1500
        for s in range(n):
            sg=max(.6,4*(1-s/(.6*n))) if rounds==0 else max(.6,2*(1-s/(.6*n))); i=g.integers(0,K,len(k)); j=(i+g.integers(1,K,len(k)))%K; Z=Y.copy(); Z[r,i],Z[r,j]=Y[r,j],Y[r,i]; dz=differ(Z,e0,e1)
            ok=np.log(g.random(len(k)))<(((d-t)**2).sum(1)-((dz-t)**2).sum(1))/(2*sg*sg); Y[ok]=Z[ok]; d[ok]=dz[ok]
        X[k]=Y; done[k]=(np.abs(d-t)<=1).all(1); rounds+=1
    out=-np.ones((R,len(w),V),np.int8); out[:,:,pos]=X.transpose(0,2,1); return l,m,w,out,float(done.mean())
def real(M): 
    x=-np.ones((len(M[2]),V),np.int8); x[:,M[3]]=M[4].T; return x
if __name__=='__main__' and sys.argv[1]=='maps':
    M=meanings(); print(len(M),'meanings and patterns;',sum(len(m[2]) for m in M),'words'); old={(l,m):(l,m,w,x,X,ok) for l,m,w,x,X,ok in pd.read_pickle(STORE)} if os.path.exists(STORE) else {}
    same=lambda m:(k:=old.get(m[:2])) is not None and k[2]==m[2] and np.array_equal(k[3],real(m)); new=[(*m,i) for i,m in enumerate(M) if not same(m)]; print('new or changed:',[m[1] for m in new])
    with mp.Pool(6) as p: r={a[:2]:a for a in p.map(shuffle,new,chunksize=1)}
    o=[r.get(m[:2]) or tuple(old[m[:2]][k] for k in (0,1,2,4,5)) for m in M]; pd.to_pickle([(l,m,w,real(M[i]),X,ok) for i,(l,m,w,X,ok) in enumerate(o)],STORE); ok=np.array([x[-1] for x in o]); print('share of invented maps that reached the target: median',np.median(ok),'lowest',sorted(zip(ok.round(3),[x[1] for x in o]))[:12])
def extra(a): return shuffle(a)[3]
if __name__=='__main__' and sys.argv[1]=='more':
    T=pd.read_pickle(STORE); J=[]
    for i,(l,m,w,x,X,ok) in enumerate(T): p=np.flatnonzero((x>=0).any(0)); J+=[(i,(l,m,w,p,x[:,p].T,10**6*k+i)) for k in range(1,1+(int(sys.argv[2])-len(X)+R-1)//R)]
    print(len(J),'more sets of',R,flush=True)
    with mp.Pool(5) as p: new=p.map(extra,[a for _,a in J],chunksize=2)
    by=collections.defaultdict(list); [by[i].append(z) for (i,_),z in zip(J,new)]; pd.to_pickle([(l,m,w,x,np.concatenate([X]+by[i]),ok) for i,(l,m,w,x,X,ok) in enumerate(T)],STORE); print('maps per meaning:',{len(t[4]) for t in pd.read_pickle(STORE)})
KEEP='data/outer_middle.pkl'
def followed():
    """the 148 forms of note 15 (one word per meaning) with their columns in the invented maps"""
    T=pd.read_pickle(STORE); ix={(l,m):i for i,(l,m,*_) in enumerate(T)}; X=[];N=[];Z=[]
    for l in 'ASC':
        t=pd.read_csv(f'results/list_{l.lower()}_matrix.csv')
        for r in t.itertuples():
            m,w=(r.pattern,None) if l=='S' else (r.meaning,r.word); i=ix[l,m]
            if l!='S' and w not in T[i][2]: print('no longer a word of three languages:',l,m,w); continue
            j=0 if l=='S' else T[i][2].index(w); x=T[i][3][j].astype(int)
            if (x!=t.loc[r.Index,NM].values.astype(int)).any(): print('corrected since note 15:',l,m,w)
            X.append(x); N.append((l,m,w or m)); Z.append(T[i][4][:100,j])
    return np.array(X),N,np.array(Z).transpose(1,0,2)
def inner(x):
    P,out,_=F.fit((x==1).astype(int),(x>=0).astype(int)); return P[:,2],P[:,2][:,None]*(1-out)
if __name__=='__main__' and sys.argv[1]=='middle':
    X,N,Z=followed(); 
    W=np.concatenate([X[None],Z]).astype(np.int8); f='data/outer_middle_in.pkl'; o=pd.read_pickle(f) if os.path.exists(f) else (np.zeros((101,0,V),np.int8),None,None); at={o[0][:,j].tobytes():j for j in range(o[0].shape[1])}; new=[j for j in range(W.shape[1]) if W[:,j].tobytes() not in at]; print('forms to fit:',len(new))
    P=np.zeros(W.shape[:2]); I=np.zeros(W.shape)
    for j in range(W.shape[1]):
        k=at.get(W[:,j].tobytes()); 
        if k is not None: P[:,j],I[:,j]=o[1][:,k],o[2][:,k]
    if new:
        with mp.Pool(6) as p: r=p.map(inner,list(W[:,new].astype(int)),chunksize=4)
        P[:,new]=[a[0] for a in r]; I[:,new]=[a[1] for a in r]
    pd.to_pickle((W,P,I),f); pd.to_pickle((N,(P[0],I[0]),P[1:],I[1:]),KEEP); print(len(N),'forms; expected number with a middle: real',P[0].sum().round(1),'invented',np.median(P[1:].sum(1)).round(1))
def middle(drop,lists='ASC'):
    """inner / outer languages, learnt from the forms that are not dropped. Outer: at most 5 points above the invented middle value; inner: otherwise, and higher than in 95 of 100 invented sets; between: the rest"""
    N,P0,I0,P,I=Q; k=np.array([l in lists for l,_,_ in N])&~drop; r=I0[k].sum(0)/P0[k].sum(); n=I[:,k].sum(1)/P[:,k].sum(1)[:,None]; md=np.median(n,0); ab=(r>n).mean(0); out=r<=md+.05; return (ab>=.95)&~out,out,r,md,ab
def load_middle():
    global Q; N,(P0,I0),P,I=pd.read_pickle(KEEP); Q=(N,P0,I0,P,I)
def rows():
    """every word, and every sound pattern both ways -> dicts with the real map x and the invented maps Z"""
    T=pd.read_pickle(STORE); o=[]
    for l,m,w,x,Z,_ in T:
        for j,g in enumerate(w):
            if l=='S':
                f=lambda a,s:np.where(a<0,-1,a if s else 1-a).astype(np.int8)
                for s in (1,0): o.append(dict(list=l,meaning=m,word=('has: ' if s else 'has not: ')+g,x=f(x[j],s),Z=f(Z[:,j],s),also=''))
            else: o.append(dict(list=l,meaning=m,word=g,x=x[j],Z=Z[:,j],also=''))
    o=[r for r in o if (r['x']==1).sum()>=3]; by=collections.defaultdict(list); drop=set()
    for i,r in enumerate(o):
        if r['list']!='S': by[r['word']].append(i)
    for g,ii in by.items(): # the same word under two meanings counts once if the maps agree in 80% of the languages known for both
        ii=sorted(ii,key=lambda i:-(o[i]['x']>=0).sum())
        for a in range(len(ii)):
            for b in ii[a+1:]:
                if ii[a] in drop or b in drop: continue
                k=(o[ii[a]]['x']>=0)&(o[b]['x']>=0)
                if k.sum() and (o[ii[a]]['x'][k]==o[b]['x'][k]).mean()>=.8: drop.add(b); o[ii[a]]['also']+=(', ' if o[ii[a]]['also'] else '')+o[b]['meaning']
    return [r for i,r in enumerate(o) if i not in drop]
def bearings(inn):
    c=XY[inn].mean(0); d=XY-c; g=np.degrees(np.arctan2(d[:,1],d[:,0])); t=np.abs(g[:,None]-g[None]); return np.minimum(t,360-t),g
def judge(X,inn,out,TH):
    ho,hi=(X==1)&out,(X==1)&inn; no,ni=((X>=0)&out).sum(1),((X>=0)&inn).sum(1); O=np.flatnonzero(out); h=ho[:,O].astype(np.int16); reach=(h[:,:,None]*h[:,None,:]*TH[np.ix_(O,O)].round().astype(np.int16)[None]).max((1,2)); return ho.sum(1),no,hi.sum(1),ni,reach
def score(r,lists='ASC',angle=90,cap=.25,sets=None):
    """shares, sides and chance for one word; also how often its own invented maps would pass (the luck rate)"""
    N=Q[0]; drop=np.array([(l==r['list'] and m==r['meaning']) or w==r['word'] for l,m,w in N]); inn,out,*_=sets or middle(drop,lists); TH,g=bearings(inn); a=judge(r['x'][None],inn,out,TH); b=judge(r['Z'],inn,out,TH)
    if a[1][0]<out.sum()/2 or a[3][0]<inn.sum()/2: return None
    f=lambda t:(t[0]/np.maximum(t[1],1),t[2]/np.maximum(t[3],1)); (po,pi),(qo,qi)=f(a),f(b); e=1e-9; n=len(qo)
    do,dn=po[0]-pi[0],qo-qi; ok=(b[0]>=3)&(b[4]>=angle); co=(1+(ok&(dn>=do-e)).sum())/(1+n); isin=bool(a[0][0]>=3 and a[4][0]>=angle and pi[0]<=cap+e and do>0)
    s=np.sort(np.where(ok,dn,-9)); own=(n-np.searchsorted(s,dn-e))/n; hit=ok&(qi<=cap+e)&(dn>0)                      # each invented map judged against the others
    ok2=b[2]>=3; ci=(1+(ok2&(-dn>=-do-e)).sum())/(1+n); isin2=bool(a[2][0]>=3 and po[0]<=cap+e and do<0); s2=np.sort(np.where(ok2,-dn,-9)); own2=(n-np.searchsorted(s2,-dn-e))/n; hit2=ok2&(qo<=cap+e)&(dn<0)
    return dict(ko=a[0][0],no=a[1][0],ki=a[2][0],ni=a[3][0],reach=a[4][0],po=po[0],pi=pi[0],outer=isin,chance=co,inner=isin2,chance_in=ci,hits={t:hit&(own<=t) for t in(.01,.05,.2)},hits2={t:hit2&(own2<=t) for t in(.01,.05,.2)},inn=inn,out=out,g=g)
def tally(S,quiet=False):
    o=[]
    for nm,a,c,h in (('OUTER languages share it, inner lack it','outer','chance','hits'),('INNER languages share it, outer lack it','inner','chance_in','hits2')):
        for t in (.01,.05,.2):
            n=sum(s[a] and s[c]<=t for s in S); L=np.sum([s[h][t] for s in S],0); o.append((nm,t,n,np.median(L),np.quantile(L,.05),np.quantile(L,.95),(L>=n).mean(),(L<=n).mean()))
            if not quiet: print(f'  {nm}, chance <= {t:.0%}: real {n}, invented sets {np.median(L):.0f} (90%: {np.quantile(L,.05):.0f} to {np.quantile(L,.95):.0f}); as many or more in {(L>=n).mean():.1%}, as few or fewer in {(L<=n).mean():.1%}')
    return o
def patches(S):
    S=set(S); left=set(S); n=0
    while left:
        st=[left.pop()]; n+=1
        while st:
            i=st.pop()
            for a,b in EDGES:
                j=b if a==i else a if b==i else None
                if j in left: left.discard(j); st.append(j)
    return n
def rivals(T):
    """what the inner languages mostly say instead: (list, meaning) -> function(inn, word)"""
    D={(l,m):(w,x) for l,m,w,x,*_ in T}
    def f(l,m,word,inn):
        if l=='S': return ''
        w,x=D[l,m]; c=[(int((x[j]==1)[inn].sum()),g) for j,g in enumerate(w) if g!=word]; return f'{max(c)[1]} ({max(c)[0]})' if c and max(c)[0] else ''
    return f
if __name__=='__main__' and sys.argv[1]=='table':
    load_middle(); inn,out,r,md,ab=middle(np.zeros(len(Q[0]),bool)); a2=middle(np.zeros(len(Q[0]),bool),'AS'); t=pd.DataFrame(dict(language=NM,inner_score=r.round(3),invented=md.round(3),sets_below=ab.round(2),side=np.where(inn,'inner',np.where(out,'outer','between')),score_AS=a2[2].round(3),invented_AS=a2[3].round(3),side_AS=np.where(a2[0],'inner',np.where(a2[1],'outer','between')))).sort_values('inner_score',ascending=False); t.to_csv('results/outer_middle.csv',index=False); print(t.to_string(index=False))
    B=rows(); S=[(b,score(b)) for b in B]; K=[(b,s) for b,s in S if s]; print(f'\n{len(B)} candidates, {len(K)} with enough known languages:',collections.Counter(b['list'] for b,_ in K)); tally([s for _,s in K]); rv=rivals(pd.read_pickle(STORE)); Z=[]
    for b,s in K:
        h=np.flatnonzero(b['x']==1); ho=[i for i in h if s['out'][i]]; g=np.sort(s['g'][ho]); gap=np.diff(np.r_[g,g[0]+360]).max() if len(g)>1 else 360; mid=np.where(s['inn'],'I',np.where(s['out'],'O','b')); nmz=lambda k:', '.join(NM[i] for i in k)
        Z.append(dict(list=b['list'],meaning=b['meaning'],word=b['word'],also=b['also'],outer_with=s['ko'],outer_known=s['no'],inner_with=s['ki'],inner_known=s['ni'],unknown=int((b['x']<0).sum()),gap=round(s['po']-s['pi'],2),reach=int(s['reach']),all_round=bool(gap<180),areas=patches(h),is_outer=s['outer'],chance=round(s['chance'],4),is_inner=s['inner'],chance_inner=round(s['chance_in'],4),middle_says=rv(b['list'],b['meaning'],b['word'],s['inn']),outer_languages=nmz(ho),between_languages=nmz([i for i in h if mid[i]=='b']),inner_languages=nmz([i for i in h if mid[i]=='I'])))
    d=pd.DataFrame(Z); d.to_csv('results/outer_all.csv',index=False); pd.to_pickle([(b['list'],b['meaning'],b['word'],b['x'],s['inn'],s['out']) for b,s in K],'data/outer_rows.pkl')
    e=d[d.is_outer&(d.chance<=.2)].sort_values(['chance','gap'],ascending=[True,False]); pd.set_option('display.width',250); print('\nOUTER'); print('\n'.join(f"{x.chance:.3f} {x.list} {x.meaning}: {x.word} | out {x.outer_with}/{x.outer_known} in {x.inner_with}/{x.inner_known} | reach {x.reach}{' round' if x.all_round else ''}, {x.areas} areas | middle: {x.middle_says} | {x.outer_languages} [+ {x.between_languages}]" for x in e.itertuples()))
