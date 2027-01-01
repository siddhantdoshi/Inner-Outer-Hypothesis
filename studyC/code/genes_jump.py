"""Step 1C (note 26): does steppe ancestry (or the date of mixing) fall off smoothly from the north-west, or jump across a line? One study at a time, groups compared within the same broad social class.
genes_jump.py -> results/genetics_jump.csv"""
import numpy as np,pandas as pd,sys; R=np.random.default_rng(0); SRC='Narasimhan 2018 preprint, Data S3'
def km(la,lo,a,b): q=np.pi/180; return 6371*np.arccos(np.clip(np.sin(la*q)*np.sin(a*q)+np.cos(la*q)*np.cos(a*q)*np.cos((lo-b)*q),-1,1))
def load(f,val,se):
    d=pd.read_csv(f'data/genetics/{f}'); d=d[(d.source==SRC)&(d.family=='Indo-European')&d[val].notna()&d.lat.notna()]; c='state_or_place' if 'state_or_place' in d else 'place'
    d=d[~d[c].fillna('').str.contains('igrants')]; d=d[(d.lat>19)|d[c].fillna('').str.contains('Goa|Mangalore|Kumta|kumta')] # people sampled abroad have no place; southern groups listed as Indo-European but living among Dravidian speakers are left out, Konkani ones kept
    d=d.assign(v=d[val]*(100 if val=='steppe' else 1),s=d[se]*(100 if val=='steppe' else 1),cls=d.social_class.fillna('unknown').replace({'unknown':'other'})); return d.reset_index(drop=True)
def steps(d,least=6):
    """every cut of the map by a straight line, and every circle, with enough groups on both sides"""
    x,y=(d.lon-d.lon.mean())*np.cos(25*np.pi/180)*111,(d.lat-d.lat.mean())*111; S={}
    for a in np.arange(0,180,15):
        p=x*np.cos(a*np.pi/180)+y*np.sin(a*np.pi/180)
        for c in np.quantile(p,np.linspace(.08,.92,18)): z=(p>c).values; S[z.tobytes() if z[0] else (~z).tobytes()]=(z,f'straight cut at {a} degrees')
    for la in np.arange(20,33,2.):
        for lo in np.arange(71,88,2.):
            for r in(200,300,450,600): z=(km(d.lat,d.lon,la,lo)<r).values; S.setdefault(z.tobytes() if z[0] else (~z).tobytes(),(z,f'{r} km round {la:.0f} N {lo:.0f} E'))
    return [s for s in S.values() if least<=s[0].sum()<=len(d)-least]
def fit(d,S):
    far=km(d.lat,d.lon,34.8,72.4).values/1000; B=np.c_[pd.get_dummies(d.cls).values.astype(float),far,far**2]; B=B[:,np.abs(B).sum(0)>0]; H=B@np.linalg.pinv(B); M=np.eye(len(d))-H; Z=np.stack([s[0] for s in S]).astype(float)@M; n=(Z**2).sum(1); ok=n>1.5; return H,M,Z,n,ok,len(d)-np.linalg.matrix_rank(B)-1
def best(v,F):
    H,M,Z,n,ok,df=F; r=M@v; b=Z@r/np.maximum(n,1e-9); sse=(r**2).sum()-b**2*n; t=np.where(ok,np.abs(b)*np.sqrt(n/np.maximum(sse/df,1e-9)),0); i=t.argmax(); return t[i],i,b[i]
def shuffled(v,cls,F,n=1000):
    H,M=F[:2]; f,r=H@v,M@v; o=[]
    for _ in range(n):
        q=r.copy()
        for c in np.unique(cls): i=np.flatnonzero(cls==c); q[i]=r[R.permutation(i)]
        o.append(best(f+q,F)[0])
    return np.array(o)
def go(nm,d,rows,sizes):
    S=steps(d); F=fit(d,S); v=d.v.values; cls=d.cls.values; t,i,b=best(v,F); N=shuffled(v,cls,F); r=F[1]@v; p=(1+(N>=t).sum())/1001; print(f'\n{nm}: {len(d)} groups, {len(S)} possible lines; spread left after class and distance {r.std():.1f}; best line: {S[i][1]}, {S[i][0].sum()} groups inside, jump {b:+.1f}, chance of one as good {p:.3f}'); bar=np.quantile(N,.95); pw={}
    for z in sizes:
        hit=[]
        for _ in range(200): q=F[0]@v+R.permutation(r); j=R.integers(len(S)); hit.append(best(q+z*S[j][0],F)[0]>bar)
        pw[z]=np.mean(hit)
    print('   planted jumps found:',{k:round(x,2) for k,x in pw.items()}); rows.append(dict(test=nm,groups=len(d),best_line=S[i][1],jump=round(b,2),chance=round(p,3),spread=round(r.std(),2),**{f'found_if_jump_{k}':round(x,2) for k,x in pw.items()})); return S[i][0]
if __name__=='__main__':
    rows=[]; d=load('genetics_ancestry.csv','steppe','steppe_se'); print(d.cls.value_counts().to_dict()); far=km(d.lat,d.lon,34.8,72.4)/1000
    for c,g in d.groupby('cls'): print(c,len(g),'mean',round(g.v.mean(),1),'fall per 1,000 km',round(np.polyfit(far[g.index],g.v,1)[0],1))
    z=go('steppe share, all groups',d,rows,(3,5,8)); print('   inside:',', '.join(d.group[z]) if z.sum()<len(d)/2 else 'outside: '+', '.join(d.group[~z]))
    go('steppe share, without tribal groups',d[d.cls!='tribal'].reset_index(drop=True),rows,(3,5,8)); go('steppe share, groups of 4 people or more',d[d.n>=4].reset_index(drop=True),rows,(3,5,8)); go('steppe share, high and middle only',d[d.cls.isin(['high','middle'])].reset_index(drop=True),rows,(3,5,8))
    d=load('genetics_dates.csv','date_generations','se'); w=1/d.s**2; m=(w*d.v).sum()/w.sum(); print('\ndates: average',round(m,1),'generations; spread beyond the stated errors: chi2 per group',round((w*(d.v-m)**2).sum()/(len(d)-1),2)); go('date of mixing (generations)',d,rows,(15,30,45)); pd.DataFrame(rows).to_csv('results/genetics_jump.csv',index=False)
