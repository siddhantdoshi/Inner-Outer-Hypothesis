"""Turns the two graders' scores into error ranges, by the fixed table in results/text_grading_rules.md. Nothing is chosen here.
text_quality.py -> results/text_quality.csv. If the graders differ, a range runs from the better score's best case to the worse score's worst case; a text either grader disqualifies with checked evidence is left out."""
import sys,re,numpy as np,pandas as pd
R={'S':{3:(0,.1),2:(.05,.25),1:(.1,.6)},'P':{3:(0,0),2:(0,.15),1:(.1,.4)},'T':{3:(0,0),2:(0,.04),1:(0,.1),0:(.05,.25)},'M':{3:(0,.02),2:(0,.06),1:(.05,.2)},'O':{3:(0,0),2:(0,0),1:(0,.8)}} # a missing score = not used
W={'Maitrayani':[1],'Taittiriya':[2,3],'Shatapatha':[4],'north-west':[5,6,7,9],'Girnar':[10],'court':[11],'Gathasaptasati':[12],'Banaras':[13],'Banaras, verb list':[14],'Old Punjabi':[15],'Old Marathi':[16],'Old Gujarati':[17],'Old Marwari':[18],'Old Awadhi':[19]}
def scores(): return pd.concat([pd.read_csv(f'results/text_scores_grader{i}.csv').assign(grader=i) for i in (1,2)],ignore_index=True)
def table(d=None):
    d=scores() if d is None else d; d['no']=d.groupby('grader').text.transform(lambda x:pd.factorize(x)[0]+1); d['q']=d.question.str.strip().str[0]; o=[]
    for w,ts in W.items():
        best=None
        for t in ts: # several texts for one place: the one with the fewest expected errors sets the ranges, and the others only add words
            r=dict(witness=w,text=t,out=''); x=d[d.no==t]
            for q in 'SPTMO':
                g=x[x.q==q]; s=sorted(g.score.astype(int)); bad=g[(g.score==0)&~g.where_checked.astype(str).str.contains('memory')]
                if 0 not in R[q] and len(bad): r['out']+=f'{q}=0 '
                s=[v if v in R[q] else min(R[q]) for v in s]; r[q],r[q+'_lo'],r[q+'_hi']=','.join(map(str,g.sort_values('grader').score)),min(R[q][v][0] for v in s),max(R[q][v][1] for v in s)
            y=[tuple(map(int,m)) for e in x[x.q=='D'].evidence.astype(str) for m in re.findall(r'years?\s+(-?\d+)\s+to\s+(-?\d+)',e)]; r['from'],r['to']=(min(a for a,_ in y),max(b for _,b in y)) if y else (np.nan,np.nan); r['mean']=sum((r[q+'_lo']+r[q+'_hi'])/2 for q in 'SPTMO')
            if not r['out'] and (best is None or r['mean']<best['mean']): best=r
            elif best is None: last=r
        o.append(best or last)
    return pd.DataFrame(o)
if __name__=='__main__':
    t=table(); t.round(3).to_csv('results/text_quality.csv',index=False); assert (t.text.notna()).all(); print(t[['witness','text','out','S','P','T','M','O','from','to']].to_string(index=False)); d=scores(); table(d); p=d.pivot_table(index=['no','q'],columns='grader',values='score'); n=d.groupby(['no','grader']).text.first().unstack(); print(n.to_string()); print('same score',(p[1]==p[2]).mean().round(2),', within one',((p[1]-p[2]).abs()<=1).mean().round(2))
