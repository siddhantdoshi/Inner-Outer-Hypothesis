# Study C: analysis rules fixed in advance

*Written 2026-11-21, while the data extraction was running and before any analysis. The only data seen so far are 8 example transcripts from one Churu (Marwari) file, viewed while testing the data access. Changes after this point go in a "Deviations" section at the end, with reasons.*

## Data
- **Source:** Vaani (`ARTPARK-IISc/Vaani`), transcribed utterances only (`isTranscriptionAvailable == 'Yes'`).
- **Language labels:** Gujarati, Marwari, Rajasthani, Shekhawati, Jaipuri, Harauti, Mewari, Mewati, Bagri, Malvi, Bhili, Wagdi, Haryanvi, Khariboli, Punjabi, Sindhi, Bhojpuri, Magahi, Maithili, Bajjika, Angika, Awadhi, Bundeli, Nimadi, Khandeshi, Odia, Marathi, Bengali.
  - **Urdu is excluded** (Perso-Arabic script; can't be put into the common transliteration).
  - **Hindi** is extracted afterwards and used only for the confound check on standard-language influence (comparing speakers labelled Hindi vs the local variety in the same district). It is not used in discovery.
- **Main analysis:** only utterances about **generic images** (`referenceImage` containing `GENERIC`).
- **District-specific images:** used only as a secondary comparison.

## Preparation
1. Strip annotation tags: `<noise>`, `</noise>`, `<pause>`, `[breathing]`, `[…]`, `<…>`. Remove `{…}` English glosses, keeping the Indic-script rendering before them.
2. Remove digits and punctuation.
3. Detect the script of each word by Unicode block (Devanagari, Gujarati, Bengali–Assamese, Odia, Gurmukhi). Transliterate to **ISO 15919** with `indic_transliteration`. Words in other scripts are dropped.
4. **Split speakers in two** by hashing `speakerID` (MD5, parity of the last hex digit):
   - **discovery** = even
   - **confirmation** = odd

   All of a speaker's utterances fall in the same half.

## Units
- **Words**
- **Word-final strings** of 1–4 characters (the end of the word marked, e.g. `ro#`)
- **Character sequences** of 2–3 letters inside words (with word-boundary markers)

**Kept only if** the unit occurs in at least 30 utterances and with at least 10 speakers in the discovery half.

## Geography
- **District coordinates** = the mean coordinates of the speakers' pincodes, from the GeoNames India postal-code file (CC-BY).
- **Districts are kept** if they have at least 15 transcribed speakers with generic-image utterances in the half being analysed.
- **Neighbours:** each district's 6 nearest districts by great-circle distance, weights scaled so each row sums to 1.

## Statistics
1. **Rate of a unit in a district** = the average over the district's speakers of the share of each speaker's utterances that contain the unit. Speakers are weighted equally, so one talkative speaker can't dominate.
2. **Spatial structure:** Moran's I of the district rates, with a permutation p-value (999 permutations, one-sided, I > expected).
3. **Discovery:** Benjamini–Hochberg FDR at q = 0.05 across all units.
4. **Confirmation:** a unit discovered in the first half is confirmed if Moran's I in the confirmation half has p < 0.05 **and** the district rates of the two halves correlate at r > 0.5.
5. **Keyness** (for describing *where* a unit is characteristic): log-odds ratio with an informative Dirichlet prior (Monroe et al. 2008), each district vs all others, on summed counts. Reported as z-scores.
6. **Grouping into features:**
   - Hierarchical clustering (average linkage) of the confirmed units, on 1 − Pearson r between their district-rate vectors.
   - Cut at r ≥ 0.7.
   - Clusters are then interpreted linguistically by Claude, with example utterances. These interpretations are hypotheses for you to check, given Claude's measured error rate (`04-claude-calibration.md`).

## Confound checks (on confirmed features)
| Confound | Check |
|---|---|
| Picture content | main analysis uses generic images only. Also report whether a feature's map holds with specific images. |
| Speaker gender | correlation of district rates computed for women only and for men only (needs ≥ 8 speakers of each gender per district). A feature is flagged if r < 0.5. |
| Language label | within each district that has both: the feature rate for speakers labelled with the local variety vs speakers labelled Hindi (Hindi extracted separately). This is descriptive. |
| Transcribers' spelling habits | can't be checked without listening. For the top features, a set of audio clips is prepared for you to check against the transcripts. |

## Outputs
- `studyC/results/`: unit tables, confirmed units, feature clusters, maps (PNG), and examples.
- `06-studyC-results.md`: the write-up, comparing discovered features with the hand-picked list F1–F13 (`03-study-design.md` §9).

## Deviations
*(Recorded here, with reasons, if any rule above changes.)*

**D1 (2026-11-21, before any analysis): regional runs added.**
- **Problem:** across all labels, almost any word is spatially structured simply because the *language* changes across space (Bengali words occur only in Bengal). Clusters would then mostly be "language identity", which is expected and uninformative.
- **Change:** in addition to the global run, C1 runs separately on two regions, chosen by state before seeing any results:
  - **West:** Gujarat, Rajasthan, Haryana, Punjab, Delhi, western UP districts, plus Madhya Pradesh districts with Malvi/Nimadi/Bundeli/Bhili labels
  - **East:** eastern UP, Bihar, Jharkhand, West Bengal, Odisha
- **Boundary structure:** within each region, the cluster structure of the confirmed units is reported:
  - how many distinct spatial patterns there are;
  - whether one dominant boundary absorbs most units (bundling) or many patterns cross each other.
- **Summary:** a PCA of the district × unit rate matrix, to show the main boundaries.

**D2 (2026-11-21, before any analysis): p-values for discovery come from the analytic Moran's I z-score (randomisation assumption), not from permutations.**
- **Reason:** with tens of thousands of units, 999 permutations can't give p-values small enough to survive the FDR correction, and 9,999 permutations for all units is too slow on this machine.
- **Permutations are kept** (999) for the confirmation step on the much smaller set of discovered units.

**D3 (2026-11-21, found during data preparation, before any analysis): the speaker key is the first 12 characters of `speakerImageHash`, not `speakerID`.**
- **Problem:** about 68% of transcribed rows have `speakerID` = "NA". The rule as written would have lumped them all into one pseudo-speaker per district, breaking both the speaker averaging and the split into halves.
- **Why this works:** `speakerImageHash` begins with a per-speaker code followed by an image code. In a test file (Rajasthani, Churu; 388 rows with a known ID), prefixes of 8–16 characters mapped one-to-one onto known speaker IDs in both directions. The 12-character prefix gave 40 distinct speakers.
- **Change:** all rules that refer to "speaker" now use this key, including the split by hash parity, which is now computed on the key.

**D3-revised (2026-11-21, before any analysis): D3 is withdrawn. The speaker key is `pincode | gender | stay(years)`.**
- **Why D3 failed:** checking `speakerImageHash` on more files showed it is not "speaker code + image code". In Valsad (Gujarati), one 12-character prefix covered a whole file of at least 39 speakers. The one-file test behind D3 was misleading.
- **The new key, checked against the 1.19 M rows that have a real `speakerID`:**
  - 97% of speaker IDs map to exactly one key, so speakers are rarely split;
  - 84% of keys hold exactly one ID (mean 1.36), so speakers are sometimes merged; row-weighted purity is 0.78.
- **Why merging is acceptable:** merged speakers always fall in the same half, so there is no leakage between discovery and confirmation. It does make "speaker" counts conservative.
- **Use:** this key replaces `speakerID` in every rule, including the split into halves.

**Bug fix (2026-11-21, not a rule change):** the first west/east runs compared state names written with spaces ("West Bengal", "Uttar Pradesh"), but the data writes them without ("WestBengal", "UttarPradesh"). As a result, West Bengal and all UP districts were silently left out of the regional runs. Fixed by comparing names with spaces removed and in lower case; both regional runs were redone. The global run was unaffected.
