import numpy as np,pandas as pd,random,shutil,os,json
E=np.load('data/voice/wide.npy'); c=pd.read_csv('data/voice/wide.csv'); E/=np.linalg.norm(E,axis=1,keepdims=True); R=random.Random(9); P=[]
def ctr(g): q=(c.gender==g).values; X=E-E[q].mean(0); return X/np.linalg.norm(X,axis=1,keepdims=True)
used=set()
def add(kind,dist,g,n,same=False,cross=False):
    X=ctr(g); q=c[(c.gender==g)&((c.dist==dist) if dist else (c.dist!='KNOWN DUPLICATES'))]; i=q.index.values; S=X[i]@X[i].T; prs=[]
    for a in range(len(i)):
        for b in range(a+1,len(i)):
            A,B=c.loc[i[a]],c.loc[i[b]]
            if (A.spk==B.spk and A.dist==B.dist)!=same: continue
            if cross and A.dist==B.dist: continue
            prs.append((S[a,b],int(i[a]),int(i[b])))
    if cross or same: R.shuffle(prs)
    else: prs.sort(reverse=True); prs=prs[:max(n*6,12)]; R.shuffle(prs)
    k=0
    for s,a,b in prs:
        ks={c.spk[a]+c.dist[a],c.spk[b]+c.dist[b]}
        if ks&used: continue
        used.update(ks); P.append(dict(kind=kind,a=c.path[a],b=c.path[b],sim=round(float(s),2),ka=c.spk[a],kb=c.spk[b])); k+=1
        if k==n: break
add('stock','KNOWN DUPLICATES','Female',6); add('nagaur','Nagaur','Female',2); add('muzaffarnagar','Muzaffarnagar','Male',2)
add('same_key',None,'Female',1,same=True); add('same_key',None,'Male',1,same=True); add('different',None,'Female',3,cross=True); add('different',None,'Male',1,cross=True); R.shuffle(P)
m=pd.read_csv('data/audio/manifest.csv'); m=m[(m.row>=0)&m.dkey.str.startswith('Gujarat')&(m.lang=='Gujarati')&m.duration.between(4,12)].drop_duplicates('spk')
t=pd.read_parquet('data/clean.parquet',columns=['speakerID','language']); has=set(t[t.language=='Gujarati'].speakerID); m=m[m.spk.isin(has)]; m=m.groupby('dkey').apply(lambda x:x.sample(min(5,len(x)),random_state=4)).reset_index(drop=True)
e=pd.read_csv('data/voice_east/manifest.csv'); e=e[(e.dist=='PaschimMedinipur')&e.spk.isin(set(t[t.language=='Bengali'].speakerID))].drop_duplicates('spk').sample(8,random_state=4)
os.makedirs('audio_check/blind2',exist_ok=True); key=[]; I=[]
for n,p in enumerate(P,1):
    for x in 'ab': shutil.copy(p[x],f'audio_check/blind2/C{n:02d}{x}.wav')
    I.append(dict(id=f'C{n:02d}',part='C')); key.append(dict(id=f'C{n:02d}',**p))
def cl(L,rows,part):
    rows=list(rows); R.shuffle(rows)
    for n,(p,s,d) in enumerate(rows,1): shutil.copy(p,f'audio_check/blind2/{part}{n:02d}.wav'); I.append(dict(id=f'{part}{n:02d}',part=part)); key.append(dict(id=f'{part}{n:02d}',kind=L,a=p,ka=s,kb=d))
cl('Gujarati',zip(m.path,m.spk,m.dkey),'D'); cl('Bengali',zip(e.path,e.spk,e.dist),'E')
pd.DataFrame(key).to_csv('audio_check/answer_key_2.csv',index=False)
s=open('audio_check/listen.html').read(); a=s.index('const I=');b=s.index(";const K='kit-v2'"); s=s[:a]+'const I='+json.dumps(I)+s[b:]
def r(x,y):
    global s
    assert s.count(x)==1,(x,s.count(x)); s=s.replace(x,y)
r("const K='kit-v2'","const K='kit-3'"); a=s.index('const Q={');b=s.index("const m=document.querySelector('main')")
O="[['speech','Is this the standard language or a local variety?',['standard','standard words, local accent','some local forms','clearly local','can\\'t tell']]]"
s=s[:a]+"const Q={C:[['same','Are these two clips the same person?',['same person','probably same','probably different','different people','can\\'t tell']]],D:"+O+",E:"+O+"};\n"+s[b:]
r("""part==='A'?'Part A: the word for "is"':'Part B: the L sound'""","({C:'Part C: same person or not?',D:'Part D: Gujarati clips',E:'Part E: Bengali clips'})[part]")
a=s.index("<audio controls");b=s.index("</audio>",a)+9; s=s[:a]+"'+(i.part==='C'?['a','b']:['']).map(x=>'<audio controls preload=\"none\" src=\"blind2/'+i.id+x+'.wav\"></audio>').join('')"+s[b:]
r("const h=['id','is','speech','l','sure','exclude','notes']","const h=['id','same','speech','exclude','notes']"); r("listening_answers.csv","listening_answers_2.csv"); r("local words or forms you notice","local forms, or a region if you recognise it")
open('audio_check/listen2.html','w').write(s); print(pd.DataFrame(key).kind.value_counts().to_dict())
