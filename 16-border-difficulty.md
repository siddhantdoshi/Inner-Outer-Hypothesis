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

## 4. Next
1. **Where people lived.** Words travel through people, so thinly settled land is a better barrier than slope. HYDE 3.4 (Utrecht University) maps estimated population from 10,000 BCE on. It also shows the big centres. Before about 1800 it is a model, not a record. *Its site checks for robots, so it must be downloaded by hand.*
2. Fill the missing states from a printed historical atlas, by fixed rules, or leave 700-1525 out.
3. Test all scores on words known to have spread late. Only then compare them with the wall round the middle (`14`).

**Files.** `studyC/code/`: `border_states.py`, `border_states_check.py`, `border_states_map.py`, `border_terrain.py`, `border_terrain_check.py`, `border_terrain_map.py`. The downloaded files stay in `studyC/data/` and are not uploaded.
