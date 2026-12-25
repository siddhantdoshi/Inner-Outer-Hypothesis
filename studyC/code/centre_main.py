"""Rule S8: the main run. Usage: centre_main.py LIST (A|AS|C) CENTRE (0 none|1 one|2 two)"""
import sys; sys.path.insert(0,'code'); import centre_model as C,real_test as T,bayes_masked as K,numpy as np,pandas as pd
w,k=sys.argv[1],int(sys.argv[2]); X,M,nm=T.data(w); other=K.ordinary(*T.data('C' if w!='C' else 'A')[:2])[1]; s=C.Test(X,M,off=k==0,two=k==2)
for b,J in (('own',None),('other list',other),('equal',np.ones(75))):
    r=[s.run(J=J,seed=q,detail=True) for q in ((1,2,3) if J is None else (1,2))]; d=r[0][1]; sh=np.concatenate([x[1]['share'] for x in r]); c=pd.Series([C.NM[a[0]] for x in r for a in x[1]['centre']]).value_counts(normalize=True).head(4); kp=np.mean([a[2] for a in d['centre']])
    print(f"{w} centres={k} borders={b}: "+' '.join('x%.3g'%10**a[0] for a in r)+f" | carried share mean {sh.mean():.3f}, 95% below {np.quantile(sh,.95):.2f}"+('' if k==0 else f" | centre share {kp:.2f}: "+', '.join(f'{n} {v:.2f}' for n,v in c.items())),flush=True)
    if J is None:
        z=np.concatenate([x[1]['z'] for x in r]); z=np.where(z[:,[C.HI]]==1,z,1-z); print('   with Hindi-Urdu:',' '.join(f'{n} {v:.2f}' for n,v in sorted(zip(C.NM,z.mean(0)),key=lambda t:-t[1]))); pd.DataFrame(dict(form=nm,carried=np.mean([x[1]['mig'] for x in r],0),ordinary=np.mean([x[1]['ordi'] for x in r],0))).to_csv(f'results/centre_forms_{w}_{k}.csv',index=False)
        if w=='A': np.save(f'results/centre_borders_{k}.npy',np.array([d['J1'],d['J2']]))
