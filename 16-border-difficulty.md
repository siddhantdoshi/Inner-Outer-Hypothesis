# How hard was each border to cross?

*Started 2026-12-25, rewritten the same day for clarity. The idea of pricing each step by geography, politics, society and culture is Siddhant's.*

## 1. Overview

### The challenge
Many words change along roughly the same line: a middle (Braj, Awadhi, Bhojpuri and neighbours) has one word, the languages around it have others. The question behind the whole study is whether that takes two migrations or only one:
- **Two migrations.** The middle and the edges were settled by different groups, who brought different words.
- **One migration.** The line formed afterwards, by the way words spread.

**Words spread in both cases.** They pass between neighbours, stop at hard borders, and flow out from strong centres, however many migrations there were. All of these could even have worked together. So the fair question is: *once spread is accounted for, does a second migration still explain more?* That needs a good account of spread, and its first part is **how hard each border was to cross**.

**Why border difficulty matters: an example** (invented numbers). A word is used in the middle and nowhere else. With one migration, it must have failed to cross every border round the middle. Say there are five:

| Chance of crossing each border | Chance that the word stops at all five |
|---|---|
| 50% (easy border) | 0.5 multiplied five times = **3%** |
| 20% (hard border) | 0.8 multiplied five times = **33%** |

With two migrations, the line is where the two groups settled. That is not free either: the second migration must have brought this word, and the word must have stayed put since. Say that comes to 10%. Then:
- **easy borders:** 10% against 3%, so the word favours two migrations by about 3 to 1;
- **hard borders:** 33% against 10%, so the *same* word favours one by about 3 to 1.

Many words stopping at the same line do not settle it either. If the borders round the middle are much harder than the rest, words pile up there without any migration. If all borders are alike, words should stop in different places, and a pile-up needs a special cause.

**What it cannot settle.** Easy borders would not prove two migrations, since a strong centre could also draw the line. Hard borders would not rule two out; they would only show that a second migration is not needed. And a migration could itself have made a border hard, if the two groups mixed less afterwards.

**The problem.** Until now the difficulty of the borders was learnt from word maps. That is circular: wherever many words stop, the method concludes "hard border", and a second migration has nothing left to explain. It matters a great deal. For the main list of 62 words and endings (List A), the odds for two migrations are x0.24, x111 or x363,000, depending only on how border difficulty is set (`14` section 1).

**So the question of this note: can border difficulty be measured from outside the language data?**

### The method
1. **Score each border from outside sources.** For the 75 pairs of languages whose areas touch, we measured four things that might make a border easy or hard: how often both sides were in the same state, how far apart they are, how much climbing lies between them, and whether the land at the border is empty (section 3).
2. **Test the scores on words we know spread late.** We took 34 loans from Persian, Arabic and Turkic. They came in after about 1000 CE, so no early migration placed them. If words simply pass from neighbour to neighbour, the borders decide where these loans stop. So if the scores are any good, they should predict it (sections 4 and 5).
3. **Ask whether the late loans stop at the line round the middle too** (section 6).
4. **Run the late loans through the odds calculation.** The right answer is known: no second migration. If the calculation says "two", it can be fooled (section 7).

The rules for steps 1 to 3 were written down and published before the scores were compared with any word. Step 4 was added after seeing the results. One exception: distance had already been compared with the word maps (`14` section 1), and did not explain them.

### The results
| Question | Answer | How sure |
|---|---|---|
| Do the four scores predict where late loans stop? | **No.** They do no better than chance, so they are not used | The test is weak: it would catch a real effect only about one time in four |
| Do late loans stop at the line round the middle? | **Yes.** The middle uses 46% of them, the edges 21% | Moderate. The clean evidence is 12 words from Grierson |
| Can the odds calculation be fooled? | **Yes.** It gives the late loans x5,500 for two migrations | Good for the full set. Partly caused by mixed sources, but x26.5 remains without them |

