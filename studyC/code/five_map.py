"""Five-step test, step 1: share of each form per speaker, then per district x label. Does not touch clean.parquet; new languages are cleaned here with prep.py's own function."""
import re,glob,sys,numpy as np,pandas as pd; sys.path.insert(0,'code')
from prep import clean_and_translit
R=np.random.default_rng(0); col=['language','speakerID','state','district','dkey','lat','lon','iso']
A=pd.read_parquet('data/clean.parquet',columns=col); F=set(pd.read_parquet('data/clean_filtered.parquet',columns=['speakerID','language']).drop_duplicates().itertuples(index=False,name=None))
geo=pd.read_csv('data/geo/IN.txt',sep='\t',header=None,dtype={1:str},usecols=[1,9,10],names=['pincode','lat','lon']).groupby('pincode')[['lat','lon']].mean()
P=[]
for L in ['Assamese','Nepali','Garhwali','Kumaoni','Khortha','Sadri','Surgujia','Surjapuri']:
    for f in glob.glob(f'data/raw/{L}/*.parquet'):
        d=pd.read_parquet(f); d=d[(d.isTranscriptionAvailable=='Yes')&d.transcript.notna()]
        if len(d): P.append(d)
n=pd.concat(P); n['iso']=n.transcript.map(lambda t:clean_and_translit(t)[0]); n=n[n.iso.str.len()>0]; n['pincode']=n.pincode.astype(str).str.extract(r'(\d{6})')[0]; n['speakerID']=n.pincode.astype(str)+'|'+n.gender.astype(str)+'|'+n['stay(years)'].astype(str); n=n.join(geo,on='pincode'); n['dkey']=n.state.str.strip()+'|'+n.district.str.strip(); n['iso']=n.iso.str.replace('ৰ','r').str.replace('ẏ','y')
n=n[~n.language.isin(A.language.unique())]; print('new-language utterances',len(n),n.groupby('language').speakerID.nunique().to_dict())
D=pd.concat([A[~A.language.isin(['Urdu'])],n[col]]); D['w']=D.iso.str.split(); T=D[['language','speakerID','district','dkey','lat','lon','w']].explode('w').dropna(subset=['w'])
OLDL=set(A.language.unique())
S=r'(?:kar|jā|dēkh|rah|khā|dē|bais|bēs|baiṭh|rākh|rakh|bōl|cal|cāl|lāg|bhar|pakaṛ|ban|kin|mār|sut|paṛh|khēl|kaha|dhar|utar|rōp|kāṭ|bēc)'
W=r'(?:lāg|lag|likh|lakh|līkh|lih|rakh|rākh|ṭhēv|baiṭh|bais|bas|bēs|banā|ban|kar|kē|lagā|lagāv|lāv|sut|bhar|rahi|raha|ga|gē|āi|dēkh)'
V={
'1/2 is':{'chh':r'(?:cha|chan|chē|chai|chaiṁ|chēṁ|chathi|chanhi|chī|chīyē|chiyai|chalai|achi|achanti|achē|āchē|āchēna|āchi|chau|chō|chuṁ|chana|chin|chu|chna)','b':r'(?:bā|bāṭē|bāṭā|bāṛē|bāḍē|bāṛī|bāḍī|bāni|bāyē|bāḍa)','h/āh':r'(?:hai|haiṁ|haī|ha|hē|hau|āhē|āhēta|āhēṁta|āhāta|āhāt|havē|havaya|hāvē|havai|hāi)'},
'3/4 participle':{'l':W+r'(?:ā|āv|v|y|ā?y|īv)?(?:l|al|ēl|ilā?ēl|alēl|lēl|il|āyal|āēl)(?:ō|ā|ī|ē|a|uṁ|u|ṁ|āṁ|ēṁ|ka|ku|ki)?','ṛ':W+r'(?:ā|āy|āv|y|ī)?(?:ēṛ|ēḍ|yōḍ|yōṛ|ōḍ|ōṛ|iyōḍ|iyōṛ|ēd|yōd)(?:ō|ā|ī|ē|a)','other':W+r'(?:ā|āy|ī)?(?:yō|yā|iyō|iyā|yuṁ|ēkō|ēkā|ēkī|yākō|iyōṁ|iyāṁ|ā|ī|ō)'},
'5 infinitive/future':{'b/v':S+r'(?:a|i|ē|ī|u)?(?:b|v)(?:ō|ā|ē|a|āra|āka|uṁ|ānuṁ|ānō|ānī|ānā|ālā|ālē|āl|ai|āi|ēka)?','n':S+r'(?:a|i|ē)?(?:n|ṇ)(?:ā|ō|ē|ī|a|uṁ|u|āraṁ)?'},
'8/9 not':{'nath':r'na[t]h[īi]|nath','naikh':r'na(?:i|ī)kh.*|nēkh.*','nah/na':r'na|nā|nahī|nahīṁ|nahi|nāhī|nahiṁ|nāhi|nēhi|nāīṁ|nāi|naī|naīṁ|kōnī|naẏa|nēī|nēi|naiṁ|nāhīṁ|nakō|chaina|nāi'},
'10 masc -o':{'ō':r'(?:kāl|kāḷ|baṛ|baḍ|mōṭ|nān|dhōl|dhōḷ|pīl|pīḷ|nīl|lāṁb|lamb|chōṭ|har|bhūr|ṭhul|sān|sēt|kāl|rāt)ō','uṁ':r'(?:kāḷ|mōṭ|nān|dhōḷ|pīḷ|nīl|lāṁb|chōṭ|lil)uṁ','ā':r'(?:kāl|kāḷ|baṛ|baḍ|mōṭ|nān|dhōl|dhōḷ|pīl|pīḷ|nīl|lāṁb|lamb|chōṭ|har|bhūr)ā'},
'11 much':{'ghaṇ':r'gha[ṇn](?:ā|ī|ō|ē|uṁ|āṁ|āṁya|ēy)','other':r'bahut.*|bahōt.*|khūb.*|khūp.*|bhaut.*|anēk.*|dhērai|bahu|bhārī|dhēr|bēśī'},
'13 soil':{'māṭ':r'mā(?:ṭ|ṭṭ|t)[iī].*','miṭ':r'mi(?:ṭ|ṭṭ|t|tt)[iī].*'},
'14 ever':{'kad':r'ka(?:d|dh)(?:ī|ē|ēy|i|īy)','kabh/other':r'kabhī|kabhi|kabahū.*|kahilē.*|kakhanō.*|kēbē'},
'15 inside':{'bhītar':r'bh(?:ī|i|ē)ta?r.*','andar':r'aṁ?n?dar.*|ātamadhyē|āta|āt'},
'16 touch':{'lāg':r'lāg(?:ā|ī|ē|ō|a|yā|yō|yuṁ|atā|atē|i|chē|alē|alā|ala|al|ēlā|ēlō|ēluṁ|ēlī|yōṛ.|yōḍ.|ēṛ.|ēḍ.)?','lag':r'la(?:g|gg)(?:ā|ī|ē|ō|a|yā|yō|atā|atē|i|alē|alā|ala|al)?'},
'16 tomorrow':{'kāl':r'kāl[īi]?|kālhi|kāli','kal':r'kala?|kall'},
'19 counting':{'-ṭā/-gō':r'(?:ēk|dō|du|dui|tin|tīn|ē|cār|cāri|pāñc|pāṁc|kata)a?(?:ṭā|ṭi|ṭī|ṭō|ṭē|gō|gōṭ|gōṭā|gōṭē|ṭhō|ṭhōrō|ṭhān|ṭhana|ṭhan|jhan|uṭā|vaṭā|jan|jana)|ēuṭā|gōṭē|gōṭāē|gōṭ|gōṭak|gōṭaka|duvaṭā|ēgō|ēṭā|ēṭi','plain':r'ēk|ēka|dō|dōna|dōn|tīna|tīn|bē|baē|ikk|ika|dui|duī|tini'},
}
w=pd.Series(T.w.unique()); out=[]
for v,fs in V.items():
    m={}
    for k,r in fs.items():
        for x in w[w.str.fullmatch(r)]: m.setdefault(x,k)
    x=T.assign(c=T.w.map(m)).dropna(subset=['c']); s=x.groupby(['language','speakerID','c']).size().unstack(fill_value=0); N=s.sum(axis=1); s=s.div(N,axis=0); i=x.groupby(['language','speakerID'])[['dkey','lat','lon']].first(); i['kept']=[(b,a) in F or a not in OLDL for a,b in i.index]
    print('\n###',v,'| words:',{k:' '.join(x[x.c==k].w.value_counts().head(9).index) for k in fs})
    g=s.reset_index(); g['kept']=i.kept.values; z=g[g.kept].groupby('language'); t=z[list(s.columns)].mean().mul(100).round(0).astype(int); t['n']=z.size(); a=g.groupby('language')[list(s.columns)].mean().mul(100).round(0); t['all-spk']=a.iloc[:,0]; print(t[t.n>=8].sort_values(s.columns[0],ascending=False).to_string())
    q=s.join(i).reset_index(); q['form']=v; out.append(q[q.kept].melt(['language','speakerID','dkey','lat','lon','form'],list(s.columns),'variant','share'))
pd.concat(out).to_parquet('results/five_map_speakers.parquet')
