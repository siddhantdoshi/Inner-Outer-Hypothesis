"""Trial of the two methods on invented histories (stage 4). stage4.py KINDS FIRST LAST [th] ; adds rows to data/stage4.csv. KINDS e.g. one,dense,loans,two . stage4.py report"""
import sys,os,time; sys.path.insert(0,'code'); import numpy as np,pandas as pd,multiprocessing as mp
OUT=os.environ.get('OUT','data/stage4.csv')
def target():
    import word_sets as W,trace_model as T,history_worlds as H; t,_,D=W.sets(); b=t[t.set=='borders']; A=[[D[l,m].get(v) for v in W.NM] for l,m in zip(b.list,b.meaning)]
    f=lambda P:(lambda z:float(np.mean(z)))([bool(a[i]&a[j]) for a in A for i,j in P if a[i] and a[j]]); return f(T.EA),f(H.FAR)
def one(a):
    kind,seed,th,tg,masks=a; import history_worlds as H,two_models as M; t0=time.time(); Xb,Xt,tr=H.world(kind,seed,masks['borders'],masks['test'],th,tg); t1=time.time(); r=[]
    for f in (M.trace,M.neighbour): t=time.time(); g,z,q=f(Xb,masks['borders'],Xt,masks['test'],**({'oracle':tr} if os.environ.get('ORACLE') and f is M.trace else {})); r+=[g,np.corrcoef(q,tr['lj'])[0,1],max((z==tr['z']).mean(),(z!=tr['z']).mean()) if kind=='two' else np.nan,time.time()-t]
    return dict(zip('kind seed th L d k trace trace_r trace_z trace_s nb nb_r nb_z nb_s make_s'.split(),[kind,seed,tr['th'],tr['L'],tr['d'],tr['k'],*r,t1-t0]))
if __name__=='__main__':
    if sys.argv[1]=='target': print('real border words: neighbours share a word in %.3f of meanings, pairs over 1200 km in %.3f'%target()); sys.exit()
    if sys.argv[1]!='report':
        masks=pd.read_pickle('data/word_masks.pkl'); masks['borders']=np.vstack([masks['borders'],pd.read_pickle('data/survey_mask.pkl')]) if os.environ.get('EXTRA') else masks['borders']; masks['test']=np.vstack([masks['test']]*int(os.environ.get('TESTX','1'))); tg=tuple(map(float,os.environ['TARGET'].split(','))); th=float(sys.argv[4]) if len(sys.argv)>4 else None; J=[(k,s,th,tg,masks) for s in range(int(sys.argv[2]),int(sys.argv[3])) for k in sys.argv[1].split(',')]; t0=time.time()
        with mp.Pool(int(os.environ.get("CORES","5"))) as p: d=pd.DataFrame(p.imap_unordered(one,J))
        d['fixed']=th if th is not None else np.nan; d.to_csv(OUT,mode='a',header=not os.path.exists(OUT),index=False); print(len(d),'histories in',round(time.time()-t0),'s; seconds each: making',d.make_s.mean().round(1),'trace',d.trace_s.mean().round(1),'neighbour',d.nb_s.mean().round(1)); print(d.groupby('kind')[['trace','nb','trace_r','nb_r','trace_z','nb_z','L']].median().round(2).to_string())
    else:
        d=pd.read_csv(OUT); d['fixed']=d.fixed.fillna(-1); print(d.groupby(['kind','fixed']).size().to_dict())
        for m in ('trace','nb'):
            o=d[d.kind=='one'][m]; c=o.quantile(.95); print(f'\n{m}: score that only 5% of ordinary one-migration histories pass: {c:+.2f}; borders recovered r = {d[m+"_r"].mean():.2f}')
            for (k,f),g in d.groupby(['kind','fixed']):
                n=len(g); p=(g[m]>c).mean(); print(f'   {k:6s} {"share "+str(f) if f>0 else "":10s} median {g[m].median():+.2f}  passes {p:.0%} (+-{1.6*np.sqrt(max(p*(1-p),.01)/n):.0%})'+(f'  line found, overlap {g[m+"_z"].mean():.2f}' if k=='two' else ''))
