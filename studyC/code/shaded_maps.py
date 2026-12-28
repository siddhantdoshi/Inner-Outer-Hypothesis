"""Shaded maps, one per form: each language's area is filled (has the form / has another / unknown) and the form's OWN fitted boundary is drawn on top (form_shapes.py).
Areas: Indian districts, each given to the nearest language among those spoken in its state; Nepal, Bangladesh, Sindh and Pakistani Punjab are rough hand-drawn outlines. They are not political borders. The shapes and boundaries of note 15 do not use them, but graph_areas.py (GRAPH=areas), border_states.py and border_people.py do: they decide which languages count as neighbours."""
import sys,textwrap; sys.path.insert(0,'code'); import numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Patch; from matplotlib.lines import Line2D; from matplotlib.path import Path; from matplotlib.colors import ListedColormap; from scipy.spatial import cKDTree; import form_shapes as F; from form_shapes import NM,XY,V,L,HI
plt.rcParams.update({'font.family':['Helvetica Neue','DejaVu Sans'],'hatch.color':'#a8a8a8','hatch.linewidth':.5}); INK,INK2,HAS,NOT,UNK,LINE='#191919','#5c5c5c','#257de0','#e6a23c','#f1f1f1','#191919'; K=111*np.cos(np.radians(25))
ST={'Gujarat':['Gujarati','Kutchi'],'Maharashtra':['Marathi'],'Goa':['Konkani'],'Odisha':['Odia'],'West Bengal':['Bengali'],'Tripura':['Bengali'],'Assam':['Assamese'],'Bihar':['Maithili','Magahi','Bhojpuri'],'Jharkhand':['Sadri','Magahi'],'Chhattisgarh':['Chhattisgarhi'],'Madhya Pradesh':['Bagheli','Bundeli','Malvi','Nimadi'],'Uttar Pradesh':['Hindi-Urdu','Braj','Kannauji','Bundeli','Awadhi','Bhojpuri'],'Uttarakhand':['Garhwali','Kumaoni'],'Delhi':['Hindi-Urdu'],'Haryana':['Haryanvi'],'Punjab':['Punjabi'],'Chandigarh':['Punjabi'],'Rajasthan':['Marwari','Dhundari','Malvi'],'Jammu & Kashmir':['Kashmiri','Dogri'],'Himachal Pradesh':['Dogri'],'Sikkim':['Nepali'],'Dadra and Nagar Haveli':['Gujarati'],'Daman and Diu':['Gujarati']}
OUT={'Nepali':[(80.1,28.8),(81,30.2),(82.1,30.3),(83.6,29.2),(84.6,28.7),(85.8,28.2),(87,27.9),(88.1,27.9),(88.1,26.4),(87,26.45),(85.8,26.6),(84.6,27.3),(83.3,27.35),(82.7,27.6),(81.9,27.9),(81.1,28.4),(80.3,28.65)],'Bengali':[(88.1,25.9),(88.5,26.45),(89.1,26.3),(89.8,25.9),(89.85,25.25),(92.4,25.1),(92.2,24.3),(91.4,24.1),(91.2,23.6),(91.7,23),(92.1,22.9),(92.5,21.2),(92,21.3),(91.8,22.3),(90.6,22.1),(89.1,21.8),(88.9,23),(88.7,24.2),(88.1,24.6),(88.3,25.3)],'Sindhi':[(66.7,24.9),(67.3,24.1),(68.2,23.8),(70,24.3),(71,24.4),(70.1,25.7),(69.6,27),(69.5,28),(68.3,28.4),(67.4,27.8),(67.3,26.5)],'Lahnda':[(69.5,28),(70.5,27.9),(71.9,27.9),(72.9,29),(73.9,30),(74.5,31),(74.6,31.8),(75.2,32.3),(74.4,32.8),(73.7,33.6),(73,33.9),(71.8,32.9),(71,31.8),(70.3,31),(70,29.5)]}
def areas(step=.12):
    b=pd.read_csv('data/geo/IN.txt',sep='\t',header=None)[[3,5,9,10]]; b.columns=['state','district','lat','lon']; b['state']=b.state.fillna('').str.replace('Orissa','Odisha').str.replace('Uttaranchal','Uttarakhand').str.replace('Jammu and Kashmir','Jammu & Kashmir'); b=b[b.lat.between(6,37)&b.lon.between(67,98)]
    m=b.groupby(['state','district'])[['lat','lon']].median().reset_index(); P=dict(zip(NM,zip(L.lon,L.lat)))
    def near(r):
        a=ST.get(r.state); return -1 if not a else min(a,key=lambda v:(P[v][0]-r.lon)**2*.82+(P[v][1]-r.lat)**2)
    m['v']=m.apply(near,axis=1); m.loc[(m.state=='Maharashtra')&m.district.astype(str).str.contains('Sindhudurg'),'v']='Konkani'; m.loc[(m.state=='Uttar Pradesh')&m.district.astype(str).str.contains('Saharanpur|Muzaffarnagar|Meerut|Bijnor|Moradabad|Rampur|Jyotiba|Bagpat|Ghaziabad'),'v']='Hindi-Urdu'
    b=b.merge(m[['state','district','v']],on=['state','district']); q=b.groupby(['state','district'])[['lat','lon']].transform('median'); b=b[((b.lat-q.lat).abs()<1.6)&((b.lon-q.lon).abs()<1.6)]
    X,Y=np.meshgrid(np.arange(66.3,97.6,step),np.arange(14.6,35.6,step)); T=cKDTree(np.c_[b.lon*.906,b.lat]); d,i=T.query(np.c_[X.ravel()*.906,Y.ravel()],k=5); vv=b.v.map(lambda v:NM.index(v) if v!=-1 else -1).values[i]; G=np.array([np.bincount(r+1).argmax()-1 for r in vv]); G[d[:,0]>.42]=-1
    for v,p in OUT.items(): k=Path(p).contains_points(np.c_[X.ravel(),Y.ravel()])&((d[:,0]>.12)|(G==-1)); G[k]=NM.index(v)
    return X,Y,G.reshape(X.shape)
