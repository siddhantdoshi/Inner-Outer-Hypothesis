"""List S: sound patterns scored from Grierson's 1928 answers. Each pattern = one sound change, tested on words of the same descent.
T[pattern] = (short title, [(item number, regex = shows the change, regex = same word without the change)]). A form matching neither is skipped (other word, loan, unclear).
Written with language names hidden; the list was fixed before any count by language or any map. ~ marks a nasal vowel; aspiration is h-superscript."""
import sys,re,unicodedata as U,numpy as np,pandas as pd; sys.path.insert(0,'code'); from list_a_load import load; from list_columns import COL
V=list(COL)
def norm(f):
    f=re.sub(r'[⁰¹²³⁴-⁹0-9 ]','',f).replace('ñ','\ue000'); d=U.normalize('NFD',f); out=''
    for ch in d: out+= '~' if ch=='\u0303' else ch
    return U.normalize('NFC',out).replace('\ue000','ñ')
D='(?:~)?'
T={
'v>b':('old v- became b-',[(11,r'^b[iī]',r'^v[iīu]'),(33,r'^b[āa]~?[lrḷ]',r'^v[āa]~?[lrḷ]'),(75,r'^bʰ?a?h?a?ū$',r'^va(hu|u|ū)')]),
's>h end':('s became h or was lost in ten, twenty, fifty',[(10,r'^(ḍ?d[aāo]h|ḍḍah|dʰā$|ḍō$)',r'^d[ao][sś]'),(11,r'^[bv][īu](h|ha|y)?$',r'^[bv]ī[sś]$'),(12,r'(j|ʦ|ñ|jʰ)āh?a?$|āx$',r'ā[sś]$')]),
's>h start':('s- became h- or x-',[(7,r'^[hx]',r'^[sś]'),(13,r'^[hx]',r'^[sś]'),(39,r'^[hx]',r'^[sś][oōuūi]'),(84,r'^h[aā]~?[ṇnḍṛ]',r'^[sś]a?ā?~?[ṇhḍṛ]')]),
's>ś':('old s is pronounced ś',[(7,r'^ś',r'^[shx]'),(39,r'^ś',r'^[shx][oōuūi]'),(84,r'^ś',r'^s[aā]')]),
'ś kept':('old ś is still ś in hundred, ten, twenty, fifty',[(13,r'^ś',r'^[shx]'),(10,r'ś',r'[sh]'),(11,r'ś$',r'[shīy]a?$'),(12,r'ś$',r'(s|h|ha|x|jā)$')]),
'c>ts':('ch and j became ts/s and dz/z',[(4,r'^[sʦ]',r'^c'),(5,r'[sʦ]$',r'(c|cgō|ci|ca|j|ja|ji|ñ)$'),(47,r'^[sʦ][ao]',r'^ca'),(118,r'^(ʣ|ź|z)',r'^j'),(35,r'^(ź|zev)',r'^j')]),
'l>r':('l between vowels became r',[(33,r'^[bv]ār',r'^[bv]ā[lḷ]'),(84,r'^barăd',r'^ba[lḷ]'),(106,r'^tar',r'^t[ao][lḷ]')]),
'ḷ':('l between vowels became retroflex ḷ',[(33,r'^[bv]āḷ',r'^[bv]ā[lr]'),(84,r'^baḷ',r'^ba[lr]'),(106,r'^taḷ',r'^t[ao][lr]')]),
'ṇ':('n between vowels is retroflex ṇ',[(50,r'^pā~?ṇ|^paṇ',r'^pān|^pan'),(72,r'ṇ',r'^b(?!.*(gin|gn)).*(n|ñe)'),(111,r'^k.*ṇ$',r'^k.*n(u)?$'),(95,r'^h?.*[aīiē]~?ṇ',r'^h.*(n|nā|nu|rn)$|^arn'),(73,r'^m[aā]ṇ',r'^m[aāiu]n(ak|aī|uh|is|as|uś|akʰ)')]),
'vowel lengthened':('long vowel where Prakrit had a short vowel and a double consonant (hāth)',[(26,r'^hā~?t',r'^h?at'),(29,r'^ā~?k',r'^a~?i?k|^acʰ'),(32,r'^kā~?n',r'^kan'),(28,r'^nā~?kʰ?[aiu]?$',r'^nakk?u?$'),(7,r'^[sśxh]ā',r'^sat'),(8,r'^ā',r'^aṭ'),(49,r'^āi?g',r'^ag'),(37,r'^p(ī|ū|ā)',r'^p[iu]ṭ')]),
'double kept':('double consonant kept (hatth)',[(26,r'tt',r'^h?[aā]~?tʰ?[aăuŭv]?'),(29,r'^akk',r'^[aā]~?i?k[^k]|^[aā]~?kʰ?$|^acʰ'),(32,r'nn',r'^k[aā]~?n'),(28,r'kk',r'^n[aā]~?k'),(7,r'tt',r'^[sśxh][aā]t'),(8,r'ṭṭ',r'^[aā]ṭ'),(49,r'gg',r'^[aā]i?g'),(37,r'ṭṭ',r'^p[iīuūā]~?ṭ')]),
'nasal added':('nasal vowel added in eye and high',[(29,r'^[aā]~k',r'^[aā]i?k|^acʰ'),(104,r'^[uū](~|n)',r'^[uū]c')]),
'nt>nd':('t, ch became voiced after a nasal (dand, panj)',[(5,r'^pa(nj|ñ)',r'^p[āø]~?n?[csʦ]'),(31,r'^ḍ?[dḍ]and',r'^dā?a?~?n?[tṭ]'),(12,r'^p[ai](nj|ñj|ñā)',r'^p[aāo]~?n?[csʦ]')]),
'nd>nn':('nd became n(n) in moon and silver',[(47,r'^cā?a?nn?$',r'^cā?a?~?n?[dḍ](ŭ|a|ā)?$'),(40,r'^cānī',r'^cā?a?~?n?d')]),
'final vowel':('short vowel kept at the end of the word (hāthu, gharu)',[(26,r't{1,2}ʰ?[aiuăĭŭe]$',r'tʰ?$'),(32,r'n[aiuăĭŭ]$',r'n$'),(28,r'k[aiuăĭŭ]$',r'kʰ?$'),(31,r'[tdṭ][aiuăĭŭ]$',r'[tdṭ]ʰ?$'),(51,r'^[gk]ʰ?ar[aiuăĭŭ]$',r'^[gk]ʰ?[ao]r$'),(7,r't[aiuăĭŭ]$',r'tʰ?$'),(49,r'g[iuăĭŭ]$',r'g$')]),
'th>t':('breath lost at the end of the word (hāt, āṭ)',[(26,r'^hā~?t[aiu]?$|^hāt$',r'tʰ'),(8,r'ṭa?$',r'ṭʰ'),(37,r'^p.*ṭ$',r'^p.*ṭʰ')]),
'gh>g':('breath lost in gh, bh, dh',[(51,r'^[gk]ar',r'^gʰ'),(52,r'^[gk][ōu]',r'^gʰ'),(71,r'^(bāv|bɔy|prā)',r'^bʰ'),(53,r'^gā?a?[dḍ]+(ā|ō|~|ai|āv|rō)',r'^g.*(h|ʰ)')]),
'cluster r':('consonant + r kept at the start of the word',[(3,r'^[tṭ]r[aēɛei]',r'^t[iī]n|^ṭē'),(71,r'^(bʰrā$|bʰirā|bʰarā|prā)',r'^bʰ?[āa][iīvyeūŭ]|^bʰā$|^bāv|^bɔy')]),
'dv>b':('two begins with b-',[(2,r'^b',r'^d')]),
'ḍ>ṛ':('ḍ between vowels became ṛ or r',[(52,r'[ṛr]',r'ḍ'),(59,r'^k[uū]~?k+ʰ?[aăuĕ]?[ṛr]',r'^k[uū]~?k+[aăuĕ]?ḍ'),(125,r'^[dḍ]ʰ?(au|ō|o|əu)~?[ṛr]',r'^[dḍ]ʰ?(au|ō|ay)ḍ')]),
'ṛ>r':('ṛ went on to plain r',[(52,r'r[āuăŭ]',r'[ṛḍ]'),(59,r'^k[uū]~?k+ʰ?[aăuĕ]?r',r'^k[uū]~?k+[aăuĕ]?[ṛḍ]'),(125,r'^[dḍ](au|ō)r$',r'^[dḍ]ʰ?(au|ō|o|ay|əu)~?[ṛḍ]'),(107,r'^nēr',r'^nēṛ|^neṛ')]),
'd>ḍ':('d- at the start of the word became retroflex',[(10,r'^ḍ',r'^d'),(31,r'^ḍ',r'^d[aāã]'),(108,r'^ḍḍ?ū',r'^d[uū]r'),(124,r'^ḍ',r'^d')]),
'h lost inside':('h between vowels lost (sister, iron, mouth)',[(38,r'^[ln](ō|o|oā|uvo|ōa|ōu|ōyā|ū~vō)$',r'^l[ouōū]h'),(72,r'^b(e|ē|ai|ɛ|ō)[nṇñ](?!̥)',r'^b[aāeo]h'),(30,r'^m(ū~|ō~|au~)$',r'^mu~?h|^mū~h|^mau~h')]),
'h moved':('breath moved to the front of the word (bhain)',[(72,r'^(bʰ(ai|ē|ɛ|ay|aĩ|ai~)[nṇ]|paiṇ)',r'^b[aāeoɛēō]i?[hnṇ]'),(53,r'^gʰ',r'^g[aā].*(dʰ|h|ḍʰ|ḍḍah)')]),
'h- lost':('h- lost at the start of the word',[(26,r'^[aā]tt?ʰ?',r'^h'),(95,r'^arn|^aē~ṇ',r'^h')]),
'au>ō':('a + u merged into ō (nine, hundred, who)',[(9,r'^n[ōɔo]~?$|^nōv$',r'^n[aā](u|o|v)'),(13,r'^[sś][ōɔo]$|^xo$',r'^sa(u|o|v)'),(111,r'^k[ōɔo][nṇ]$',r'^ka(u|va)')]),
'ai>ē':('a + i merged into ē (sit, ox, sister)',[(120,r'^b[ēe](s|ṭʰ|h)',r'^bai'),(84,r'^bēl',r'^bail'),(72,r'^bʰ?[ēeɛ][nṇñ]',r'^bʰ?a[iyĩ]')]),
'l>n':('l- became n- in iron',[(38,r'^n',r'^l')]),
'r̥>u':('Sanskrit r̥ became u in back',[(37,r'^p[uū]ṭ',r'^p[iī]~?ṭ')]),
'kṣ>ch':('Sanskrit kṣ became ch in eye',[(29,r'^acʰ',r'^[aā]~?i?k')]),
'implosive':('b, d, g, j at the start are written double (implosive)',[(2,r'^bb',r'^b[^b]|^d'),(35,r'^jj',r'^j[^j]'),(55,r'^gg',r'^g[^g]'),(124,r'^ḍḍ',r'^ḍ[^ḍ]|^d'),(10,r'^ḍḍ',r'^ḍ[^ḍ]|^d')]),
}
def score(q,T=T):
    """share of test words showing the change, per pattern and variety -> 1 (2/3 or more), 0 (1/3 or less), -1"""
    q=q.assign(n=q.form.map(norm)); M={}; W={}
    for p,(t,L) in T.items():
        r=[];w=[]
        for v in V:
            s=[]
            for k,a,b in L:
                x=q[(q.v==v)&(q.k==k)].n; y=[1 if re.search(a,f) else 0 if re.search(b,f) else None for f in x]; y=[i for i in y if i is not None]
                if y: s.append(np.mean(y))
            need=2 if len(L)>=3 else 1; m=np.mean(s) if len(s)>=need else np.nan; r.append(-1 if np.isnan(m) else 1 if m>=2/3-1e-9 else 0 if m<=1/3+1e-9 else -1); w.append(len(s))
        M[p]=r; W[p]=w
    return pd.DataFrame(M,index=V).T,pd.DataFrame(W,index=V).T

