"""Accurate, differentiable solution of the word-tracing equation, written by the independent auditor (28 December) after finding the first version (trace_model.grow) too coarse."""
import sys; sys.path.insert(0,'code'); import numpy as np,torch; D=torch.float64; V=31
def grow(C,L,B0=None,n=8,m=9):
    h=L/n; G=C-torch.diag(1+C.sum(1)); eye=torch.eye(V,dtype=D); e=h/2**m; P=torch.linalg.matrix_exp(G*e); W0=torch.diag_embed(eye) # V x V x V : e_k e_k'
    W=e/2*(W0+P@W0@P.T)
    for _ in range(m): W=W+P@W@P.T; P=P@P
    M=torch.diagonal(W,dim1=1,dim2=2).T; Mi=torch.linalg.inv(M)
    def step(X,t): Y=P@X@P.T; d=(t-torch.diagonal(Y,dim1=-2,dim2=-1))@Mi.T; return Y+torch.einsum('...k,kij->...ij',d,W)
    A=torch.ones(V,V,dtype=D); B=None if B0 is None else torch.as_tensor(B0,dtype=D)
    for _ in range(n):
        A=step(A,1.)
        if B is not None: B=step(B,0.)
    return A,B
if __name__=='__main__':
    import trace_model as T,history_worlds as H,time; from scipy.linalg import expm
    def ex(C,L,A0):
        r=C.sum(1);s=(r[:,None]+r[None]+2);I=np.eye(V);off=(1-I).ravel(); Q=(np.kron(C,I)+np.kron(I,C)-np.diag(s.ravel()))*off[:,None]; return (expm(Q*L)@A0.ravel()).reshape(V,V)
