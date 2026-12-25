"""Rules D4-D6: how often did a language change its word between its older stage and today? Only records showing ONE of the two words, and only where today's word is known."""
import numpy as np,pandas as pd
MID=['Braj','Kannauji','Bundeli','Awadhi','Bagheli','Bhojpuri','Magahi','Maithili','Sadri','Malvi','Nimadi','Marwari','Dhundari','Hindi-Urdu','Haryanvi','Chhattisgarhi']
def records():
    S=pd.read_csv('results/old_stage_languages.csv').fillna(''); a=pd.read_csv('results/list_a_matrix.csv').set_index('meaning'); D=pd.read_csv('results/old_stage_words.csv').set_index('meaning')
    S['then']=np.where((S.tracked!='')&(S.rival!=''),'both',np.where(S.tracked!='','tracked','rival')); S['now']=[int(a.loc[m,l]) if l in a.columns else -1 for m,l in zip(S.meaning,S.language)]; S['middle']=S.language.isin(MID); S['stage']=S.meaning.map(D.stage); return S
def ratios(S,names,meanings,keep=.9):
    """per form: languages with a usable older record and LR[f,r,side] = chance of the record if carried (side 1 = has the word) / if ordinary"""
    u=S[(S.now>=0)&(S.then!='both')]; ch={n:((u[u.now==n].then=='tracked').astype(int)!=n) for n in (0,1)}; c={n:(v.sum()+.5)/(len(v)+1) for n,v in ch.items()}; R=[]
    for m in meanings:
        r=[]
        for x in u[u.meaning==m].itertuples():
            t=int(x.then=='tracked'); o=(1-c[x.now]) if t==x.now else c[x.now]; f=lambda s: ((keep if t==s else 1-keep) if x.now==s else .5)/o; r.append((names.index(x.language),f(0),f(1)))
        R.append(r)
    w=max(1,max(map(len,R)))+1; rec=np.full((len(R),w),-1); LR=np.ones((len(R),w,2))
    for i,r in enumerate(R):
        for j,(l,a,b) in enumerate(r): rec[i,j]=l; LR[i,j]=(a,b)
    return rec,LR,c
if __name__=='__main__':
    S=records(); print(len(S),'records;',(S.then=='both').sum(),'show both words;',(S.now<0).sum(),'where today is unknown'); u=S[(S.now>=0)&(S.then!='both')]; print(pd.crosstab([u.middle.map({True:'middle',False:'edge'}),u.now.map({1:'has it now',0:'lacks it now'})],u.then))
    b=S[(S.now>=0)&(S.then=='both')]; print('both words then:'); print(pd.crosstab(b.middle.map({True:'middle',False:'edge'}),b.now.map({1:'has it now',0:'lacks it now'})))
    print('changed side:'); [print(f"  {x.language}: {x.meaning}: then {x.tracked or x.rival} | now {'has' if x.now else 'lacks'} the tracked word") for x in u[(u.then=='tracked').astype(int)!=u.now].itertuples()]
    print(S.stage.value_counts().to_dict())
