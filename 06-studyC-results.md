# Study C Results: Data-Driven Feature Discovery in Vaani

*Run 2026-11-21, autonomously, while you were away. Rules: `05-studyC-preregistration.md`, including deviations D1, D2, D3-revised and one bug fix. Code: `studyC/code/`. Outputs: `studyC/results/`.*

**How to read this:**
- Claude's linguistic interpretations of clusters (e.g. "this is the Bhojpuri copula") are *hypotheses*, given Claude's measured error rate (`04-claude-calibration.md`). They are marked *[interp.]* and need your check.
- Anything not in the pre-registration is marked **exploratory**.

---

## 1. Summary (rewritten 2026-12-24 to match the filtered re-run in §15)

1. **The method works in the east.** Bottom-up discovery found thousands of units with a spatial pattern that **replicate in held-out speakers** (6,202 global, 4,044 east), and about 85% of those that could be re-tested were confirmed again after filtering. **The western run could not have worked** (§3.3).
2. **The eastern continuum** (Bhojpuri → Bajjika → Magahi → Maithili → Angika → Bengali → Odia) breaks down into many crossing features rather than one bundle (§3.2).
3. **Which findings about particular forms survive:** the table in §15.
4. **The biggest caveat is who is speaking and how.** Hindi-labelled speakers switch to standard Hindi (§5), one set of Rajasthani "speakers" is probably a few people (§12), and transcripts hide sound differences (§9, §15e).
5. **Speech-model pilot (§6):** real regional structure in the audio, not yet separable from recording conditions.

---

## 2. Data actually used

| | |
|---|---|
| Vaani Parquet files read (text columns only) | 2,576 (1,873 regional labels + 703 Hindi, every 8th file) |
| Rows scanned | 5.59 M |
| Transcribed utterances kept | 338,524 (non-Hindi 262,663) |
| … of which about **generic images** (used for discovery) | 142,433 (non-Hindi about 113,000) |
| Speakers (approximate key, D3-revised) | 28,470 |
| Districts | 140 |
| Pincodes geocoded (GeoNames) | 99.3% |

**Problems found and handled:**
- **Speaker IDs are missing for 68% of rows.** The speaker key is approximated by pincode + gender + years of residence. Checked against the 1.19 M rows that have a real ID: 97% of speakers map to one key, and keys sometimes merge 2–3 speakers. This is conservative and causes no leakage between halves.
- **An earlier attempt to use `speakerImageHash` as the speaker key failed validation** and was withdrawn before any analysis.
- **A state-name bug** silently dropped West Bengal and UP from the regional runs. It was caught and fixed, and those runs were redone.

---

## 3. C1: discovery results (pre-registered)

### 3.1 Overview

| Region | Districts | Utterances | Speakers | Units tested | Discovered (FDR 5%) | **Confirmed** in held-out speakers | Feature clusters |
|---|---|---|---|---|---|---|---|
| Global | 60 | 109,033 | 14,042 | 10,258 | 8,542 | **6,202** | 558 |
| East | 37 | 65,058 | 8,937 | 7,425 | 5,545 | **4,044** | 243 |
| West | 8 | 15,101 | 1,868 | 3,354 | 714 | **541** | 3 |
| *West incl. Hindi-labelled (exploratory)* | 23 | 24,270 | 3,821 | 4,029 | 1,301 | 910 | 23 |

**Confirmation rates are high:** median correlation between the district maps of the two speaker halves is 0.82–0.96.

### 3.2 East: the main feature clusters *[interp.]*

| Cluster (size) | High in | Characteristic forms | Interpretation |
|---|---|---|---|
| 232 (1,129) | Kolkata, N 24 Parganas, Dakshin Dinajpur, Paschim Medinipur | *lāgachē, ēkaṭā, duṭō*, endings *-ṭā, -ēra* | Bengali (classifiers *-ṭā/-ṭi*, genitive *-ēra*) |
| 175 (963) | Khordha, Nuapada, Malkangiri, Sambalpur | *achi, gōṭē, bhitarē*, endings *-ri, -āṅka* | Odia |
| 121 (168) | Saran, Gopalganj, Supaul, Begusarai | *mēṁ, kē, para, sē*, endings *-ala, -gala, -la* | Bihari: *-l-* participle forms with Hindi-like postpositions |
| 130 (146) | Supaul, Gaya, Saran, Araria | *aura, hai, kō, yahām̐* | Standard Hindi-like speech within Bihar |
| 118 (49) | Vaishali, Samastipur, Ghazipur, Deoria | *ēgō, baiṭhala, rakhala* | Bihari classifier *-gō*; *-ala* participles |
| 75 (46) | Purnia, Saharsa, Darbhanga, Madhepura | ***chī, chīyē***, *saba, jē* | Maithili *chh-* copula |
| 39 (36) | E Champaran, Deoria, Muzaffarpur, Gorakhpur | ***bā, bāṭē***, *laikā, karatā* | Bhojpuri copula *b-* |
| 38 (31) | Ghazipur, Gopalganj, Deoria, Gorakhpur | ***naikhē***, *mēharārū, laukata* | Bhojpuri negative *naikhē* (Turner: < *ā́kṣēti*, the same root as *chh-*) |
| 26 (28) | Deoria, Varanasi, Gorakhpur, Ghazipur | *gaila, gaīla, kaunō, ōkarē* | Bhojpuri *-l-* past |
| 77 (16) | Bhagalpur, Madhepura, Saharsa | ***chai, chē***, *hōya* | Angika / eastern Maithili *chh-* copula |

