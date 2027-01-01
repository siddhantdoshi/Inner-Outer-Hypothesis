"""Step 1B (note 26): do both researchers agree on enough places for a culture to give a line? Run from studyC/"""
import pandas as pd
a=pd.read_csv('results/archaeology_places_1.csv').set_index(['culture','place']).status; b=pd.read_csv('results/archaeology_places_2.csv').set_index(['culture','place']).status
M={'Late Harappan (all)':'Late Harappan (incl. Cemetery H, Jhukar, Rangpur)','Cart or chariot burials':'Cart or chariot burials (added)','Chalcolithic Black-and-Red Ware (Ganges and east)':'Chalcolithic Black-and-Red Ware (Ganges plain and east)','Bactria-Margiana or Pirak type finds':'Central Asian (BMAC) type burials or objects (added)','Ganeshwar-Jodhpura':'Ganeshwar-Jodhpura culture (added)','Horse remains before c. 800 BCE':'Horse remains before c. 800 BCE (added)','Iron before c. 1000 BCE':'Iron before c. 1000 BCE (added)','Megalithic (Himalayan cists and menhirs)':'Megalithic and cist burials (Himalayan)','Megalithic (Vindhya and Chota Nagpur)':'Megaliths of Chota Nagpur and the Vindhyas (added)','Neolithic-chalcolithic of Bihar Bengal Odisha':'Neolithic-chalcolithic of Bihar, Bengal and Odisha','New burial rite 2000-800 BCE':'New burial customs 1900-1000 BCE: urn, pot or extended cemeteries (added)','Cord-marked Neolithic of the north-east':'Northeast Indian Neolithic (added)','Northern Neolithic (Kashmir)':'Northern Neolithic of Kashmir','Savalda':'Savalda and Daimabad phases (added)'}
S={'P':1,'A':0}; r=[]
for c in a.index.levels[0]:
    d=M.get(c,c)
    if d not in b.index.levels[0]: continue
    x,y=a[c],b[d].reindex(a[c].index); 
    for nm,f in(('stray counts as present',{'P':1,'E':1,'A':0}),('stray counts as unknown',S)):
        u,v=x.map(f),y.map(f); k=u.notna()&v.notna(); ag=k&(u==v); r.append((c,nm,int(ag.sum()),int((k&(u!=v)).sum()),int((ag&(u==1)).sum()),int((ag&(u==0)).sum())))
t=pd.DataFrame(r,columns='culture reading places_agreed places_in_conflict agreed_present agreed_absent'.split()).sort_values(['reading','places_agreed'],ascending=[True,False]); print(t.to_string(index=False)); t.to_csv('results/archaeology_line_rule.csv',index=False)
p=pd.DataFrame({'r1':a['Painted Grey Ware'],'r2':b['Painted Grey Ware']}); print(p.T.to_string())