def surfaces(X,Y):
    """for every distinct split: the average area it covers, over all ellipses / lines that give that split"""
    key=lambda z:tuple(z.astype(int)); g=np.c_[X.ravel()*K,Y.ravel()*111]; ix={k:i for i,k in enumerate(map(tuple,F.ZM.astype(int)))}; S=np.zeros((len(ix),len(g)),np.float32); n=np.zeros(len(ix)); jx={k:i for i,k in enumerate(map(tuple,F.ZS.astype(int)))}; T=np.zeros((len(jx),len(g)),np.float32); m=np.zeros(len(jx))
    for cx in np.arange(XY[:,0].min(),XY[:,0].max()+1,75):
        for cy in np.arange(XY[:,1].min(),XY[:,1].max()+1,75):
            d=XY-[cx,cy]; e=(g-[cx,cy]).astype(np.float32)
            for q in (1,.7,.5,.35):
                for t in ([0] if q==1 else np.arange(0,180,22.5)):
                    c,s=np.cos(np.radians(t)),np.sin(np.radians(t)); a=(d@[c,s])**2+((d@[-s,c])/q)**2; b=None
                    for r in np.geomspace(150,1100,10):
                        z=a<r*r
                        if min(z.sum(),V-z.sum())<3: continue
                        k=key(~z); D,N,i=(S,n,ix.get(k)) if k in ix else (T,m,jx.get(k))
                        if i is None: continue
                        if b is None: b=(e[:,0]*c+e[:,1]*s)**2+((-e[:,0]*s+e[:,1]*c)/q)**2
                        D[i]+=b<r*r; N[i]+=1
    for a in np.linspace(0,np.pi,180,endpoint=False):
        u=np.array([np.cos(a),np.sin(a)]); p=XY@u; h=g@u
        for c in np.linspace(p.min(),p.max(),80):
            z=p>c
            if min(z.sum(),V-z.sum())<3: continue
            f=z[HI]; w=~z if f else z; i=jx.get(key(w))
            if i is not None: T[i]+=(h<=c) if not f else (h>c); m[i]+=1
    near=cKDTree(XY).query(g)[1]; miss=[]
    for Q,N,Z in ((S,n,F.ZM),(T,m,F.ZS)): # splits no curve on this coarse grid reproduces: use the areas nearest to the inside languages, not an empty map
        Q/=np.maximum(N,1)[:,None]; e=np.flatnonzero(N==0); Q[e]=1-Z[e][:,near]; miss.append(f'{len(e)} of {len(Z)}')
    print('splits drawn by nearest language:',miss); return S,T
def boundary(X,M,S,T):
    """chance that each point lies on the side that HAS the form (0.5 = the boundary). One division can be stored with either side called outside, so averaging "inside" would blur it"""
    X=X*M
    def f(a,U): q=np.exp(a-a.max((0,1))); q/=q.sum((0,1)); return q[:,1].T@U+q[:,0].T@(1-U) # [:,0] = the outside has it
    return f(F.lk(F.ZM,F.WM,X,M),S),f(F.lk(F.ZS,F.WS,X,M),T)
