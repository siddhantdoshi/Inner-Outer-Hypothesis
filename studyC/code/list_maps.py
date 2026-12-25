"""Where each language is placed (list_locations.png, list_nodes.csv). The maps of single forms are drawn by shaded_maps.py."""
import sys,textwrap,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.lines import Line2D; sys.path.insert(0,'code'); from list_columns import COL,PLACE
plt.rcParams['font.family']=['Helvetica Neue','DejaVu Sans']; plt.rcParams['font.sans-serif']=['DejaVu Sans']
INK,INK2,BLUE='#191919','#666666','#257de0'
g=pd.read_csv('data/jambu/graph_nodes.csv').set_index('Name')[['ID','lat','lon']]; L=pd.DataFrame([(v,g.ID.get(v,'list_'+v),*(PLACE.get(v) or tuple(g.loc[v,['lat','lon']]))) for v in COL],columns=['Name','ID','lat','lon']); L['n']=1; L.to_csv('results/list_nodes.csv',index=False); P=L.set_index('Name')
b=pd.read_csv('data/geo/IN.txt',sep='\t',header=None,usecols=[9,10]).round(1).drop_duplicates(); b=b[b[9].between(6,37)&b[10].between(67,98)]; b.columns=['lat','lon']
def base(ax,s): ax.scatter(b.lon,b.lat,s=s,c='#ececec',marker='s',lw=0,zorder=0); ax.set(xlim=(65.5,97.5),ylim=(13.5,36.5),xticks=[],yticks=[]); ax.set_aspect(1.1); [q.set_visible(False) for q in ax.spines.values()]
if __name__=='__main__':
    W=list(pd.read_csv('results/list_b_matrix_13.csv').columns[5:])
    fig,ax=plt.subplots(figsize=(11,9.2)); base(ax,9); ax.scatter(P.lon,P.lat,s=60,c=[BLUE if v in W else 'white' for v in P.index],edgecolor=BLUE,lw=1.4,zorder=3)
    left={'Haryanvi','Gujarati','Marathi','Dhundari','Kannauji','Sindhi','Kutchi','Lahnda','Marwari','Konkani','Bundeli'}
    dy={'Hindi-Urdu':-11,'Dhundari':-13,'Maithili':-12,'Marwari':5}
    for v in P.index: ax.annotate(v,(P.lon[v],P.lat[v]),xytext=(-7 if v in left else 7,dy.get(v,4)),textcoords='offset points',ha='right' if v in left else 'left',fontsize=10,color=INK,zorder=4)
    ax.set_title('Where each language is placed: one point per language',loc='left',fontsize=14,fontweight='bold',color=INK); ax.legend(handles=[Line2D([],[],marker='o',ls='',mfc=BLUE,mec=BLUE,ms=8,label='in Lists A and B'),Line2D([],[],marker='o',ls='',mfc='white',mec=BLUE,mew=1.4,ms=8,label='in List A only')],loc='lower right',frameon=False,fontsize=11); fig.savefig('results/list_locations.png',dpi=110,bbox_inches='tight',facecolor='white')
