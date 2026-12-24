# Study design: data, features and background factors

*Draft v2 of 2026-11-21, trimmed 2026-12-24. **The question, the model and the next steps are now in `12-bayesian-method.md`.** Study C's rules and results are in `05` and `06`. Kept here: data sources, the feature list, the factors any ordinary explanation must include, the language-shift rules, and the plan for the Gujarati–Rajasthani line (Study B).*

---

## 1. Principles that still apply

**We can't just credit the leftovers to Inner–Outer.** Whatever a baseline model fails to explain absorbs everything it leaves out: other factors, a wrongly built model of spread, measurement error, and unknown historical events. So Inner–Outer needs a **predicted pattern of its own**, tested the way a signal is tested against background in physics, including a correction for having looked in many places (the look-elsewhere effect).

**No groupings are assumed in advance** (decided 2026-12-23).
- Zero groups (a smooth continuum), one, or several are all allowed, as is partial membership. Clustering methods always return clusters, so "is there any grouping at all?" is tested first.
- Uncertainty is reported for everything: the number of groups, each variety's membership, and each boundary, by resampling features and varieties and by varying the model's settings.
- Features are not chosen, weighted or dropped because of how they fit a map. Discovered features (Study C) are used alongside hand-picked ones.
- A word's history is judged blind: before looking at which varieties have it.
- The labels "Inner" and "Outer" are not used for varieties during the analysis.

---

## 2. Data that already exists

### Project Vaani (IISc + ARTPARK, funded by Google): present-day speech
- **Scale:** about 31,000 h of speech, of which 2,122 h is transcribed. About 156k speakers, 165 districts, 105 language labels.
- **Elicitation:** speakers describe images, using *"the language or dialect they typically use at home"*.
- **Speakers are verified residents of their recorded pincode** (Aadhaar/PAN).
- **Labels are fine-grained** but self-reported (Marwari, Shekhawati, Jaipuri, Mewari, Harauti, Bagri, Wagdi, Bhili, Haryanvi, Bhojpuri, Bajjika, Maithili…). Gujarat is labelled only "Gujarati".
- **Transcripts are verbatim**, by transcribers from the same district.
- **Districts near the Gujarati–Rajasthani line:**
  - Gujarat: Devbhoomi Dwarka, Gandhinagar, Navsari, Valsad
  - Rajasthan: Barmer, Bikaner, Churu, Jaipur, Jaisalmer, Nagaur
  - Haryana: Charkhi Dadri, Jhajjar, Rohtak
  - **The boundary districts themselves are missing.**
- **Licence:** CC-BY-4.0, on Hugging Face (`ARTPARK-IISc/Vaani`). Details in §11.

### AI4Bharat (IIT Madras): IndicVoices
About 7–12k h, 145–208 districts. Labels stop at the 22 scheduled languages, and transcripts are standardised (except Level 1). Secondary use only.

### Sources for the feature table
- **CDIAL (Turner)** and the **Jambu** database: the historical source of each word, and so whether a value is old or new.
- **Grierson, *Linguistic Survey of India*:** features of hundreds of varieties around 1900, and their comparative word lists. *(Check whether a digitised version exists, e.g. the Borin/Saxena work.)*
- **Grammars and handbooks** (Masica 1991; Cardona & Jain 2003; individual grammars): grammatical features.
- **Grambank:** typological features of many Indo-Aryan languages. Useful for coverage, but values still need classifying as old or new.
- **Old texts:** Ashokan inscriptions, Prakrit and Apabhramsha, Tessitori's *Old Western Rajasthani*, Old Awadhi, Braj, Old Bengali. Used for dating and for the gap test.
- **People's Linguistic Survey of India:** state volumes (check Gujarat and Rajasthan).

---

## 3. The feature table

**Rows (varieties):** about 50–80 New Indo-Aryan varieties with known locations (approximate centres). Coverage should include Sindhi, Lahnda, Punjabi, Haryanvi, Khari Boli, Braj, Awadhi, Bhojpuri, Maithili, Bengali, Assamese, Odia, Marathi, Konkani, Gujarati (with its dialects), the Rajasthani varieties, Bhili/Wagdi, Pahari, Nepali, Kashmiri/Dardic and Sinhala–Dhivehi.

**Columns (features):** about 60–150 features across lexicon, sound changes, morphology and syntax. For each value, record:
- the value
- whether it is old or new (Old/Middle Indo-Aryan as the reference point), with the source
- the earliest attestation, if known
- confidence
- source and data stream (literature, Survey, Vaani, clips, songs)

**Starting inventory** (to be extended):

