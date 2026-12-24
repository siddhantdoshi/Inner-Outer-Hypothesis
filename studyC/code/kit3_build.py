import pandas as pd,numpy as np,torch,torchaudio,librosa,soundfile as sf,re,unicodedata,json,random,os,sys,shutil
from torchaudio.pipelines import MMS_FA as B
R=random.Random(33); torch.set_num_threads(4)
W=pd.read_csv('data/audio_l/words.csv'); Y=dict(zip(W.w,W.y)); m=pd.read_csv('data/audio_l/manifest.csv')
want={'Gujarati':['pīḷā','kāḷā','maḷī','vādaḷī','vāḷā','āvēlā','āvēlī','lagāvēlā','mukēlā','lāgēlā','divālō','nīlā'],'Marathi':['niḷā','pivaḷā','sagaḷē','kāḷā','śāḷā','ḍōḷē','kāḷyā','pivaḷī','āmhālā','khālī','malā','mulagā','ālā','kēlī','tyālā','cālū']}
I=[]; used=set()
for L,ws in want.items():
    for y,n in (('ḷ',6 if L=='Marathi' else 4),('l',3)):
        c=0
        for w in ws:
            if (y=='ḷ')!=('ḷ' in w): continue
            q=m[(m.language==L)&m.iso.fillna('').str.contains(r'(?:^| )'+w+r'(?: |$)')&~m.speakerID.isin(used)]
            if len(q) and c<n: r=q.sample(1,random_state=7).iloc[0]; used.add(r.speakerID); I.append(dict(kind=L,path=r.path,word=w,iso=r.iso,known=y,district=r.district)); c+=1
raj=pd.read_csv('data/kit3/raj.csv').groupby(lambda i:i).first(); raj['st']=raj.word.str[:3]; raj=raj.sample(frac=1,random_state=3); raj=raj[raj.groupby('st').cumcount()<2].head(24)
I+=[dict(kind='raj',path=r.path,word=r.word,iso=r.iso,known='',district=r.district) for r in raj.itertuples()]
k=pd.read_csv('audio_check/answer_key.csv').merge(pd.read_csv('audio_check/listening_answers.csv',encoding='utf-8-sig'),on='id'); sys.path.insert(0,'code'); from prep import clean_and_translit
for r in k[k.id.isin(['B01','B03','B08','B10','B11','B14','B16','B18'])].itertuples(): I.append(dict(kind='repeat '+r.id,path=f'audio_check/blind/{r.id}.wav',word=r.word,iso=clean_and_translit(r.transcript)[0],known='',district=r.district))
def rom(w):
    w=w.replace('ś','sh').replace('ṣ','sh').replace('r̥','ru').replace('ṁ','n').replace('m̐','n').replace('c','ch').replace('chh','ch'); w=unicodedata.normalize('NFD',w); return re.sub('[^a-z]','',''.join(c for c in w if not unicodedata.combining(c)))
al=B.get_model(with_star=False).eval(); D=B.get_dict(star=None); os.makedirs('audio_check/blind3',exist_ok=True); R.shuffle(I); pub=[]; key=[]; order={'raj':0,'repeat':0,'Gujarati':1,'Marathi':2}; I.sort(key=lambda i:order[i['kind'].split()[0]])
for i in I:
    ws=i['iso'].split(); r=[rom(w) for w in ws]; ok=[j for j in range(len(ws)) if r[j]]; t=next(j for j in ok if ws[j]==i['word']); y,_=librosa.load(i['path'],sr=16000)
    with torch.no_grad(): em,_=al(torch.tensor(y)[None])
    a,s=torchaudio.functional.forced_align(em,torch.tensor([[D[c] for j in ok for c in r[j]]],dtype=torch.int32),blank=0); sp=torchaudio.functional.merge_tokens(a[0],s[0].exp()); c0=sum(len(r[j]) for j in ok if j<t); g=sp[c0:c0+len(r[t])]; q=len(y)/em.shape[1]/16000; c=float(np.mean([x.score for x in g]))
    t0,t1=max(0,g[0].start*q-.10),min(len(y)/16000,g[-1].end*q+.12)
    if c<.35 or t1-t0>1.6: print('skip',i['kind'],i['word'],round(c,2)); continue
    n=sum(1 for p in pub if p['part']==order[i['kind'].split()[0]])+1; p=order[i['kind'].split()[0]]; id=f"{'FGH'[p]}{n:02d}"; z=y[int(t0*16000):int(t1*16000)].copy(); f=160; z[:f]*=np.linspace(0,1,f); z[-f:]*=np.linspace(1,0,f); z=z/max(1e-4,abs(z).max())*.8
    sf.write(f'audio_check/blind3/{id}w.wav',np.r_[np.zeros(2400),z,np.zeros(6400),z,np.zeros(1600)],16000); shutil.copy(i['path'],f'audio_check/blind3/{id}f.wav')
    w=re.sub('[lḷ]','_',i['word'],count=1); pub.append(dict(id=id,part=p,cue=w)); key.append(dict(id=id,**i,score=c,t0=t0,t1=t1))
pd.DataFrame(key).to_csv('audio_check/answer_key_3.csv',index=False)
s=open('audio_check/listen.html').read(); a=s.index('const I=');b=s.index(";const K='kit-v2'"); s=s[:a]+'const I='+json.dumps(pub,ensure_ascii=False)+s[b:]
def rp(x,y):
    global s
    assert s.count(x)==1,(x,s.count(x)); s=s.replace(x,y)
rp("const K='kit-v2'","const K='kit-4'"); a=s.index('const Q={');b=s.index("const m=document.querySelector('main')")
s=s[:a]+"const QL=[['l','The missing sound is',['plain l (ल)','retroflex ḷ (ळ)','like Tamil ழ','ṛ / flap (ड़)','something else','can\\'t tell']],['sure','How sure are you?',['sure','fairly sure','guess']]];const Q=[QL,QL,QL];\n"+s[b:]
rp("""part==='A'?'Part A: the word for "is"':'Part B: the L sound'""","['Part F: Rajasthan','Part G: Gujarati','Part H: Marathi'][part]"); rp("let part=''","let part=-1")
rp("""(i.cue?' · listen for the word for "'+i.cue+'"':'')""","' · '+i.cue"); a=s.index('<audio controls');b=s.index('</audio>',a)+9; s=s[:a]+"<small>The word, twice</small><audio controls preload=\"none\" src=\"blind3/'+i.id+'w.wav\"></audio><small>Full clip, if you need it</small><audio controls preload=\"none\" src=\"blind3/'+i.id+'f.wav\"></audio>'"+s[b+1:] if s[b]=="'" else s[:a]+"<small>The word, twice</small><audio controls preload=\"none\" src=\"blind3/'+i.id+'w.wav\"></audio><small>Full clip, if you need it</small><audio controls preload=\"none\" src=\"blind3/'+i.id+'f.wav\"></audio>"+s[b:]
rp("const h=['id','is','speech','l','sure','exclude','notes']","const h=['id','l','sure','exclude','notes']"); rp('listening_answers.csv','listening_answers_3.csv'); rp('local words or forms you notice','anything unusual, or if the wrong word was cut out')
open('audio_check/listen3.html','w').write(s); print(len(pub),'items',pd.Series([k['kind'].split()[0] for k in key]).value_counts().to_dict())
