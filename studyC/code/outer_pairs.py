"""Do far-apart outer languages share more words than expected? Rule O6 of note 21. The middle is learnt from Lists A and S when C is tested, and from C when A is tested."""
import sys; sys.path.insert(0,'code'); import outer_catalogue as O,numpy as np,pandas as pd; from outer_catalogue import NM,XY
if __name__=='__main__':
    O.load_middle(); T=pd.read_pickle(O.STORE); D=np.sqrt(((XY[:,None]-XY[None])**2).sum(2)); NB=np.zeros((31,31),bool)
    for a,b in O.EDGES: NB[a,b]=NB[b,a]=1
    def agree(l):
        num=np.zeros((1001,31,31)); den=np.zeros((1001,31,31))
        for L,m,w,x,Z,_ in T:
            if L!=l: continue
            X=np.concatenate([x[None],Z]); h=(X==1).astype(np.float32); k=(X>=0).any(1).astype(np.float32); s=np.einsum('rwi,rwj->rij',h,h)>0; num+=s; den+=k[:,:,None]*k[:,None,:]
        return num/np.maximum(den,1),den[0]
    G=[];tot={}
    for l,learn in (('C','AS'),('A','C')):
        inn,out,*_=O.middle(np.zeros(len(O.Q[0]),bool),learn); TH,_=O.bearings(inn); a,n=agree(l); up=np.triu(np.ones((31,31),bool),1)&(n>=20); far=TH>=90
        kinds={'outer-outer, opposite sides':out[:,None]&out[None]&far&~NB,'outer-outer, same side':out[:,None]&out[None]&~far&~NB,'inner-outer':(inn[:,None]&out[None]|out[:,None]&inn[None])&~NB,'inner-inner':inn[:,None]&inn[None]&~NB}
        print(f'\nList {l} (middle learnt from {learn}: {inn.sum()} inner, {out.sum()} outer)'); ref=kinds['outer-outer, opposite sides']&up
        for k,q in kinds.items(): q=q&up; v=a[:,q].mean(1); print(f'  {k}: {q.sum()} pairs, {D[q].mean():.0f} km apart on average | share a word in {v[0]:.1%} of meanings, invented {np.median(v[1:]):.1%} ({np.quantile(v[1:],.05):.1%} to {np.quantile(v[1:],.95):.1%}); as high in {(v[1:]>=v[0]).mean():.1%}')
        # the same distance: each opposite outer pair against inner-outer pairs within 150 km of its distance
        io=np.argwhere(kinds['inner-outer']&up); dio=D[io[:,0],io[:,1]]; oo=np.argwhere(ref); d=[];w=[]
        for i,j in oo:
            z=io[np.abs(dio-D[i,j])<=150]
            if len(z)>=3: d.append(a[:,i,j]-a[:,z[:,0],z[:,1]].mean(1)); w.append((i,j))
        d=np.array(d); v=d.mean(0); print(f'  opposite outer pairs minus inner-outer pairs at the same distance ({len(d)} pairs): {v[0]:+.1%}, invented {np.median(v[1:]):+.1%} ({np.quantile(v[1:],.05):+.1%} to {np.quantile(v[1:],.95):+.1%}); as high in {(v[1:]>=v[0]).mean():.1%}')
        for i,j in oo: G.append((l,NM[i],NM[j],round(D[i,j]),int(n[i,j]),round(a[0,i,j],3),round(np.median(a[1:,i,j]),3),round((a[1:,i,j]>=a[0,i,j]).mean(),3)))
    g=pd.DataFrame(G,columns='list a b km meanings share invented as_high'.split()); g.to_csv('results/outer_pairs.csv',index=False); p=g.assign(x=g.share-g.invented).pivot_table(index=['a','b'],values=['share','invented','x','km'],aggfunc='mean').sort_values('x',ascending=False); print(p.round(2).head(10).to_string()); print(p.round(2).tail(5).to_string()); print(g[(g.a=='Gujarati')&(g.b=='Bengali')].to_string(index=False)); print('pairs above 95% of invented:',(g.as_high<=.05).sum(),'of',len(g))