**Structure:**
- About two-thirds of the variance lies on two components (PC1 40%, PC2 25%), which separate Bengali and Odia from the Bihari area.
- The two largest clusters hold 52% of the confirmed units.
- **Across the Bihari area, features form many smaller crossing patterns rather than one bundle:**
  - the copula splits *b-* (west Bihar, east UP) from *chh-* (north and east Bihar);
  - the classifier *-gō* covers the centre;
  - the *-l-* participle covers all of Bihar.

Maps: `studyC/results/east/map_*.png`.

### 3.3 West (pre-registered run): not a meaningful test

- **Only 8 districts** qualify (Gandhinagar, Valsad, Churu, Nagaur, Fazilka, Kapurthala, Pathankot, Hamirpur). Most western speakers were labelled "Hindi" and were excluded by rule.
- **The test could not have worked.** Each district was compared with its 6 nearest, i.e. nearly all the others, so the statistic is almost constant (median I ≈ 0 among confirmed units). **Do not use this run, for or against.** The filtered re-run (7 districts) has the same flaw.
- One cluster (89% of units) is simply Gujarati vs the rest.

**Exploratory run including Hindi-labelled speakers** (23 districts):
- PC1 = Gujarat (47% of the variance)
- PC2 = Punjab (32%)
- **PC3 = Marwari in Churu and Nagaur** (6%)
- Hindi-labelled Haryana, Bikaner, Jaipur and western-UP districts sit together as standard Hindi.
- **A cluster shared by Marwari and Gujarati** (c16): masculine *-yō, -rō, -riyō, -ḍyō, -aḍā*. *[interp.]*

### 3.4 Confound checks (pre-registered)

| Region | Districts used | Median r between women-only and men-only maps | Units flagged (r < 0.5) | Median r between district-specific-image and generic-image maps |
|---|---|---|---|---|
| Global | 66 / 71 | 0.71 | 22% | 0.85 |
| East | 38 / 41 | 0.75 | 16% | 0.86 |
| West | 10 / 10 | 0.90 | 15% | 0.93 |

- **The large linguistic clusters are robust** (r_gender 0.72–0.90; r_images 0.79–0.96).
- **Flagged clusters are mostly object names and loanwords** (e.g. east 219: *pōsṭāra, pyānḍēla, chādēra*; r_gender 0.50). They likely reflect what was talked about, not dialect. Report them as weak.
- Per-unit and per-cluster tables: `results/<region>/confounds_*.csv`.

---

## 4. Targeted checks of the hand-picked features and your observations (descriptive)

Rate = the share of a speaker's utterances containing the form, averaged over a district's speakers. Full table: `studyC/results/targeted/rates.csv`; maps: `studyC/results/targeted/maps.png`.

**Copula ("is")**

| Zone | Form | Typical rate |
|---|---|---|
| Gujarati (Gandhinagar, Valsad) | ***chē*** | 0.95 |
| Maithili (Samastipur, Darbhanga, Saharsa, Madhepura, Purnia, Begusarai) | ***chī / chai*** | 0.36–0.48 (with *chē* 0.1–0.2); lower in Supaul and Araria, where *hai* dominates |
| Angika (Bhagalpur) | ***chē / chai*** | 0.32 / 0.42 |
| Bengali (all Bengal + Tripura + Barak valley) | ***āchē*** | 0.17–0.35 |
| Odia | ***achi*** | 0.22–0.30 |
| Marwari / Rajasthani (Nagaur, Churu) | ***hai*** (*chē* 0.03–0.09) | 0.80–0.86 |
| Punjabi, Khariboli, Bundeli | *hai* | 0.5–0.85 |
| Bhojpuri (E UP, W Bihar) | ***bā / bāṭē*** | 0.3–0.6 |
| Marathi | ***āhē*** | 0.6–0.85 |

