# One migration or two? The method

*Draft of 2026-12-24. Framing, the four conclusions per form and the Bayesian approach: Siddhant. Formalization, simulations and code: Claude. **First result: `14`.** The evidence collected so far for 20 forms is in `11`.*

## 1. The questions
1. Are there similarities among outer varieties that inner ones lack? "Outer" and "inner" are found by the data, not set in advance.
2. If so, which, and how strongly is each present?
3. Do two migrations explain them better than one? One is simpler, so two carries the burden of proof.

**A limit on question 3.** Maps of modern speech can show an old two-way split. They cannot show whether it arose *before* people entered India (two migrations) or soon *after* (one migration that split early). Both leave the same map. So question 3 has two parts:
- **3a. Was there an old two-way split at all?** This method answers that. Below, "TWO" means such a split.
- **3b. Did it exist before arrival?** This needs other evidence: forms that one group shares with relatives outside India (Nuristani, Iranian) and the other group lacks, plus ancient DNA and archaeology. Not started.

If 3a comes out "no", 3b does not arise.

## 2. What we record for each form
| | Conclusion | How it is given |
|---|---|---|
| 1 | Map | per variety: has it / uses a different word / **unknown** |
| 2 | Does it fit an inner-outer split? | chance that each variety is "outer", with ranges |
| 3 | How strong is it as evidence? | the **size** of its Bayes factor |
| 4 | Which way does it lean? | the **direction** of its Bayes factor: above 1 leans to two, below 1 to one |

One number carries 3 and 4: x8 is fairly strong towards two, x0.9 is very weak towards one.

## 3. The two stories being compared
**ONE.** Every form had an ordinary history: kept, lost in places, spread to neighbours, or arisen twice. Each has its own footprint, but some borders are harder to cross than others, and those borders are shared by all forms. The model learns border difficulty from the data.

**TWO.** The same, except that a share *θ* of forms came with one of two groups. Those forms all follow the **same** hidden split, imperfectly (kept about 80% of the time, leaked across about 20%). The model works out the split and *θ*.

**Whatever spreads words belongs in both.** The only difference between ONE and TWO is the second group. Hard borders are already in both. A strong centre, from which words spread to a different distance each time, was in *neither* at first, so its effect was mistaken for a second group. It is now in both, and each story learns its own borders (`17`).

For each form *f*, let *R_f* = P(its evidence | it came with a group) / P(its evidence | ordinary history). Then

> Bayes factor for the form = (1 − θ) + θ · R_f
>
> Bayes factor for everything = average over all splits and all θ of the product of these

What follows from this:
- **A single form can never count strongly for one migration.** Its lowest value is 1 − θ (x0.85 if 15% of forms were carried). Evidence for one migration builds up from many forms that show no pattern.
- **So the forms that fit nothing must be in the list.** Leaving them out removes the evidence for one migration.
- **Two migrations wins only if many forms agree on the same split.** One striking form is not enough.
- **Occam's razor is partly built in:** TWO has more freedom and pays for it, because its odds are averaged over every possible split.

### How single forms add up
**Each form is a new piece of evidence, but only for one particular split at a time.** The calculation has three layers:
1. **Fix a split** (these languages on one side, those on the other) and a share *θ*. Now the forms can be multiplied: each gives (1 − θ) + θ · R_f.
2. **Repeat for every split and share.** 31 languages allow about two billion splits. Those that many forms support are searched for and added up exactly, the rest are sampled.
3. **Average,** weighted by the starting belief in each split. That average is the total.

So forms count together only if they agree on *where* the line is. In list A (borders from the same list), multiplying the 62 forms tested one by one gives x0.0014, while testing them together gives x0.40 to x0.43. The first is wrong, because it lets every form pick its own split.

| Borders from | Typical form adds | The most useful forms add |
|---|---|---|
| the same list | x0.98 to x1.00 | *hariṇ* "deer" x2.0, *sā̃ṛ* "bull" x1.5, *sē* "from" x1.4 |
| list C | x0.88 | *sē* x11.5, *sā̃ṛ* x11.4, *nīce* "down" x7.3, *bēṭā* "son" x3.1 |

*A form's value is the total with it, divided by the total without it.* It depends on which other forms are present, so forms have no fixed value of their own.

