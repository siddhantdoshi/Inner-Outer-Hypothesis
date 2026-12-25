# How hard was each border to cross?

*Started 2026-12-25. Why this is needed: `14` section 1. The idea of pricing each step by geography, politics, society and culture is Siddhant's; the full plan is in `12` section 5. This note holds the scoring rules and the scores.*

## 1. Rules, written before the data was opened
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

**Population** (*written 2026-12-25, before any population file was opened*)
- **N1. Source:** HYDE 3.4 (Utrecht University), estimated people per square of about 9 km. Before about 1800 these are model estimates, not counts.
- **N2. Years used:** 1000 BCE for 1500-500 BCE; the average of 1000 BCE and year 0 for 500-200 BCE; then year 0, 500, 1000, 1400, 1600 and 1800 for the other six periods.
- **N3. Three scores per border and period:**
  1. *Nearness:* take a random person from each area. Their closeness is 1 at no distance and halves every 50 km. The score is the average over all pairs. Also reported with 25 and 100 km.
  2. *Empty border:* people per square km on land within 50 km of both areas, divided by the same for the two areas as a whole. Below 1 means the border runs through thinly settled land.
  3. *Pull:* people in one area divided by people in the other, times nearness. It has a direction, so it can say which side is more likely to pass words on.
- **N3a.** *Technical choices added after opening the files, before any border was scored.* Each HYDE square belongs to the language area it lies in. Distances are straight lines over the Earth's surface. Density uses HYDE's own land area. "Land within 50 km of both areas" includes land of any third language. The year-500 file came last. It has the same fixed pattern as the others (section 6), so it changes nothing.
- **N4. Borders:** the 75 pairs of touching areas (section 5). The older 71 pairs are reported too.
- **N5. Known weakness:** today's language areas are used for all periods, and the model may place past people partly by land and water. *Checked since: it does (section 6). So this score is not independent of terrain.*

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

## 2. Shared states: the scores
![How often neighbouring areas were in the same state](studyC/results/border_states.png)

