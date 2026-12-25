"""One explanation without a second migration for every form whose own boundary is middle-against-edges (chance >= 50%). Written by hand from edge_words.csv, form_history.txt (Turner's records of old and modern languages) and the forms themselves. Shape and place are filled in from form_shapes.csv.
Kinds: old = middle took a new word, edges kept the old one | many = middle shares a new word, edges have many different ones | kept = middle kept the old word, edges changed each in its own way | two = two old words, areas settled differently | open = a word without old records sits on opposite edges
Trust: good = old records back it | fair = the pattern fits but nothing is dated | weak = shape or word history is shaky"""
import pandas as pd; from collections import Counter
T='''A: sit|old|good|All 15 outside languages have *bais-*, the plain Sanskrit verb. The middle has *baiṭh-*, built on its past participle ("seated").|*bais-* is still in Hindi and Bhojpuri dictionaries, Old Marwari and Old Maithili.
A: he|old|good|Edges keep Sanskrit *sa/ta-* (*se, to*). The middle switched to the pointing word *vah, ū* ("that one").|*so* "he" in Old Awadhi, Hindi, Marwari, Kumaoni.
A: silver|old|good|Edges keep *rūpā*. The middle took *cā̃dī*, which first meant "moonlight".|*rūpā* in Hindi, Punjabi, Marwari, Kumaoni; *rūpa* in Old Awadhi.
A: moon|old|good|Most languages keep *cā̃d*. Awadhi and the hills use *jūn*, which first meant "moonlight".|*cā̃d* in Old Awadhi, Garhwali, Nepali. *Jūn* also turns up in Kashmiri and Assamese, so it follows the Himalaya: one for the arc study.
A: son|old|good|Edges keep *putra* (*pūt*). The middle took *bēṭā*.|*pūt* in Hindi, Awadhi, Bhojpuri, Bengali, Odia.
A: far|old|weak|*dūr* almost everywhere. Four neighbours answered with four other words.|*dūr* in Old Awadhi, Kumaoni, Nepali. Shape is a coin toss (51%).
A: before|old|fair|*āgē* almost everywhere. Three Bihar languages took *sāmnē*-type words.|*āgai* in Old Maithili. A Bihar patch, not a centre.
S: l>r|old|fair|A sound change, *l* to *r* between vowels, that spread through Awadh and Bihar. Edges keep the older *l*.|Sindhi and Kutchi have it too, probably separately.
C: where|old|fair|The middle built *kahā̃*. Marathi, Odia, Bengali, Assamese and Dogri keep forms of Sanskrit *kutra*.|No record of *kutra* in the middle.
C: when|old|good|The middle built *kab* on the model of *ab* "now". Ten edge languages keep Sanskrit *kadā*.|Turner derives *kab* this way. No record of *kadā* in the middle.
C: here|old|fair|Edges keep *ettha*, the Pali and Prakrit word (*itthe, ethe*). The middle has *yahā̃*.|*ithā̃* "hither" in Kumaoni.
C: root|old|good|The middle took *jaṛ*, first "matted hair, fibrous root". Four edge languages keep Sanskrit *mūla*.|*mūl* in Hindi and Kumaoni, *mūri* in Old Awadhi.
C: stone|old|good|*pātthar* almost everywhere. Rajasthan and Malwa took *bhāṭā*.|*pātharī* "precious stone" in Old Marwari. A western patch, not a centre.
C: ant|old|fair|The middle shares *cī̃ṭī*, "pincher". Odia, Bengali and Dogri keep Sanskrit *pipīlikā*.|Only 8 outside languages known.
C: skin|old|fair|Edges keep *cām*. The middle took *khāl*, first "leather".|*cām* survives in Hindi, Kumaoni and Punjabi, but only as "hide, leather".
A: of a father|many|good|The middle has *k-*. Edges have *jo* (Sindhi), *no* (Gujarati), *cā* (Marathi), *dā* (Punjabi), *r* (Bengali). Sanskrit had an ending here. Each region built its own marker after that ending wore away.|The edges share nothing, so there is nothing for an outer group to have brought.
A: from a father|many|good|Same story: *sē, sū̃* in the middle, 14 different answers outside.|Sanskrit used an ending.
A: our|many|fair|*hamār-* is "we" plus the same *k-/kar-* marker as "of a father", so it follows that map.|Not an independent witness.
A: agent marker: he beat|many|good|A late marker of Braj, Bundeli, Haryanvi and Hindi.|A late form: Beames could trace it back only to the 1600s. Gujarati and Marathi are unknown here, though both have a similar marker.
A: cultivator|many|fair|The middle shares *kisān*. Almost every edge language has its own word.|Names of jobs change with land systems and trade.
A: shepherd|many|fair|The middle shares *gaḍariyā*, from *gaḍḍara* "sheep". Edges say "sheep-keeper" in their own words, or use a caste name (*rabārī*).|*gaḍḍarī* "sheep" is in Prakrit.
A: woman|many|fair|*lugāī* in and around Rajasthan and Braj, probably from *log* "people". Edges have about nine other words.|Polite words for women are replaced often.
A: bull|many|fair|The middle shares *sā̃ṛ*. Edges have nine or more words.|The older *balad* "ox" survives on both sides.
A: bad|many|weak|*bhū̃ḍā* in three neighbours only. Nearly every language has its own word.|Too small a patch to mean much.
A: why|many|fair|*kāhe* in the middle. Edges each join "what" with "for" in their own way.|*kyõ* covers the west, including Hindi.
C: bite|many|fair|The middle stretched *kāṭ-* "cut" to mean "bite". Edges have about nine other verbs.|*kāṭ-* "cut" itself is known everywhere.
C: throw|many|fair|*phēṅk-* covers the middle. Edges have seven other verbs.|No old record of *phēṅk-*, so it looks recent.
A: fire|kept|good|Everyone had *āg*. Edges replaced it one by one: *devtā* "god" (Gujarati), *ṭāḍho* "cool" (Kutchi), *vistav* (Marathi), *nār* (Kashmiri). Some of these look like ways of not naming fire.|*āgi* in Old Gujarati, Old Marathi and Old Bengali.
A: come|kept|good|Everyone had *āv-*. Edges now use three different verbs: *ac-* (Sindhi, Kutchi), *ās-* (Bengali, Odia, Assamese), *yē-* (Marathi, Konkani).|*āvai* in Old Bengali and Old Gujarati.
A: near|kept|good|*niyar, nēṛē* from Sanskrit survives in a northern belt. Edges have 14 one-off words.|Recorded in Old Bengali, Odia, Gujarati, Kashmiri.
A: future|kept|good|The middle keeps the Sanskrit future in *-h-/-s-*. So do Gujarati and Lahnda, far away. Others built new futures: *-b-*, *-gā*, *-lā*, *-nd-*.|Edges share no single marker. See *-lā* below.
A: wife|kept|weak|*bahū* means "wife" in the west. Elsewhere it survives as "bride, daughter-in-law".|A shift of meaning, not of word.
S: au>ō|kept|weak|The middle keeps *au* (*nau*). Edges have *ō* (*nō*).|A simple change that can happen many times. Shape is a coin toss (50%).
C: how|kept|fair|*kais-* continues a Sanskrit word, also in Marathi and Konkani. Other edges built their own.|
C: green|kept|weak|*harā* continues a Sanskrit word. Sindhi, Kutchi, Lahnda and Odia have *sāvā*-type words.|Unknown for 11 languages.
C: tree|kept|good|*rūkh* survives in the west, and also in Nepali, Chhattisgarhi and Konkani. Others took *pēṛ, gāch, jhāṛ*.|In Ashoka's inscriptions and Prakrit. Scattered survivors of a word once found everywhere.
C: white|kept|good|*dhaulā* survives in the middle-west, and also in Assamese, Odia, Konkani and Kutchi.|In Old Awadhi, Old Gujarati and Prakrit.
C: rotten|kept|fair|*saṛ-* continues a Sanskrit verb. Edges have five other words.|Unknown for 11 languages.
C: pull|kept|fair|*khī̃c-* is in Prakrit and once reached the edges. Edges now use five other verbs, and the east *ṭān-*.|Recorded in Odia, Punjabi and Kutchi.
A: stand|two|good|Three regions, three words: *ṭhāṛh-* (middle and east), *ūbh-* (west and Marathi), *khaṛ-* (north-west).|Turner records the first two on nearly every side.
A: down|two|fair|*nīce* and *tale* are both Sanskrit words, and both are known nearly everywhere.|*tara* in Old Awadhi, *talai* in Old Marwari.
A: who|two|weak|*ke, ko* and *kaun* are both old. Old Awadhi and Old Marwari had both.|A Bihar patch, not a centre.
C: tail|two|fair|*pū̃ch* and *nēgur* are both Sanskrit words. Four edge languages settled on the second.|*pū̃ch* "tail" is recorded in Kashmiri, Odia and Old Marathi, so it was at the edges too.
C: old|two|good|*purānā* and *jūnā* are both old. Gujarati, Marathi and Malwa prefer *jūnā*.|Gujarati and Marathi have both. A western patch, not a centre.
C: swim|two|fair|*tar-* and *paũr-* are both old. Bihar and its neighbours prefer *paũr-*.|*tar-* is recorded in Odia ("cross") and Nepali ("cross, swim"). An eastern patch.
C: mountain|open|weak|*pahāṛ* almost everywhere, but it has no old record at all. Rajasthan and Malwa use *ḍū̃gar* and *bhākhar*. Either *pahāṛ* spread late and missed Rajasthan, or Rajasthan changed.|First dates of *pahāṛ* in old texts would settle it.
C: ashes|open|weak|The middle has *rākh*, already in Prakrit. Sindhi, Lahnda, Bengali and Assamese share *chāī*. Other edges have *chār* and *suāh*.|*chāī* may come from the older *chār*, or be an old word lost in the middle.
C: forest|open|fair|*ban* survives in Bihar and Awadh. *jaṅgal*, first "dry scrub", took over on both sides.|*ban* "forest" is recorded in Punjabi, Kashmiri and Assamese, so *jaṅgal* spread late. It is the Hindi-Urdu word.'''
K={'old':'Middle took a new word, edges kept the old one','many':'Middle shares a new word, edges have many different ones','kept':'Middle kept the old word, edges changed each in its own way','two':'Two old words, areas settled differently','open':'Not settled: a word without old records on opposite edges'}
s=pd.read_csv('results/form_shapes.csv'); s=s[s.middle>=.5]; key=lambda f:'S: '+f[3:].split(' (')[0] if f[0]=='S' else f.rsplit(' (',1)[0] if f.count('(')==1 else f.split(' (')[0]
d=pd.DataFrame([l.split('|') for l in T.split('\n')],columns='key kind trust explanation evidence'.split()); s['key']=s.form.map(key); d=d.merge(s,on='key',how='outer',indicator=True); assert (d._merge=='both').all(),d[d._merge!='both'][['key','_merge']]
C=['Braj','Kannauji','Bundeli']; d['centre']=(d[C]<.5).sum(1)>=2; d['shared_by']=d.outside_has.map(lambda v:'edges' if v>=.5 else 'middle'); d['order']=d.kind.map(list(K).index); d=d.sort_values(['order','middle'],ascending=[True,False])
d[['form','middle','shared_by','centre','kind','trust','explanation','evidence']].to_csv('results/form_explanations.csv',index=False)
if __name__=='__main__':
    print(Counter(d.kind),Counter(d.trust)); print('patch covers the centre (Braj, Kannauji, Bundeli):',d.centre.sum(),'of',len(d),'| not:',', '.join(d[~d.centre].key))
    with open('results/form_explanations.md','w') as f:
        for k,n in K.items():
            x=d[d.kind==k]; f.write(f'\n### {n} ({len(x)})\n| Form | Sure of shape | What happened | Records and doubts | Trust |\n|---|---|---|---|---|\n')
            for r in x.itertuples(): f.write(f'| **{r.key[3:].replace("agent marker: he beat","he beat (*nē*)").replace("l>r","l became r").replace("au>ō","au became ō")}** | {int(r.middle*100)}% | {r.explanation} | {r.evidence} | {r.trust} |\n')
