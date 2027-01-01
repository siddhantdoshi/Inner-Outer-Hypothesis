"""A sealed check before the second attempt. The invented histories were matched to ten overall figures of the real slow words, so rule 3 can hardly fail any more. These ten other properties were not matched. They are worked out inside the run, and only 'pass' or 'stop' is ever printed or saved, because some of them lean towards one story. Proposed by the third auditor.
sealed_check.py   -> how often invented histories of each kind are stopped"""
import sys; sys.path.insert(0,'code'); import numpy as np; from history_real import V,iu,BU
I,J=iu; Dm=(BU[:,None]==np.arange(5)).astype(float); Dm/=Dm.sum(0); inb=lambda p:p-(Dm.T@p)[BU]; GR=np.zeros((V,V),bool); GR[I[BU==0],J[BU==0]]=True; GR|=GR.T
def pieces(m):
    left=set(np.flatnonzero(m)); n=0
    while left:
        st=[left.pop()]; n+=1
        while st:
            i=st.pop(); nb=[j for j in left if GR[i,j]]; left.difference_update(nb); st+=nb
    return n
def properties(Eb,Kb,Et,Kt,cells):
    """how slow-word agreement follows border-word agreement once distance is allowed for (4), how alike languages are on average in both (1), and the shape of the slow words' maps (5)"""
    P=[(E&K).sum(0)/np.maximum(K.sum(0),1) for E,K in((Eb,Kb),(Et,Kt))]; b,t=map(inb,P); sl=(b@t)/(b@b); L=lambda p:np.bincount(I,p,V)+np.bincount(J,p,V); w=(Et&Kt).sum(1)/np.maximum(Kt.sum(1),1); big,sec,sc=[],[],[]
    for c in cells:
        al={}
        for i,x in enumerate(c):
            for a in (x or ()): al.setdefault(a,np.zeros(V,bool))[i]=True
        k=sum(bool(x) for x in c); z=sorted((m.sum() for m in al.values()),reverse=True)+[0]; big.append(z[0]/k); sec.append(z[1]/k); sc+=[pieces(m)-1 for m in al.values() if m.sum()>1]
    return np.array([np.corrcoef(b,t)[0,1],sl,(t-sl*b).std(),t.std(),np.corrcoef(L(P[0]),L(P[1]))[0,1],(w>.95).mean(),((w-w.mean())**3).mean()/w.std()**3,np.mean(big),np.mean(sec),np.mean(sc)])
def invented(WW):
    import history_gains as G,history_real as Q; M=G.masks(); K=np.r_[M['b'],M['t']]; k=K[:,I]&K[:,J]; o=[]
    for W in WW: x=W[:,:2].transpose(0,2,1).astype(np.int64); E=Q.same(x)&k; o.append(properties(E[:93],k[:93],E[93:],k[93:],[[set(x[m,i].tolist()) if K[m,i] else None for i in range(V)] for m in range(93,152)]))
    return np.array(o)
def stop(p,H): lo,hi=np.quantile(H,[.005,.995],0); return bool(((p<lo)|(p>hi)).sum()>=2)
if __name__=='__main__':
    sys.argv=['x','none']; import attempt2 as A; X,W,y,Z=A.bank(2_000_000,3_000_000); H=invented(W); h=np.arange(len(H))%2==0; g=(y[:,1]+2*(y[:,4]>0)).astype(int); s=np.array([stop(H[i],H[h!=h[i]]) for i in range(len(H))]); print(len(H),'histories; stopped: neither, split only, burst only, both',[s[g==j].mean().round(3) for j in range(4)])
