import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
t=pd.read_csv('results/remap_districts.csv'); g=pd.read_csv('data/districts.csv').drop_duplicates('district').set_index('district')[['lat','lon']]
t=t[(t.set=='filtered')&(t.language!='Hindi')&(t.n>=8)].join(g,on='district').dropna(subset=['lat'])
fig,ax=plt.subplots(2,3,figsize=(13,9.5),sharex=True,sharey=True)
for a,(f,c,T) in zip(ax.flat,[('copula "is"','chh-','"is": chh- type (chhe, chhi, achhe, achhi)'),('copula "is"','h-','"is": h- type (hai)'),('copula "is"','b-','"is": b- type (ba, bate)'),('copula "is"','āh-','"is": ahe'),('participle ending','-l-','participle in -l- (lagelo, rakhala)'),('participle ending','-ṛ-/-ḍ-','participle in -r-/-d- (lagero)')]):
    x=t[(t.feature==f)&(t.form==c)].sort_values('share'); w=(x.hi-x.lo).clip(0,1)
    s=a.scatter(x.lon,x.lat,c=x.share,cmap='viridis_r',vmin=0,vmax=1,s=70*(1-w)+12,edgecolor='#555',linewidth=.4); a.set_title(T,fontsize=10); a.set_aspect(1.08); a.grid(alpha=.2)
for a in ax[1]: a.set_xlabel('longitude')
for a in ax[:,0]: a.set_ylabel('latitude')
fig.colorbar(s,ax=ax,shrink=.6,label='share of speakers\' uses'); fig.suptitle('Filtered speakers, local-language labels. One dot per district and language; smaller dots are less certain.',fontsize=11)
fig.savefig('results/remap_maps.png',dpi=130,bbox_inches='tight')
