"""What makes a second migration hard to see? Networks taught on 136,000 histories (loans in at most 30% of the words), 24,000 held back, split by the lowest and highest third of each setting. Finds at the 5% false-alarm bar, set within each group."""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,history_words as H,history_frozen as F
X,y=H.load(1_000_000,2_000_000,keys='Xy',kind='w5'); q=y[:,15]<=.3; h=np.arange(len(X))>=136000; S=[F.teach(X[q&~h],y[q&~h,1],s) for s in range(3)]; X,y=X[q&h],y[q&h]; s=F.score(S,X); H.tell('all held back',s,y); two=y[:,1]==1; o=[]
N=dict(L='time, in word changes',slow='speed of the test words',spread='spread of word speeds',vsd='spread of language speeds',ease='borders easier in the middle',far='copying beyond neighbours',cut='languages cut off',k='strength of the centre',slowedge='edges change slowly (low = slower)',late='late loans',dial='dialect differences at the start',patchy='patchy start',syn='second words')
def f(m): c=np.quantile(s[m&~two],.95); q=m&two&(y[:,2]>.3); return (s[q]>c).mean(),(s[q]>np.log(20)).mean()
for i,(k,nm) in enumerate(N.items()):
    v=y[:,6+i]; a,b=np.quantile(v,[1/3,2/3]); lo,hi=(v<=a),(v>=b) if b>v.min() else (v>v.min()); 
    if a==b: lo,hi=(v==np.median(v)),(v!=np.median(v))
    x,z=f(lo),f(hi); o.append((nm,lo.sum(),hi.sum(),x[0],z[0],x[1],z[1],x[0]-z[0]))
o=pd.DataFrame(o,columns='setting n_low n_high found_low found_high over20_low over20_high difference'.split()).sort_values('difference',key=abs,ascending=False).round(2); o.to_csv('results/history_limits.csv',index=False); print(o.to_string(index=False))