**The *-l-* participle / perfect (Southworth's key feature)**, checked against the actual matching words:
- **Gujarati *-ēl-*:** 4,767 tokens (*lakhēluṁ, mūkēlī, āvēlī, karēlī, lagāvēlā*)
- **Marathi *-lēl-*:** 17,150 (*lāvalēlē, ṭhēvalēlē, basalēlē, kēlēlī*)
- **Bhojpuri *-al-*:** 13,840 (*rahala, lāgala, rakhala, gaila, baiṭhala, likhala*)
- **Maithili *-al-*:** 8,279
- **Marwari / Rajasthani: none.** The equivalent participle is ***-ēṛ-*** (2,898: *lāgēṛī, karēṛī, līkhēṛō, banāyēṛī, rakhēṛō*).
- **Punjabi: neither.**

**The retroflex lateral *ḷ*:** transcripts turned out to be unreliable for it (§9), so use the audio map in `08-retroflex-map.md`. For the record, the share of utterances written with *ḷ*: Gujarati 27%, Marathi 22, Konkani and Malvani 24–26, Odia 21, Bhili (Dhule) 12, Marwari and Rajasthani about 1 (*kālo* 173 : *kāḷo* 2), and 0 in Halbi, Chhattisgarhi, Gondi, Hindi, Bengali, Bihari and Punjabi. It appears in the same words: "black" *kāḷā / kaḷā*, "blue" *niḷā / nīḷa* (Marathi, Odia), "yellow" *pīḷā / pivaḷā*, "get" *maḷ- / miḷ-* (Gujarati, Odia).

**Other forms:**
- **Genitive:** Gujarati *nō/nī* 0.13–0.17; Rajasthani *rō/rī* 0.06–0.07 (Hindi-like *kā/kī/kē* 0.21–0.24 in the same districts); Bengali *-ēra* 0.34–0.47.
- **Negatives:** *nathī* (Gujarati, rare in descriptions); *kōnī* (Marwari, 0.01); *naikhē* (Bhojpuri).
- **Lexical items** ("soil", "what", "inside"): too rare in picture descriptions to map reliably. They are better suited to the clip-collection stream.

---

## 5. The language label check (pre-registered, descriptive)

Within districts that have both Hindi-labelled and local-labelled speakers (`studyC/results/targeted/label_check.csv`):
- **Bihar and eastern UP:** Hindi-labelled speakers use *hai* in 0.79–0.90 of utterances and almost none of the local forms. Local-labelled speakers in the same districts use *bā* (Bhojpuri, 0.5–0.6), *chī* (Maithili, about 0.4–0.5), *-ala* (0.4–0.5) and *-gō* (0.1–0.3). **The label marks a real register switch.**
- **Gujarat:** the same. Hindi-labelled speakers use *hai* 0.74–0.85 and *chē* 0.
- **Rajasthan (Churu, Nagaur): the exception.** Even Marwari- and Rajasthani-labelled speakers are mostly Hindi-like (*hai* 0.81–0.87; *kōnī* 0.014; *-ēṛō* 0.04; *rō* 0.06), and differ only mildly from Hindi-labelled speakers.

**Implication:** Vaani's Rajasthani data under-represents Marwari forms. Listening showed that these speakers really do say *hai*; the transcribers did not add it (§9). Absences in Rajasthani (e.g. low *kōnī*, *chē*) are weak evidence.

---

## 6. C2: speech-model pilot (exploratory, western districts)

### 6.1 Setup
- **Model:** `facebook/mms-300m`, a pretrained multilingual wav2vec2 with 24 transformer layers. Its licence is CC-BY-NC, which fits non-commercial research.
- **Audio:** generic-image clips, sampled to maximise distinct speakers per district.
  - 5,647 clips from 651 speakers in 25 districts.
  - The analysis uses only the 20 western districts with at least 8 speakers (4,469 clips, 546 speakers). Diaspora districts such as Mumbai and Bangalore are excluded.
  - **Audio adds coverage the text can't:** Haryana (Rohtak, Jhajjar, Charkhi Dadri) and western UP have almost no transcripts but plenty of audio.

### 6.2 Layer-wise probing (district identity, test speakers never seen in training)

| Layer | 0 (acoustic features) | 4 | 8 | **10 (best)** | 12 | 16 | 20 | 24 |
|---|---|---|---|---|---|---|---|---|
| District balanced accuracy (chance 0.05) | 0.225 | 0.313 | 0.340 | **0.349** | 0.338 | 0.337 | 0.315 | 0.302 |
| Gender balanced accuracy | 0.87 | 0.91 | 0.91 | 0.89 | 0.90 | 0.91 | 0.90 | 0.89 |

**Reading:**
- District is predictable for unseen speakers well above chance.
- **A large part is acoustic or recording-channel information** (22.5% at layer 0; collection vendors and devices likely differ by district).
- The **phonetic and linguistic middle layers add about 12 points** over layer 0, then the top layers lose some. That fits a genuine accent and dialect signal on top of channel effects, but the two aren't cleanly separated here.
- Gender (about 0.9) is a sanity check.

### 6.3 Sparse autoencoder on layer 12

**Setup:**
- **Layer 12** was fixed in advance, before seeing the probing results; it scores 0.338, close to the best.
- **Frames:** 193,016 frame-level states (at most 40 frames per clip, first 8 s) from 4,826 western clips.
- **Autoencoder:** TopK, 2,048 components, k = 32, 15 epochs.
  - A plain L1 penalty gave a poor trade-off (either 256 active components with 45% of the variance unexplained, or 13 active with 79% unexplained), so TopK was used.
  - Result: 31% of the variance unexplained; 247 components never used.
- **Screening:** each component's activation frequency per clip → speaker → district, with the same rules as C1 (Moran's I + FDR on the discovery half; permutation test + r > 0.5 on the confirmation half).

