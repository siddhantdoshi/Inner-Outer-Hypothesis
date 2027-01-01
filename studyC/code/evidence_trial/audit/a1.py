from lib import *
import lib
setup(True); from lib import *
y,z,N,two=lib.y,lib.z,lib.N,lib.two
print('files',[(f.split('_')[-1],len(g['y'])) for f,g in zip(FN,F)]); print('seed dup',len(Y)-len(np.unique(Y[:,0])),'N no burst',N,'late max',Y[:,3].max(),'two share',two.mean())
b=get('b').astype(np.float32)[:,:465]; 
# near copies: nearest learner of each judged history versus nearest judged
tr,te=split(4); A=b-b.mean(0); G=torch.tensor(A).to(DEV); D=torch.cdist(G[te[:1000]],G); D[torch.arange(1000),torch.tensor(te[:1000]).to(DEV)]=9e9
print('nearest distance to learners',np.quantile(D[:,tr].min(1)[0].cpu().numpy(),[0,.01,.5]).round(3),'to other judged',np.quantile(D[:,te].min(1)[0].cpu().numpy(),[0,.01,.5]).round(3))
cs=Y[:,2:]; print('identical settings rows (L)',len(Y)-len(np.unique(Y[:,6])))
L=z[two][:,0]; u,n=np.unique(L,axis=0,return_counts=True); print('true lines',len(L),'different',len(u),'top 20 cover',np.sort(n)[::-1][:20].sum()/len(L),'top 160',np.sort(n)[::-1][:160].sum()/len(L),'seen twice+',n[n>1].sum()/len(L),'share with <=3 or >=28',((L.sum(1)<=3)|(L.sum(1)>=V-3)).mean())
for mode in('theirs','as often'):
    for k in(0,3,6):
        told,_=mk_told(mode,tr); X=given(told,k,k+1,[]); s=fit(X,two,tr,2)(X[te]); show(f'LINE ALONE, no words; pool {mode}, {k} wrong',cal(s,two[te]),two[te])
base=np.c_[rate('b'),rate('s')]; c=cal(fit(base,two,tr)(base[te]),two[te]); show('today',c,two[te])
