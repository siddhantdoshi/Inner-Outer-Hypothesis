# Does the data need two migrations? First result

*Run 2026-12-24 on the lists in `13`. The reading rules (`12` section 7, rules 9 to 17) were committed to GitHub before the first run. Belief in TWO starts at 10%.*

## In short
- **No sign of a second migration.** Every list leans to one, by about 3 or 4 to 1. That is a mild lean, not proof.
- **No inner and outer groups appear.** Left to find a split by itself, the model could not place a single language with 80% confidence (Hindi only marks which side is called inner).
- **Grierson's and Southworth's maps do no better than chance.** One-migration history is 6 to 10 times better at explaining the data than either map.
- **What this rules out:** a second migration along either of those maps that is still well preserved in about 10% or more of these forms.
- **What it does not rule out:** a second migration that has since been mostly worn away, or one that was never strong in everyday words.

## 1. The main result
A number above 1 favours two migrations. The bar for a claim was 100.

| List | Forms | For TWO | Range over 5 starts | Belief in TWO, from 10% |
|---|---|---|---|---|
| **A: Grierson's words and endings** | 62 | **x0.30** | 0.23 to 0.35 | 3% |
| **A + S: with sound patterns** | 77 | **x0.24** | 0.21 to 0.30 | 3% |
| **C: more words** (read separately) | 71 | **x0.23** | 0.21 to 0.35 | 3% |
| A, only the 21 languages with surveys | 48 | x0.29 | 0.26 to 0.33 | 3% |
| C, only the same 21 | 52 | x0.29 | 0.28 to 0.34 | 3% |

C does not add up with A: the lists share languages and history, so the numbers must not be multiplied.

**Against made-to-match worlds.** For each list, 100 one-migration worlds were invented with the same counts, gaps and borders. None passed 100. The real lists score a little higher than most of them: above 97 of 100 (A), 95 (A + S) and 91 (C). So real history has slightly more pattern than the invented kind. That could be a faint split, or just history being messier than the model.

**Changing the settings.** 39 variations per list: each language left out in turn, the five strongest forms left out, and seven changes to the model. The highest value anywhere is x1.0. Nothing comes near 100.

## 2. The published maps, tested directly
This is a sharper test, because the model does not have to search for the split.

| Map | A | A + S | C | Real A + S beats |
|---|---|---|---|---|
| Grierson's Inner-Outer | x0.11 | x0.11 | x0.10 | 61 of 100 one-migration worlds |
| Southworth's | x0.15 | x0.15 | x0.14 | 69 of 100 |
| Plain east-west divide | x0.16 | x0.14 | x0.16 | 66 of 100 |

All three are ordinary scores for a world with one migration.

**Would the test have seen it?** A second migration was planted in matched worlds (A + S, 30 worlds each):

| Planted along | Forms carried | Kept by 80% of the group: found | Kept by 65%: found |
|---|---|---|---|
| Grierson's map | 5% | 9 of 30 | 0 of 30 |
| | 10% | 24 of 30 | 3 of 30 |
| | 15% | 28 of 30 | 1 of 30 |
| Southworth's map | 5% | 6 of 30 | 0 of 30 |
| | 10% | 22 of 30 | 1 of 30 |
| | 15% | 30 of 30 | 0 of 30 |

- **Well preserved (80%):** not one of these 180 worlds scored as low as the real data, even at 5%.
- **Worn down (65%):** the test is nearly blind.
- **With no map given,** the model has to search. It then finds a 30% migration 19 times in 20 with list A and 20 in 20 with A + S, but a 15% one only 0 and 3 times in 20.
- These worlds were made with the model's own assumptions, so the detection rates are optimistic.

## 3. Your questions, one by one
**1. Are there similarities that only outer languages share?** Some single forms look that way, but they do not agree with each other on who is outer.

| Form | Outer (Grierson) | Inner (Grierson) | Fit to his map | Fit to Southworth's |
|---|---|---|---|---|
| *rūpya* for "silver" (not *cā̃dī*) | 10 of 12 | 2 of 15 | x10 | x54 |
| au became ō (*nō*, not *nau*) | 5 of 8 | 2 of 12 | x6 | x5 |
| past tense in *-l-* | 9 of 12 | 0 of 15 | x0.1 | x0.3 |

**2. How strong are they?** Not stronger than chance. The best form out of 77 is as good or better in 61 of 100 one-migration worlds for Grierson's map, and 28 of 100 for Southworth's.

**Why the *-l-* past does not count for more.** It is the classic argument, and it does fit: nine outer languages, no inner one. But its languages form two solid blocks, Marathi-Konkani and the whole east, where neighbours always agree. Ordinary spread explains that at least as well. It is also missing from Lahnda, Sindhi and Kutchi, which Grierson counts as outer. The model cannot say whether an arc like this is spread or a migration path. That needs the arc study (`12` section 5).

**3. Do two migrations explain it better than one?** No, on this evidence. Since no old split was found (3a), there is nothing yet to date to before or after arrival (3b).

## 4. What went wrong along the way
1. **Assamese had no neighbours in the first run.** Bengali is just beyond the 650 km limit, so nothing connected them. It was found after the first results and published-map scores had been seen. After linking them everything was rerun. The first run gave A x0.41, A + S x0.41 and C x0.24, so by the rules A was "undecided" then and leans to one now. The conclusion does not depend on it: neither version comes near 100. First-run files end in `_old`.
2. **Three speed changes** to the code. Two were checked to give identical numbers. The third, the generator of matched worlds, gives the same kind of worlds, not the same ones.
3. **The planted-migration check, the 65% case and the best-form check were added after the main result**, to find out what a "no" means.

## 5. Limits
- **The words are a sample of everyday vocabulary, sounds and endings.** Verb endings are few. Pronominal suffixes, one of Grierson's main arguments, are not in the lists.
- **Rule 5 picks words shared by about half the languages.** The matched worlds allow for this, but rarer forms are not tested.
- **Halbi, Bhili and others are missing** from Grierson's questionnaire. Halbi matters most, since it links Marathi to Odia.
- **The lists show languages of 1900 or later.** Three thousand years of borrowing could have worn a real split down to the level this test cannot see.
- **Two groups with no in-between.** A gradual outer-ness, as Zoller proposes, was not tested.

## 6. What would change the answer
1. **Older texts.** They can show whether forms such as *rūpya* or *-l-* were once in the middle. This is the best way to see a worn-down split.
2. **The arc study:** is the *-l-* arc spread or a path? Dates and contact at each border.
3. **Forms that resist borrowing:** endings, pronouns and pronominal suffixes, gathered for all languages by the same questions.

**Files.** `studyC/code/`: `real_test.py`, `real_test_forms.py`, `real_test_best_forms.py`, `real_test_power.py`, `real_test_power_maps.py`, `bayes_masked.py`. `studyC/results/`: `test_*.json` (scores, each language's placing, each form), `test_worlds_*.txt`, `test_stress_*.txt`, `test_maps_*.txt`, `test_forms_by_map.csv`, `test_power*.txt`, `test_best_forms.txt`.
