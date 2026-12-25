"""List A: which words are the same word. Read by Claude 2026-12-24 with language names hidden.
Each meaning: items used, then groups as (root, kind, pattern); first match wins. kind n = native, L = loan, ? = doubtful. Anything unmatched is native and stands alone.
Patterns run on simplified spelling (no length, nasal, retroflex or tone marks; h kept). 'S:' = search anywhere, otherwise the whole form must match."""
import re,unicodedata,sys
def simp(s):
    s=re.sub(r'[⁰¹²³⁴-⁹0-9]','',s); s=unicodedata.normalize('NFD',s); s=''.join(ch for ch in s if not unicodedata.combining(ch))
    for a,b in (('ʰ','h'),('ʸ','y'),('ʱ','h'),('æ','e'),('ɔ','o'),('ø','o'),('ɛ','e'),('ʦ','c'),('ʣ','j'),('ŋ','n'),('ə','a'),('ɣ','g')): s=s.replace(a,b)
    return re.sub(r'\s+',' ',s).strip()
# meanings where every variety has the same word, or fewer than 3 differ (read, not mapped)
SAME={1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight',9:'nine',10:'ten',12:'fifty',13:'hundred',26:'hand',28:'nose',31:'tooth',32:'ear',35:'tongue',39:'gold',46:'sun',52:'horse',54:'camel',55:'cow',71:'brother',72:'sister',116:'yes',117:'no',123:'die'}
# same history as another item, so counted there
MERGED={19:'my',21:'our',23:'of a father',24:'he',25:'of a father',65:'two',66:'plural',67:'of a father',68:'to a father',69:'from a father',79:'daughter',80:'horse',81:'horse',83:'plural',85:'cow',86:'bull',87:'cow',88:'dog',89:'dog',90:'dog',91:'dog',93:'goat',94:'goat',96:'deer',97:'deer'}
DOUBT={112:'what: the k- words cannot be sorted into separate older words with confidence',44:'god: nearly all learned or Persian words',45:'devil: nearly all learned or Persian words',41:'slave: nearly all Persian words',60:'duck: nearly all Persian batak'}
G=[
('twenty',[11],[('viṁśati','n',r'b.*|v.*'),('kōḍi','n',r'k.*')]),
('I',[14],[('mhū̃','?',r'mhu'),('ahám','n',r'h?au|hu|hav'),('máyā','n',r'm(a|ai|oy|ui?|e|i|oe)?'),('asmá pl. as sg.','n',r'ham|amb?h?m?e|ami'),('boh','?',r'boh')]),
('my',[15],[('mēr-','n',r'mer.*|myoro'),('mōr-','n',r'moro?a?|mvar'),('mhār-','n',r'mh?aro'),('hamār-','n',r'ham+ara?|amb?h?m?ara?'),('majh-','n',r'mojo|maja')]),
('we',[16],[('ātmán','n',r'pan|apane'),('asmá','n',r'h?a.*|m?h?e|mhe')]),
('our',[17],[('mhāṇ-','?',r'mhano'),('asmá+kara','n',r'S:^(ham|am|m)h?a?m?h?a?(r|o$)'),('k- with we','n',r'S: k[eo]$'),('asmá+ḍa','n',r'h?a?sad+a|sara'),('jo with we','n',r'S: jo$'),('c- with we','n',r'S: c[oa]$')]),
('thou',[18],[('tuṣmá pl. as sg.','n',r'tumb?h?[ei]'),('ātmán','n',r'aha|apane|apni'),('tvám','n',r't.*|cah')]),
('you',[20],[('ātmán','n',r'aha|apane|apnara'),('tohi','?',r'tohi'),('toh-','n',r'to(ha.*|ra|h sabh| hot|h)?'),('tuṣmá','n',r'.*')]),
('he',[22],[('sá/tá-','n',r's(e|o|uh)|to|tyo|teo?|tini|xi'),('ō/vah','n',r'.*')]),
('foot',[27],[('*padara','n',r'pair|peru|per'),('padga','n',r'pag'),('pā́da','n',r'pa.*'),('*gōḍḍa','n',r'gvar|go[rd]a?'),('*khuṭṭa','n',r'khuto?')]),
('eye',[29],[('cákṣus','n',r'cokkhu|cok|soku'),('*ḍōla','n',r'dol[oa]'),('ákṣi','n',r'a.*')]),
('mouth',[30],[('mū̃ḍō','?',r'mundho|mudo'),('múkha','n',r'm.*'),('tuṇḍa','n',r'tond')]),
('hair',[33],[('vā́la','n',r'[bv]a[lr][ua]?'),('kḗśa','n',r'kesa?'),('cūḍa','n',r'cul|suli')]),
('head',[34],[('śíras','n',r'sir|hiry'),('másta','n',r'mat.*'),('mūrdhán','n',r'mu.*'),('kapā́la','n',r'kapar')]),
('belly',[36],[('udára','L',r'odar'),('*pēṭṭa','n',r'p.*'),('*ḍhiḍḍha','n',r'dhid.*|tidd.*')]),
('back',[37],[('pr̥ṣṭhá','n',r'p.*')]),
('iron',[38],[('*lōhakhaṇḍa','n',r'lokhand|lokad'),('lōhá','n',r'lo.*|lu.*|no.*')]),
('silver',[40],[('*cāndī','n',r'c.*'),('rū́pya','n',r'r.*')]),
('cultivator',[42],[('gr̥hastha','L',r'gi?r[au]?h?a?s?t?h?.*'),('Persian/Arabic','L',r'jimdar|kast kar|muzera'),('kr̥ṣāṇa','n',r'ki.*|karasan'),('karṣa','n',r'karisya|karaso'),('ksīanu','?',r'ksianu'),('kṣḗtra','n',r'khet.*|setakari'),('khēḍ-','n',r'khed.*'),('cāṣa','n',r'casa')]),
('shepherd',[43],[('gaḍḍara','n',r'gad[ae]r.*|garar.*|gareri'),('gōpāla','n',r'gauli|guvalyo'),('car-','n',r'carva.*|carava.*'),('*bharavāṭa','n',r'bhar ?vad')]),
('moon',[47],[('candramas','L',r'can?da?ra?ma( ji)?|candra|sondro|candarma|candama'),('candrá','n',r'c.*'),('jyṓtsnā','n',r'j.*|z.*')]),
('fire',[49],[('agní','n',r'a.*'),('bāsde','n',r'basadev|bast[ei]|vasadi')]),
('ass',[53],[('gardabhá','n',r'ga.*|ghado'),('*khōtta','n',r'khot+a')]),
('dog',[56],[('*kutta','n',r'k[ou]t.*'),('kukkura','n',r'kuk.*'),('gaṇḍak','n',r'g.*'),('śván','n',r'hunu|sune')]),
('cat',[57],[('biḍāla','n',r'b.*'),('mārjārá','n',r'ma.*'),('minnī','n',r'min.*|myau')]),
('bird',[58],[('pakṣin','L',r'paksi'),('jānvar','L',r'jana.*'),('caṭaka learned','L',r'catak'),('caṭaka','n',r'c.*|sorai'),('pakṣín','n',r'p.*')]),
('cock',[59],[('murgh','L',r'm[uo]r.*'),('kukkuṭá','n',r'S:k[uo]kh?[aeu]?[rdk]|kukhuro'),('*kōmba','n',r'komb.*')]),
('father',[61],[('pitā','L',r'pita'),('*bāppa','n',r'b.*'),('pitŕ̥','n',r'p.*'),('*dādda','n',r'dad[ao]')]),
('of a father',[62],[('k-','n',r'S: k[aeou]*r?$| kau$'),('r-','n',r'S:(ra| ra|ro|er|or)$'),('j-','n',r'S: jo$'),('d-','n',r'S:da$'),('c-','n',r'S: c[ao]$'),('n-','n',r'S:no$|sondu$')]),
('to a father',[63],[('kh- (kakṣa)','n',r'S: khe$'),('k-','n',r'S: kh?[aeou]+$|(ba)?p(ok|aik)$'),('n-','n',r'S:n[eu]i?$|nai$'),('lā-','n',r'S: lai?$')]),
('from a father',[64],[('s-','n',r'S: s[aeiu]$'),('th-','n',r'S: th[iu]$|tharu$'),('t-','n',r'S: t[ei]$'),('l-','n',r'S: le$')]),
('mother',[70],[('mātā','L',r'mata'),('*mahattārī','n',r'ma(ha)?tari|matai|mhautari'),('mātŕ̥','n',r'm.*'),('ambā','n',r'am+a'),('āyikā','n',r'ai|ayo|avai|iya')]),
('man',[73],[('ādmī/mard/learned','L',r'y?ad[ai]?mi|mard.*|maddu|maraud|purus|byakti|manusya?'),('māṛū','?',r'mar?d?u'),('mahanyuvŭ','?',r'maha.*'),('mā́nuṣa','n',r'm(an|in|un|as).*'),('jána','n',r'jana?'),('lōká','n',r'logu?')]),
('woman',[74],[('aurat/zanāna/strī','L',r'a[uv]a?rat|janan.*|zanama|stri.*'),('zālă','?',r'zala'),('triy','?',r'triy'),('mehar-','n',r'meh.*'),('lugāī','n',r'l.*'),('jánī','n',r'jani'),('baiyar','n',r'baiyari|baira|bayyar'),('māug','n',r'maugi|maiki.*'),('bāī','n',r'baedi|bayadi|bail munis')]),
('wife',[75],[('zanāna/strī/patnī','L',r'janan.*|stri|patni|adami'),('mehar-','n',r'meh.*'),('vadhū́','n',r'bah?u|bhau|vah?u|vauti.*|bauriya'),('baiyar','n',r'baiyar'),('jōru','n',r'jor.*'),('jōĕ','n',r'joe|jve'),('māug','n',r'mau?gi?|maipa'),('gr̥há','n',r'gh?ar.*|ghoini'),('bāī','n',r'baya.*|bail'),('lugāī','n',r'lugai'),('lāḍ-','n',r'la[dr]i'),('svāminī','?',r's(v|y)a.*|savani'),('jánī','n',r'jani')]),
('child',[76],[('bacca/aulād/bālaka','L',r'b+ac.*|ulad|bala.*'),('bāla','n',r'ba[lr]|bbaru'),('laṛ-','n',r'lar.*|lora'),('chō-','n',r'cho.*|chau.*|chura.*')]),
('son',[77],[('putra','L',r'putra'),('*bēṭṭa','n',r'bet.*'),('po','?',r'po'),('putrá','n',r'p.*'),('chō-','n',r'cho.*'),('laṛ-','n',r'la.*'),('dīkarō','n',r'di.*'),('cēlō','n',r'celo|cyolo')]),
('daughter',[78],[('kanyā','L',r'kanya'),('*bēṭṭa','n',r'bet.*|bit.*'),('duhitŕ̥','n',r'd.*|jhia|ti|zi'),('chō-','n',r'cho.*'),('laṛ-','n',r'la.*')]),
('plural of -ā nouns',[82],[('-ē','n',r'S:^\w+[^i]e$'),('-ā','n',r'gh(o|va)[rd]a'),('-n','n',r'S:^\w+an$')]),
('bull',[84],[('ṣaṇḍá','n',r's.*'),('balivárda','n',r'b(ai|oi|e|o)l|bala?d|barad.*'),('dāntá','n',r'd+a(n)?du?'),('ḍhagg-','n',r'dhago|tagga')]),
('goat',[92],[('khassī','L',r'khas+i'),('*bōkka','n',r'boko'),('barkara','n',r'b.*'),('chāgala','n',r'S:chel|sagol|chavul'),('paṭṭha','n',r'pat.*')]),
('deer',[95],[('hariṇa learned','L',r'.*horin|andira harina'),('mr̥gá','n',r'S:mira?g'),('ḗṇa','n',r'aeno|hyeno'),('hariṇá','n',r'h.*|arn')]),
('good',[98,99,100,101],[('Persian/Arabic','L',r'S:^(bes|nek|khas)'),('*bhalla','n',r'S:^bha?l'),('accha','n',r'S:^ac+h'),('caṅga','n',r'S:^ca[nu]'),('nikkā','n',r'S:^nik'),('cōkṣa','n',r'S:^cok'),('khara','n',r'S:^khar'),('sāra','n',r'S:^sar')]),
('bad',[102,103],[('Persian/Arabic','L',r'S:^(kh?arab|kharap|larab|bekar|nakara)'),('*bura','n',r'S:^bur'),('*bhuṇḍa','n',r'S:^bhun?d'),('nāgā','n',r'S:^naga')]),
('boy',[102,103],[('laṛ-','n',r'S: la[rd]|kharab larak'),('chō-','n',r'S: ch(o|au|u)'),('lauṇḍā','n',r'S: lond'),('muṇḍā','n',r'S: munda')]),
('up',[105],[('vair','?',r'vair'),('upári','n',r'up.*|opor.*|var|huru|hyuru'),('másta','n',r'math.*'),('ucca','n',r'uc.*'),('utt-','n',r'ut.*')]),
('down',[106],[('nīcá','n',r'ni.*'),('adhástāt','n',r'het.*|etha'),('tala','n',r'ta[lr].*|tol.*'),('khāl','n',r'khal.*')]),
('near',[107],[('nazdīk/nikaṭa learned','L',r'naj.*|nag.*|nikat.*'),('pārśvá','n',r'pas.*'),('níkaṭa','n',r'ner.*|niare'),('lakaṭhā','?',r'lakatha'),('lagna','n',r'l.*'),('kárṇa','n',r'kan.*')]),
('before',[109],[('pūrva','L',r'pur.*'),('*prathilla','n',r'p.*'),('ágra','n',r'S:^a+g|^agg'),('sammukhá','n',r'sam.*|saha.*|sumuke')]),
('behind',[110],[('paścāt','L',r'pascat'),('pās phāle','?',r'pas phale'),('paścā́','n',r'p[aie][cs].*'),('pr̥ṣṭhá','n',r'puthiy?a|pat.*'),('mārga','n',r'mage')]),
('who',[111],[('kaḥ punar','n',r'k(au|a|ava|o|u)nu?'),('ká-','n',r'k.*')]),
('why',[113],[('kyõ','n',r'kiu|kyau|kyo|kyu'),('kāh-','n',r'kah.*|kae.*|kaye|ka')]),
('and',[114],[('va/ēvaṁ','L',r'va|eban'),('ō','?',r'o'),('ápara','n',r'h?a?[uo]?r?u?|avar|aru|h[oa]r|aor|eor'),('anyá','n',r'a?n[ei]')]),
('but',[115],[('Persian/learned','L',r'l.kin|magar|kintu|parant.*|baki|baluk'),('punar','n',r'p[aiu]ni?|phir'),('para','n',r'pa(r|ri|ra|i)|pe')]),
('go',[118],[('yā́ti','n',r'[jz]a'),('vrajati','n',r'v[ai]n')]),
('eat',[119],[('khā́dati','n',r'kh.*'),('jēmati','n',r'j.*')]),
('sit',[120],[('upaviṣṭa','n',r'b(ai|a|e)th?'),('upaviśati','n',r'[bv].*')]),
('star',[48],[('nakṣatra/sitāra','L',r'n.*k.*|sitara'),('tā́rā','n',r't.*')]),
('water',[50],[('jala/udaka learned','L',r'jal.?|jol|udak'),('pānī́ya','n',r'p.*')]),
('house',[51],[('makān','L',r'makan'),('gr̥há','n',r'gh.*|gara|kar|grh')]),
('high',[104],[('uccá','n',r'uc.*|unc.*')]),
('far',[108],[('dūrastha','L',r'durasth'),('dūrá','n',r'd+u.*')]),
('come',[121],[('ās-','n',r'as|ah|es'),('ac-','n',r'ac'),('yē-','n',r'y.*'),('āvai','n',r'a.*')]),
('stand',[122],[('*khaḍa','n',r'kh.*'),('ūrdhvá','n',r'u.*'),('*ṭhāḍḍha','n',r'thar.*'),('sthitá','n',r'thi.*')]),
('give',[124],[('dádāti','n',r'd.*'),('arpáyati','n',r'ap')]),
('run',[125],[('*dravaḍati','n',r'd(a|au|o|e|ay)u?[rd]|dhod'),('bhajyátē','n',r'bh.*|paj+'),('dhāvati','n',r'dh?av')]),
('is',[128],[('*acchati','n',r'S:ch|xi ase'),('hai/āhē','n',r'S:h(ai|e)$| ae$'),('hekē','n',r'S:heke')]),
('was',[134],[('*acchati','n',r'S:ch'),('sthitá','n',r'S: th(a|o|iyo|ila)$'),('h- (bhū/as)','n',r'S: (hato|hau|h?uo|ho|hota)$'),('*rahati','n',r'S: rah')]),
('present: he beats',[141],[('-t- participle','n',r'S:marda|marta|marito'),('old present','n',r'.*')]),
('agent marker: he beat',[147],[('tyānē̃/tāṇẽ','?',r'S:^(tyane|tane|tene) '),('nē','n',r'S: ne '),('lē','n',r'S: le ')]),
('past: he beat, he went',[147,165],[('-l-','n',r'S:(mar|pit|mal)\w*l\w*$|g[eaoi]*l\w*$'),('no -l-','n',r'.*')]),
('future',[151,153,156],[('-nd-','n',r'S:marin?dh?'),('-b-','n',r'S:(mar|pit)\w*b\w*$'),('-gā','n',r'S:g(a|e|ao|eo|an)$|marag$'),('-iṣya-','n',r'S:mar[iae]?[hs](au|o|ai|e|a|i|in)?$'),('-lā','n',r'S:(mar|kut|pit)\w*l\w*$')]),
]
# English glosses used when comparing with other sources
GL={'I':'i','my':'my','we':'we','our':'our','thou':'thou|you sg|you|you sing','you':'you|you pl|ye','he':'he|that|he, she, it|this|she','star':'star','water':'water','house':'house|home','high':'high|tall|lofty','far':'far|distant|distance','but':'but','is':'is|to be|be|was','was':'was|is|be|to be','eat':'eat|eats|to eat','give':'give|gives','bad':'bad|ugly|evil|wicked','twenty':'twenty','head':'head','belly':'belly|stomach','back':'back','silver':'silver','hair':'hair','foot':'foot|leg','eye':'eye','mouth':'mouth|face','moon':'moon','fire':'fire','ass':'ass|donkey','dog':'dog','cat':'cat','bird':'bird','cock':'cock','father':'father','mother':'mother','man':'man|person','woman':'woman','wife':'wife','son':'son','daughter':'daughter|girl','bull':'bull|ox|bullock','goat':'goat|he-goat','deer':'deer|antelope','good':'good','up':'up|above|over','down':'down|below|under','near':'near','before':'before|front','behind':'behind|after|back','who':'who','why':'why','and':'and','iron':'iron','sit':'sit|sits|sitting','stand':'stand|stands|standing|erect|upright','run':'run|runs|flee','go':'go|goes','come':'come|comes','cultivator':'cultivator|farmer|peasant|ploughman','shepherd':'shepherd|herdsman|goatherd','boy':'boy|child|lad','child':'child|boy|infant'}
ITEMS={m:(it,gs) for m,it,gs in G}
def assign(m,form):
    s=simp(form)
    for root,kind,p in ITEMS[m][1]:
        if (re.search(p[2:],s) if p.startswith('S:') else re.fullmatch(p,s)): return root,kind
    return 'alone: '+form,'n'
# exceptions in the 'same word' meanings: forms NOT from the shared word
EXC={26:'taraba',28:'nas',35:'zaban',39:'bhangar|kancan|subarn',46:'beli|beir|dyu|dehu|gham|thakur',52:'tatua',54:'kare',55:'dhandi',71:'biran|dada|dajyu|kokai|nana',72:'apa|bai|bibi|didi|mai|nani|bobbo|bhuli'}
if __name__=='__main__':
    from list_a_load import load
    q=load(); seen=set(SAME)|set(MERGED)|set(DOUBT)|{i for m,it,g in G for i in it}; print('items not placed:',[ (k,q[q.k==k].item.iloc[0]) for k in range(1,169) if k not in seen])
    print('same-word meanings, varieties with only a different word:',{SAME[k]:sum(all(re.fullmatch(e,simp(f)) for f in g.form) for _,g in q[q.k==k].groupby('v')) for k,e in EXC.items()})
    if len(sys.argv)<2: sys.exit()
    for m,(it,gs) in ITEMS.items():
        d={}
        for f in sorted(q[q.k.isin(it)].form.unique()): d.setdefault(assign(m,f),[]).append(f)
        al=[f for (r,k),v in d.items() if r.startswith('alone') for f in v]; print(f"\n[{m}] "+' ;; '.join(f"{r}{'' if k=='n' else ' <'+k+'>'}= {', '.join(v)}" for (r,k),v in d.items() if not r.startswith('alone'))+(f" ;; ALONE= {', '.join(al)}" if al else ''))
