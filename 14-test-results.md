# Does the data need two migrations? First result

*Run 2026-12-24 on the lists in `13`. The reading rules (`12` section 7, rules 9 to 17) were committed to GitHub before the first run. Belief in TWO starts at 10%.*

## In short
- **No sign of a second migration in words, endings and sounds** (lists A and S). They lean to one, by about 3 or 4 to 1. That is a mild lean, not proof.
- **List C, the modern words, is undecided.** Its odds are x0.39. *Corrected 2026-12-25 from x0.23, which counted as leaning to one: see section 4, item 2.*
- **No single inner-outer line fits all forms together.** Left to find one, the model could not place a single language with 80% confidence (Hindi only marks which side is called inner). *Corrected 2026-12-25: this note first said "no inner and outer groups appear". That was too strong. Taken one form at a time, a middle does appear (`15`).*
- **Grierson's and Southworth's maps do no better than chance.** One-migration history is 6 to 10 times better at explaining the data than either map.
- **What this rules out:** a second migration along either of those maps that is still well preserved in about 10% or more of these forms.
- **What it does not rule out:** a second migration that has since been mostly worn away, or one that was never strong in everyday words.

## 1. The main result
A number above 1 favours two migrations. The bar for a claim was 100.

| List | Forms | For TWO | Range over 5 starts | Belief in TWO, from 10% |
|---|---|---|---|---|
| **A: Grierson's words and endings** | 62 | **x0.30** | 0.23 to 0.35 | 3% |
| **A + S: with sound patterns** | 77 | **x0.24** | 0.21 to 0.30 | 3% |
| **C: more words** (read separately) | 71 | **x0.39** | 0.29 to 0.62 | 4% |
| A, only the 21 languages with surveys | 48 | x0.29 | 0.26 to 0.33 | 3% |
| C, only the same 21 | 52 | x0.47 | 0.35 to 0.59 | 5% |

C does not add up with A: the lists share languages and history, so the numbers must not be multiplied.

**Against made-to-match worlds.** For each list, 100 one-migration worlds were invented with the same counts, gaps and borders. None passed 100. The real lists score a little higher than most of them: above 97 of 100 (A), 95 (A + S), 94 (C) and 99 (C with 21 languages). So real history has slightly more pattern than the invented kind. That could be a faint split, or just history being messier than the model.

**Changing the settings.** 39 variations per list: each language left out in turn, the five strongest forms left out, and seven changes to the model. The highest value anywhere is x1.0. Nothing comes near 100.

## 2. The published maps, tested directly
This is a sharper test, because the model does not have to search for the split.

| Map | A | A + S | C | Real A + S beats |
|---|---|---|---|---|
| Grierson's Inner-Outer | x0.11 | x0.11 | x0.10 | 61 of 100 one-migration worlds |
| Southworth's | x0.15 | x0.15 | x0.13 | 69 of 100 |
| Plain east-west divide | x0.16 | x0.14 | x0.14 | 66 of 100 |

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

## 3. How much do the starting belief and the bar matter?
**Where they came from.** Both were Claude's choices. 10% was a way to put the burden of proof on two migrations. 100 is a common mark for very strong evidence. Neither was worked out from data.

**The measured odds do not depend on either.** They come from the forms alone. The starting belief only changes what one concludes from them:

| Belief in TWO before | After, at odds x0.30 (A) | After, at x0.24 (A + S) | At the most favourable setting (x1.0) |
|---|---|---|---|
| 10% | 3% | 3% | 10% |
| 25% | 9% | 7% | 26% |
| 50% | 23% | 19% | 51% |
| 75% | 47% | 42% | 76% |
| 90% | 73% | 68% | 90% |

**So the direction is safe and the size is not.** The data never raise belief in two migrations. But someone who starts at 90% still ends near 70%, because odds of 3 or 4 to 1 are mild. No bar above 1 would have been passed.

**What does move the odds:** the model's settings, from x0.09 to x1.0 (section 1). Assuming that groups keep only 60 or 65% of their words gives x0.24 to x0.28, no different from the main result.

**A flaw in the rule.** Starting at 10% *and* asking for 100 counts the burden of proof twice. **Suggested change, waiting for Siddhant's decision:** start even (50%) and ask for 20, which means ending at 95% belief. None of the 300 matched one-migration worlds reached 20 (highest: x1.0), so the lower bar would not have raised a false alarm here.

*This section replaces one that sorted forms by Grierson's outer and inner languages. Siddhant pointed out that this defeats the purpose. Each form's own boundary is in `15`.*

## 4. What went wrong along the way
1. **Assamese had no neighbours in the first run.** Bengali is just beyond the 650 km limit, so nothing connected them. It was found after the first results and published-map scores had been seen. After linking them everything was rerun. The first run gave A x0.41, A + S x0.41 and C x0.24, so by the rules A was "undecided" then and leans to one now. The conclusion does not depend on it: neither version comes near 100. First-run files end in `_old`.
2. **List C depended partly on luck until 2026-12-25.** A language may have two words per meaning. When several were equally common, the order of the database rows decided. That touched 2% of cells. Now a fixed rule decides, and *kaṭhe* "where" was moved to its family. The odds went from x0.23 to x0.39. Six random orders under the old rule gave x0.18 to x0.31, so the old figure was typical of the old rule, and the new one is a little higher than any of them. Lists A and S do not use this step.
3. **Three speed changes** to the code. Two were checked to give identical numbers. The third, the generator of matched worlds, gives the same kind of worlds, not the same ones.
4. **The planted-migration check, the 65% case and the best-form check were added after the main result**, to find out what a "no" means.

## 5. Limits
- **The words are a sample of everyday vocabulary, sounds and endings.** Verb endings are few. Pronominal suffixes, one of Grierson's main arguments, are not in the lists.
- **Rule 5 picks words shared by about half the languages.** The matched worlds allow for this, but rarer forms are not tested.
- **Halbi, Bhili and others are missing** from Grierson's questionnaire. Halbi matters most, since it links Marathi to Odia.
- **The lists show languages of 1900 or later.** Three thousand years of borrowing could have worn a real split down to the level this test cannot see.
- **Two groups with no in-between.** A gradual outer-ness, as Zoller proposes, was not tested.

## 6. What would change the answer
1. **Older texts.** They can show whether *-l-* and the five newer edge words (`15` section 3) were ever in the middle, and when. This is the best way to see a worn-down split.
2. **The arc study:** is the *-l-* arc spread or a path? Dates and contact at each border.
3. **Forms that resist borrowing:** endings, pronouns and pronominal suffixes, gathered for all languages by the same questions.

**Files.** `studyC/code/`: `real_test.py`, `real_test_forms.py`, `real_test_best_forms.py`, `real_test_power.py`, `real_test_power_maps.py`, `bayes_masked.py`. `studyC/results/`: `test_*.json` (scores, each language's placing, each form), `test_worlds_*.txt`, `test_stress_*.txt`, `test_maps_*.txt`, `test_forms_by_map.csv`, `test_power*.txt`, `test_best_forms.txt`, `prior_table.txt`.
