"""One map page for note 21: twelve outer similarities by the rules, four that miss them. -> results/outer_maps.png"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,shaded_maps as SM; from form_shapes import NM; import matplotlib.pyplot as plt; from matplotlib.colors import ListedColormap; from matplotlib.patches import Patch; from matplotlib.lines import Line2D
HAS,SOME,NOT,UNK,INK,INK2='#2a78d6','#9ec5f4','#dedcd4','#ffffff','#1c1c1a','#5f5e5a'
R={(l,m,w):x for l,m,w,x,*_ in pd.read_pickle('data/outer_rows.pkl')}; N=pd.read_csv('results/outer_notes.csv').set_index(['list','meaning','word']); inn=(pd.read_csv('results/outer_middle.csv').set_index('language').side.reindex(NM)=='inner').values
P=[('A','sit','upaviśati','bais- "sit"'),('A','son','putrá','pūt "son"'),('A','daughter','duhitŕ̥','dhī "daughter"'),('C','root','mū́la','mūl "root"'),('A','from a father','th-','th- "from"'),('C','day','divasá','divas "day"'),('S','v>b','has not: old v- became b-','old v- kept'),('A','he','sá/tá-','so, se, to "he"'),('C','yellow','haridrā','haldī word for "yellow"'),('S','s>h end','has: s became h or was lost in ten, twenty, fifty','s weakened in "ten, twenty"'),('A','plural of -ā nouns','-ē','plural in -ē'),('A','behind','pr̥ṣṭhá','pīṭh word for "behind"'),('A','silver','rū́pya','rūpā "silver"'),('A','past: he beat, he went','-l-','past in -l-'),('A','future','-lā','future in -lā'),('A','is','*acchati','chh- "is"')]
if __name__=='__main__':
    X,Y,G=SM.areas(); plt.rcParams['hatch.color']='#c9c7c0'; fig,ax=plt.subplots(4,4,figsize=(13,11.2),facecolor='white')
    for a,(l,m,w,t) in zip(ax.flat,P):
        x=R[l,m,w]; r=N.loc[(l,m,w)]; C=np.full(G.shape,np.nan)
        for i,v in enumerate(x): C[G==i]={1:2,0:1,-1:0}[int(v)]
        a.imshow(np.ma.masked_invalid(C),origin='lower',extent=(X.min(),X.max(),Y.min(),Y.max()),cmap=ListedColormap([UNK,NOT,HAS]),vmin=0,vmax=2,interpolation='nearest',aspect=1.1)
        if (C==0).any(): a.contourf(X,Y,(C==0).astype(float),levels=[.5,1.5],colors='none',hatches=['/////'])
        for i in range(31): a.contour(X,Y,(G==i).astype(float),levels=[.5],colors='white',linewidths=.6)
        a.contour(X,Y,np.isin(G,np.flatnonzero(inn)).astype(float),levels=[.5],colors=INK,linewidths=1.5); a.set(xticks=[],yticks=[],xlim=(66.3,97.4),ylim=(14.6,35.5)); [s.set_visible(False) for s in a.spines.values()]
        a.set_title(t,fontsize=12,color=INK,loc='left',pad=16,fontweight='bold'); a.text(0,1.02,f"outer {r.outer}, inner {r.inner}; {r.grade}",transform=a.transAxes,fontsize=9.5,color=INK2)
    fig.legend(handles=[Patch(fc=HAS,label='has it'),Patch(fc=NOT,label='has another'),Patch(fc=UNK,ec='#c9c7c0',hatch='/////',label='unknown'),Line2D([],[],color=INK,lw=1.5,label='the middle')],loc='lower center',ncol=4,frameon=False,fontsize=11); fig.subplots_adjust(left=.02,right=.98,top=.94,bottom=.05,wspace=.05,hspace=.28); fig.savefig('results/outer_maps.png',dpi=110); print('ok')
