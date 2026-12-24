import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
a=pd.read_csv('results/map_l_tokens.csv'); q=a[a.cls.isin(['black','yellow'])&(a.v!='unclear')]
s=lambda x:f"{(x.v=='retroflex').sum()}/{len(x)}"
print('clearly local speakers only:',{k:s(x) for k,x in q[q.local==True].groupby('group')}); print('not clearly local:',{k:s(x) for k,x in q[(q.local==False)&q.group.isin(['Haryana','Chhattisgarhi','Halbi (Bastar)','Bhojpuri','Western UP','Rajasthan (Marwari)','Rajasthan (Rajasthani)'])].groupby('group')})
t=q[q.group.isin(['Rajasthan (Marwari)','Rajasthan (Rajasthani)','Punjab','Haryana'])]; w=t.assign(sp=np.where(t.word.str.contains('ḷ'),'written ḷ','written l')); print(w.groupby(['group','sp']).apply(s).to_string()); print('by word:',{k:s(x) for k,x in t.groupby(['group','cls'])})
g=pd.read_csv('data/districts.csv').drop_duplicates('district').set_index('district')[['lat','lon']]; d=q.groupby('district').agg(k=('v',lambda v:(v=='retroflex').sum()),n=('v','size')).join(g).dropna(); d=d[d.n>=3]
fig,ax=plt.subplots(figsize=(9,8)); c=ax.scatter(d.lon,d.lat,c=d.k/d.n,cmap='viridis_r',vmin=0,vmax=1,s=45+14*d.n.clip(upper=20),edgecolor='#444',lw=.6)
for x in ['Valsad','Churu','Nagaur','Kapurthala','Jhajjar','Bastar','Khordha','Pune','NorthSouthGoa','Dhule','Nuapada','Kabirdham','Jaipur','Gorakhpur','Kolkata']:
    if x in d.index: ax.annotate({'NorthSouthGoa':'Goa'}.get(x,x),(d.lon[x],d.lat[x]),xytext=(7,5),textcoords='offset points',fontsize=8)
ax.set(xlabel='longitude',ylabel='latitude',title='Retroflex l in "black" and "yellow", measured from audio\n(bigger dot = more speakers; districts with 3+ clear cases)'); ax.set_aspect(1.08); ax.grid(alpha=.2); fig.colorbar(c,shrink=.7,label='share of speakers with a retroflex sound'); fig.savefig('results/map_l.png',dpi=130,bbox_inches='tight')
