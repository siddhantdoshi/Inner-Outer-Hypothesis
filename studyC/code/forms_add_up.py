"""How do single forms add up to one total? (asked by Siddhant, 2026-12-25). Uses the reliable totals of split_total.py, for list A, with border difficulty learnt from A itself (own) and from list C.
1. every form tested alone, then multiplied; 2. the total as forms are added in random order; 3. what each form adds: total with all / total without it; 4. which borders come out hard, and whether A and C agree.
Usage: forms_add_up.py -> results/forms_add_up.txt, results/forms_added_value.csv"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,real_test as T,split_total as Q; from real_test import K,NM,EA,L; from split_total import given; from multiprocessing import Pool; from scipy.stats import spearmanr
def go(a): X,M,O,sw=a; return Q.total(X,M,O,1,sweeps=sw,N=100,starts=1)[0]
if __name__=='__main__':
    f=open('results/forms_add_up.txt','w')
    def say(*x): print(*x,flush=True); print(*x,file=f)
    P=Pool(int(__import__('os').environ.get('PROCS',6))); X,M,names=T.data('A'); XC,MC,_=T.data('C'); O,J=K.ordinary(X,M); JC=K.ordinary(XC,MC)[1]; n=len(X); g=np.random.default_rng(1); sizes=[1,5,10,20,30,40,50]; ords=[g.permutation(n) for _ in range(4)]; out={}
    for nm,o in (('own',O),('C',given(X,M,JC)[0])):
        jobs=[(X,M,o,40)]+[(np.delete(X,i,0),np.delete(M,i,0),np.delete(o,i),25) for i in range(n)]+[(X[p[:k]],M[p[:k]],o[p[:k]],25) for p in ords for k in sizes]+[(X[[i]],M[[i]],o[[i]],4) for i in range(n)]
        r=np.array(P.map(go,jobs,chunksize=2)); full=r[0]; adds=full/r[1:n+1]; run=r[n+1:n+1+4*len(sizes)].reshape(4,-1); alone=r[-n:]; out[nm]=adds
        say(f'list A, borders {nm}: total x{full:.3g}. Each form alone x{alone.min():.2f} to x{alone.max():.2f}; those multiplied together x{np.prod(alone):.2g}'); say(f'   running total after {sizes} and all {n} forms, four random orders:')
        for x in run: say('     ',' '.join(f'x{v:.2g}' for v in [*x,full]))
        q=np.argsort(-adds); s=lambda q:', '.join(f'{names[i][3:]} x{adds[i]:.2f}' for i in q); say('   what a form adds, most:',s(q[:8])); say('   least:',s(q[::-1][:8])); say(f'   raise the total: {(adds>1.02).sum()}, lower it: {(adds<.98).sum()}, about nothing: {((adds<=1.02)&(adds>=.98)).sum()}')
    pd.DataFrame(dict(form=names,adds_own_borders=out['own'].round(3),adds_borders_from_C=out['C'].round(3))).sort_values('adds_borders_from_C',ascending=False).to_csv('results/forms_added_value.csv',index=False)
    ll=L[['lon','lat']].values; d=np.array([np.hypot((ll[i,0]-ll[j,0])*np.cos(np.radians(24)),ll[i,1]-ll[j,1])*111 for i,j in EA]); s=spearmanr(J,JC); say(f'\nborders: {len(EA)}. Ease learnt from A against C: rank correlation {s[0]:.2f} (p={s[1]:.1g}). Ease against distance: A {spearmanr(J,d)[0]:.2f}, C {spearmanr(JC,d)[0]:.2f}')
    m=np.log(J)+np.log(JC); o=np.argsort(m); h=lambda k:f'{NM[EA[k,0]]}-{NM[EA[k,1]]} ({J[k]:.2f}, {JC[k]:.2f})'; say('   hardest (ease in A, in C; 1 = average):',', '.join(h(k) for k in o[:14])); say('   easiest:',', '.join(h(k) for k in o[::-1][:10]))
    IN=['Braj','Kannauji','Bundeli','Awadhi','Bagheli','Bhojpuri','Magahi','Maithili','Sadri','Malvi','Nimadi','Marwari','Dhundari','Hindi-Urdu','Haryanvi','Chhattisgarhi']; a=np.isin([NM[i] for i in EA[:,0]],IN); b=np.isin([NM[i] for i in EA[:,1]],IN); gm=lambda q:np.exp(np.mean(np.log(q))); say(f'   average ease, borders between middle and edges ({(a!=b).sum()}): A {gm(J[a!=b]):.2f}, C {gm(JC[a!=b]):.2f}; borders inside either ({(a==b).sum()}): A {gm(J[a==b]):.2f}, C {gm(JC[a==b]):.2f}')