### What it means
- **Border difficulty is still not measured from outside.** We cannot yet say whether the borders round the middle were hard.
- **The line round the middle can probably form without a migration.** The late loans show much the same line.
- **The high odds (x111 and x118) do not prove a second migration.** *(Reworded 2026-12-26: the loans show that a hard wall existed after 1000 CE. They do not show what made it, and an old migration is one possibility.)* They rule out simple spread between neighbours. A strong centre that sent its words outwards could probably score just as high, but that is not tested yet.
- **The verdict stays undecided.** The next step is to add a strong centre to the way words spread, under one migration and under two alike (section 8).

## 2. How a word map becomes a test
**The map.** For each word we mark every language as *has it*, *lacks it* or *unknown*. Example: the loan *najīk* "near". In Grierson's survey, Magahi, Bhojpuri, Awadhi, Bagheli, Bundeli, Kannauji, Garhwali, Kumaoni, Nepali, Nimadi and Sadri have it. The other 20 have another word.

**The spread model.** It gives a probability to every possible map, on one assumption: neighbours tend to agree. How strongly they agree at a given border is that border's **ease**. An average border has an ease of about 1. A lower number means that words often stop there.

**Testing a score.** We work out how probable the 34 real maps are in two ways:
1. all borders equally easy;
2. each border's ease set by the score, with the strength of the effect chosen to fit best.

The **gain** is how many times more probable the second makes the maps. A gain of x1 means the score adds nothing.

**Is the gain more than luck?** Any score fits a little by accident. So we invent sets of 34 maps by computer, with the same number of *has it* and *unknown* as the real ones, but with borders that have nothing to do with the scores. The real gain must beat 95% of them. There are 200 sets for each of three kinds of invented world:
- all borders equal;
- borders easy or hard at random;
- borders easy or hard at random, but alike within a region.

**The odds** in section 7 are a different number: how many times more probable the maps are if a second migration laid down one shared line, compared with spread alone (`12`).

**Which languages are neighbours?** At first each language was one point on the map, which is too crude. Marathi's point is Pune, 252 km from the middle of its area. That missed 14 pairs that really touch, such as Sindhi-Lahnda, and linked 10 that do not, such as Kashmiri-Garhwali. We now use the **75 pairs whose areas touch**. The areas are approximate and modern. The older network of 71 pairs is still reported in `14`.

## 3. The four scores
| Score | Measures | Hardest borders by this score | Main weakness |
|---|---|---|---|
| Same state | Chance that a point on each side lay in the same state, 1200-1900 | Bengali-Nepali (0.01), Kannauji-Nepali (0.02) | Many regional kingdoms are missing |
| Distance | Average distance between the two areas | Bengali-Nepali (734 km), Marathi-Bagheli (675 km) | Partly the size of the areas |
| Climb | Uphill metres per 100 km of route | Dogri-Garhwali (2,343 m), Garhwali-Kumaoni (2,266 m) | Depends on how fine the height map is |
| Empty border | People living near the border, compared with the two areas as a whole | Sindhi-Gujarati (0.18), Bhojpuri-Chhattisgarhi (0.29) | A model of the past, not a count |

All values: `studyC/results/border_late_scores.csv`.

### 3.1 Shared states
![How often neighbouring areas were in the same state](studyC/results/border_states.png)