def panel(ax,st,G,X,Y,Z,shape):
    C=np.full(G.shape,np.nan)
    for i,x in enumerate(st): C[G==i]={1:2,0:1,-1:0}[x]
    ax.imshow(np.ma.masked_invalid(C),origin='lower',extent=(X.min(),X.max(),Y.min(),Y.max()),cmap=ListedColormap([UNK,NOT,HAS]),vmin=0,vmax=2,interpolation='nearest',aspect=1.1)
    if (C==0).any(): ax.contourf(X,Y,(C==0).astype(float),levels=[.5,1.5],colors='none',hatches=['/////'])
    for i in range(V): ax.contour(X,Y,(G==i).astype(float),levels=[.5],colors='white',linewidths=.6)
    if shape!='none': z=Z.reshape(G.shape); ax.contourf(X,Y,np.ma.masked_where(G==-1,z),levels=[.2,.8],colors=[LINE],alpha=.2); ax.contour(X,Y,z,levels=[.5],colors=LINE,linewidths=1.7,linestyles='-' if shape=='middle' else '--')
    ax.set(xticks=[],yticks=[],xlim=(66.3,97.4),ylim=(14.6,35.5)); [q.set_visible(False) for q in ax.spines.values()]
def sheets(items,title,out,G,X,Y,per=16,nc=4,note="",row=3.05):
    """items: (heading, small text, states, surface, shape)"""
    N=int(np.ceil(len(items)/per)); files=[]
    for p in range(N):
        I=items[p*per:(p+1)*per]; nr=int(np.ceil(len(I)/nc)); H=row*nr+1.05; fig,ax=plt.subplots(nr,nc,figsize=(14,H),squeeze=False)
        for a in ax.flat: a.axis('off')
        for a,(h,s,st,Z,sh) in zip(ax.flat,I): a.axis('on'); panel(a,st,G,X,Y,Z,sh); a.set_title(h,fontsize=11.5,color=INK,loc='left',pad=15,fontweight='bold'); a.text(0,1.025,s,transform=a.transAxes,fontsize=9,color=INK2)
        fig.subplots_adjust(left=.01,right=.99,bottom=.01,top=1-1.02/H,wspace=.04,hspace=.19); fig.text(.012,1-.27/H,title+(f' ({p+1} of {N})' if N>1 else ''),fontsize=15,color=INK,fontweight='bold',va='center'); fig.legend(handles=[Patch(fc=HAS,label='has the form'),Patch(fc=NOT,label='has another'),Patch(fc=UNK,ec='#9a9a9a',hatch='/////',lw=0,label='unknown')]+([] if note=='plain' else [Line2D([],[],c=LINE,lw=1.7,label="this form's own boundary"),Patch(fc=LINE,alpha=.2,label='darker strip: where the boundary could lie (20-80%)')]),loc='upper left',ncol=5,frameon=False,fontsize=10,bbox_to_anchor=(.004,1-.4/H),labelcolor=INK)
        f=f'results/{out}_{p+1}.png' if N>1 else f'results/{out}.png'; fig.savefig(f,dpi=105,facecolor='white'); plt.close(fig); files.append(f)
    return files
if __name__=='__main__':
    import re,real_test as RT; X,Y,G=areas(); x2,y2=X[::3,::3],Y[::3,::3]; S,T=surfaces(x2,y2); from scipy.interpolate import RegularGridInterpolator as RI
    up=lambda z:RI((y2[:,0],x2[0]),z.reshape(x2.shape),bounds_error=False,fill_value=None)(np.c_[Y.ravel(),X.ravel()]); it=[]; D=pd.read_csv('results/form_shapes.csv').set_index('form'); from sound_names import SH
    for run in ('AS','C'):
        A,M,names=RT.data(run); zm,zs=boundary(A,M,S,T)
        for i,f in enumerate(names):
            r=D.loc[f]; sh=['none','side','middle'][int(np.argmax(r[['none','side','middle']].values.astype(float)))]; l,rest=f.split(': ',1); st=np.where(M[i]==1,A[i],-1)
            if l=='S': h,s=SH[rest.split(' (')[0]]
            else: m=re.match(r'(.*?) \((.*)\)$',rest); h,s=m.group(1),m.group(2)
            it.append((sh,r[sh],h,f'{s}  ·  {int(r[sh]*100)}% sure of shape',st,up(zm[i] if sh=='middle' else zs[i]) if sh!='none' else None,l))
    it.sort(key=lambda t:-t[1])
    for sh,ti,o in (('middle','Middle against edges','shapes_middle'),('side','One side against the other','shapes_side'),('none','No clear boundary','shapes_none')): print(sheets([(h,s,st,Z,k) for k,_,h,s,st,Z,_ in it if k==sh],ti,o,G,X,Y))
