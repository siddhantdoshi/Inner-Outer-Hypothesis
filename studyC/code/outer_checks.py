"""Checks of the catalogue (note 21, rule O8). Usage: outer_checks.py rules | blank | bihar | ways (ten other cut-offs for the middle; also without the words whose grouping is unsure)"""
import sys; MODE=sys.argv[1] if len(sys.argv)>1 else ''; sys.path.insert(0,'code'); import outer_catalogue as O,numpy as np,multiprocessing as mp
if __name__=='__main__':
    O.load_middle(); B=O.rows()
    if MODE=='rules':
        for nm,k in (('as committed',{}),('60 degrees',dict(angle=60)),('120 degrees',dict(angle=120)),('inside at most 15%',dict(cap=.15)),('inside at most 35%',dict(cap=.35)),('middle from Lists A and S only',dict(lists='AS'))):
            K=[(r,s) for r in B if (s:=O.score(r,**k))]; t=O.tally([s for _,s in K],quiet=True); f=lambda x:f'{x[2]} real, {x[3]:.0f} by luck ({x[4]:.0f} to {x[5]:.0f}; as many in {x[6]:.1%})'; print(f'{nm}: OUTER {f(t[1])} | INNER {f(t[4])} |',', '.join(f"{r['meaning']} {r['word']}" for r,s in sorted(K,key=lambda z:z[1]['chance']) if s['outer'] and s['chance']<=.05),flush=True)
        for r in B:
            if r['word'] in ('rū́pya','-lā','upaviśati','kútra'): 
                s=O.score(r); print(r['meaning'],r['word'],f"outer {s['ko']}/{s['no']} inner {s['ki']}/{s['ni']} chance {s['chance']:.3f} | inner with it:",', '.join(O.NM[i] for i in np.flatnonzero((r['x']==1)&s['inn'])),'| between:',', '.join(O.NM[i] for i in np.flatnonzero((r['x']==1)&~s['inn']&~s['out'])))
    if MODE=='blank': # planted nothing: smooth random patches made by a different method (form_shapes_null.py), judged against the shuffled maps
        import form_shapes_null as W; g=np.random.default_rng(8); hit=[]; hin=[]; n=0
        for r in B:
            m=(r['x']>=0).astype(int); x=(r['x']==1).astype(int); p,c=W.partners(x,m,n=3)
            for y in p: 
                s=O.score(dict(r,x=np.where(m==1,y,-1).astype(np.int8)))
                if s: n+=1; hit.append(s['outer'] and s['chance']<=.05); hin.append(s['inner'] and s['chance_in']<=.05)
        print(f'planted nothing: {n} invented patchy words; called outer at 5%: {np.mean(hit):.1%}; called inner at 5%: {np.mean(hin):.1%}')
    if MODE=='ways':
        import pandas as pd; from list_fixes import UNSURE
        def cut(a,b,l,r):
            N,P0,I0,P,I=O.Q; k=np.array([x in l for x,_,_ in N])&~np.array([(x==r['list'] and m==r['meaning']) or w==r['word'] for x,m,w in N]); s=I0[k].sum(0)/P0[k].sum(); return s>=a,s<=b,s,None,None
        W=[('rule',0,0)]+[(x,y,'ASC') for x,y in ((.6,.25),(.55,.25),(.5,.2),(.5,.25),(.5,.3),(.45,.25),(.45,.35),(.4,.35),(.4,.399))]+[(.5,.25,'AS')]; T={}
        for w in W:
            K=[(r,s) for r in B if (s:=O.score(r,sets=None if w[0]=='rule' else cut(*w,r)))]; q=lambda K:O.tally([s for _,s in K],quiet=True); f=lambda x:f'{x[2]} real, {x[3]:.0f} by luck ({x[4]:.0f} to {x[5]:.0f}; as many in {x[6]:.1%})'; t=q(K); u=q([(r,s) for r,s in K if r['meaning'] not in UNSURE]); s0=K[0][1]
            print(f"{w}: {s0['inn'].sum()} inner, {s0['out'].sum()} outer | OUTER 5% {f(t[1])}; without unsure words {f(u[1])} | 1% {f(t[0])} | INNER 5% {f(t[4])}",flush=True)
            for r,s in K: T.setdefault((r['list'],r['meaning'],r['word']),[]).append((s['chance'] if s['outer'] else 1,s['chance_in'] if s['inner'] else 1))
        d=pd.DataFrame([(*k,len(v),sum(a<=.05 for a,_ in v),sum(a<=.2 for a,_ in v),round(float(np.median([a for a,_ in v])),3),sum(b<=.05 for _,b in v),round(float(np.median([b for _,b in v])),3)) for k,v in T.items()],columns='list meaning word ways outer_at_5 outer_at_20 outer_median inner_at_5 inner_median'.split()); d.to_csv('results/outer_ways.csv',index=False); print(d[d.outer_at_20>=3].sort_values(['outer_at_5','outer_at_20'],ascending=False).to_string(index=False))
    if MODE=='bihar': # tried after seeing the data (audit): the classic claim puts Bihar outside, our middle puts it inside
        inn,out,*_=O.middle(np.zeros(len(O.Q[0]),bool)); b=np.array([n in ('Maithili','Magahi','Bhojpuri','Sadri') for n in O.NM])
        for nm,i,o in (('our middle, fixed',inn,out),('Bihar and Sadri outside',inn&~b,out|b),('Bihar and Sadri left out',inn&~b,out)):
            K=[(r,s) for r in B if (s:=O.score(r,sets=(i,o,None,None,None)))]; t=O.tally([s for _,s in K],quiet=True)[1]; print(f'{nm}: 5% {t[2]} real, {t[3]:.0f} by luck; as many in {t[6]:.1%} |',', '.join(f"{r['meaning']} {r['word'][:22]} {s['ko']}/{s['no']} {s['ki']}/{s['ni']} {s['chance']:.3f}" for r,s in sorted(K,key=lambda z:z[1]['chance']) if s['outer'] and (s['chance']<=.05 or r['word'] in ('-l-','rū́pya','sá/tá-'))))
        K=[s for r in B if (s:=O.score(r))]; print('words that could reach 5% at all:',sum(s['hits'][.05].any() for s in K),'of',len(K))
