"""One small map per form, Lists A and B. Filled = has it, open = has a different word, cross = unknown. Grey background = Indian pincode locations (GeoNames), for orientation only."""
import sys,textwrap,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.lines import Line2D; sys.path.insert(0,'code'); from list_columns import COL,PLACE
plt.rcParams['font.family']=['Helvetica Neue','DejaVu Sans']; plt.rcParams['font.sans-serif']=['DejaVu Sans']
INK,INK2,BLUE='#191919','#666666','#257de0'
g=pd.read_csv('data/jambu/graph_nodes.csv').set_index('Name')[['ID','lat','lon']]; L=pd.DataFrame([(v,g.ID.get(v,'list_'+v),*(PLACE.get(v) or tuple(g.loc[v,['lat','lon']]))) for v in COL],columns=['Name','ID','lat','lon']); L['n']=1; L.to_csv('results/list_nodes.csv',index=False); P=L.set_index('Name')
b=pd.read_csv('data/geo/IN.txt',sep='\t',header=None,usecols=[9,10]).round(1).drop_duplicates(); b=b[b[9].between(6,37)&b[10].between(67,98)]; b.columns=['lat','lon']
def base(ax,s): ax.scatter(b.lon,b.lat,s=s,c='#ececec',marker='s',lw=0,zorder=0); ax.set(xlim=(65.5,97.5),ylim=(13.5,36.5),xticks=[],yticks=[]); ax.set_aspect(1.1); [q.set_visible(False) for q in ax.spines.values()]
def draw(ax,row,V,ms):
    for st,kw in ((-1,dict(marker='x',c='#9c9c9c',s=ms*.45,lw=1)),(0,dict(marker='o',facecolor='white',edgecolor=BLUE,s=ms,lw=1.3)),(1,dict(marker='o',facecolor=BLUE,edgecolor='white',s=ms*1.15,lw=.8))):
        v=[x for x in V if row[x]==st]; ax.scatter(P.lon[v],P.lat[v],zorder=2+st,**kw)
def key(a='has the word',b='has a different word'): return [Line2D([],[],marker='o',ls='',mfc=BLUE,mec='white',ms=9,label=a),Line2D([],[],marker='o',ls='',mfc='white',mec=BLUE,mew=1.3,ms=8,label=b),Line2D([],[],marker='x',ls='',c='#9c9c9c',ms=6,label='unknown')]
def pages(M,V,title,out,ttl,per=16,nc=4,lab=()):
    n=int(np.ceil(len(M)/per)); files=[]
    for p in range(n):
        X=M.iloc[p*per:(p+1)*per]; nr=int(np.ceil(len(X)/nc)); fig,ax=plt.subplots(nr,nc,figsize=(14,3.05*nr+.9),squeeze=False); 
        for a in ax.flat: a.axis('off')
        for a,(_,r) in zip(ax.flat,X.iterrows()):
            a.axis('on'); base(a,3); draw(a,r,V,46); k=sum(r[v]>=0 for v in V); h=sum(r[v]==1 for v in V); t,s=ttl(r); a.set_title(t,fontsize=11.5,color=INK,loc='left',pad=14,fontweight='bold'); a.text(0,1.02,f'{s}  ·  {h} of {k} known',transform=a.transAxes,fontsize=9,color=INK2)
        top=1-.75/(3.05*nr+.9); fig.subplots_adjust(left=.01,right=.99,bottom=.01,top=top-.02,wspace=.04,hspace=.2); fig.text(.012,1-.3/(3.05*nr+.9),f'{title} ({p+1} of {n})' if n>1 else title,fontsize=15,color=INK,fontweight='bold',va='center'); fig.legend(handles=key(*lab),loc='upper right',ncol=3,frameon=False,fontsize=10.5,bbox_to_anchor=(.995,1-.08/(3.05*nr+.9)),labelcolor=INK)
        f=f'results/{out}_{p+1}.png' if n>1 else f'results/{out}.png'; fig.savefig(f,dpi=110,facecolor='white'); plt.close(fig); files.append(f)
    return files
if __name__=='__main__':
    A=pd.read_csv('results/list_a_matrix.csv'); B=pd.read_csv('results/list_b_matrix_13.csv'); V=list(COL); W=list(B.columns[5:])
    print(pages(A,V,'List A: Grierson’s questionnaire','list_a_maps',lambda r:(r.meaning,r.word))); print(pages(B,W,'List B: deśī words, 13 languages','list_b_maps',lambda r:(r.word,textwrap.shorten(r.meaning.replace(';',','),30,placeholder='…'))))
    C=pd.read_csv('results/list_c_matrix.csv'); S=pd.read_csv('results/list_s_matrix.csv')
    SH={'v>b':('old v- became b-','bīs, not vīs'),'s>h end':('final s became h or was lost','vīh, not vīs'),'l>r':('l became r','bār, not bāl'),'ḷ':('l became retroflex ḷ','kāḷā, not kālā'),'ṇ':('retroflex ṇ','pāṇī, not pānī'),'vowel lengthened':('vowel made long','hāth, not hatth'),'nasal added':('nasal vowel added','ā̃kh, not ākh'),'nt>nd':('t, ch voiced after n','dand, not dā̃t'),'final vowel':('final short vowel kept','hāthu, not hāth'),'cluster r':('tr-, bhr- kept','trē, not tīn'),'dv>b':('two begins with b-','ba, not dō'),'ḍ>ṛ':('ḍ became ṛ','ghōṛā, not ghōḍā'),'h lost inside':('h between vowels lost','bēn, not bahin'),'h moved':('breath moved to front','bhain, not bahin'),'au>ō':('au became ō','nō, not nau')}
    print(pages(C,V,'List C: more words (modern surveys and dictionaries)','list_c_maps',lambda r:(r.meaning,r.word))); print(pages(S,V,'List S: sound patterns, from Grierson’s answers','list_s_maps',lambda r:SH[r.pattern],lab=('shows the sound','does not')))
    fig,ax=plt.subplots(figsize=(11,9.2)); base(ax,9); ax.scatter(P.lon,P.lat,s=60,c=[BLUE if v in W else 'white' for v in P.index],edgecolor=BLUE,lw=1.4,zorder=3)
    left={'Haryanvi','Gujarati','Marathi','Dhundari','Kannauji','Sindhi','Kutchi','Lahnda','Marwari','Konkani','Bundeli'}
    dy={'Hindi-Urdu':-11,'Dhundari':-13,'Maithili':-12,'Marwari':5}
    for v in P.index: ax.annotate(v,(P.lon[v],P.lat[v]),xytext=(-7 if v in left else 7,dy.get(v,4)),textcoords='offset points',ha='right' if v in left else 'left',fontsize=10,color=INK,zorder=4)
    ax.set_title('Where each language is placed: one point per language',loc='left',fontsize=14,fontweight='bold',color=INK); ax.legend(handles=[Line2D([],[],marker='o',ls='',mfc=BLUE,mec=BLUE,ms=8,label='in Lists A and B'),Line2D([],[],marker='o',ls='',mfc='white',mec=BLUE,mew=1.4,ms=8,label='in List A only')],loc='lower right',frameon=False,fontsize=11); fig.savefig('results/list_locations.png',dpi=110,bbox_inches='tight',facecolor='white')
