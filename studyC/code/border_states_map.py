"""One small map per period: the 71 borders, darker = more often in the same state. -> results/border_states.png"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,border_states as S,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.colors import LinearSegmentedColormap; from bayes_model import L
plt.rcParams['font.family']=['Helvetica Neue','DejaVu Sans']; INK,INK2='#191919','#5c5c5c'; C=LinearSegmentedColormap.from_list('b',['#cde2fb','#6da7ec','#256abf','#0d366b']); t=pd.read_csv('results/border_states.csv'); k=pd.read_csv('results/border_states_coverage.csv'); x,y,g,NM=S.grid(); P={v:(a,b) for v,a,b in zip(L.Name,L.lon,L.lat)}
f,A=plt.subplots(2,4,figsize=(15,8.6)); A=A.ravel()
for a,p in zip(A,S.PERIODS[1:]):
    c=S.lab(p); a.scatter(x,y,s=3.2,c='#ececea',marker='s',lw=0); q=t.sort_values(c,na_position='first')
    for r in q.itertuples(index=False):
        v=r[t.columns.get_loc(c)]; (x1,y1),(x2,y2)=P[r.a],P[r.b]; a.plot([x1,x2],[y1,y2],color='#a9a9a6' if np.isnan(v) else C(v),lw=.9 if np.isnan(v) else 3,ls=(0,(2,2)) if np.isnan(v) else '-',solid_capstyle='round')
    for v,(u,w) in P.items(): a.plot(u,w,'o',ms=4,color=INK,mec='white',mew=.8)
    a.set_title(c.replace('-',' to '),loc='left',fontsize=13,color=INK,pad=14); a.text(0,1.012,f'{t[c].notna().sum()} of 71 borders known, {k[c].mean():.0%} of the land recorded',transform=a.transAxes,fontsize=9.5,color=INK2); a.set_aspect(1.1); a.axis('off')
a=A[7]; a.axis('off')
D={'Haryanvi':(-1.5,.1),'Hindi-Urdu':(1.2,-.15),'Punjabi':(-1.2,0),'Garhwali':(1.6,.1),'Kumaoni':(1.7,.1),'Marwari':(-1.6,.15),'Dhundari':(-.6,-.62),'Braj':(.35,-.72),'Kannauji':(.2,.62),'Awadhi':(.2,.62),'Nepali':(.6,.6),'Bhojpuri':(-1.0,-.72),'Maithili':(1.7,.15),'Magahi':(1.5,.05),'Sadri':(-.1,-.65),'Bengali':(1.6,0),'Bundeli':(-.7,-.65),'Bagheli':(.2,-.7),'Chhattisgarhi':(-.2,-.65),'Odia':(.2,-.65),'Gujarati':(.2,-.7),'Kutchi':(-.2,.6),'Dogri':(1.3,0),'Lahnda':(-1.3,0),'Malvi':(1.1,-.5),'Nimadi':(1.4,0)}
a.scatter(x,y,s=3.2,c='#ececea',marker='s',lw=0)
for v,(u,w) in P.items(): q=D.get(v,(0,.62)); a.plot(u,w,'o',ms=3.5,color=INK); a.text(u+q[0],w+q[1],v.replace('Hindi-Urdu','Hindi').replace('Chhattisgarhi','Chhatt.'),fontsize=7.6,ha='center',va='center',color=INK)
a.set_aspect(1.1); a.set_title('Which point is which',loc='left',fontsize=13,color=INK,pad=14)
f.suptitle('How often were neighbouring language areas in the same state?',x=.03,ha='left',fontsize=17,color=INK,y=.985); m=plt.cm.ScalarMappable(cmap=C,norm=plt.Normalize(0,1)); b=f.colorbar(m,cax=f.add_axes([.03,.045,.2,.016]),orientation='horizontal'); b.set_ticks([0,.5,1],labels=['never','half the time','always']); b.outline.set_visible(False); b.ax.tick_params(length=0,labelsize=10,colors=INK2); f.text(.26,.047,'Dashed: too little recorded to say.  State borders: Cliopatria v0.2.2 (CC BY 4.0). Language areas are approximate and of today.',fontsize=10,color=INK2)
f.subplots_adjust(left=.02,right=.99,top=.89,bottom=.09,wspace=.03,hspace=.2); f.savefig('results/border_states.png',dpi=130,facecolor='white')