### What the total includes, and what it does not
| Evidence | In the odds? | How |
|---|---|---|
| Neighbours sharing words | **Yes** | ONE expects neighbours to agree, more across easy borders |
| How hard each border is | **Yes, but from the wrong place** | Learnt from the word maps themselves. This decides the answer (`14` section 1) |
| Unknown cells | **Yes** | Counted as no evidence |
| An arc along the edge | **Only in part** | Each link counts as a pair of neighbours. The path, its direction and its order in time do not count |
| Older texts | **No** | Used only in the explanations in `15` |
| States, terrain, routes, culture | **No** | Section 5 |
| Date of a form | **No** | A first record from 1600 says little about age, so it is not used against a form. Only finding a form in the other group's older texts counts (`17`, D8) |
| Independent rise of the same form | **Only roughly** | All forms are treated as equally likely to arise twice |

**Starting belief:** 10% for TWO. Results are always shown as a Bayes factor too, so anyone can use their own.

| Combined Bayes factor | Belief in TWO, starting from 10% |
|---|---|
| 1 | 10% |
| 10 | 53% |
| **100 (the bar for a claim)** | **92%** |
| 1000 | 99% |

### How one probability is worked out: "sit"
**Step 1. The map.** 31 languages are known. 15 have *bais-*, 16 do not.

**Step 2. Score every possible boundary.** There are 3,002 ways to cut the map into two sides and 5,223 ways to draw a middle. On one side of a boundary about 80% of the languages should have the word, on the other about 20%. For each boundary, work out the chance of getting exactly this map. Then average over all boundaries of the same shape.

| Shape | Chance of exactly this map |
|---|---|
| No boundary | 1 in 9.6 billion |
| One side against the other | 1 in 1.6 billion |
| Middle against edges | 1 in 7.6 million |

**Step 3. Compare.** All three are tiny, as any exact map is. Only the ratios matter. The shapes start equal, so the middle ends with 99.4%.

**Step 4. The boundary itself.** Each boundary keeps its share of the weight. The best one has 16%, the best twenty 77%. Adding up the weight of those that put a language outside gives its chance of being outside. That is the shaded strip on the map.

**This says only what shape the map has, not why.** One or two migrations is a separate calculation (above): all forms together must follow *one* hidden split. *Corrected 2026-12-25: this note gave "sit" x0.02 and the future x19 as their share in it. Those numbers were averages over different splits and do not measure what a form adds.*

## 4. How older texts change the strength
Your rule holds: finding the form in an old in-between language weakens it, and not finding it strengthens it more the further back we look. The two are far from equal.
- **Found:** close to decisive. The middle had it, so *R_f* falls towards 0 and the form drops to its floor.
- **Not found:** worth much less, because the middle could have lost it before the text was written.

Most that "searched and not found" can multiply the odds against "the middle had it and lost it" (loss equally likely at any time since 1500 BCE):

| Text of the middle from | certain to show the form | 90% likely to | 30% likely to |
|---|---|---|---|
| about 1575 | x1.1 | x1.1 | x1.0 |
| about 1200 | x1.3 | x1.3 | x1.1 |
| about 800 | x1.5 | x1.5 | x1.1 |
| about 250 BCE (Ashokan) | x2.8 | x2.4 | x1.2 |
| about 1000 BCE (Vedic) | x7.1 | x4.4 | x1.3 |

- **Medieval texts are for ruling forms out.** Real support has to come from Ashokan and Vedic evidence.
- **Text length matters.** To be 95% sure of seeing a form, we need about three times its spacing. *Jūṭh-* occurs about once in 44,000 words of Chhattisgarhi web text, so a word like it needs about 130,000 words. *Is* needs very few.

## 5. How hard was each step?
### Arc of neighbours: spread or migration?
An arc does not settle a form. A longer chain is less likely to be spread, *if* borders are equally hard to cross:

| Chance of crossing each border | 2 borders | 4 | 6 | 8 |
|---|---|---|---|---|
| 50% | 25% | 6% | 2% | 0.4% |
| 70% | 49% | 24% | 12% | 6% |
| 90% | 81% | 66% | 53% | 43% |

So everything depends on how easy the crossings were. Four tests, planned:
1. **Partial arcs.** Spread leaves many forms stopped partway along the arc. Migration fills the whole arc, with holes in random places. The model already uses this.
2. **Leaks inward.** A form spreading along the edge should also leak into the middle. The more inward borders it failed to cross, the less it looks like spread.
3. **Dates.** Spread gives first records that get later along the chain. Migration gives no such order.
4. **Contact.** For each border, by century: see the plan below.