*Source: [Cliopatria v0.2.2](https://zenodo.org/records/24518977) (Bennett and others 2025, CC BY 4.0). The table uses the older 71 pairs.*

| Period | Borders with a score, of 71 | Land in a recorded state | Average score |
|---|---|---|---|
| 1500-500 BCE | 0 | 0% | unknown |
| 500-200 BCE | 46 | 45% | 0.97 |
| 200 BCE-300 CE | 65 | 57% | 0.74 |
| 300-700 | 59 | 62% | 0.72 |
| 700-1200 | 38 | 57% | 0.46 |
| 1200-1525 | 50 | 56% | 0.64 |
| 1525-1750 | 70 | 80% | 0.84 |
| 1750-1900 | 71 | 88% | 0.72 |

- **Nothing before about 500 BCE,** the very period in which a second migration would have arrived. State borders can price the later spread of words, not the first settlement.
- **500-200 BCE says little.** Almost the only recorded state is the Maurya empire, so every known border scores near 1.
- **Regional kingdoms are missing,** mostly around Rajasthan, Gujarat, Malwa, Odisha and Assam. Not in the file by name: Ahom, Mewar, Marwar, Amber (Jaipur), the Gujarat, Malwa and Khandesh sultanates, Gajapati, the Kalachuris, Garhwal, the Gond kingdoms and Koch. So the scores lean towards "same state", most of all for 700-1525.
- **Check:** all 399 scores were computed again from random pairs of points. Largest difference 0.006.

### 3.2 Distance and walking time
![Quickest walking routes](studyC/results/border_terrain.png)

*Source: [ETOPO 2022](https://www.ncei.noaa.gov/products/etopo-global-relief-model) (NOAA), heights about every 2 km.*

We first computed the quickest walk between neighbours, slower on slopes. **It turned out to be almost pure distance** (rank correlation 0.999), so the test uses plain distance between the areas instead.
- Only six borders are delayed more than 5% against a map with no hills or sea: Gujarati-Marathi 13%, Kashmiri-Garhwali 10%, Garhwali-Kumaoni, Dogri-Garhwali and Dogri-Kashmiri 7%, Kumaoni-Nepali 6%.
- **Why so little?** A walker goes round hills through the gaps, and heights averaged over 2 km smooth out steep valleys. Forest, desert and flooded rivers were probably the bigger obstacles in central India **[general knowledge]**, and they are not in this score.
- **Gujarati-Marathi is probably wrong.** Its delay is the walk around the Gulf of Khambhat, which people crossed by boat.
- **Check:** all 142 routes were walked again step by step with the same times, and a separate search agreed on six hilly borders.

### 3.3 Climb (from Siddhant's 3D idea)
**The idea** was to measure distance over the real surface of the land instead of a flat map. As a length this changes almost nothing: 0.9% at most (Kumaoni-Nepali). Heights are tiny next to horizontal distances, and what a slope costs is effort, not length:

| Slope | Extra length in 3D | Extra walking time |
|---|---|---|
| 5% | 0.1% | 2% |
| 10% | 0.5% | 21% |
| 20% | 2% | 72% |
| 30% | 4% | 144% |

**The useful form is total climb,** adding up all the uphill metres. Unlike walking time, it does see the Ghats, the Satpuras and the edge of Chota Nagpur:

*Values on the older network of 71 pairs:*

| Border | Climb, metres per 100 km |
|---|---|
| Kashmiri-Garhwali (areas do not touch) | 2,446 |
| Garhwali-Kumaoni | 2,236 |
| Marathi-Konkani | 1,070 |
| Magahi-Sadri | 451 |
| Marathi-Nimadi | 396 |
| Odia-Chhattisgarhi | 322 |
| Middle of all 71 | 189 |
| Braj-Kannauji | 51 |

### 3.4 Empty borders
![Borders that run through thinly settled land](studyC/results/border_people.png)

*Source: [HYDE 3.4](https://public.yoda.uu.nl/geo/UU01/BV65K3.html) (Klein Goldewijk, Utrecht University, CC BY 4.0), estimated people per square of about 9 km.*

**The score** is people per square km within 50 km of both areas, divided by the same for the two areas as a whole. Below 1, the border runs through thinly settled land.

| Border | Score |
|---|---|
| Sindhi-Gujarati | 0.18 |
| Bhojpuri-Chhattisgarhi | 0.29 |
| Magahi-Chhattisgarhi | 0.30 |
| Sindhi-Kutchi | 0.43 |
| Sindhi-Marwari | 0.49 |
| Bengali-Assamese | 0.51 |
| Gujarati-Marwari | 0.53 |

- **It sees barriers that climb misses:** the Rann of Kutch, the Thar desert and the hills north of Chhattisgarh.
- **Most borders are not empty.** 19 of 75 fall below 0.8, and 38 are more thickly settled than the areas they divide.
- **It is one map, not a history.** Inside India, HYDE has the same pattern in every year we checked up to 1600, multiplied by a different total. In 78% of squares, 1000 BCE is exactly 0.282 times 1600, and the year 500 is 0.694 times. The rest follow the ratio of another present-day country (Pakistan and Bangladesh, or Nepal). [The authors say](https://essd.copernicus.org/articles/9/927/2017/) they keep today's administrative units for all years. So each border gets one score for all periods up to 1750.
- **Two other population scores were dropped.** *Nearness* of people was mostly distance again (rank correlation -0.95). *Pull* of the larger area would only show which land is fertile, not where the centres of an age were.
- **Checks:** world totals match HYDE's published ones, and separate code gave the same scores (largest difference 0.0005).

## 4. The late loans
**34 words:** 12 from Grierson's survey (about 1900) and 22 from modern word lists. Examples: *gulām* "slave", *najīk* "near", *khūn* "blood", *dil* "heart". They were picked by spelling with the language names hidden. At least 3 languages must have the word, 3 must lack it, and 20 must have an answer. List: `studyC/results/late_words.csv`.

**The two sources are not equally good:**
- **Grierson** put one questionnaire to all 31 languages. This is the clean set, but small.
- **The modern lists** mix field surveys (21 languages) with dictionaries (10 languages). Dictionaries prefer native words, and all ten of those languages lie at the edges. So the modern lists make the edges look poorer in loans than they are.

## 5. First test: do the scores predict where late loans stop?
**No.** To pass, a score had to beat 95% of the invented sets in all three kinds of world.

| Score | Gain | Invented sets beaten, of 200 (equal / random / regional) | Passed? |
|---|---|---|---|
| **All four together** | x4.8 | 110 / 101 / 74 | **no** |
| Same state | x2.3 | 164 / 161 / 138 | no |
| Distance | x1.0 | 32 / 36 / 28 | no |
| Climb | x3.0 | 171 / 170 / 178 | no |
| Empty border | x1.2 | 101 / 89 / 74 | no |

- **A gain of x4.8 is not enough.** Four scores with nothing to do with the words do as well about half the time.
- **Only two point the expected way.** Climb makes borders harder and a shared state makes them easier. Distance and empty land come out slightly the wrong way round.
- **This does not show that mountains and states never mattered.** We also invented words whose borders really do follow the scores. The test caught the effect in only 26 of 100 sets. The scores are unproven, not refuted.
- **Loans may be a poor guide to spread between neighbours.** Many probably came through courts, officials and towns, not from village to village.

As agreed beforehand, the scores are not used.

## 6. Second test: do late loans stop at the line round the middle?
**Yes.**

![Share of the late loans in each language](studyC/results/late_words_map.png)

**The wall** means the 24 borders between the 16 middle languages and the rest. The middle group was found from List A, not from the loans. On List A these borders have an average ease of 0.55, against 1.04 for the others.

We tested two things in the same way as the scores: *the wall*, and *the ease of all 75 borders as learnt from List A*.

| Predictor | Late loans used | Gain | Invented sets beaten, of 200 (equal / random / regional) |
|---|---|---|---|
| The wall | all 34 | x8.4 | 199 / 199 / 199 |
| | Grierson's 12 | x3.1 | 196 / 198 / 196 |
| | modern, surveyed languages only | x1.0 | 96 / 103 / 104 |
| List A's borders | all 34 | x159 | 200 / 200 / 200 |
| | Grierson's 12 | x3.9 | 197 / 193 / 195 |
| | modern, surveyed languages only | x2.0 | 194 / 196 / 197 |

- **The loans have much the same shape as the old words.** The middle uses 46% of them, the edges 21%. In Grierson alone it is 38% against 24%.
- **No early migration did this,** so something after 1000 CE could draw the shape. Courts and administration in the north are the obvious guess. But in Grierson's words the peak is Magahi (92%), not Delhi, so the centre is not identified.
- **The clean evidence is thin.** Without the dictionary languages, the modern words no longer show the wall, though only five edge languages are then left. That leaves Grierson's 12.

**Attempts to break the result**
- *Do the loans only mirror List A, because some meanings are in both?* No. With the 5 Grierson loans whose meaning is not in List A, the wall still beats at least 197 of 200.
- *Does one language cause it?* No, but it is close. Leaving out one language at a time, Grierson's gain falls from x3.1 to x2.0 at worst (without Nepali), about the level needed to pass.
- *Would any group of 16 languages do?* No. The real middle beats 99% of 300 random groups.
- *Does it depend on the spread model?* No. Simply counting how often neighbours differ gives 8.4 percentage points more across the wall than elsewhere. In the invented sets, 95% stay below 3 to 4 points.

## 7. Third test: can the odds be fooled?
**Yes.** Late loans were not placed by an early migration, so the odds for two migrations should be low. They are not:

| Late loans used | Odds, with List A's borders | Odds, all borders equal |
|---|---|---|
| All 34 | **x5,500** | x391,000 |
| Modern, all languages (22 words) | x1,830 | x276,000 |
| Modern, surveyed languages only (21 words) | **x26.5** | x71 |
| Grierson's 12 | x0.62 | x0.76 |

- **Simple spread between neighbours does not explain it.** In 100 invented sets of the 34 words, where words only pass between neighbours, the highest odds are x5.9. For the 21 words, one set in 100 goes above x26.5 (x42).
- **Mixed sources explain part of it.** Without the dictionary languages the modern words fall from x1,830 to x26.5. That is still high.
- **Grierson's 12 are too few to raise the alarm.** Twenty random sets of 12 words from List A give only about x1.5 in the middle case. So their low odds do not clear the method.

**So high odds mean "not simple spread between neighbours". They do not mean "second migration".** The late loans are such a case. A strong centre is the likeliest reason, but that has not been tested.

**One more reading, promised in the rules (L9).** With border difficulty learnt from the late loans instead, the odds for two are x7,030 for List A, x22,600 with sound patterns added, and x10,900,000 for List C. For List A and List C, none of 200 invented one-migration worlds comes as high. The same warning applies: this rules out simple spread, and does not show a migration.

## 8. Next
*Items 1 and 2 are done: results in `17`. With a centre in both stories the odds for two fall to between x0.27 and x13, and to between x0.23 and x2.3 once finds in older stages count.*
1. **Add a strong centre to both sides of the comparison** (corrected by Siddhant). A centre is not a rival to one or two migrations. It is part of how words spread, and could have been at work in either case, together with hard borders. At present the model has no centre at all, so anything a centre did can be credited to a second migration. That is probably what happened with the late loans.

   | | One migration | Two migrations |
   |---|---|---|
   | Hard and easy borders | yes | yes |
   | Strong centre (words flow out more easily than in) | yes | yes |
   | A second migration that laid down a shared line | no | **yes** |

   The late loans can help set how strong a centre may be, since no early migration touched them. An earlier centre may have been weaker, stronger or somewhere else, so this is a guide, not a fixed value. Three outcomes are possible:
   - *the second migration adds nothing:* one is enough;
   - *it still adds a lot:* two migrations, with a centre and hard borders alongside;
   - *the two cannot be told apart,* because the centre's reach and the migration's line fall in the same place. Then only age can decide.
2. **Use age.** A centre after 1000 CE cannot explain a middle that already shows in older texts. Dated first records of the List A words can separate what a centre did from what a migration did.
3. **Find where the centres were, and when.** Candidate: the [city populations of Reba and others 2016](https://www.nature.com/articles/sdata201634), 1,599 cities worldwide. How many are in India is not yet checked. Excavated sites and radiocarbon dates (p3k14c) show where people lived before writing, but depend on where people have dug. KK10 seems to start from population by modern territory, like HYDE (from a search summary; the paper itself was not read). *Suggested by Gemini through Siddhant.*
4. **Later:** more late loans to make the first test stronger, missing kingdoms from a printed atlas, and one cost map of the land instead of separate scores.

## Appendix: the rules as written
*Copied unchanged from the first version, apart from section numbers. Each block was written before the step it governs, and later additions are marked. The dated originals are in the git history.*

**General**
1. **Mechanical measures only.** Claude already knows which borders came out hard in the word maps. So every score must be computed by a fixed rule from published data, with no judgement about single borders.
2. **Scores are pushed to GitHub before they are compared with any word map.**
3. **Eight periods,** cut at usual turning points in Indian history, not at anything seen in the words: 1500-500 BCE, 500-200 BCE, 200 BCE-300 CE, 300-700, 700-1200, 1200-1525, 1525-1750, 1750-1900.
4. **Unknown stays unknown.** A gap in the historical record is never read as "separate".
5. **No factor is weighted by hand.** Weights are learnt later from late words only (`12` section 5, step 3).

**Shared states**
- **P1. Source:** Cliopatria v0.2.2, state borders from 3400 BCE to 2024.
- **P2. Areas:** each language's area on our shaded maps (`15` section 6), as a grid of points. These are today's areas, and approximate.
- **P3. Score for one year:** take a random point in each of the two areas. The score is the chance that both lie in the same state. Points in no recorded state are left out.
- **P4. When a year counts:** at least half of both areas must lie in some recorded state. Otherwise that year is unknown for that border.
- **P5. Score for a period:** the average over every tenth year. At least a third of those years must be known, otherwise the period is unknown for that border.
- **P6. Empires held together loosely** count the same as tight kingdoms. That is a weakness, not a choice about any border.
- **P7.** *Added after opening the data, before any border was scored.* Entries in brackets, such as "(Mahajanapadas)" and "(Delhi Sultanate)", are umbrella labels laid over the separate states or dynasties they contain. They are left out, and so are "relations" (alliances, nominal overlords). Only single states count.

**Terrain** (*written before any elevation data was fetched*)
- **T1. Source:** ETOPO 2022, height of the land about every 2 km (US government, NOAA).
- **T2. Walking time:** the standard hiking rule (Tobler) turns slope into walking speed. The sea cannot be crossed on foot.
- **T3. Two scores per border:** hours on the quickest route between the two language points, and how much slower that route is than flat ground of the same length. The first is mostly distance, the second mostly mountains.
- **T3a.** *Technical choices added after download, before any border was scored.* Steps go to the eight neighbouring points. Uphill and downhill differ, so both directions are averaged. Sea = land below 0 m that connects to the open ocean.
- **T4. The same for all periods.** Rivers, desert and forest are not in this score and need their own sources.
- **T5.** *Added after seeing that.* Delay against a map with no hills and no sea, so that detours count too.
- **T6.** *Added 2026-12-25, not compared with any word map.* Climb on the quickest route, metres per 100 km.

**Population** (*written 2026-12-25, before any population file was opened*)
- **N1. Source:** HYDE 3.4 (Utrecht University), estimated people per square of about 9 km. Before about 1800 these are model estimates, not counts.
- **N2. Years used:** 1000 BCE for 1500-500 BCE; the average of 1000 BCE and year 0 for 500-200 BCE; then year 0, 500, 1000, 1400, 1600 and 1800 for the other six periods.
- **N3. Three scores per border and period:**
  1. *Nearness:* take a random person from each area. Their closeness is 1 at no distance and halves every 50 km. The score is the average over all pairs. Also reported with 25 and 100 km.
  2. *Empty border:* people per square km on land within 50 km of both areas, divided by the same for the two areas as a whole. Below 1 means the border runs through thinly settled land.
  3. *Pull:* people in one area divided by people in the other, times nearness. It has a direction, so it can say which side is more likely to pass words on.
- **N3a.** *Technical choices added after opening the files, before any border was scored.* Each HYDE square belongs to the language area it lies in. Distances are straight lines over the Earth's surface. Density uses HYDE's own land area. "Land within 50 km of both areas" includes land of any third language. The year-500 file came last. It has the same fixed pattern as the others (section 3.4), so it changes nothing.
- **N4. Borders:** the 75 pairs of touching areas (section 2). The older 71 pairs are reported too.
- **N5. Known weakness:** today's language areas are used for all periods, and the model may place past people partly by land and water. *Checked since: it does (section 3.4). So this score is not independent of terrain.*
- **N6.** *Added after seeing this.* Rule N2 is withdrawn: there are not eight periods of evidence. Each border gets **one** score from HYDE, the 1600 map, for all periods up to 1750. The 1800 map is used for 1750-1900 only. The year-500 file has the same pattern: 0.694 times 1600 in 78% of squares, 0.369 in 16% (Pakistan and Bangladesh) and 0.494 in 5% (Nepal).

**Late words** (*written 2026-12-25, before any late word was mapped or compared with a score*)
- **L1. Which words:** loans from Persian, Arabic or Turkic, in the meanings of Grierson's list and List C. They reached these languages after about 1000 CE **[general knowledge]**, so no early migration can explain where they stop. Loans of doubtful origin (*lāl*, *saṛak*, *gandā*, *zanānā*) are left out.
- **L2. How chosen:** by spelling pattern, with language names hidden. At least 3 languages with the loan, 3 without, 20 with an answer. Each loan counts once. Result: **34 words**, 12 from Grierson (one questionnaire, about 1900) and 22 from modern lists. List: `studyC/results/late_words.csv`.
- **L3. Has it:** the language gives the loan. *Lacks it:* it gives only other words. *Unknown:* no answer.
- **L4. Four scores per border,** on the 75 borders of touching areas: same state (average of 1200-1525, 1525-1750 and 1750-1900, where known); average distance between the two areas; climb per 100 km; empty border. The last three on a log scale. Expected direction: same state makes a border easier, the rest make it harder (an emptier border is harder).
- **L5. Test.** The spread model is fitted to the late words twice: with all borders equal, and with each border's ease set by the four scores and one weight each. *Gain* = how much more probable the maps become (log10), after a penalty for large weights.
- **L6. Passing.** The gain must beat 95% of 200 invented sets of words from each of three worlds: all borders equal; borders differing at random; borders differing at random but alike in the same region. Invented sets have the same counts and gaps as the real ones. The weights must point the expected way, and the 12 Grierson words alone must agree. **If the scores fail, they are not used.** Single scores are reported against a stricter bar (98.75%), since four are tried.
- **L7. Could the test see it?** The same is run on invented words whose borders really follow the scores.
- **L8. Second question: do late words stop at the wall round the middle too?** The wall is the set of borders between the middle (16 languages, as found in List A) and the rest. Same test, one weight. Also with the borders learnt from List A as the only predictor. *If yes, whatever makes the wall was at work after 1000 CE.* If no, the wall belongs to older words, which is what a second migration would predict.
- **L9.** If late words can say anything about borders, the odds in `14` are computed once more with borders learnt from the late words only. This is reported as a third reading. The bar stays as it was.

**Files.** `studyC/code/`: `border_states.py`, `border_states_check.py`, `border_states_map.py`, `border_terrain.py`, `border_terrain_check.py`, `border_terrain_map.py`, `border_3d.py`, `graph_areas.py`, `border_people.py`, `border_people_check.py`, `border_people_map.py`, `late_words.py`, `late_words_map.py`, `border_late.py`, `border_late_check.py`, `border_late_odds.py`, `border_late_control.py`. Counts behind sections 5 and 6: `studyC/results/border_late_beats.txt`. The downloaded files stay in `studyC/data/` and are not uploaded.
