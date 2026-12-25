"""Control for old_line.py: the same dictionary, the same words and languages, but its MODERN entries. If they stand on their region's side and the older ones do not, the difference is age and not dictionary noise."""
import sys; sys.path.insert(0,'code'); import old_records as O,numpy as np,pandas as pd
ids=O.c.sql("select ID,Name from languages where Name in ('Awadhi','Marwari','Gujarati','Marathi','Punjabi','Bengali','Maithili','Hindi','Hindi-Urdu','Urdu','Assamese','Odia','Oriya')").df(); print(ids.to_string(index=False)); names={r.ID:('Hindi-Urdu' if r.Name in('Hindi','Urdu') else 'Odia' if r.Name=='Oriya' else r.Name) for r in ids.itertuples()}
old=dict(O.OLD); O.OLD.clear(); O.OLD.update({'Pa':'Pali','Pk':'Prakrit','Ap':'Apabhramsha','As':'Ashokan','NiDoc':'Niya',**names}); D,S=O.table(); O.OLD.clear(); O.OLD.update(old); S=S.fillna(''); S['then']=np.where((S.tracked!='')&(S.rival!=''),'both',np.where(S.tracked!='','tracked','rival')); S.to_csv('results/modern_stage_languages.csv',index=False); print(len(S),'modern records',S.then.value_counts().to_dict())
T=pd.read_csv('results/old_line.csv'); a=pd.read_csv('results/list_a_matrix.csv').set_index('meaning'); from old_change import MID; L=list(a.columns[1:]); R=np.random.default_rng(2)
def share(m,ls): v=[a.loc[m,l] for l in ls if a.loc[m,l]>=0]; return np.mean(v) if v else np.nan
E=[]
for x in S.itertuples():
    if x.language not in L: continue
    mid=x.language in MID; d=share(x.meaning,[l for l in L if l in MID and l!=x.language])-share(x.meaning,[l for l in L if l not in MID and l!=x.language]); E.append((x.meaning,x.language,mid,abs(d),int((d>0)==mid),a.loc[x.meaning,x.language],x.then))
M=pd.DataFrame(E,columns='meaning language middle contrast expected now modern'.split())
def score(q,col): t=(q[col]=='tracked').astype(int); return (t==q.expected).mean()
for cut in (.3,.4,.5):
    m=M[(M.contrast>=cut)&(M.modern!='both')]; o=T[(T.contrast>=cut)&(T.then!='both')]; z=T[T.contrast>=cut].merge(M[['meaning','language','modern']],on=['meaning','language']); p=z[(z.then!='both')&(z.modern!='both')]
    print(f'contrast >= {cut}: modern entries alone: {len(m)} records, {score(m,"modern"):.0%} on their region\'s side | older entries: {len(o)}, {score(o,"then"):.0%} | same word and language in both: {len(p)} pairs, older {score(p,"then"):.0%}, modern {score(p,"modern"):.0%}, Grierson {(p.now==p.expected).mean():.0%}')
    if len(p): d=[(lambda q:score(q,'modern')-score(q,'then'))(p.iloc[R.integers(0,len(p),len(p))]) for _ in range(3000)]; print(f'   modern minus older, same pairs: {np.mean(d):+.0%} (95%: {np.quantile(d,.025):+.0%} to {np.quantile(d,.975):+.0%})')
    a1=[score(m.iloc[R.integers(0,len(m),len(m))],'modern')-score(o.iloc[R.integers(0,len(o),len(o))],'then') for _ in range(3000)]; print(f'   modern minus older, all records: {np.mean(a1):+.0%} (95%: {np.quantile(a1,.025):+.0%} to {np.quantile(a1,.975):+.0%})')
