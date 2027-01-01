from lib import *
import lib
setup(False); y,z,N,two,bur,oldb,none=(getattr(lib,k) for k in 'y z N two bur oldb none'.split())
base=np.c_[rate('b'),rate('s')]; ag=np.c_[rate('b',(1,2)),rate('s',(1,2))]; lv=np.c_[leave('bl'),leave('sl')]; full=np.c_[base,ag,lv]; w_=y[:,5]
O=two|oldb; tr,te=split(4)
print('positive share',O.mean().round(3),'of them old burst only',(oldb&~two).sum()/O.sum())
# 1 the claim, by kind of history and by burst date
for nm,X in(('today',base),('ages+leavers',full),('ages+leavers+20 very slow',np.c_[full,rate('v20',(0,1,2))])):
    C=[]
    for k in(4,0,1):
        a,b=split(k); c=cal(fit(X,O,a)(X[b]),O[b]); show(f'O {nm} fold {k}',c,O[b]); C.append((b,c))
    b=np.concatenate([i for i,_ in C]); c=np.concatenate([j for _,j in C]); bo=bur[b]&~two[b]
    print('   yes: two no later burst',(c[two[b]&~bur[b]]>L20).mean().round(3),'two with burst',(c[two[b]&bur[b]]>L20).mean().round(3),'nothing',(c[none[b]]>L20).mean().round(4),'| burst only, by century of burst (12 = 300 BCE):',{f'{i}-{j-1}':(round(float((c[bo&(w_[b]>=i)&(w_[b]<j)]>L20).mean()),3),int((bo&(w_[b]>=i)&(w_[b]<j)).sum())) for i,j in((2,6),(6,9),(9,11),(11,12),(12,13),(13,15),(15,20),(20,27),(27,36))})
    print('   true odds among those over 20:1',((c>L20)&O[b]).sum()/O[b].sum(),'/',((c>L20)&~O[b]).sum()/(~O[b]).sum())
# 2 label date moved while the age mark stays at 300 BCE
for cutd,nm in((8,'700 BCE'),(10,'500 BCE'),(12,'300 BCE'),(14,'100 BCE'),(17,'200 CE')):
    t=two|(bur&(w_<cutd)); a,b=split(4)
    for xn,X in(('today',base),('ages+leavers',full)): show(f'line older than {nm}; {xn}',cal(fit(X,t,a)(X[b]),t[b]),t[b])
# 3 question: old split, yes or no, later bursts only as nuisance (bursts before 300 BCE removed); and how common later bursts are
ok=~oldb; 
for share in(.5,.25,.1,0.):
    w=np.where(bur,share/(1-share) if share else 0,1.)*ok; a,b=split(4); a=a[w[a]>0]; 
    for xn,X in(('today',base),('ages+leavers',full)):
        m=fit(X,two,a,w=w); bb=b[w[b]>0]; s=m(X[bb]); c=cal(s,two[bb],w[bb]); wb=w[bb]; f=lambda g:(wb*g*(c>L20)).sum()/(wb*g).sum(); print(f'old split against none or later burst; bursts in {share:.0%} of histories; {xn}: clear yes {f(two[bb]):.3f} false yes {f(~two[bb]):.4f} {time.time()-t0:.0f}s',flush=True)
