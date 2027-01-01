"""Fresh no-burst histories in which the extra evidence is made under other assumptions. gen.py FIRST LAST -> audit/gen.npz"""
import sys,os,time; C='TRIAL/code'; sys.path.insert(0,C); import numpy as np,rich2 as R2,history_v2 as N,slow_words as SW; from history_real import V,NM; RD=R2.RD
def world(seed):
    R=np.random.default_rng([seed,4711]); two=seed%2
    for _ in range(60):
        r=N.find(R,two,N.TOL*1.6,p_king=.75,p_wave=0.)
        if r is None: return None
        c,x,E,t,_=r; q=SW.slow(R,c,t,SW.TOLS*1.6,reads=RD)
        if q is not None: break
    else: return None
    if c['late']>.35: return None
    y,_,d=q; who=[(NM.index(h[R.integers(len(h))]),int(dt[R.integers(len(dt))]),R.uniform(*p)) for h,dt,p in R2.HOME.values()]; pd,pf=R.uniform(.5,.85),R.uniform(0,.1); o={}
    o['b'],o['bl']=R2.feats(R,x[0],x[1],R2.Kb,who,pd,pf); o['s'],o['sl']=R2.feats(R,y[0],y[1],R2.Kt,who,pd,pf)
    # very slow items: as assumed; old line in half / a quarter / none as many of them; twice as fast; a third of them one-off (judged wrongly)
    for nm,tt,sp in(('v',t,.35),('v_half',t/2,.35),('v_quarter',t/4,.35),('v_none',0.,.35),('v_fast',t,.7)):
        z=N.run(R,c,120,d['s']*sp,tt,RD,d['a'],d['tidy']); Kx=R2.Kt[R.integers(59,size=120)]
        for m in(20,120): o[f'{nm}{m}'],_=R2.feats(R,z[0][:m],{k:v[:m] for k,v in z[1].items()},Kx[:m],who,pd,pf)
    # age marks: a form is found in old texts only if it was said in the middle (old texts come from there); forms of other places at a third of the rate
    mid=[NM.index(i) for i in('Hindi-Urdu','Braj','Kannauji','Haryanvi','Awadhi','Magahi','Punjabi')]
    def biased(x,K):
        s=x[1][12]; s2=s.copy()
        for w in range(len(s)):
            f=np.unique(s[w]); lost=f[~np.isin(f,s[w,mid])&(R.random(len(f))<.67)]; s2[w][np.isin(s[w],lost)]=-5
        return R2.feats(R,x[0],{**x[1],12:s2},K,who,pd,pf)[0]
    o['b_mid'],o['s_mid']=biased(x,R2.Kb),biased(y,R2.Kt); return o,[seed,two,t,c['late'],0,-1,c['L'],d['s'],d['a'],pd],np.stack([c['z']&bool(two),np.zeros(V,bool)])
if __name__=='__main__':
    import multiprocessing as mp; a,b=int(sys.argv[1]),int(sys.argv[2]); t0=time.time()
    with mp.Pool(2) as p: F=[r for r in p.imap_unordered(world,range(a,b),chunksize=4) if r is not None]
    np.savez('TRIAL/audit/gen.npz',y=np.array([f[1] for f in F]),z=np.stack([f[2] for f in F]),**{k:np.stack([f[0][k] for f in F]).astype(np.float16) for k in F[0][0]}); print(len(F),'made',round(time.time()-t0),'s')
