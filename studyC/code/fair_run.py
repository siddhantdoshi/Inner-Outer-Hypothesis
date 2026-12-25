"""The corrected comparison (F1-F4). Usage: fair_run.py LIST fixed|own SEED ; LIST = A, AS, C, loans, loansurveyed, Ahindi (standard Hindi)"""
import sys; sys.path.insert(0,'code'); import fair_spread as S,fair_model as F,centre_model as C,real_test as T,bayes_masked as K,numpy as np,pandas as pd
g=lambda x:'x%.3g'%10**x; one=np.ones(75)
def lists(w):
    if w.startswith('loan'): import centre_matched as Q; return Q.loans('surveyed' if 'sur' in w else 'all')
    if w=='Ahindi':
        import centre_hindi as H; s=np.array(H.new('WESTERNHINDIHINDOSTANI')[0]); X,M,_=T.data('A'); X=X.copy(); M=M.copy(); X[:,C.HI]=(s==1); M[:,C.HI]=(s>=0); k=(X.sum(1)>=3)&((M-X).sum(1)>=3); return X[k],M[k]
    return T.data(w)[:2]
def fixed(t,J,seed,N=800,T_=30): O,J,_,st=t.ord.fit(J=J); return S.odds(t,O,J,st,N,T_,seed)
def own(t,starts,seed,its=4,N=200,T_=20,final=(800,30)):
    ones=[];twos=[]
    for a,J0 in enumerate(starts):
        o,_=F.basin(t,J0,its=its+1,two=False); ones.append(o); O,J,_,st=t.ord.fit(J=J0); st=(np.log(J),st[1],st[2]); import torch; st=(torch.tensor(st[0]).double(),st[1],st[2])
        for i in range(its): bf,d=S.odds(t,O,J,st,N,T_,seed+10*a+i); O,J,pr,st=t.ord.fit(d['ordi'],st,steps=40)
        e,*_=t.one(O,J); bf,d=S.odds(t,O,J,st,*final,seed+10*a+9); twos.append((O.sum()+pr+e+bf,F.laplace(t,d['ordi'],st),J,d))
    v=lambda x:x[0]+x[1]; a,b=max(ones,key=v),max(twos,key=v); return (v(b)-v(a))/np.log(10),(max(x[0] for x in twos)-max(x[0] for x in ones))/np.log(10),b[3],[(v(x)-v(a))/np.log(10) for x in twos],a[2]
def side(d): z=d['z']; z=np.where(z[:,[C.HI]]==1,z,1-z).mean(0); return ' '.join(f'{n} {v:.1f}' for n,v in sorted(zip(C.NM,z),key=lambda q:-q[1]))
if __name__=='__main__':
    w,mode,s=sys.argv[1],sys.argv[2],int(sys.argv[3]); sys.argv=['x','lib']; F.switch(True); S.ring(__import__('os').environ.get('RING','1')=='1'); X,M=lists(w); t=C.Test(X,M); JO=K.ordinary(X,M)[1]; JC=K.ordinary(*T.data('A' if w=='C' or w.startswith('loan') else 'C')[:2])[1]
    if mode=='own': r,r0,d,al,_=own(t,[JO,JC,one],s); print(w,len(X),s,'own borders',g(r),'| untuned charge',g(r0),'| per start',' '.join(map(g,al)),'| share %.2f'%d['share'].mean(),'|',side(d),flush=True)
    else:
        for n,J in (('own (one story\'s)',JO),('other list',JC),('equal',one)): b,d=fixed(t,J,s); print(w,len(X),s,'fixed borders:',n,g(b/np.log(10)),'| share %.2f'%d['share'].mean(),'|',side(d),flush=True)
