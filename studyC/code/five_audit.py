"""Audit of the five-step verdicts: count the two futures (never measured before), and list the words behind doubtful rows."""
import re,glob,sys,pandas as pd; sys.path.insert(0,'code')
from prep import clean_and_translit
A=pd.read_parquet('data/clean.parquet',columns=['language','speakerID','district','iso']); P=[]
for L in ['Assamese','Nepali','Garhwali','Kumaoni','Khortha','Sadri','Surgujia','Surjapuri']:
    for f in glob.glob(f'data/raw/{L}/*.parquet'):
        d=pd.read_parquet(f); d=d[(d.isTranscriptionAvailable=='Yes')&d.transcript.notna()]
        if len(d): P.append(d.assign(iso=d.transcript.map(lambda t:clean_and_translit(t)[0]),speakerID=d.pincode.astype(str)+'|'+d.gender.astype(str)+'|'+d['stay(years)'].astype(str))[['language','speakerID','district','iso']])
D=pd.concat([A]+P); D=D[D.language!='Urdu']; T=D.assign(w=D.iso.str.split()).explode('w').dropna(subset=['w']); N=D.groupby('language').speakerID.nunique(); W=pd.Series(T.w.unique())
S=r'(?:kar|jā|āv|ā|dēkh|rah|khā|dē|lē|bais|bēs|baiṭh|rākh|rakh|bōl|cāl|lāg|ban|kaha|kah|mil|maḷ|paḍ|paṛ|ha|hō|hu|hūṁ|as|thā|līkh|pī|ṭhēv|ghē|yē|sāṁg|dis|vāp|mār|gar)'
def show(n,r,k=9):
    m=set(W[W.str.fullmatch(r)]); x=T[T.w.isin(m)]; print(f'\n## {n}: tokens {len(x)}')
    g=x.groupby('language').agg(tok=('w','size'),spk=('speakerID','nunique'),words=('w',lambda s:' '.join(f'{a}:{b}' for a,b in s.value_counts().head(k).items()))); g['%spk']=(100*g.spk/N.reindex(g.index)).round(0); print(g[g.spk>=3].sort_values('%spk',ascending=False)[['tok','spk','%spk','words']].head(16).to_string())
show('-s- future',S+r'(?:a|i|ī|ē)?(?:ś|s|sy|śy)(?:ē|uṁ|ī|ō|yuṁ|yō|yūṁ|ūṁ)')
show('-l- future / -l present',S+r'(?:ī|ē|i|a|āy|vē|yē)?l(?:ā|a|ē|ō|ū|ī)?|(?:hō|ha|jā|dē|yē|ghē|as)(?:īla|ēla|īl|ēl)')
show('genitive/dative me',r'mārē|mhārē|mārī|manē|mhanē|āmāra|āmāra|āmākē|hamara|hamarā|malā|mērē|mujhē|mōra|mōrā|mōkē')
show('counting suffix words',r'(?:ēk|dō|du|dui|tin|tīn|cār|cāri|pāñc|pāṁc|kata)a?(?:ṭā|ṭi|ṭī|ṭō|ṭē|gō|gōṭ|gōṭā|gōṭē|ṭhō|ṭhōrō|ṭhān|ṭhana|ṭhan|jhan|uṭā|vaṭā|jan|jana)')
show('bhitar',r'bh(?:ī|i|ē)ta?r.*',5); show('ghan',r'gha[ṇn](?:ā|ī|ō|ē|uṁ|āṁ)',5); show('nathi',r'nath[īi]',3)
print(N.to_dict())