# Extra test words from List C's sources, added 2026-12-24 after the first count and before any map: Grierson has too few words with l between vowels to reach 20 languages.
X={'ḷ':[('black',r'^k[āa]ḷ',r'^k[āa][lr]'),('fruit',r'^[pf]ʰ?h?[aɔo]ḷ',r'^[pf]ʰ?h?[aɔo][lr]'),('yellow',r'^p[iī~].*ḷ',r'^p[iī~].*[lr]')],
   'l>r':[('black',r'^k[āa]r',r'^k[āa][lḷ]'),('fruit',r'^[pf]ʰ?h?[aɔo]r',r'^[pf]ʰ?h?[aɔo][lḷ]'),('yellow',r'^p[iī~].*r',r'^p[iī~].*[lḷ]')]}
def score_all(q):
    """list S: Grierson's test words, plus the extra words for the two l patterns"""
    M,W=score(q); d=pd.read_pickle('data/listc/raw_all.pkl'); d=d[d.kind!='kogancheck']; d=d.assign(n=d.form.map(norm)); q=q.assign(n=q.form.map(norm)); detail={}
    for p,L in X.items():
        for v in V:
            s=[]
            for k,a,b in T[p][1]:
                y=[1 if re.search(a,f) else 0 for f in q[(q.v==v)&(q.k==k)].n if re.search(a,f) or re.search(b,f)]
                if y: s.append(np.mean(y))
            g=len(s)
            for m,a,b in L:
                y=[1 if re.search(a,f) else 0 for f in d[(d.v==v)&(d.meaning==m)].n if re.search(a,f) or re.search(b,f)]
                if y: s.append(np.mean(y))
            z=np.mean(s) if len(s)>=2 else np.nan; M.loc[p,v]=-1 if np.isnan(z) else 1 if z>=2/3-1e-9 else 0 if z<=1/3+1e-9 else -1; W.loc[p,v]=len(s); detail[p,v]=(g,len(s),z)
    return M,W,detail
if __name__=='__main__':
    q=load(); M,W,D=score_all(q); k=(M>=0).sum(axis=1); h=(M==1).sum(axis=1); ok=(h>=3)&(k-h>=3)&(k>=20); print(ok.sum(),'patterns kept:',' | '.join(f'{p} {h[p]}/{k[p]}' for p in M.index if ok[p])); print('not kept:',' | '.join(f'{p} {h[p]}/{k[p]}' for p in M.index if not ok[p]))
    O=M[ok]; O.insert(0,'title',[T[p][0] for p in O.index]); O.insert(0,'pattern',O.index); O.to_csv('results/list_s_matrix.csv',index=False)
