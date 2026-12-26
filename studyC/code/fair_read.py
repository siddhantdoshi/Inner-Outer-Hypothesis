"""Reads results/fair/all.txt (columns: fair_worlds.py, fair_real.py) and compares the dividing lines of the lists"""
import numpy as np,sys; sys.path.insert(0,'code')
W={}
for l in open('results/fair/all.txt'):
    a=l.split('|')[0].split()
    if a[0] in('oneS','spread15','spread30'): W.setdefault(a[0],[]).append([float(x) for x in a[2:7]])
for k,v in W.items():
    v=np.array(v); print(k,len(v),'log10 odds, own borders: median %.1f, range %.1f to %.1f'%(np.median(v[:,0]),v[:,0].min(),v[:,0].max()),'| other-list borders: %.1f, %.1f to %.1f'%(np.median(v[:,3]),v[:,3].min(),v[:,3].max()),'| above x20 / x3 / below x1/3 / x1/20:',[(int((v[:,0]>np.log10(20)).sum())),int((v[:,0]>np.log10(3)).sum()),int((v[:,0]<-np.log10(3)).sum()),int((v[:,0]<-np.log10(20)).sum())],'| share',np.round(np.quantile(v[:,4],[0,.5,1]),2),'| in the real range 4.3-5.4:',int(((v[:,0]>=4.3)&(v[:,0]<=5.4)).sum()),'at or above 4.3:',int((v[:,0]>=4.3).sum()),'at or below 5.4:',int((v[:,0]<=5.4).sum()))
import centre_model as C; T='/private/tmp/claude-501/s/796253058848/scratchpad/'; P={}
for w in ('A_1_own','A_2_own','AS_1_own','C_1_own','loans_1_own','loansurveyed_1_own'):
    d=np.load(T+f'real_{w}.npz'); z=d['z']; z=np.where(z[:,[C.HI]]==1,z,1-z); P[w]=z.mean(0)
print('%-15s'%'side of Hindi',*P); [print('%-15s'%n,*['%6.2f'%P[w][i] for w in P]) for i,n in enumerate(C.NM)]
