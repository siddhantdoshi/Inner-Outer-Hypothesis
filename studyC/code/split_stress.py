"""How solid are the odds when border difficulty comes from the other list? Leaves out each language and each form in turn, and describes the splits. Usage: split_stress.py A C  (test list A with borders from list C)"""
import sys; sys.path.insert(0,'code'); import numpy as np,real_test as T,split_total as Q,split_peaks as S; from real_test import NM,K,V; from split_total import given; from multiprocessing import Pool
def run(a): n,X,M,J,sw=a; t,p,g,Z,v=Q.total(X,M,given(X,M,J)[0],1,sweeps=sw,N=120,starts=1,detail=True); return n,t,g,Z[np.argsort(-v)[:3]],np.sort(v)[::-1][:3]
if __name__=='__main__':
    a,b=sys.argv[1:3]; X,M,names=T.data(a); XB,MB,_=T.data(b); JB=K.ordinary(XB,MB)[1]; j=[('all',X,M,JB,50)]
    for i in range(V):
        m=M.copy(); m[:,i]=0; mb=MB.copy(); mb[:,i]=0; ok=((X*m).sum(1)>=2)&((m-X*m).sum(1)>=2); j.append(('- '+NM[i],X[ok],m[ok],JB,25))
    for f in range(len(X)): k=np.arange(len(X))!=f; j.append((names[f],X[k],M[k],JB,25))
    P=Pool(int(__import__('os').environ.get('PROCS',3))); r=P.map(run,j,chunksize=2); n,t,g,Z,v=r[0]; print(f'{a} with borders from {b}: x{t:.3g}'); X_,G,FT=S.tables(X,M,given(X,M,JB)[0])
    for z,w in zip(Z,v): k=(z@X_.T).astype(int); q=(z@M.T).astype(int); s=G[np.arange(len(X)),q,k]/np.log(10); o=np.argsort(-s); print(f'  split x{2*np.exp(w):.3g}: other side from Hindi:',', '.join(NM[i] for i in np.flatnonzero(z)),'| follow it (log10 R):',', '.join(f'{names[i][3:]} {s[i]:.1f}' for i in o[:8]))
    x=sorted(r[1:],key=lambda y:y[1]); L=[y for y in x if y[0][:2]=='- ']; F=[y for y in x if y[0][:2]!='- ']; sh=lambda q:', '.join(f'{y[0].lstrip("- ")} x{y[1]:.2g}' for y in q); print('without one language, lowest:',sh(L[:8]),'... highest:',sh(L[-3:])); print('without one form, lowest:',sh(F[:10]),'... highest:',sh(F[-3:]))
