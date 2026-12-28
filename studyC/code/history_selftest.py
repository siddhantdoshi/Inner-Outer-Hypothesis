"""Each ingredient of history_real.py switched on alone, against what it must do. Nothing else changes, so every answer is known beforehand."""
import sys; sys.path.insert(0,'code'); import numpy as np,history_real as Q; from trace_model import V,NM,D2
OFF=dict(L=1e-9,slow=1.,spread=.01,vsd=0.,late=0.,wall=1.,moved=0,dial=0.,patchy=0.,syn=0.,own=0.,slip=0.,fuzzy=50.,odd=False,middle=False,cut=0.,far=0.,far_kashmiri=1.,moving=False,slowedge=1.,ease=0.,wave=0.); bad=0
def go(two=0,th=None,**k):
    f,c,X,z=Q.world(7,two,th,raw='all',force={**OFF,**k}); return f,X,z,Q.same(X).mean(0),Q.iu,c
def say(nm,ok,txt): global bad; bad+=not ok; print('ok ' if ok else 'BAD',nm,'-',txt)
f,X,z,S,(i,j),c=go(); say('nothing on',S.min()==1,f'lowest sharing {S.min():.2f}, must be 1')
f,X,z,S,(i,j),c=go(1,(.5,.5)); a=z[i]!=z[j]; say('line, half the words',abs(S[a].mean()-.5)<.15 and S[~a].min()==1,f'across the line {S[a].mean():.2f} (about .5), same side {S[~a].min():.2f} (1)')
f,X,z,S,(i,j),c=go(late=1.); n=np.mean([len(set(w[:,0])) for w in X]); say('loan in every word',S.min()<.7 and n>1.5,f'lowest sharing {S.min():.2f}, words per meaning {n:.2f} (2 where the area has an edge)')
f,X,z,S,(i,j),c=go(late=1.,syn=1.,fuzzy=1e6); b=np.mean([(w[:,0]!=w[:,1]).mean() for w in X]); say('loan, everyone with a second word',b>.2,f'{b:.0%} hold two different words, some of them the old one beside the loan')
f,X,z,S,(i,j),c=go(slip=.2,fuzzy=1e6); say('one-off answers, 20%',abs(S.mean()-.64)<.05,f'sharing {S.mean():.2f}, must be .8 x .8 = .64')
f,X,z,S,(i,j),c=go(slip=.2,syn=1.,own=1.,fuzzy=1e6); b=(X[...,0]!=X[...,1]).mean(); say('own second word',b>.99 and abs(S.mean()-.64)<.05,f'{b:.0%} hold two words, sharing still {S.mean():.2f} (.64)')
f,X,z,S,(i,j),c=go(dial=1.,groups=5); n=np.mean([len(set(w[:,0])) for w in X]); say('five dialects at the start',n==5,f'{n:.1f} words per meaning, must be 5')
f,X,z,S,(i,j),c=go(wave=1.); n=np.mean([len(set(w[:,0])) for w in X]); say('wave over the middle',1.5<n<=2,f'{n:.2f} words per meaning (2)')
f,X,z,S,(i,j),c=go(L=.5,base=-9.,k=0.,d=0.); say('change without copying',abs(S.mean()-np.exp(-1.))<.04,f'sharing {S.mean():.3f}, must be e^-1 = .368')
f1,*_,c=go(L=.5,base=1.5); f0,*_=go(L=.5,base=-1.); say('easier borders',f1[0]>f0[0]+.1,f'neighbours share {f1[0]:.2f} with easy borders, {f0[0]:.2f} with hard ones')
f1,X,z,S,(i,j),c=go(L=.8,base=1.5,far_kashmiri=.001); k=NM.index('Kashmiri'); m=(i==k)|(j==k); say('Kashmiri cut off',S[m].mean()<S[~m].mean()-.05,f'Kashmiri {S[m].mean():.2f}, others {S[~m].mean():.2f}')
f1,*_=go(L=.8,base=0.,ease=3.,centre=NM.index('Braj'),wide=400.); f0,*_=go(L=.8,base=0.,ease=0.,centre=NM.index('Braj')); say('easier near the centre',f1[8]>f0[8]+.05,f'central minus edge borders {f1[8]:+.2f} against {f0[8]:+.2f}')
f1,X,z,S,(i,j),c=go(L=.8,base=.5,slowedge=.1,centre=NM.index('Braj')); f0,X0,*_=go(L=.8,base=.5,centre=NM.index('Braj')); e=lambda X:np.mean(X[:,NM.index('Kashmiri'),0]==0); say('slow edges keep old words',e(X)>e(X0)+.1,f'Kashmiri keeps {e(X):.0%} against {e(X0):.0%}')
print('all as expected' if not bad else f'{bad} WRONG')