### A price for every step (Siddhant's objection, 2026-12-25)
**The objection:** counting steps does not show which story is simpler. Steps differ in difficulty, and that depends on geography, politics, society and culture. He is right, and it applies to both the step count (`15` section 4) and the odds (`14` section 1).

**The price of a step is how unlikely it is** (minus the logarithm of its chance). Then the prices in a story add up, and the difference between the two stories *is* the log of the Bayes factor. The step count and the odds become one calculation.

| Step | What sets its price | Source |
|---|---|---|
| A word crosses a border | Same state or not, century by century | Historical state borders ([Cliopatria](https://zenodo.org/records/24518977), open data, 3400 BCE to today) |
| | Mountains, desert, large rivers, forest | Elevation and river maps |
| | Trade, pilgrimage and army routes | Historical atlas, coded by hand |
| | Pull of a centre: court, literary language, holy city. Words travel *out* from it more easily than in | List of centres with dates, coded by hand |
| | Contact between people: marriage area, migrant work, bilinguals | Early censuses, if usable |
| A word arises | Is it a common change ("seated" > "sit", *l* > *r*) or a one-off? How often do other languages do it? | Lists of common sound and meaning changes |
| A word is lost | Everyday words are lost more slowly | Word frequency |
| A long arc | The sum of its borders, compared with the way through the middle | from the above |

**Order of work**
1. Score the 71 borders in eight periods, **without looking at any word map.** Rules written down first. *Started: rules and shared-state scores are in `16`.*
2. Check that the scores predict how *late* words spread (Persian loans, *cā̃dī*, *nē*). Late words cannot come from an early migration. If the scores fail here, they are not used. ***Done 2026-12-25: they failed (`16` section 5).** So steps 3 to 5 cannot go ahead with these scores. The next step is to add a strong centre to the spread in *both* stories (`16` section 8).*
3. Set the weights of the factors on late words only, then fix them.
4. Put the prices in place of the learnt borders. Add dates and older texts: a form found in the middle at some date must be explained there by both stories.
5. Recompute the odds.

**What would decide it.** If terrain, states and centres explain the wall round the middle, one migration is enough. If the middle is more separate than they predict, especially for old forms, that supports two. A barrier nobody recorded could look the same.

## 6. Does it work? Simulated histories with a known answer
Forms spread, were lost or arose twice across 36 real language locations. For ordinary forms the simulator works differently from the model; carried forms are simulated much as the model expects, and every hidden split is a ring, so detection rates may be optimistic. "Carried" = share of forms that came with a group.

**Correction, 2026-12-24.** The model had a flaw: data with no geography at all favoured TWO by 10^12 or more. It is fixed (`13` section 3). The table below is from the version before the fix and is too optimistic about finding a second migration. With the corrected model, 62 forms find a 30% second migration 8 times in 10 and a 15% one 0 times in 10; 100 forms find a 15% one 3 times in 10.

| True history (before the fix) | Typical Bayes factor for TWO | Passed 100 |
|---|---|---|
| One, 100 forms | 0.08 | 0 of 20 |
| One, with shared hard borders | 0.06 | 0 of 20 |
| One, with a hard border right round the middle | 0.06 | 0 of 20 |
| One, only the best-looking 20 of 300 forms | 0.3 | 0 of 20 |
| **Two, 15% carried, 20 forms** | **0.3** | **0 of 20** |
| Two, 30% carried, 20 forms | 20 | 7 of 20 |
| Two, 15% carried, 50 forms | 1,000 | 11 of 20 |
| Two, 15% carried, 100 forms | 300,000 | 18 of 20 |
| Two, 5% carried, 100 forms | 0.1 | 0 of 20 |

**What the simulations taught us**
1. **Twenty forms are too few.** With a modest second migration, 20 forms usually lean the *wrong* way. ~~About 100 are needed.~~ More than 100 are needed.
2. **Below about 5% carried, a second migration is invisible.** "Leans to one" can also mean "two, but nearly erased".
3. **A first version without shared borders was badly fooled:** about 10^24 to 1 for TWO in a one-migration world. It was discarded.
4. **Dictionary gaps are the biggest danger.** The middle varieties are thinly recorded (Turner entries: Hindi-Urdu 5,811; Awadhi 751; Bundeli 322; Braj 313). Reading a gap as "absent" gave 10^15 to 1 for TWO in a one-migration world. Marking gaps as unknown: 0 of 10 false claims, and 9 of 10 real ones found (80 forms, 15% carried).

**Limits.** Real history is messier than the simulator. The split is treated as two groups with no in-between. One point stands for each language.

## 7. Rules, fixed before any map was drawn (2026-12-24)
Siddhant asked for the lists and maps to be built without further simulations. These rules were committed to GitHub first.

**Building the lists**
1. **Varieties.** Every variety in our original list that Grierson covers (31). One column each: spoken over written, standard over regional.
2. **One form = one history.** Items that test the same thing count once: all persons of "am, is, are", all persons of a tense, *my* with *thy*, *our* with *your*, *he* with *they*, *his* with *their*, *cow* listed twice, and so on. No root is used twice in the list. If a meaning's chosen word is already used, that meaning is dropped.
3. **Same word = same descent.** Forms go in one group if they come from the same older word, however different they sound. Judged with language names hidden. Doubtful = unknown.
4. **Loans** from Persian, Arabic, Turkish, English and recent Sanskrit are never chosen. A variety that gives only a loan is *unknown*, since the loan hides what was there before.
5. **Which word, for each meaning:** the group whose share of the known varieties is closest to half. Ties go to the larger group, then alphabetical order. It needs at least 3 varieties with it, 3 without, and 20 known. Never chosen by location.
6. **Three states.** *Has it*: any word the variety lists belongs to the group. *Lacks it*: it lists only other native words. *Unknown*: nothing, only loans, or doubtful. ~~"Lacks it" becomes unknown if another source in the database records the word there with the same meaning.~~ *Last sentence dropped for List A on 2026-12-24, before any map was drawn: it would have erased 39% of the "lacks it" cells in the well-recorded half of the languages but 21% in the thinly recorded half (rank correlation with record size 0.72). The thin ones are mostly in the middle, so it could fake a split. In List A every variety answered the same questionnaire, so that answer stands.*
7. **List B (deśī words)** uses the same three states, from Turner's descendants. "Lacks it" needs a different word recorded there for the same meaning. A word already in List A is left out of B. Words possibly from Dravidian or Munda are marked and kept apart. *Added 2026-12-24, before any map was drawn: List B covers only the 13 languages with 2,000 or more words in Turner, with at least 9 of the 13 known. Across all 31, the share of deśī words a language "has" follows the size of its Turner record (rank correlation 0.84), so thinly recorded languages would look as if they lacked them. List B is reported on its own and never pooled with List A.*
8. **Grouping is checked** against Turner's own links wherever the database has them, and the disagreement rate is reported.

**Lists C and S (added 2026-12-24, before any count by language or any map of them)**

*List C: more words*
- **C1. Meanings:** every basic meaning in the standard 207-word and 210-word survey lists that Grierson did not ask, minus modern goods and New World crops. No choosing by how a word looks.
- **C2. One kind of source per language**, fixed in `list_c_sources.py`: 21 languages from surveys made inside their own region, 10 from Kogan's 2016 lists (words with expert "same descent" decisions) topped up from Wiktionary.
- **C3. At most two words per language and meaning:** the one given in most places, and a second if at least a third of places give it. This stops a language with 30 surveyed villages from "having" more words than a language with one.
- **C4. Excluded sources:** Zoller 2023 and Southworth 2005, because both argue for the Outer hypothesis and picked words for that purpose. Turner is not used to fill gaps, since it can only show that a word exists.
- **C5.** Grouping, loans, choice of word and the three states follow rules 3 to 6. A word already in List A is dropped.
- **C6. Three checks before List C is used:** (a) my groupings against Kogan's and Turner's; (b) *source effect*: nine languages are in both kinds of source, so how often do the two disagree, and in which direction? (c) *Hindi shift*: Grierson's answers (about 1900) against today's surveys for the same meanings. If (b) or (c) shows a difference that could imitate a split, List C is reported separately and not pooled.

*List S: sound patterns (Siddhant's idea)*
- **S1. One sound change = one form**, however many words show it.
- **S2.** The patterns are every change that Grierson's words can test, from the handbooks and from Siddhant's notes. The full list is in `list_s.py`, including those that will turn out too rare. *Amended 2026-12-24, after the first count and before any map was drawn (written into this note afterwards): Grierson has too few words with l between vowels, so* l > r *and* ḷ *each got three extra test words from List C's sources: black, fruit, yellow.*
- **S3.** Only words of the same descent count. A different word, a loan or an unclear spelling is skipped.
- **S4. Has it:** at least 2/3 of the test words show it. *Lacks it:* at most 1/3. In between, or fewer than two test words where three or more exist: unknown. The same limits as rule 5 apply (3 with, 3 without, 20 known).
- **S5.** A pattern that only repeats a List A form is dropped. *-ō* nouns (*ghōṛō*) are left out for this reason: they go with the *-ā* plural.
- **S6. Checks:** the same patterns scored from Turner's spellings, and *ḷ* against the audio map (`08`).
- **S7.** Sounds change the same way independently more often than words do. List S is reported on its own first, then with the words.

*What was seen beforehand:* a rough count of 11 sound patterns (totals only), and Grierson's forms with language names hidden.

**Running the test**

9. **Either group may be the one that changed.** Words found only in the middle count as much as words found only at the edges.
10. **A claim for TWO needs a Bayes factor of 100 or more** on List A, and must survive leaving out any one variety and changing the model's settings.
11. **Published maps are compared only after the split is fixed.** The original 20 forms stay in a separate, labelled list, since they were picked for being striking.

*Rules 12 to 17 were added 2026-12-24, before the first run on real, unshuffled data. By then the maps of single words had been looked at, but no combined result.*

12. **Runs, in this order:** List A; A with S; List C alone; C with only its 21 survey languages, and A with the same 21 for comparison. Five random starts each; the middle value is reported with its range.
13. **One-migration worlds made to match.** For each run, 100 invented worlds with the same number of "has it" per form, the same unknown cells and the same learnt borders, but no hidden group. This is needed because rule 5 picks words near half and half, which could favour a split. A claim for TWO must also beat at least 99 of the 100.
14. **Settings changed for rule 10:** border difficulty (tighter, looser), how strongly the split prefers neighbours (none, double), how well groups keep forms (70%, 90%), an even starting belief about the share carried, and leaving out the five strongest forms.
15. **"TWO" does not by itself mean "inner-outer".** The model finds any old two-way divide, including a plain east-west one. So the shape is judged separately, using only languages placed with at least 80% confidence. If one straight line on the map separates the two groups with at most two mistakes, the finding is *two halves*, not *edges against middle*.
16. **Reading the number:** *Replaced 2026-12-26, because it asked far more of two than of one. Now the same in both directions: above x20 or below x1/20 supports a story, above x3 or below x1/3 leans, the rest is undecided (`18` section C).* The first version: 100 or more = supports TWO, if it passes rules 10 and 13. Below 1/3 = leans to one. Anything else = undecided. With 62 to 77 forms, "one" cannot rule out a weak second migration.
17. **Published maps last.** After the results above are saved, three fixed maps are tested directly against ONE: Grierson's, Southworth's, and a plain east-west divide (Turner's view, with the line drawn between Western and Eastern Hindi). Membership is in `real_test.py`; disputed languages are left open. A good score for Grierson's map on Grierson's own data is partly circular.

*Rules 18 to 20 were added 2026-12-25, after the first result, at Siddhant's request.*

18. **Every form gets its own boundary,** fitted from that form alone, with its uncertainty, and a shaded map. Forms are not sorted by anyone's published groups.
19. **Every form whose own boundary is middle against edges gets an explanation without a second migration,** with the evidence for it and how far it can be trusted. If there is none, the form is listed as open.
20. **Starting belief and bar** (rule 10, and the 10% start) are under review: together they count the burden of proof twice (`14` section 3). Until Siddhant decides, both are reported.
21. **Both stories for every form** (Siddhant's idea). Each form in rule 19 is explained with one migration and with two, on its own boundary. ~~The steps are counted by one rule, and the form favours the shorter story.~~ *Changed 2026-12-25: steps are not equally hard (Siddhant), and the first count also let words spread for free in one story but not in the other. The cheaper story is now given for two prices of spreading (`15` section 4), until section 5 supplies real prices. It uses the same maps as the odds, so it must not be multiplied in.*
22. **An explanation must fit its heading.** Each heading has a rule in numbers, and `form_explanations.py` stops if an entry breaks it.
23. **Ties between equally common words** in List C go to a word shared with other languages, then by alphabet (`14` section 4).
24. **The odds are always given for borders from the same list and from the other list,** until borders are scored from outside (section 5). No claim either way before that. *Added 2026-12-25, after seeing both.*

## 8. What remains
| Step | What | Depends on |
|---|---|---|
| A | ~~Build the rule-chosen list and its three-state maps~~ **Done** (`13`): 62 forms, 31 languages | |
| A2 | ~~Add more forms~~ **Done** (`13`): 15 sound patterns (List S), 71 more words (List C) | |
| B | ~~Run questions 1, 2 and 3a~~ **Done, reopened 2026-12-25** (`14`): a shared line round the middle exists. The latest reading, after the audit (`18`), leans towards two (`17`) | |
| B2 | ~~A boundary, a shaded map and an explanation for each form~~ **Done** (`15`): 48 forms are middle against edges; 5 newer words sit on opposite edges | |
| C | Search older texts of the in-between languages, Vedic and Ashokan first. Start with the past *-l-*, the future *-lā*, *chāī* "ashes", *pahāṛ* and *jaṅgal* (`15` section 3) | can start now |
| **D** | **A price for every step** (section 5): states, terrain, routes and centres for the 71 borders, by period. Then the arcs, starting with the *-l-* past | Scores **tried and dropped** (`16`); a centre is in the model (`17`). The arcs are still open |
| D2 | A list of forms that resist borrowing: verb endings, pronouns, pronominal suffixes | can start now |
| E | 3b: links outside India, DNA, archaeology | **Proposal written: `19`.** The archaeological scoring can start now |

Code: `studyC/code/split_total.py` (the odds), `bayes_graph.py`, `bayes_model.py`, `bayes_borders.py`, `bayes_masked.py`, `bayes_history.py`, `bayes_sim.py`, `bayes_sim_masked.py`. Results: `studyC/results/bayes_sim.txt`, `bayes_sim_masked.txt`.

## 9. Word lists: sources
*The finished lists and maps are in `13`.*

**List A, Grierson's 1928 comparative list.** 168 fixed items in 31 varieties. *Corrected 2026-12-24: an earlier version said 28. Nimadi, Magahi and Sadri are there too, filed in the database under Malvi and "Bihari".* Still missing: Halbi, Bhili, Mewari, Hadauti, Angika, Kamtapuri, Sambalpuri.

**List B, deśī words (Siddhant's idea).** Words the Prakrit tradition could not derive from Sanskrit. Source: Sheth's Prakrit dictionary, which cites Hemacandra's 12th-century deśī word list (4,349 different words) and marks 5,227 as deśī in its origin field; 3,402 are in both.

| Step | Turner entries |
|---|---|
| Linked to Turner by identical Prakrit form | 1,419 |
| ...headword not found in Sanskrit (reconstructed) | 367 |
| ...recorded widely enough to read (3+ varieties if no source word is given, otherwise 5+) | 187 |
| ...meanings agree (read by Claude with language names hidden, doubtful = dropped) | **157** |
| ...and Turner gives no source word at all | **45** |

Cautions:
1. **An old word is not an old region.** Prakrit texts show that a word existed by a date, not where it was used.
2. **Gujarat bias.** 73% of the list has a Gujarati descendant, against 64% expected from other reconstructed entries recorded equally widely (z = 2.5). The analysis must be repeated without Gujarati and its neighbours.
3. **Local sources.** Words borrowed from Dravidian or Munda can be shared by varieties that border those families, with no migration. Origin must be checked and those words kept apart.
4. **Gaps.** Turner is thin for Awadhi, Braj, Bundeli and others. "Absent" needs a search of fuller dictionaries, as was done for *eṭho*.
5. **Deśī does not mean opaque.** Many deśī words have since been given Sanskrit roots; only 45 of the 157 have none in Turner.

Why it matters for question 3b: a word missing from Sanskrit, shared with Nuristani or Iranian, and kept by only one group in India would point to a split *before* arrival. Not checked yet.

**The *orḍo* example:** Turner 2550 is *ōḍra* 'China rose'. Turner lists Gujarati *orḍo* 'principal room' under 450 *apavaraka* 'inner apartment', a Sanskrit word; Sheth gives the same source for Prakrit *ōaraya* 'small room'. No Prakrit *ōraḍa* was found in this data.

**On *eṭho*:** the Prakrit dictionary has several deśī words for 'leavings, jūṭhā' (*ucchiraṇa, uḍuhia, uddharaṇa, ṇavōddharaṇa, chōṭṭi*), but none resembling *eṭho*. A related deśī word, *viṭṭālia* 'made jūṭhā, polluted', survives as Gujarati *vaṭāḷ*, Marathi *viṭāḷ*, Hindi *biṭālnā* and others (Turner *viṭṭāla).

Code: `studyC/code/desi_list.py`, `desi_core.py`, `desi_clean.py`. List: `studyC/results/desi_core.csv` (column `ok` = meaning agrees, `opaque` = no source word).
