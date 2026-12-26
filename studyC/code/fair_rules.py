"""Sensitivity to the spreading rules, one at a time. Usage: fair_rules.py LIST RULE [SEED]"""
import sys; sys.path.insert(0,'code'); w,k=sys.argv[1:3]; s=int(sys.argv[3]) if len(sys.argv)>3 else 1; sys.argv=['x','lib']; import fair_spread as S,fair_model as F,centre_model as C,fair_run as U,numpy as np
g={'survival67':[.7],'survival80':[1.4],'survival90':[2.2],'survival58':[.35]}.get(k); kw={}
if g: S.GG=np.array(g)
elif k in('line_any','line_compact'): C.BZ={'line_any':0.,'line_compact':.6}[k]
elif k in('borders_alike','borders_unequal'): sd={'borders_alike':.4,'borders_unequal':1.2}[k]; S._fit.__defaults__=(None,None,sd,25,None); S.charge.__defaults__=(None,4,sd)
elif k=='share_flat': p=np.gradient(C.TH); C.LW=np.log(p/p.sum())
elif k in('no_centre','two_centres'): kw=dict(off=k=='no_centre',two=k=='two_centres')
else: assert k=='standard'
X,M=U.lists(w); F.switch(True); S.ring(True); t=C.Test(X,M,**kw); full,none,old,d=S.whole(t,t.ord.fit()[1],s); print(w,k,s,'%.2f %.2f %.2f'%(full,none,d['share'].mean()),flush=True)
