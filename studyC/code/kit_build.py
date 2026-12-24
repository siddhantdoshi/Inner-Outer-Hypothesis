import pandas as pd, shutil, os, json, random
A=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'audio_check'); os.chdir(A)
old=pd.read_csv('listening_sheet.csv'); new=pd.read_csv('_new/new.csv')
num=old.clip.str[:2].astype(int) if False else old['clip'].str[:2].astype(int)
cop=old[(old.check.isin(['raj_hai','haryana_any']))|num.isin([27,29])]
items=[dict(part='A',src='clips/'+r['clip'],district=r['district'],label=r['label'],check=r['check'],word='',transcript=r['transcript']) for _,r in cop.iterrows()]
items+=[dict(part='B',src='_new/'+r['file'],district=r['district'],label=r['label'],check=r['check'],word=r['word'],transcript=r['transcript']) for _,r in new.iterrows()]
rnd=random.Random(20261223); a=[i for i in items if i['part']=='A']; b=[i for i in items if i['part']=='B']; rnd.shuffle(a); rnd.shuffle(b)
os.makedirs('blind',exist_ok=True); gl={'kā':'black','pī':'yellow','dh':'white','bā':'cloud'}; pub=[]
for p,l in (('A',a),('B',b)):
    for n,i in enumerate(l,1):
        i['id']=f'{p}{n:02d}'; shutil.copy(i['src'],f"blind/{i['id']}.wav"); pub.append(dict(id=i['id'],part=p,cue=gl.get(i['word'][:2],'')))
pd.DataFrame(a+b)[['id','part','check','word','district','label','transcript','src']].to_csv('answer_key_DO_NOT_OPEN.csv',index=False)
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Listening check</title>
<style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui;max-width:760px;margin:0 auto;padding:16px 16px 90px}fieldset{border:1px solid #8886;border-radius:8px;margin:14px 0;padding:10px 14px}legend{font-weight:600}audio{width:100%}p{margin:8px 0 2px}label{display:inline-block;margin:2px 14px 2px 0}input[type=text]{width:100%;box-sizing:border-box;padding:6px;font:inherit}footer{position:fixed;bottom:0;left:0;right:0;padding:12px;background:Canvas;border-top:1px solid #8886;text-align:center}button{font:inherit;padding:8px 16px}</style>
<h1>Listening check</h1><p>Wear headphones and replay as often as you like. Choose what you hear, not what you expect. "Can't tell" is a useful answer. Answers are kept in this browser; press Save at the end.</p><main></main><footer><span id="n"></span> <button id="s">Save answers (CSV)</button></footer>
<script>const I=__I__;const K='kit-v2';let S={};try{S=JSON.parse(localStorage[K]||'{}')}catch(e){}
const Q={A:[['is','Which word for "is/are" do you hear?',['hai','ha','he','se / sai','chhe / chhai','more than one','none','can\\'t tell']],['speech','Overall, how does this person sound?',['local variety','mixed','standard Hindi','can\\'t tell']]],
B:[['l','In this word, the L sound is',['plain l (ल)','retroflex ḷ (ळ)','ṛ (ड़)','something else','word not there','can\\'t tell']],['sure','How sure are you?',['sure','fairly sure','guess']]]};
const m=document.querySelector('main');let part='';
function count(){const d=I.filter(i=>S[i.id+'.exclude']||Q[i.part].every(q=>S[i.id+'.'+q[0]])).length;document.querySelector('#n').textContent=d+' of '+I.length+' done'}
function put(k,v){S[k]=v;try{localStorage[K]=JSON.stringify(S)}catch(e){}count()}
for(const i of I){if(i.part!==part){part=i.part;const h=document.createElement('h2');h.textContent=part==='A'?'Part A: the word for "is"':'Part B: the L sound';m.append(h)}
const f=document.createElement('fieldset');f.innerHTML='<legend>'+i.id+(i.cue?' · listen for the word for "'+i.cue+'"':'')+'</legend><audio controls preload="none" src="blind/'+i.id+'.wav"></audio>';
for(const [k,t,o] of Q[i.part]){const p=document.createElement('p');p.textContent=t;f.append(p);for(const v of o){const l=document.createElement('label'),r=document.createElement('input');r.type='radio';r.name=i.id+'.'+k;r.checked=S[r.name]===v;r.onchange=()=>put(r.name,v);l.append(r,' '+v);f.append(l)}}
const xl=document.createElement('label'),x=document.createElement('input');x.type='checkbox';x.checked=!!S[i.id+'.exclude'];const dim=()=>f.style.opacity=x.checked?.55:1;x.onchange=()=>{put(i.id+'.exclude',x.checked?'scripted':'');dim()};xl.style.cssText='display:block;margin-top:10px;font-weight:600';xl.append(x,' Reject: sounds read from a script or unnatural');f.append(xl);dim();const p=document.createElement('p');p.textContent='Notes (optional): local words or forms you notice';const n=document.createElement('input');n.type='text';n.setAttribute('aria-label','Notes for '+i.id);n.value=S[i.id+'.notes']||'';n.oninput=()=>put(i.id+'.notes',n.value);f.append(p,n);m.append(f)}count();
document.querySelector('#s').onclick=()=>{const c=x=>'"'+String(x||'').replace(/"/g,'""')+'"';const h=['id','is','speech','l','sure','exclude','notes'];const t=[h.join(',')].concat(I.map(i=>h.map(k=>c(k==='id'?i.id:S[i.id+'.'+k])).join(','))).join('\\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\\ufeff'+t],{type:'text/csv'}));a.download='listening_answers.csv';a.click()}</script></html>'''
open('listen.html','w').write(html.replace('__I__',json.dumps(pub)))
print(len(a),len(b))
