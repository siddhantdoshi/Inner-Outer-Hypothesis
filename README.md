# The Inner–Outer Hypothesis: a data-driven test

Do the Indo-Aryan languages at the edges of the region (such as Gujarati, Marathi, Odia and Bengali) share things that the languages in the middle lack? The idea goes back to Hoernle (1880) and Grierson, and is still disputed. This project tests it with recordings and transcripts of present-day speech, historical dictionaries, and explicit statistics.

**Three questions, in this order:**
1. Are there similarities between outer languages that inner ones lack?
2. What are they, and how strong is each?
3. Are they better explained by **one migration or two**?

The first two stand on their own: a similarity is worth recording whatever caused it.

## Status, 2 January 2027
| Question | Where it stands |
|---|---|
| 1 and 2 | **Answered as far as our word lists allow** ([catalogue](21-outer-similarities.md)). There are a few clear outer similarities. Whether there are more than luck would give is not settled |
| 3 | **The word maps can't tell: 1.0 to 1** ([result](25-result.md)). An earlier lean towards two no longer stands. We then checked grammar, archaeology and genetics: none could make the answer clear, alone ([checks](26-next-steps.md)) or combined ([combined test](28-combined-test.md)). That combined test was too crude to trust, so a [second attempt](29-three-layer-model.md) has begun |

## Approach
- **No groups are assumed.** Which languages count as "inner" or "outer", if any, is estimated from the data, with uncertainty. Published groupings are compared only at the end.
- **For question 3, one migration is the simpler story,** so two has to earn its place. Both are held to the same standard.
- **A missing early record is never evidence** that a word is young.
- **Sounds are measured from audio.** Transcripts are used only to find the words.
- **Rules are written down before results are seen,** and corrections are kept on record.

## Findings so far

### Questions 1 and 2: what do the outer languages share?
- **Two firm cases:** "sit" (*bais-*), and the pair "son, daughter" (*pūt, dhī*). *Th-* "from" and *mūl* "root" come next, each with a doubt. Most are old words for which the middle now uses another ([catalogue](21-outer-similarities.md)).
- **More than luck? Not settled.** The fixed rules give 8 against 3 by luck, just over the line. Under most other ways of drawing the middle the lead goes away.
- **The middle agrees with itself far more than luck would give:** 19 shared forms against 4. This is the strongest pattern in the data.
- **A boundary for each form:** 48 of 148 forms look like a middle against its edges, more than chance. The middle, around Braj, Bundeli, Kannauji and Awadhi, shares them. The edges mostly keep old Sanskrit words or each have their own ([shaded maps](15-boundaries-and-reasons.md)).
- **Retroflex *ḷ*, measured from audio:** nearly universal in the Gujarati, Marathi, Konkani and Odia samples, partial in Rajasthan and Punjab, and not found in Chhattisgarhi, Halbi or Bengali ([map and limits](08-retroflex-map.md)).
- **"Leftover food", *eṭho*:** found in the west and the east, also in Magahi, Maithili and Malvi, but not in the six other middle languages searched. Whether west and east have the same word is open ([search](10-five-step-test.md)).
- **"Is" in *chh-*** (*chhe*, *achhi*): shared by west and east today, but older records show it in the middle too ([evidence for 20 forms](11-verdicts-explained.md)).

### Question 3: one migration or two?
- **Today's words can't tell.** A method tested on thousands of invented histories gives 1.0 to 1, from 59 slow-changing meanings in 31 languages. That is no evidence for either story ([result](25-result.md)).
- **It took two attempts.** The first was stopped by a rule fixed in advance, with no odds seen, because the real words looked unlike the invented ones ([method](23-new-method.md)).
- **An old split and a later burst of new words leave almost the same map,** so words alone could at best show that a line exists. History would have to date it.
- **Ancient texts help only a little,** because they speak for so few places ([tests](24-ancient-texts.md)).
- **Better evidence was looked for, and isn't there yet.** Grammar changes faster than hoped. Archaeology and genetics give no usable dividing line, and can't tell one arrival from two ([checks and rehearsal](26-next-steps.md)).
- **Two earlier leans were withdrawn:** one towards one migration, after an [audit](18-bias-audit.md), and one towards two, after an error was found ([old result](17-centre-and-dates.md)).

### Along the way
- **Lists:** [62 words and endings, 15 sound patterns and 71 more words in 31 languages](13-word-lists-and-maps.md), all chosen by rule.
- **Shift to Hindi since about 1900:** in 44% of the cases where a language had a different word from Hindi, it now has Hindi's. The rate looks higher where Hindi is the official language (a lead, not a result).

None of these is proof. They are what the evidence so far supports.

## What is where

