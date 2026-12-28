# The Inner–Outer Hypothesis: a data-driven test

Do the Indo-Aryan languages at the edges of the region (such as Gujarati, Marathi, Odia and Bengali) share an old layer that the languages in the middle lack? And if they do, does it take **two migrations** to explain it, or is **one** enough?

The idea goes back to Hoernle (1880) and Grierson, and is still disputed. This project tests it with recordings and transcripts of present-day speech, historical dictionaries, and explicit statistics.

**Status (26 December 2026): leaning towards two migrations, not established.** Many words, endings and sounds change along roughly the same line, between a middle (Braj, Awadhi, Magahi and neighbours) and the edges. Ordinary spread, hard borders and one strong centre, as modelled here, do not explain that line. But they do not explain where late Persian and Arabic loanwords stop either, and those came far too late for an ancient migration. So a pattern like this can arise without an early migration, which makes the lean much weaker than the raw odds. The lean also needs migration words to have survived fairly well: if only about 58% did, the result is even ([main result](17-centre-and-dates.md)). An earlier "modest lean to one migration" was [withdrawn after an audit](18-bias-audit.md).

## Approach
- **No groups are assumed.** Which languages count as "inner" or "outer", if any, is estimated from the data, with uncertainty. Published groupings are compared only at the end.
- **One migration is the default.** Two migrations carries the burden of proof.
- **Each form gets four conclusions:** a map, how well it fits an inner–outer split, how strong it is as evidence, and which way it leans. These are combined by Bayesian updating.
- **Sounds are measured from audio.** Transcripts are used only to find the words.
- **Rules are written down before results are seen,** and corrections are kept on record.

The method and next steps are in [12-bayesian-method.md](12-bayesian-method.md).

## Findings so far
- **One migration or two? It leans towards two.** For 62 words and endings the odds for two are about 100,000 to 1, and 20 invented one-migration histories never came close. But late loanwords score from 2,000 to 70 million to 1, so high odds can arise without an early migration. That weakens the evidence but does not cancel it. A separate list of 71 modern words shows no preference, which is only partly explained and counts against the lean ([main result](17-centre-and-dates.md), [earlier versions](14-test-results.md)). Grierson's and Southworth's exact maps did badly in the earlier tests.
- **A boundary for each form:** 48 of 148 forms look like a middle against its edges, more than chance. The middle, around Braj, Bundeli, Kannauji and Awadhi, shares them; the edges mostly keep old Sanskrit words or each have their own. Each has [a shaded map and is explained with one migration and with two](15-boundaries-and-reasons.md). Which story is simpler depends on how hard it was for words to cross each border. The best leads for two are the future in *-lā* and *chāī* "ashes".
- **Lists:** [62 words and endings, 15 sound patterns and 71 more words in 31 languages](13-word-lists-and-maps.md), all chosen by rule. The 71 come from modern sources and are kept separate.
- **Shift to Hindi since about 1900:** in 44% of the cases where a language had a different word from Hindi, it now has Hindi's. The rate looks higher where Hindi is the official language (a lead, not a result).
- **Simulations:** 62 forms can reveal a strong second migration but not a modest one. Reading a gap in a dictionary as "this language lacks the word" can create strong false evidence for two migrations.
- **Retroflex *ḷ*, measured from audio:** nearly universal in the Gujarati, Marathi, Konkani and Odia samples, partial in Rajasthan and Punjab, and not found in Chhattisgarhi, Halbi or Bengali ([map and limits](08-retroflex-map.md)).
- **"Leftover food", *eṭho*:** found in the west and the east, with only *jūṭhā* found in between. Whether west and east have the same word is open ([search](10-five-step-test.md)).
- **"Is" in *chh-*** (*chhe*, *achhi*): shared by west and east today, but older records show it in the middle too ([evidence for 20 forms](11-verdicts-explained.md)).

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
| [12](12-bayesian-method.md) | **Current method, simulations and next steps** |
| [13](13-word-lists-and-maps.md) | **Word and sound lists: how they were built and checked** |
| [14](14-test-results.md) | First result of the one-or-two test, before a centre was in the model |
| [15](15-boundaries-and-reasons.md) | **Shaded map, own boundary and explanation for every form** |
| [16](16-border-difficulty.md) | How hard each border was to cross: scores from outside the language data, and their test on late loans |
| [17](17-centre-and-dates.md) | **Main result: one migration or two, with a strong centre and with dates** |
| [18](18-bias-audit.md) | Audit: how the study was tilted towards one migration, and what was corrected |
| [19](19-other-evidence.md) | **Proposal: testing the result with genes and archaeology** (not started) |
| [20](20-dynamic-model.pdf) ([LaTeX](20-dynamic-model.tex)) | **Design of a new model with time in it** (not built or fitted yet) |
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