**Results:** 19 districts; 1,727 components tested; 241 discovered; **124 confirmed** (r between halves 0.56–0.98).

**Which regions each confirmed component is strongest in:**

| Pattern | Components |
|---|---|
| Gujarat only | 34 |
| Punjab only | 29 |
| Western UP only | 21 |
| Haryana + western UP | 13 |
| Haryana + Punjab | 9 |
| Punjab + western UP | 6 |
| Gujarat + Punjab | 4 |
| **Gujarat + Rajasthan** | **4** |
| Rajasthan + western UP | 3 |
| Haryana + Rajasthan | 1 |
| **Rajasthan only** | **0** |

**Correlations between regional profiles:** Rajasthan correlates positively only with **Gujarat (r = 0.25)**, and negatively with Haryana (−0.20), Punjab (−0.17) and western UP (−0.31).

**Reading (exploratory):**
- **In sound, Rajasthan (Churu, Jaipur, Nagaur) has no components of its own and leans towards Gujarat**, whereas its *transcripts* looked Hindi-like (§5).
- **One reading:** accent and pronunciation keep a Gujarati-leaning (Grierson-style) character that transcription or lexical shift hides. That fits your point that Marwari *ḷ* is under-recorded.
- **The main alternative is recording channel or vendor:** if Gujarat and Rajasthan were collected by the same vendor or with similar devices, the shared components would be artefacts. The fact that layer 0 alone reaches 22.5% district accuracy shows channel effects are strong.
- **This can't be resolved without listening.**

**Listening snippets:** 72 one-second snippets, 3 each for the top 12 confirmed components in the 2 districts where each is most frequent, with the transcript of the source clip where one exists.
- Files: `studyC/results/c2/sae_L12/snippets/` and `snippets.csv`.
- **Most useful first:** listen to the Gujarat+Rajasthan components (latents 349, 1498, 209, 1115) and a few Gujarat-only ones (e.g. 733, 370), and judge whether they sound like a speech sound (e.g. *ḷ*, aspiration, a vowel quality) or like recording noise or room tone.
- Note: the current snippet export covers the top 12 by z-score. Snippets for the Gujarat+Rajasthan latents can be exported on request.

### 6.4 Next step for C2
A channel control: either compare components across speakers recorded by the same vendor in different districts (if vendor metadata can be obtained from the Vaani team), or regress out layer-0 (acoustic) district information first.

---

## 7. What this means for Inner–Outer

- **Study C provides** an inventory of present-day features with maps that replicate. **It does not test Inner–Outer:** that is the job of `12-bayesian-method.md`.
- **Boundaries cross at the Gujarati–Rajasthani line.** The *-l-* participle splits Gujarati from Marwari (Southworth's line), while *ghaṇī*, *ḷ* and, weakly, masculine *-o* group them together (Grierson's picture). The boundary districts themselves (north Gujarat, Kutch, Sirohi, Jalore, Udaipur, Dungarpur) are missing from Vaani.
- **Worth asking the Vaani team:** were transcribers told to standardise Rajasthani, and does a true speaker ID exist for the 68% marked "NA"?

---

## 8. File index