| File | Contents |
|---|---|
| [00](00-state-of-the-field.md) | Background: the hypothesis, its critics, reading list |
| [01](01-elicitation-protocol.md), [01b](01b-scoring-key-SEALED.md) | Questionnaire with answers so far, and its sealed scoring key |
| [02](02-my-observations.md) | First-hand observations about the languages |
| [03](03-study-design.md) | Data sources, feature list, language shift to Hindi, plan for the Gujarati–Rajasthani line |
| [04](04-claude-calibration.md) | Test of how reliable the AI assistant's recall is |
| [05](05-studyC-preregistration.md), [06](06-studyC-results.md) | Finding regional features in speech transcripts: rules fixed in advance, and results |
| [07](07-audio-pilot.md), [08](08-retroflex-map.md) | Detecting retroflex *ḷ* from audio, and the map |
| [09](09-ideas-and-credits.md) | Who contributed which idea |
| [10](10-five-step-test.md), [11](11-verdicts-explained.md) | First test of 20 forms, and the evidence for each |
| [12](12-bayesian-method.md) | Method, simulations and rules of the first model |
| [13](13-word-lists-and-maps.md) | **Word and sound lists: how they were built and checked** |
| [14](14-test-results.md) | First result of the one-or-two test, before a centre was in the model |
| [15](15-boundaries-and-reasons.md) | **Shaded map, own boundary and explanation for every form** |
| [16](16-border-difficulty.md) | How hard each border was to cross: scores from outside the language data, and their test on late loans |
| [17](17-centre-and-dates.md) | Question 3, earlier result: a lean towards two, now replaced by [25](25-result.md) |
| [18](18-bias-audit.md) | Audit: how the study was tilted towards one migration, and what was corrected |
| [19](19-other-evidence.md) | Proposal: testing the result with genes and archaeology. First checks are in [26](26-next-steps.md) |
| [20](20-dynamic-model.pdf) ([LaTeX](20-dynamic-model.tex)) | Older design of a model with time in it, replaced by 23 |
| [21](21-outer-similarities.md) | **Questions 1 and 2: catalogue of what the outer languages share.** With a [map for every form](studyC/results/outer_lookup.html) |
| [22](22-word-sets-and-rates.md) | Which meanings teach the borders and which test question 3, and how fast words change |
| [23](23-new-method.md) | **New method for question 3: how it works, its trial, and the rules for the real run** |
| [24](24-ancient-texts.md) | Ancient texts: which can speak for which place, and the rules for using them |
| [25](25-result.md) | **The result for question 3, and what could settle it** |
| [26](26-next-steps.md) | **Could grammar, archaeology or genetics settle question 3?** Rules, results, and why we stopped |
| [28](28-combined-test.md) | **Language, archaeology and genetics combined line by line:** rules, rehearsal, why we stopped, and why that failure isn't reliable |
| [29](29-three-layer-model.md) | **One history, three layers:** rules for evolving words, genes and archaeology together (in progress) |
| [27](27-paper-draft.md) | **First draft of the paper,** built around the three questions. Not yet reviewed by a specialist |
| [26](26-better-evidence.md) | What could make a clear answer more likely: kinds of evidence and programs compared on invented histories |
| [references](references/README.md) | Literature, what each source is for, and how far it was read |
| [studyC/code](studyC/code) | All scripts |
| [studyC/results](studyC/results) | Tables, maps and simulation output |
| [studyC/audio_check](studyC/audio_check) | Listening tests (pages and answers; recordings not included) |

## Running it
Python 3.10. Run scripts from inside `studyC/`. The simulations need no downloads:

```bash
pip install numpy scipy pandas torch
```

```bash
cd studyC && python code/bayes_sim_masked.py 10
```

Everything else needs the source data below, which is not in this repository. Those scripts also use `duckdb`, `pyarrow`, `huggingface_hub`, `scikit-learn`, `transformers`, `torchaudio`, `indic_transliteration` and `matplotlib`.

## Data sources

| Source | Used for |
|---|---|
| [Project Vaani](https://huggingface.co/datasets/ARTPARK-IISc/Vaani) (IISc and ARTPARK, CC-BY-4.0) | Speech and transcripts. Example sentences in the result tables come from here |
| [Jambu](https://github.com/moli-mandala/data) | Turner's *Comparative Dictionary of the Indo-Aryan Languages*, Grierson's 1928 comparative list, Sheth's Prakrit dictionary and other word lists |
| [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) | Web text, for word use and standard-language word lists |
| [Kogan 2016](https://www.jolr.ru/article.php?id=190) | Basic word lists with same-descent decisions, for ten languages in List C |
| Wiktionary Swadesh lists (CC-BY-SA) | Filling gaps in those ten languages |
| Vashantor | Bengali dialect sentences, for checking the standard-speech filter |
| [GeoNames](https://www.geonames.org/) (CC-BY) | Pincode locations |
| [Cliopatria](https://zenodo.org/records/24518977) (CC BY 4.0) | Borders of historical states |
| [ETOPO 2022](https://www.ncei.noaa.gov/products/etopo-global-relief-model) (NOAA) | Height of the land |
| [HYDE 3.4](https://public.yoda.uu.nl/geo/UU01/BV65K3.html) (Utrecht University, CC BY 4.0) | Modelled population |

**Not included:** raw data, voice recordings, and tables listing individual speakers.

## Credits
Research direction, observations and listening judgements: Siddhant Doshi. Code, analysis and drafting: with Claude (Anthropic). Details are in [09](09-ideas-and-credits.md). Some historical claims rest on the assistant's general knowledge; they are marked **[memory]** and still need checking.

A few notes refer to a separate project on Marathi ळ (`../marathi-retroflex-lateral/`), which is not in this repository.
