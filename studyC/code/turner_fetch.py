"""Fetch Turner entries by headword search (politely, one at a time) and save raw text."""
import urllib.request,urllib.parse,re,html,time,json,os
Q={1:['ā́kṣēti','acchati'],2:['vártatē','vartatē'],3:['lagna','lagyati','likhita','rakṣita','gatá'],4:['ghaṭita'],5:['kartavya','karaṇīya'],6:['kariṣyati','karṓti'],7:['láti','lā́ti','lagati'],8:['nāsti','násti','ásti'],9:['ná'],10:['ghōṭa','ghōṭaka','kāla'],11:['ghaná'],12:['ācaṣṭa','ut-śiṣṭa','juṣṭa'],13:['mŕ̥ttikā','mr̥ttikā'],14:['kadā́','kadā','kadācit'],15:['abhyantará','abhyantara'],16:['lagná','lagyati','kalya','kálya','hásta'],17:['kā́la','kāla','nī́la','nīla','pītala','pīta','mílati','vārdala','phála','játa'],18:['mama','ahám'],19:['ḗka','ṭaṅka','gōṭṭa','gōṭa'],20:['cálati','calati']}
os.makedirs('data/turner',exist_ok=True); U='https://dsal.uchicago.edu/cgi-bin/app/soas_query.py?'; done={}
for f,qs in Q.items():
    for q in qs:
        if q in done: continue
        for mode in ({'searchhws':'yes','matchtype':'exact'},{'searchhws':'yes'}):
            u=U+urllib.parse.urlencode({'qs':q,**mode}); t=''
            for k in range(3):
                try: t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (research script)'}),timeout=40).read().decode('utf8','replace'); break
                except Exception as e: time.sleep(6*(k+1)); t='ERR '+repr(e)
            x=re.sub(r'<(script|style).*?</\1>','',t,flags=re.S); x=re.sub(r'<br ?/?>|</p>|</div>|</tr>','\n',x); x=html.unescape(re.sub(r'<[^>]+>','',x)); x=re.sub(r'[ \t]+',' ',re.sub(r'\n\s*\n+','\n',x)).strip(); time.sleep(1.5)
            if 'No results' not in x and len(x)>400 and not x.startswith('ERR'): break
        done[q]=1; open('data/turner/'+re.sub(r'\W','_',q)+f'_{f}.txt','w').write(u+'\n'+x[:60000]); print(f,q,mode,len(x),x[:80].replace('\n',' | ') if x.startswith('ERR') or 'No results' in x else 'ok',flush=True)