| Path | Contents |
|---|---|
| `studyC/code/extract.py`, `extract_hash.py` | Vaani text extraction (DuckDB over HTTP), and row alignment |
| `studyC/code/prep.py` | Cleaning, ISO 15919 transliteration, speaker key, halves, geocoding |
| `studyC/code/c1.py` | C1 discovery (Moran's I, FDR, confirmation, keyness, clusters, PCA, maps) |
| `studyC/code/confounds.py` | Gender and image-type checks |
| `studyC/code/targeted.py` | Targeted form maps |
| `studyC/code/c2_*.py` | C2 pilot (audio fetch, embeddings, probing, SAE) |
| `studyC/results/{global,east,west,west_withhindi}/` | `units.csv`, `clusters.csv`, `cluster_profiles.csv`, `cluster_examples.csv`, `pca_*`, `confounds_*`, `map_*.png`, `summary.json` |
| `studyC/results/targeted/` | `rates.csv`, `maps.png`, `label_check.csv` |
| `studyC/audio_check/` | Listening kit: `clips/`, `listening_sheet.csv` |
| `studyC/data/` | Extracted text (about 90 MB), audio sample (about 1 GB), embeddings. Not needed for reading results. |

---

## 9. Listening check, 2026-12-23 (37 clips, blind, one listener)

Files: `studyC/audio_check/listening_answers.csv`, `answer_key.csv`.

- **Copula: transcripts match the audio.** All 13 judgeable Rajasthan clips transcribed with *hai* were heard as *hai* (one was unintelligible), and both clips transcribed with *chhe* as *chhe*. Marwari *hai* is what speakers said, not a transcriber's correction. In the 2 Haryana clips *ह* was written where *hai* was heard.
- **Both register shift and local speech are present.** Of those 13 clips, 6 sounded like standard Hindi and 7 local. Shekhawati-labelled: 5 of 7 standard Hindi. Marwari-labelled: 5 of 5 judgeable clips local.
- **Retroflex *ḷ* is unreliable in the transcripts, both ways.** Written with plain ल: heard as *ḷ* in 6 of 14. Written with ळ: heard as plain *l* in 2 of 5.
- **Other flattening:** *paṛyā*-type participles written as Hindi *paṛā* (clip A08).
- **Scripted delivery:** 4 of 37 clips (A03, A05, A14, B12).
- **Limits:** one listener; B02 and B07 were judged after a hint about where the word falls.

- **Is Rajasthani two varieties pooled?** Not shown. An apparent link between *chhe* and genitive *ko* came from one repeated stock phrase about colours; without colour words, *ko* is common in both groups (33 of 56 genitive tokens for *chhe* speakers, 151 of 347 for *hai* speakers) and *ro* is rare in both. What stands: speakers rarely mix *chhe* and *hai* (739 *hai*, 44 *chhe*, 45 mixed), and *ḷ* was heard in 6 of 6 Marwari-labelled vs 3 of 13 Rajasthani-labelled clips.

---

## 10. Grouping speakers without labels, 2026-12-23 (exploratory)

Code and fixed rules: `studyC/code/speakers.py`. Logs: `studyC/logs/speakers_*.log`. The two re-runs (dropping stock-phrase and Hindi-labelled speakers) were added after seeing the first run.

| Run | Speakers | Any gap on the main axes? | Are splits confirmed on held-out speakers? | Stability (1 = identical) |
|---|---|---|---|---|
| Rajasthan, all | 534 | No (all p = 1) | Some pairs | 0.58 |
| Rajasthan, cleaned | 437 | No (all p = 1) | **None** (p 0.32-0.95) | 0.68 |
| Rajasthan + Gujarat, cleaned | 806 | **Yes, one** (p < 0.001) | Gujarati from every other group | 0.90 |

- **Within Rajasthan (Churu, Nagaur): no confirmed groups once the data are cleaned.** The mixture model still prefers 4 components, but they shade into each other, mainly from local speech to Hindi-like speech. The gap test has limited power for small groups, so this is "not shown", not "shown absent".
- **Gujarat vs Rajasthan: a clear gap,** but it coincides with different scripts, different transcribers and about 450 km with no data. It cannot be read as a linguistic boundary.

### Data-quality warning: possible coached or duplicated speakers
- 21 of the 44 *chhe* speakers use one stock phrase ("... *ko rang ... najar aa reho chhe*") in over 20% of utterances. **All 21 are recorded as women, all are labelled Rajasthani, and they are spread over 18 pincodes.** Possible causes: coaching, or a few people recorded under many identities.
- A second set of 26 speakers (all labelled Rajasthani) shares another colour phrase and was not caught by the filter.
- These speakers' voices were then compared: see §12.

---

## 11. Age and the shift to Hindi, 2026-12-23 (exploratory)
Code: `studyC/code/age_shift.py`. Years of residence (single-place residents, 18-80) stand in for age.
- **Vaani does not show younger speakers using more Hindi. Where there is a trend, it runs the other way.** Among local-labelled speakers, within-district rank correlation between years and share of standard-Hindi function words: Maithili +0.28 (n about 1,100), Rajasthan +0.11, Bhojpuri +0.06; Magahi, Bajjika and Angika not significant.
- **This does not refute the user's observation.** Speakers were recruited, probably with language targets, and chose how to speak to a recorder. Someone raised only in Hindi would be labelled Hindi and so be missing from this comparison. Coached speech (section 10) adds to the doubt.
- Hindi-labelled speakers rarely list a regional language as known (Rajasthan 0-20%, UP 1-2%, depending on age band). That fits either loss or under-reporting.

---

## 12. Voice comparison, 2026-12-23 (exploratory)
Code: `studyC/code/voice.py`, `voice_compare.py`, `voice_test.py`. Model: `microsoft/wavlm-base-plus-sv`. All sets are female, Rajasthani-labelled, Churu/Nagaur. Threshold from 44 other Vaani women (9% error; 11.5% for different people in the same district).

| Set | "Speakers" | Median similarity between different "speakers" (same person: 0.81) | Pairs that sound like one person | 
|---|---|---|---|
| Controls | 23 | 0.10 | 10% (95% CI 4-18), i.e. the error rate |
| Stock phrase 1 (*najar aa reho chhe*) | 24 | **0.71** | **75%** (52-95) |
| Stock phrase 2 (*safed rang dikheri*) | 18 | **0.65** | **75%** (53-92) |

- **Reading:** these 42 "speakers" are probably a handful of people recorded under many identities (different pincodes and years of residence). A shared recording set-up could raise similarity too, but controls from the same districts do not show it. Not yet confirmed by ear; the number of real people is not estimated reliably.
- **Consequence:** for these entries the place metadata cannot be trusted. Half of the strongly *chhe*-using "speakers" (section 9) are in this set, so Rajasthani *chhe* rates and maps are not usable as they stand.
- **Unknown:** how common this is elsewhere in Vaani. All results in sections 3-6 that count speakers assume it is rare.

---

## 13. How widespread are duplicate voices? 2026-12-23 (exploratory)
Code: `studyC/code/voice_east_fetch.py`, `voice_wide.py`, `voice_wide_test.py`; full table `studyC/results/voice_wide.csv`. About 670 speaker keys in 24 districts plus the stock-phrase set. Cut-off set so that 1% of pairs from *different* districts pass; it catches only 54-63% of same-key pairs, so mild duplication would be missed.
- **Large samples look clean:** Khordha 0.2-0.6%, Nagpur 0.6-1.1% (37-75 keys per gender). Most other districts are also near the 1% expected by chance.
- **Stock-phrase set for reference:** 27%.
- **To check further:** Muzaffarnagar men 20% (11 keys), Nagaur women 19% (9), Samastipur women 6% (19). All intervals include 0, and about 30 groups were tested, so these are leads, not findings.
- **Reading:** duplication looks local, not general. Not sampled: most of Bihar, Bengal and Maharashtra.

## 14. Standard-Hindi filter
Folded into §15, whose figures replaced it. Rules: `03` §5b. Verdicts: `studyC/results/standard_filter.csv`.

---

## 15. Filtered re-run, 2026-12-23 (its feature claims replace those in §3 and §4)
Code: `studyC/code/standard_filter.py`, `standard_filter_all.py`, `remap.py`, `remap_plot.py`. Data: `results/remap_districts.csv` (with 95% intervals), map `results/remap_maps.png`.

**Bug fixed:** the first filter treated any word glossed in English once or twice as English, which removed *hai* and *ahe*. Fixed: a word counts as English only if glossed in at least half its uses. All numbers below are after the fix.

### Filters (all five standards now built)
- **Hindi, against the listener's 17 clips:** 15 agree, 2 undecided, 0 contradict (all 11 local/mixed kept; 4 of 6 standard Hindi identified).
- **Gujarati, Bengali, Marathi, Odia:** standard = words found in at least 5 of 30,000 web documents. There is no standard-labelled speech to set the cut-off, so it is transferred from Hindi; it is very low (1.1% local words) and may mistake spelling habits for local speech. Validation: §15b–15d.
- **Unplanned sanity check:** most local by this measure are Hailakandi (94%), Sambalpur (79%) and Nuapada (60%), all known for distinct speech; Kolkata is 12%.
- **Gujarat:** 85% standard, 9% local. Vaani says little about Gujarati dialects.
- 163 stock-phrase speakers dropped; 8,012 of 29,928 speaker entries set aside as standard, mostly Hindi-labelled.

### Which earlier findings survive?
| Finding | Verdict | Filtered figures (share of speakers' uses) |
|---|---|---|
| *chh-* "is" in Gujarati, Maithili, Angika, Bengali, Odia | **Survives, stronger** | Gujarati 100%, Bengali 99%, Odia 93%, Angika 70 -> 86%, Maithili 49 -> 64% (73% among clearly local speakers) |
| *ba / bate* in Bhojpuri; *hai* in Marwari | **Survives** | Bhojpuri 68 -> 74%; Marwari 93% *hai* |
| *-l-* participle in Gujarati, Marathi, Bihari, not in Marwari, Punjabi, Hindi | **Survives, but see below** | Marathi 99%, Bhojpuri and Maithili 90%, Gujarati 66%; Marwari 1%, Rajasthani 0%, Hindi 5%, Punjabi 7% |
| *-r-/-d-* participle (*lagero*) only in Marwari/Rajasthani | **Survives** | 41% and 51%, 0% everywhere else |
| Eastern feature discovery | **Mostly survives** | 85% of original units that could be re-tested confirmed again (global 77%) |
| **Western feature discovery** | **Cannot be tested** | See §3.3 |
| Masculine *-o* shared by Gujarati and Marwari | **Weak** | Marwari 33%, Rajasthani 39%, Gujarati 18% *-o* plus 16% neuter *-um*; the count mixes in plurals |
| Retroflex *l* | **Measured from audio instead** | `08-retroflex-map.md` |

### The -l- participle has no gap
The in-between varieties have it: **Halbi (Bastar) 78%**, Odia 83% (36 speakers), Konkani 92%, with Chhattisgarhi at 21%. In this data *-l-* forms a **continuous arc** from Gujarat through Maharashtra, Bastar and Odisha to Bengal and Bihar. Whether that reflects spread between neighbours or a migration path is open (`12` section 5). Bengali (57%) depends on how its verb forms are counted.

*chh-* "is" does have a gap (Marathi *ahe*, Hindi-belt *hai*, Bhojpuri *ba*), but the gap zone once had it too (`11`, form 1).

**Word for "much": *ghan-* vs *bahut* survives** as a Gujarati-Rajasthan link: Gujarati 100% *ghan-*, Marwari 32%, Rajasthani 17%, about 0% everywhere else (Marathi has too few cases to say).

### 15b. Validation of the four filters without a listener, and final version (v3)
Code: `studyC/code/filter_validate.py`, log `studyC/logs/filter_validate_v3.txt`. Prompted by the lack of any check on the Gujarati, Bengali, Marathi and Odia filters.

| Test | Gujarati | Bengali | Marathi | Odia |
|---|---|---|---|---|
| Local speakers, spelling variants removed (share of decided) | 3.4% | 10% | 6% | 32% |
| Same with speakers shuffled between districts, before removing them (chance) | 1-2% | 3-4% | 3% | 7-13% |
| Agreement between two halves of one speaker's words (kappa; 1 = perfect) | 0.27 | 0.43 | 0.38 | 0.51 |

- **Fault found and fixed:** 43-55% of v1's local words were one letter from a common standard word, i.e. mostly spelling. They are now ignored (cost: some real one-letter local pronunciations are lost). Cut-off kept at 1.1%.
- **What the filters can do:** find clearly different speech and districts with much local speech (Sambalpur 70%, Hailakandi 63%, Unakoti 42%).
- **What they cannot do:** judge individual speakers reliably (kappa 0.27-0.51). For Gujarati, too little local speech was detected to say the filter works on dialects.
- **Conclusions do not depend on the version:** across v1, v2 and v3, at most 9 of about 1,800 district figures differ by more than 0.1 (largest 0.19). v3: eastern discovery 86% confirmed again, global 84%; *-l-* Gujarati 63%, Marathi 99%, Halbi 78%, Bihari about 90%, Marwari 1%; *chh-* figures unchanged. Section 15's table quotes v1; files in `results/` are v3.

### 15c. Gujarati filter checked by ear, 2026-12-23 (kit 2, part D: 15 clips, 15 speakers, one listener)
| Listener | n | Filter v3: standard | undecided | local |
|---|---|---|---|---|
| Standard | 10 | 8 | 2 | 0 |
| Standard words, local accent | 4 | 3 | 1 | 0 |
| Some local forms | 1 | 1 (missed) | 0 | 0 |

- **Agrees on 11 of the 12 speakers it decided.** v1 wrongly called one accent-only speaker (D08) local; the spelling fix corrected that.
- **Not shown: that it finds dialect speakers.** Only one clip had a local form (*haalta* for *chaalta*, D05), and the filter missed it. In all Gujarati transcripts *haal-* is written once against 83 *chaal-*, so transcripts probably hide this sound change.
- **Surti retroflexion (listener's notes, D04, D08):** dental sounds heard as retroflex. The transcripts show the same trend: retroflex written for a standard dental 2.6 times per 1,000 words in Valsad vs 0.4 in Gandhinagar (25% vs 10% of speakers), e.g. *dekhaya* with retroflex d. Navsari has too few speakers (18). v3 ignores these as spelling variants, which is right for a words-and-grammar filter, but they are real evidence about pronunciation.
- **Transcripts also hide** *drisya* for *drishya* (heard in D06; never written in Valsad, against 204 *drishya*).

### 15d. Listener-free validation, 2026-12-23 (replaces the ear check, by the user's decision)
Code: `studyC/code/filter_known.py`. Principle: test on speech or text whose variety was labelled by someone else and never used to build the filter. Score = share of "odd words" (not in the standard list, not one letter from a common standard word). Detection is at 5% false alarms.

| Known variety | Source | Odd words: standard/main language vs variety | Detected |
|---|---|---|---|
| Barishal, Chittagong, Mymensingh, Noakhali, Sylhet | Vashantor, same sentences in standard and dialect (12,500 pairs) | 1.4% vs 12-26% | 71-100% with 30 words, 97-100% with 60, 100% with 120 |
| Halbi | Vaani label, 114 speakers | 5.6% vs 22.7% | 94% |
| Konkani | Vaani label, 191 | 3.7% vs 22.0% | 98% |
| Bhili | Vaani label, 16 | 2.1% vs 11.7% | 100% |
| Sambalpuri | Vaani label, 13 | 5.6% vs 10.7% | 46% |
| Malvani | Vaani label, 52 | 3.7% vs 6.2% | **31%** |
| Sylheti | Vaani label, 4 | 3.0% vs 7.3% | 2 of 4, too few |

- **The filter works for varieties well apart from the standard, and misses close ones** (Malvani, Sambalpuri). "Not flagged" must never be read as "speaks the standard".
- **Vaani is harder than Vashantor:** spelling is noisier (main-language speakers have 2-6% odd words, vs 1.4%). Vashantor is written sentences by dialect writers, probably more strongly dialectal than ordinary speech.
- **Use from here on:** the four filters mark *clearly* local speech; speakers not marked are "unknown", and any result is reported both with and without the filter.

### 15e. The one-letter rule was discarding real sound changes, 2026-12-23 (raised by the user)
Code: `studyC/code/sound_swaps.py`; output `studyC/results/sound_swaps_*.csv`.
- **Size of the problem:** in five known Bengali dialects, 41-55% of non-standard words are one sound away from a common standard word, so the rule threw them out. Many follow known-looking regular swaps (p>h in Noakhali, 44 words; ch>s in Mymensingh, 32; k>kh in Sylhet, 47).
- **Replacement:** a typo is irregular, a sound change repeats. Keep a swap when it occurs in at least 4 different words and 8 speakers of a district, at 3x or more the rate elsewhere (permutation test, 5% false discovery rate).
- **It recovers the listener's Surti observation without a listener:** Valsad d>retroflex d (29 words, 34 speakers), t>retroflex t (26 words, 20 speakers), dh>retroflex dh (4 words, 11 speakers); almost absent elsewhere in Gujarat.
- **Odia:** 13 swaps, mostly Sambalpur (e.g. i>e in 38 words, 83 speakers). Some may be transcriber spelling habits: a regular habit of one local transcriber looks the same.
- **Marathi and Bengali: first run could not have found anything** (smallest possible p from 1,500 shuffles is 0.00067, while a single finding among 7,380 Bengali tests needs about 0.000007). Redone the same day with a stratified yes/no test per speaker, `studyC/code/sound_swaps2.py`:
  - **Bengali: 60 local swaps, 29 of them in Hailakandi** (ch>s 49 speakers, kh>k or h, o>u 55, p>ph 29), then West Tripura 7, Unakoti 5. ch>s, kh>h and p>ph also appear in the known eastern dialects of Vashantor. The Kolkata, Sahebganj and Jamtara entries (y, r-type letters) are two ways of encoding the same letter, not speech.
  - **Marathi: 9 weak ones,** the most widespread in Dhule (t>y, *disataya*, 33 speakers) and Gondia (retroflex l > retroflex d, *midatata*, 21). Little local sound change is visible in the transcripts; that does not show it is absent from speech.
  - **Gujarati 5, Odia 26** (22 in Sambalpur). Gandhinagar also writes retroflex l as retroflex d (*made* for *male*, 23 speakers), the kind of substitution the user reported for Marwari.
- **"One letter" was also uneven:** in the shared Roman alphabet *chh*-type sounds take two letters, so *chhe* > *se* counted as two changes and *chaalta* > *haalta* as one. Swaps are now counted per sound.
- **To do:** build this into the filter (15d's detection rates will change) before relying on it.