| Area | Features |
|---|---|
| Verb | *-l-* past/participle; *-(i)tavya* infinitive/future; future marker (*-s- / -b- / -g- / -l- / -ih-*); copula (*chh- / h- / s- / ah-*); negative copula; pronominal suffixes; ergativity |
| Nominal | genitive marker (*-n- / -r- / -k- / -er / -c-*); dative marker; neuter gender; oblique stems; agreement of adjectives |
| Sound | *ṛ* > *a / i / u*; *i/u* length contrast; *kṣ* > *kh / cch*; compensatory lengthening vs keeping double consonants; *n* > *ṇ*; retroflex *ḷ*; *s* > *h* / *ś*; *ch* > *s / h*; *l* > *n* (east); medial aspiration (Morgenstierne's "sister") |
| Lexicon | items from Southworth's list; "leftover food" *eṭh- / jūṭh- / uṣṭ-*; "inside" *bhītar / andar*; "ever" *kadī / kabhī*; "what"; basic vocabulary from the Survey's word lists |

---

## 4. Why the old/new marking matters, and how it's done

- Each value is classified against Old Indo-Aryan, Middle Indo-Aryan, and Turner's derivations as **old (retention)**, **new (innovation)**, or **uncertain**.
- **Borrowings get their own marking** (Persian, Sanskrit learned forms, Dravidian/Munda), so they feed the contact covariates rather than counting as inheritance.
- **Who codes:** Claude drafts the classification with references. You check a stratified sample, and disagreements get resolved against the sources. Agreement is measured with Cohen's kappa (target > 0.8).
- **Every Claude-drafted value used in the tests is checked against a source, not just a sample** (reasons and error rates: `04-claude-calibration.md`).

---

## 5. Ordinary causes the background must include

Everything except an early split:

1. **Spread from an origin estimated from the data** (decided 2026-12-23). Each form has its own unknown starting point, estimated with uncertainty. No centre is favoured in advance; the Midland is one possibility among many.
2. **Isolation by distance.** Similarity between varieties falls off with distance.
3. **Barriers.** Distance is weighted by terrain: the Thar, the Aravallis, the Vindhyas, the Himalayas, river systems.
4. **Contact layers (covariates):**
   - Persian/Urdu: distance to Mughal and sultanate centres
   - Sanskrit and standard-language influence: Hindi media, schooling
   - substrates: overlap with Dravidian, Munda, Bhili and Tibeto-Burman areas
   - historical political units: kingdoms, princely states, modern state borders
   - known migrations (e.g. Marwari traders)
5. **The same change happening independently.** Changes that are common across languages (e.g. "stay" > "be", *s* > *h*) get a chance of arising separately, estimated from typology.
6. **Successive waves that overwrite.** Changes spread in a time sequence. A later wave from the centre can replace an earlier, widely spread form in the same slot (e.g. Hindi *hai* replacing an older copula). This leaves relics of the earlier wave at the edges, *including* earlier new forms. So separated west/east sharing is expected, with no early split, for forms the middle once had and later replaced. That's why the history of the gap zone is essential (`12` section 4).

---

### 5b. Language shift to Hindi (added 2026-12-23, from the user)
- **The bias:** across the Hindi belt (Rajasthan, Haryana, UP, Bihar, MP, Chhattisgarh) many people default to standard Hindi. Local speech is stigmatised (*gavār*, *dehātī*), Hindi and English carry prestige and jobs, families raise children in Hindi, and most of these languages lack official recognition (they are not in the Eighth Schedule; Maithili is an exception). The user reports a clear age pattern: younger people shift more, and some never learnt the local language.
- **No direction is assumed (revised twice on 2026-12-23 after the user's objections).** Shift is not a centre-to-edge process. Rajasthan and Bihar, at opposite ends of the Hindi belt, are both reported to shift heavily. It plausibly follows official status, schooling, city vs village, class, age and family attitudes, and varies within a district. Regional standards (Gujarati, Bengali, Marathi, Odia) can flatten their own local dialects in the same way.
- **What it can do to the results, in either direction:**
  - a form lost in between: looks like a gap that was never there (false support for a west-east link);
  - a form lost at an edge: hides a real link (false evidence against one);
  - it cannot by itself make two distant regions share a new local form, except one borrowed from the same standard language.
- **Standard-speech filter (proposed by the user, 2026-12-23; replaces estimating the amount of flattening):** a yes/no decision.
  - A speaker is set aside if their speech fully matches a standard variety (Hindi, Gujarati, Bengali...) **and** others in the area use local forms that the standard lacks.
  - Decided per **speaker**, from all their clips together, and only with enough speech; a single short clip can match the standard by chance. Too little speech = "undecided", not "standard".
  - When testing a given form, the decision is made **without looking at that form**, to avoid circularity.
  - If nobody in an area uses non-standard forms, nobody is set aside: the standard may be the local variety there.
  - Set aside for words and grammar only. A local accent in standard speech is still evidence about pronunciation.
  - Among speakers kept, a form that is used counts as evidence; a form that is missing counts only weakly, since they may be partly shifted.
- **Other rules:** never assume shift depends on distance from a centre. Never read a missing local form as absence, anywhere. Describe each variety from its least-shifted speakers as well as the average. Exclude forms that belong to the relevant standard language when looking for links. Check against sources that predate mass schooling (Grierson's Survey).

## 6. Control checks (validating the background)

Before testing for a signal, the background must reproduce features whose history we already know, **without** any early split:
- **Persian loans** (*andar*, *darvāzā*…): a centre-and-cities pattern.
- **The *-l-* past**, if Southworth is right that it spread west to east from Marathi. It should look like a spreading innovation.
- **Recent standard-Hindi influence** (Vaani speakers who choose Hindi; modern loans).
- **Khari Boli short-vowel forms** (*kal*, *lag-*): a local innovation with Punjabi links.

**Rule:** if the background fails the controls, fix it before going any further. The controls are fixed before the main analysis.

---

## 7–8. Checks from the earlier plan that `12` does not yet include

- **Step vs smooth change (geography).** For each variety, take the share of peripheral forms it has. Ordinary spread predicts a smooth change with distance and barriers; an early split predicts an extra **step** at the membership line. Study B is the high-resolution version at the Gujarati–Rajasthani line: Gujarat and Marwar are at similar distances from the Midland, so distance can't explain a step there.
- **Check what's left over:** after the best model, the remaining variation should show no spatial structure.
- **Several outcomes of one old form** (e.g. *ṛ* > *a* and *ṛ* > *i*) are recorded as separate forms.
- **Selection-bias check:** run the test separately on hand-picked forms, on forms discovered in Study C, and on both. Disagreement would mean the hand-picked forms carried a bias, which is itself a finding.
- **Sensitivity:** how distance and barriers are set, leaving out forms and varieties, uncertain histories, and the prior (Cathcart's lesson, `00` §3).

---

## 8b. Where neural models (transformers) fit

**Principle:** machine learning as the *instrument*, explicit models as the *inference*. That's the same split as in particle physics: ML for reconstruction and identification, a likelihood fit with an explicit model for the physics.

**Why not train one model end-to-end and read the answer off it**
- **The inference sample is small.** Roughly 50–80 varieties × 100 features. Hours of audio don't add independent samples of *history*.
- **What a model learns is present-day similarity.** That similarity mixes inheritance with contact, standard-Hindi influence, recording conditions and the picture shown. It has no direction (old/new) and no time.
- **Vaani-specific confound:** many images are district-specific, so a model separating districts may be learning picture content, not dialect.
- **Patterns inside the model** (how it represents each variety) aren't evidence unless the features behind them can be extracted and checked.

**Useful roles**
1. **Measurement:** speech recognition and text taggers fine-tuned to pull the Study B features (copula, genitive, etc.) out of Vaani audio and transcripts and out of the clips. Validated against hand coding (κ > 0.8).
2. **Help with old/new classification (the crux):** train a model on CDIAL/Jambu to predict modern forms from Old Indo-Aryan ones.
   - Forms it **can't** predict from regular sound laws are flagged as candidate loans, or as irregular shared innovations. Irregular shared innovations are the most valuable evidence.
   - Prior work: Cathcart & Rama's neural model of Indo-Aryan historical phonology; the SIGTYP shared tasks on predicting reflexes.
3. **A descriptive present-day dialect map:** speech representations from Vaani, restricted to utterances about the **generic** images (`GENERIC_*`, shown in every district), to control for picture content. Gives a similarity surface to compare with the baseline. It is not a test of Inner–Outer.
4. **Help with building the table:** LLMs draft feature values from grammars and the Survey, with citations. A human checks every value used.

---

## 9. Study B: close-up at the Gujarati–Rajasthani line

The strongest local prediction of Southworth's grouping is a bundled boundary between Gujarati and Rajasthani. Grierson's predicts a gradual transition with Outer traces inside Rajasthani, and ordinary spread predicts boundaries that scatter. Study B tests this at district resolution, and its data also feeds the feature table.

**Local features (frequent in image descriptions):**

| # | Feature | Variants |
|---|---|---|
| F1 | 3rd-person copula | *chhe / he / se / hai / sai / ase* |
| F2 | Negative copula | *nathī / konī / nahī̃ / nā* |
| F3 | Genitive marker | *-no/-nī/-nũ* · *-ro/-rī* · *-kā/-kī* |
| F4 | Dative/object marker | *-ne / -nai / -naĩ / -ko / -kū̃* |
| F5 | Locative | *-mā / -mẽ / -maĩ / -mā̃y* |
| F6 | Neuter gender | *-ũ* endings |
| F7 | Demonstratives | *ā / e* · *yo / vo* · *yah / vah* |
| F8 | Adjectival participle | *-yo / -el- / -ṛo* |
| F9 | Present progressive | *kare chhe / karī rahyo chhe / kar ryo hai / karai hai* |
| F10 | *ṇ* vs *n* | *pāṇī / pānī* |
| F11 | Retroflex *ḷ* | ળ / ळ |
| F12 | *ch / chh* → *s / h* | *hālo*, *sokro* |
| F13 | Lexical items | *māṭī / miṭṭī*; boy/girl; "what" |

**Data streams**
- **A. Vaani:** the 13 districts, plus Wagdi/Bhili data from the boundary belt. Transcript-vs-audio check on about 100 utterances.
- **B. Location-tagged everyday clips** for the missing boundary districts (north Gujarat, Kutch, Sirohi, Jalore, Pali, Udaipur, Dungarpur, Hadoti).
  - **Sampling:** search by place hashtag, take the first N eligible clips in a fixed order.
  - **Eligible:** unscripted everyday speech, a location marker, a local speaker.
  - **Record:** link, date, location tag, local-speaker judgement, short excerpt, features, confidence.
  - **Ethics:** collect by hand, store links only, no personal details.
- **C. Folk songs:**
  - **Gap test:** forms preserved in songs from the in-between zone.
  - **Rhyme evidence.**
  - **Only fixed positions count:** refrains, stock phrases, rhyme words.
  - **Flag** songs that use a regional poetic language rather than local speech.

**Analysis**
- Fit a sigmoid cline for each feature along transects (e.g. Dwarka → Barmer → Jaisalmer → Bikaner → Churu → Rohtak; north Gujarat → Sirohi/Jalore → Nagaur → Jaipur).
- **Do the boundaries line up?** A shared-centre model vs a separate-centre-per-feature model (hybrid-zone methods from biology; HZAR).
- **Modern border vs old frontier:** compare with the modern state border, former princely-state borders, and Grierson's maps from around 1900.

---

## 9b. Study C: data-driven feature discovery (done)

Purpose: find the features that vary across districts **bottom-up**, to surface variation nobody has catalogued and to check hand-picked features for selection bias. Rules: `05-studyC-preregistration.md`. Results: `06-studyC-results.md`.

**Not done yet:** using it on what transcripts can't show, i.e. constructions and word order, and pronunciation other than *ḷ* (vowel quality, breathy voice, *ṇ/n*, *ch* > *s/h*).

---

## 11. Risks

- **Judging a word's history is the crux.** Mitigations: explicit sources, an "uncertain" category, runs that exclude uncertain items, and outside review by a historical linguist.
- **The same change happening twice** can imitate shared history. Weight by how common each change is across languages; give the strongest weight to irregular or morphological forms.
- **Data unevenness:** around 1900 (Survey) vs today (Vaani), and literature vs speech. Keep the data stream as a variable and test sensitivity to it.
- **Vaani-specific:** self-reported labels, shift to Hindi (§5b), and image descriptions as a careful register. Measured problems: `06`.
- **Modern borders:** a sharp boundary may follow today's state line rather than an old frontier. Compare with older borders and Grierson's maps.

---

## 12. The Vaani dataset on Hugging Face

*First look, 2026-11-21.*

**Access**
- You have access to **`ARTPARK-IISc/Vaani`** (CC-BY-4.0, auto-approved access).
- **`ARTPARK-IISc/Vaani-transcription-part`** (2,122 h, transcribed audio only) has **its own access form**, not yet filled in. It needs name, country, company and purpose.

**Structure**
- The dataset is organised into 106 subsets, one per language label (`audio/<Language>`) plus `images`. They are Parquet files with the audio embedded, e.g. Marwari is 38 files, about 18 GB.
- **Fields:**
  - `language`, `languagesKnown`, `speakerID`, `gender`
  - `state`, `district`, `pincode`
  - `stay(years)`: years of residence, e.g. "Jashpur(36)"
  - `isTranscriptionAvailable`: Yes / No
  - `transcript`, `referenceImage`, `UtteranceSequenceID`
- No age or education field is exposed.

**Utterance counts (all audio) for the relevant labels**

| Label | Utterances | | Label | Utterances |
|---|---|---|---|---|
| Gujarati | 207,916 | | Haryanvi | 28,719 |
| Rajasthani | 136,882 | | Khariboli | 10,152 |
| Marwari | 84,485 | | Hindi | 10.1 M |
| Bhili | 1,832 | | Sindhi | 1,698 |
| Malvi | 639 | | Jaipuri | 635 |
| Shekhawati | 492 | | Bagri | 346 |
| **Wagdi** | 197 | | Harauti | 158 |
| Mewari | 144 | | Mewati | 132 |

- **Wagdi and Bhili** come from the Bhili belt of southern Rajasthan and eastern Gujarat, on the boundary zone. Their districts still need checking.
