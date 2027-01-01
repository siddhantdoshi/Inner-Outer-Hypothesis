import sys; A=sys.argv[1:]; 
import beat as B; from beat import *
Lsrc=None
def feats2(ix,E,names):
    o=[]
    for a in range(0,len(ix),250):
        s=ix[a:a+250]; ww=T(w[s]); e=B.ex.all([T(q[a:a+250]) for q in E]); f=[fz[s],ds[s],lse(ww),ww.max(1)[0]]
        for k in names:
            G_,c_=e[k]; x=G_+c_
            for z in(.6,1.,1.5): f+=[lse(z*ww+x),lse(z*ww+1.5*x)]
            pw=torch.softmax(ww,1); f+=[lse(ww+G_),lse(ww+c_),lse(x),lse(G_),lse(c_),(ww+x).max(1)[0],x.max(1)[0],(pw*G_).sum(1),(pw*c_).sum(1)]
        o.append(torch.stack(f,1))
    return torch.cat(o)
fa=X.GUESS['fair']; VAR={'fair':fa,'jump always':(1.,*fa[1:]),'jump always, 5 +- 1.3':(1.,5.,1.3,*fa[3:]),'jump+dates hopeful, cultures fair':(1.,6.,1.5,20.,6.,.5,.15),'cultures hopeful, genes fair':(*fa[:5],1.,.05),'hopeful':X.GUESS['hopeful']}
DR=2; Y=Yt.repeat(DR); print('name guess look auc yes false yes@1%false clearno falseno | recalibrated yes false',flush=True)
def run(nm,g,looks,tl):
    X.GUESS['v']=g; B.PAR.clear(); B.PAR['v']=g; inv=lambda ix,l,s:C.invent(ix,y,Z,K,pool,'v',l,s)
    f=torch.cat([feats2(al,inv(al,tl,11+s),['v']) for s in range(DR)]); m=C.teach(f,Y,torch.ones(len(Y),device=DEV),**kw)
    for l in looks: tell(nm+(' mixed looks' if tl is None else f' taught look {tl}'),'v',l,[m(feats2(te,inv(te,l,100+s),['v'])).cpu().numpy() for s in range(5)])
run('fair, sharper weights',VAR['fair'],(1.,2.),None)
for k in list(VAR)[1:]: run(k,VAR[k],(1.,2.),None)
run('fair, no look-alikes',VAR['fair'],(0.,),0.)
say('done')
