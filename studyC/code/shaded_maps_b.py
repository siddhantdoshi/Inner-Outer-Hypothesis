"""List B (words the Prakrit tradition called deśī), shaded and split by what is known of their origin. No boundaries: list B is not evidence (13 languages, uneven dictionaries)."""
import sys; sys.path.insert(0,'code'); import pandas as pd,numpy as np; from shaded_maps import areas,sheets; from form_shapes import NM
d=pd.read_csv('results/list_b_matrix_13.csv'); X,Y,G=areas(); t=lambda v:str(v).lower()=='true'
C=[c for c in d.columns if c in NM]; f=d.foreign_link.map(lambda v:t(v) or (isinstance(v,str) and v.lower() not in ('','false','nan'))); o=d.opaque.map(t); kind=np.where(f,'foreign',np.where(o,'none','sanskrit')); print(pd.Series(kind).value_counts().to_dict(),'languages',len(C))
for k in ('none','foreign','sanskrit'): print(k,':',', '.join(d[kind==k].word))
import textwrap; it=lambda k:[(r.word,textwrap.shorten(str(r.meaning),38,placeholder=' …'),np.array([getattr(r,'_'+str(0),-1) if False else (d.at[r.Index,n] if n in C else -1) for n in NM]),None,'none') for r in d[kind==k].itertuples()]
print(sheets(it('none')+it('foreign'),'Deśī words with no known Sanskrit source (the last two may be Dravidian)','list_b_no_source',G,X,Y,per=20,nc=5,note='plain',row=2.5)); print(sheets(it('sanskrit'),'Called deśī, but Turner links them to Sanskrit','list_b_sanskrit',G,X,Y,per=25,nc=5,note='plain',row=2.5))