*State borders: [Cliopatria v0.2.2](https://zenodo.org/records/24518977) (Bennett and others 2025, CC BY 4.0), overlaid on our language areas. Scores: `studyC/results/border_states.csv`.*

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

**These have not been compared with any word map yet** (rule 2).

**What the source cannot tell us**
1. **Nothing before about 500 BCE.** That is the very period in which a second migration would have arrived. State borders can price the *later* spread of words, not the first settlement.
2. **500-200 BCE is empty of information.** Almost the only recorded state is the Maurya empire, so every known border scores near 1.
3. **Many regional states are missing.** Not in the file by name: Ahom, Mewar, Marwar, Amber (Jaipur), the Gujarat, Malwa and Khandesh sultanates, Gajapati, the Kalachuris, Garhwal, the Gond kingdoms and Koch. Large empires are recorded better than small kingdoms. So the scores lean towards "same state", most of all for 700-1525.
4. **The missing states are mostly around Rajasthan, Gujarat, Malwa, Odisha and Assam,** so the gap is not even across the map. It must not be read as those areas being joined or separate.
5. **Today's language areas** are used for all periods.

**Checks.** All 399 scores were computed again by drawing random pairs of points: largest difference 0.006. The list of missing states is a name search (`results/border_states_check.txt`); a state could be there under another name.

## 3. Terrain: the scores
![Quickest walking routes](studyC/results/border_terrain.png)

*Heights: [ETOPO 2022](https://www.ncei.noaa.gov/products/etopo-global-relief-model) (NOAA). Scores: `studyC/results/border_terrain.csv`.*

- **Walking hours** (first score of T3) run from 16 (Haryanvi-Hindi) to 194 (Marathi-Chhattisgarhi). They are almost pure distance: rank correlation with straight-line walking time 0.999.
- **"Slower than flat ground"** (second score) **tells us almost nothing.** It is 1.000 or 1.001 for 56 of the 71 borders, and at most 1.07.
- **T5.** *Added after seeing that.* Delay against a map with no hills and no sea, so that detours count too. Above 5% for only six borders: Gujarati-Marathi 13%, Kashmiri-Garhwali 10%, Garhwali-Kumaoni, Dogri-Garhwali and Dogri-Kashmiri 7%, Kumaoni-Nepali 6%.

**Why so little?**
1. **The heights are too smooth.** Averaged over 2 km, a steep valley side becomes a gentle slope. Kashmiri-Garhwali is delayed 10% at 2 km, 5% at 4 km and 1% at 7 km, so finer data would show more, but only in the mountains.
2. **A walker goes round hills.** The Vindhyas and Satpuras have gaps, and the route finds them.
3. **Slope was not the main obstacle in central India.** Forest, desert, rivers in flood and empty country were **[general knowledge, no source yet]**. None of these is in this score.
4. **Boats are left out.** The largest delay is the walk around the Gulf of Khambhat, which people crossed by sea. For Gujarati-Marathi this score is probably wrong.

**What can be said:** distance and slope, measured this way, cannot be what makes the borders round the middle hard. *The distance half was already known: `14` section 1 compared distance with the word maps before these rules existed.* Mountains may still matter for about a dozen northern borders.

**Checks.** All 142 routes were walked again step by step (same times). A separate search found the same quickest times for six hilly borders in both directions. Made-up flat land gives the time expected by formula.

## 4. Would 3D distance be better? (Siddhant's question)
**The idea:** measure distance over the surface of the land, not on a flat map.

**As a length, it changes almost nothing.** Over the 71 borders the 3D line is longer than the flat one by 0.004% in the middle case and 0.9% at most (Kumaoni-Nepali). The order of the borders stays the same (rank correlation 0.9999).

**Why:** height differences are tiny next to horizontal ones. What slope costs a walker is time and effort, not length.

| Slope | Extra length in 3D | Extra walking time |
|---|---|---|
| 5% | 0.1% | 2% |
| 10% | 0.5% | 21% |
| 20% | 2% | 72% |
| 30% | 4% | 144% |

3D length also has no fixed value. Like a coastline, it grows with finer maps: 0.12% extra with a height every 15 km, 0.88% with one every 2 km.

**The useful form of the idea is total climb,** adding up all the uphill metres. **T6.** *Added 2026-12-25, not compared with any word map.* Climb on the quickest route, metres per 100 km:

| Border | Climb per 100 km |
|---|---|
| Kashmiri-Garhwali | 2,446 |
| Garhwali-Kumaoni | 2,236 |
| Marathi-Konkani | 1,070 |
| Magahi-Sadri | 451 |
| Marathi-Nimadi | 396 |
| Odia-Chhattisgarhi | 322 |
| Middle of all 71 | 189 |
| Braj-Kannauji | 51 |

Unlike walking time, this does see the Ghats, the Satpuras and the Chota Nagpur edge. It also depends on how fine the map is, so only the comparison between borders counts. Scores: `studyC/results/border_3d.csv`.

## 5. One point per language is too crude
**Found while checking the 3D idea.** Every language has been one point on the map. The median point lies 79 km from the middle of its language's area. Marathi is 252 km off (its point is Pune) and Marwari 213 km. Marwari-Dhundari is 96 km between points, but 388 km between average places in the two areas.

**It matters because neighbours were chosen from those points.** Compared with areas that really touch:
- **14 links were missing:** Sindhi-Lahnda, Marathi-Bagheli, Bengali-Nepali, Maithili-Sadri, Magahi-Chhattisgarhi, Bhojpuri-Chhattisgarhi, Bhojpuri-Bundeli, Awadhi-Bundeli, Bagheli-Nimadi, Bundeli-Dhundari, Braj-Haryanvi, Kannauji-Nepali, Haryanvi-Dogri, Hindi-Dogri.
- **10 links join areas that do not touch,** such as Kashmiri-Garhwali and Braj-Malvi.

What this does to the odds is in `14` section 1. **From now on both networks are reported.** The areas are approximate and modern, and the word maps do not clearly prefer either network (list A fits slightly worse with areas, list C better).

**Distances and climbs in sections 3 and 4 have the same weakness.** They will be redone from people to people, not point to point, once population maps are in.

## 6. People: the scores, and why they are not a map of the past
![Borders that run through thinly settled land](studyC/results/border_people.png)

*Population: [HYDE 3.4](https://public.yoda.uu.nl/geo/UU01/BV65K3.html) (Klein Goldewijk, Utrecht University, CC BY 4.0), overlaid on our language areas. Scores: `studyC/results/border_people_areas.csv` (75 borders), `border_people.csv` (71).*

**HYDE does not map how people moved about inside India.** Up to 1600 it has one pattern, multiplied by a different total each year. In 78% of the squares in our areas, 1000 BCE is exactly 0.282 times 1600. The rest have the ratio of another present-day country (Pakistan and Bangladesh 0.157, Nepal 0.32). So Bihar has the same share of India's people before the first cities of the Ganges plain as under the Mughals.

- **The authors say so in part:** [they keep today's administrative units for all years](https://essd.copernicus.org/articles/9/927/2017/) and place early people by soil, slope and distance to water. (Read for version 3.2; version 3.4 was tested here.)
- **N6.** *Added after seeing this.* Rule N2 is withdrawn: there are not eight periods of evidence. Each border gets **one** score from HYDE, the 1600 map, for all periods up to 1750. The 1800 map is used for 1750-1900 only. The year-500 file has the same pattern: 0.694 times 1600 in 78% of squares, 0.369 in 16% (Pakistan and Bangladesh) and 0.494 in 5% (Nepal).
- **Pull is dropped before 1750.** It would only say which area is large and fertile, not where the centres of an age were.

**What is left, as one map of where the land feeds many people:**

| Border | People on the border, against its two areas |
|---|---|
| Sindhi-Gujarati | 0.18 |
| Bhojpuri-Chhattisgarhi | 0.29 |
| Magahi-Chhattisgarhi | 0.30 |
| Sindhi-Kutchi | 0.43 |
| Sindhi-Marwari | 0.49 |
| Bengali-Assamese | 0.51 |
| Gujarati-Marwari | 0.53 |

- **It sees barriers that slope missed:** the Rann of Kutch, the Thar desert and the hills north of Chhattisgarh. It is nearly unrelated to climb (rank correlation 0.13).
- **Most borders are not empty.** 19 of 75 fall below 0.8, and 38 are more thickly settled than the areas they divide.
- **Nearness is mostly the size and distance of the areas** (rank correlation with average distance -0.95), so it adds little.

**Checks.** World totals match HYDE's published ones. Nearness was found again by drawing 400,000 random pairs of people for 98 border-years (largest difference 0.0004), and the empty-border score with separate code (largest difference 0.0005). *Not compared with any word map.*

## 7. The test on late words: the scores fail
*Run 2026-12-25 by rules L1-L9. 34 Persian, Arabic and Turkic loans, 75 borders. Gains are powers of ten: 1.0 means the maps become ten times more probable.*

| Predictor | Gain | Beats invented sets (three kinds of world, 200 each) | Passed? |
|---|---|---|---|
| All four scores | 0.68 | 55%, 50%, 37% | **no** |
| Same state | 0.37 | 82%, 80%, 69% | no |
| Distance | 0.01 | 16%, 18%, 14% | no |
| Climb | 0.47 | 86%, 85%, 89% | no |
| Empty border | 0.08 | 50%, 44%, 37% | no |

- **So the scores are not used**, as agreed beforehand. Climb and shared states point the expected way, but chance does as well about one time in seven for climb, and one in three to five for shared states.
- **This does not show that mountains and states never mattered.** With 34 words the test finds an effect planted on purpose only 26% of the time. The scores are unproven, not refuted.
- **Loans may also be a poor guide to neighbour-to-neighbour spread.** Many came through courts, officials and towns, not across the village border.

## 8. Late words draw the middle too
![Share of the late loans in each language](studyC/results/late_words_map.png)

| Predictor | Words | Gain | Beats invented sets |
|---|---|---|---|
| Wall round the middle | all 34 | 0.92 | 100%, 100%, 100% |
| | Grierson's 12 | 0.49 | 98%, 99%, 98% |
| | Grierson's 5 whose meaning is not in List A | 0.33 | 99%, 98.5%, 99.5% |
| | modern words, surveyed languages only | 0.00 | 48%, 51%, 52% |
| Borders learnt from List A | all 34 | 2.20 | 100%, 100%, 100% |
| | Grierson's 12 | 0.59 | 98%, 96%, 98% |
| | modern words, surveyed languages only | 0.30 | 97%, 98%, 98.5% |

- **The loans have the same shape as the old words.** The middle has 46% of them, the edges 21%. In Grierson alone it is 38% against 24%.
- **They cannot come from an early migration.** So something after 1000 CE was able to draw this shape without one. Courts and administration in the north are the obvious guess, but in Grierson's words the peak is Magahi (92%), not Delhi, so the centre is not identified.
- **How far to trust it.** The modern words look stronger than they are: all ten dictionary-sourced languages are edge languages, and dictionaries prefer native words. Without them the wall adds nothing, though only five edge languages are left. The clean evidence is Grierson's 12 words.
- **Checks.** Separate code finds the wall with a grid of weights. Counting only how often neighbours differ, with no spread model, gives 8.4 points more difference across the wall (95% bar: 3 to 4 points). The real middle beats 99% of 300 random groups of 16 languages. No single language carries it: leaving out one at a time, Grierson's gain falls to 0.31 at worst (without Nepali), which is right at the 95% bar.

## 9. What this does to the odds
**The odds for two migrations can be fooled.** *This control was added after seeing the results above.* Late loans should score low for two. They do not:

| Late words | Borders from List A | Borders all equal |
|---|---|---|
| All 34 | **x5,500** | x391,000 |
| Modern, surveyed languages only (21 words) | **x26.5** | x71 |
| Grierson's 12 | x0.62 | x0.76 |

- **Plain spread between neighbours does not do this.** In 100 invented one-migration worlds of the 34 words, the highest odds are x5.9. For the 21 surveyed ones, one world of 100 goes higher (x42).
- **Mixed sources are part of it, not all of it.** Taking out the dictionary languages cuts the modern words from x1,830 to x26.5, still above 20.
- **Grierson's 12 stay quiet, but they are too few to tell.** Twenty random sets of 12 words from List A give a median of about x1.5.
- **So x118 and x111 in `14` are not evidence for a second migration.** Late words that no migration carried score as high. They rule out plain spread between neighbours. They do not separate a second migration from a strong centre.

**Third reading (rule L9): borders learnt from the late words only.** List A x7,030, A + S x22,600, List C x10,900,000. No invented one-migration world comes near (List A: highest x59 of 100 if the late words met the same borders, x644 of 100 if they met others). By the control above, this has the same double meaning.

## 10. Next
1. **Build the strong-centre story into the model** as a third rival: words flow out from a centre more easily than in. The late loans set how strong a centre can be. Then ask whether the old words need more than that.
2. **Use age.** A centre after 1000 CE cannot explain a middle that is already there in older texts. Dated first records of the List A forms are what separates the two stories.
3. **Where the centres were.** Needs dated evidence. Candidate: the [city populations of Reba and others 2016](https://www.nature.com/articles/sdata201634), 1,599 cities worldwide. How many are in India is not yet checked. Excavated sites and radiocarbon dates (p3k14c) show where people lived before writing, but dig coverage is uneven. KK10 is no way round HYDE's problem, since it too seems to start from population figures by modern territory (from a search summary; the paper itself was not read). *Suggested by Gemini through Siddhant.*
4. Later: one cost map instead of separate scores, and the missing states from a printed atlas. More late words would make the test in section 7 stronger.

**Files.** `studyC/code/`: `border_states.py`, `border_states_check.py`, `border_states_map.py`, `border_terrain.py`, `border_terrain_check.py`, `border_terrain_map.py`, `border_3d.py`, `graph_areas.py`, `border_people.py`, `border_people_check.py`, `border_people_map.py`, `late_words.py`, `late_words_map.py`, `border_late.py`, `border_late_check.py`, `border_late_odds.py`, `border_late_control.py`. The downloaded files stay in `studyC/data/` and are not uploaded.
