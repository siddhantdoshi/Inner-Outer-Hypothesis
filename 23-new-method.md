# The new method for question 3, and its trial on invented histories

*28 December 2026, extended 1 January 2027.* **The result is in [note 25](25-result.md): can't tell, 1.0 to 1.** *This note is about the method. Everything up to "The second version" describes the trial on invented histories, before any real run.*

## In short
**The question:** can today's word maps tell one migration from two?

**The method:** invent many thousands of word histories with a known answer, half with one migration and half with two. A small neural network learns what tells them apart. Then we ask it about the real maps.

**What the trial shows**
- **It rarely sees a second migration that isn't there.** On ordinary one-migration histories it reaches 20 to 1 for two in 0.3% of cases (3 of 1,012).
- **Its odds can be taken at their word.** Where it said over 20 to 1, two migrations were true in 98% of cases (range 96 to 99.5%).
- **It often can't tell.** If a second migration marked half to two thirds of the words, it reaches 20 to 1 in 28% of cases.
- **It can't tell an old split from a later burst of new words in the middle.** Both leave nearly the same line. **Even a 5% chance of such a burst weakens a reading worth 79 to 1 on average to 13 to 1.** So a strong result would show a line, and history has to say what made it.

## The idea
**Every word a language uses was either made there or copied from a neighbour.** So any word can be traced back in time, from copy to copy.

**One or two migrations is a question about the start.**
- *One migration:* at the start everyone has the same word, apart from local dialect differences.
- *Two migrations:* for some share $\theta$ of the meanings, languages inside some region start with a different word from those outside. The same local differences are allowed.

**A strong centre and dense population are in both stories.** Neither counts as a sign of two.

## How the histories are invented
In a unit of time language $i$ makes a new word at rate 1, and copies the word of language $j$ at rate

$$C_{ij} = J_{ij}\, a_j, \qquad a_j = \left(\frac{\text{people}_j}{\text{typical}}\right)^{d} (1 + k\, c_j)$$

| Symbol | Meaning |
|---|---|
| $J_{ij}$ | ease of crossing the border between $i$ and $j$; the same both ways, and small or zero if they don't touch |
| $a_j$ | how much language $j$ is copied: grows with its population and with its nearness $c_j$ to a centre of power |
| $d,\ k$ | strength of population and of centres |

**Everything we don't know is varied at random,** in the same way for both stories:
- **Borders:** how easy each is, how much that shifts between three eras, whether they are easier near a centre, hard walls, languages that are cut off
- **Centres:** where they lie, in the middle or at the edges, and how strong they are
- **Speed of change:** of words, of languages, of the edges, and how much slower the test words are than the border words
- **The start:** small groups that already differed, and patchy maps
- **Answers:** second words for the same thing, and one-off answers
- **Loans from outside** that we failed to spot: usually under 10% of the words, never over 30%

**Only histories that look like the real data are kept.** Their border words must agree with ours on 12 figures, such as how often neighbours share a word (67%) and far-apart languages do (41%), and how many different words a meaning has (7.8). For the histories used to judge the method, about 1 draw in 900 passes. They also have the same gaps as our data.

**A wider check:** we compared 14 figures of the real border words with the invented ones. All 4 that were never matched on purpose lie where 90% of the invented ones do, and so do 9 of the 10 that were. The exception: real meanings differ from each other slightly more than invented ones. No test word was used for any of this.

## How a map is judged
**The network sees one number for each pair of languages:** how often they share a word, once for the 93 border meanings and once for the 59 test meanings ([note 22](22-word-sets-and-rates.md)). It also sees, for 160 possible lines, how much more alike languages are within the sides than across, beyond what distance explains. It never saw a real word map or a published grouping.

**It learnt from 152,000 histories** and was judged on 2,027 others.

**It answers with odds.** They hold for equal starting belief in both stories, and for shares $\theta$ spread evenly from 0.1 to 0.9.

**Is this still our mathematical model?** Yes. The copying model makes every history. The network only replaces the last step, turning a map into odds.

**Could our equation do the job alone?** The equation at the end of this note can also be fitted to a map directly. We tried both on 1,500 of the held-back histories, with the same bar for each: 5% of one-migration histories pass.

| Second migration marked… | Found by the equation | Found by the network | Both together |
|---|---|---|---|
| 10–30% of the words | 5% | 16% | 16% |
| 30–50% | 10% | 34% | 34% |
| 50–70% | 16% | 56% | 56% |
| 70–90% | 22% | 62% | 62% |

- **The equation is right about ordinary copying, but knows nothing of loans, one-off answers or old dialects.** Whatever it can't explain looks to it like an old line. Taken literally, its odds pass 20 to 1 for two in 99.7% of *one*-migration histories.
- **It adds nothing to the network.** So the network gives the result, and the equation explains how lines fade.

## What to expect from the real run
| If the truth is… | Over 20 to 1 for two | 3 to 20 for two | Can't tell | Over 3 to 1 for one |
|---|---|---|---|---|
| One migration | 0.3% | 1% | 76% | 22% |
| Two, marking 10–30% of the words | 3% | 6% | 80% | 10% |
| Two, marking 30–50% | 12% | 14% | 72% | 2% |
| Two, marking 50–70% | 28% | 17% | 54% | 1% |
| Two, marking 70–90% | 32% | 20% | 47% | 1% |

- **The most likely outcome is "can't tell", whichever story is true.**
- **Strong odds for *one* are almost impossible.** Only 1% of one-migration histories reach 20 to 1, because a weak second migration looks the same as none. So a "can't tell" is not evidence for one.
- **Between 3 and 20 to 1 it is slightly too careful:** it said 85% on average, and 92% were two.
- **More histories would still help a little.** Each doubling added about one point to how often it picks the right story: 66, 67, 68 and now 70%. The next doubling would take well over an hour of computing.

## Stress test
Each case breaks one assumption, usually more severely than anything in the training. There were 100 histories of each kind per case, and second migrations marked 30 to 70% of the words. With so few, 0% can really be up to 4%, 1% up to 5%, and 18% can be 11 to 27%. These histories had to match the real border words only loosely, because strange cases rarely match closely.

| Case | One migration called two, at 20 to 1 | Two migrations found, at 20 to 1 |
|---|---|---|
| Nothing broken | 0% | 26% |
| Test words change much faster | 1% | 18% |
| Test words change much more slowly | 0% | 41% |
| Very strong dialect differences at the start | 0% | 0% |
| Very patchy maps at the start | 1% | 28% |
| Edges that change much more slowly | 1% | 36% |
| Edges that change faster | 0% | 13% |
| Very hard wall round a region | 0% | 33% |
| Very strong centre | 0% | 10% |
| Four languages moved | 3% | 13% |
| A line round the middle, as in Inner–Outer | 1% | 35% |
| A line of an odd shape (also in the training) | 1% | 12% |
| Most answers hold two words | 0% | 23% |
| **Direct sea trade between all coastal languages** | **6%** | 28% |
| **Unspotted loans in three quarters of the words** | **18%** | 41% |
| **A later burst of new words over the middle** | **18%** | 45% |

- **A strong centre, hard borders and old words kept at the edges fooled it in 0 or 1 of 100 cases.** These were the rivals we worried about most.
- **Three things can fool it, and perhaps a fourth:** languages that moved (3 of 100). Loans can be ruled out from word origins. The others need history (below).
- **A very strong centre hides second migrations.** It finds 10% of them instead of 26%, so "can't tell" would mean even less there.

## An old split or a later burst?
**We tested directly whether the maps can tell them apart.** An old line should have faded more in fast words than in slow ones, and a late burst should not. In these histories bursts were equally common in both stories, and each network learnt from 13,000.

| Network | One migration and a burst: called two, at 20 to 1 | Two migrations, no burst: found, at 20 to 1 |
|---|---|---|
| Never shown bursts | 24% (early burst) to 48% (late or strong) | 18% |
| Taught about them | 0 to 0.8% | **0%** |

**Once a network expects such bursts, almost no map takes it to 20 to 1.** It does learn something: against late bursts it still ranks old splits higher. But it is never sure. An auditor's networks taught on 6,000 to 24,000 histories did the same.

**So the odds depend on how likely a burst is, and only history can say that.** We use the network that was not taught about bursts, and always print this table beside its odds:

| Chance of a burst over the middle | What "over 20 to 1 for two" is worth on average | What "3 to 20" is worth |
|---|---|---|
| None | 79 to 1 | 7 to 1 |
| 1% | 39 to 1 | 7 to 1 |
| **5%** | **13 to 1** | 5 to 1 |
| 10% | 7 to 1 | 4 to 1 |
| 25% | 3 to 1 | 3 to 1 |
| 50% | 2 to 1 | 2 to 1 |

"Burst" here means a wave of new words that covered 8 to 18 languages round the middle, or a region of another shape, and replaced 10 to 90% of the words. It comes from 5,000 histories, so the first row is uncertain (43 to 310). **The bar of 20 to 1 is met only if the chance of a burst is below about 3%.**

## Where the line runs, and which words carry it
**A second network says where the line runs.** It learnt from 70,000 two-migration histories, and gives for each pair of languages the chance that they were on different sides. Those chances are honest too.

| Two-migration histories | Languages on the right side | A line drawn at random |
|---|---|---|
| All | 79% | 65% |
| **Where the odds pass 20 to 1** | **93%** (at least 77% in nine cases out of ten) | 64% |
| Where the odds stay under 3 to 1 | 75% | 65% |

- **So a line is worth comparing with old kingdoms only if the odds are high.** Below that it is little better than a guess.
- **Which words carry the line is much harder to say.** When 60% of the words carried it, 80% of our ten best guesses did. Knowing the true line hardly helps, because a single word map holds too little information. That is why the origins of *all* test words must be checked, not only those of a chosen few.

## What hides a second migration
24,000 histories were held back and split into the lowest and highest third of each setting. "Found" means past the bar that 5% of one-migration histories pass, for second migrations that marked over 30% of the words.

| Setting | Found in the lowest third | Found in the highest third |
|---|---|---|
| **Local differences that already existed at the start** | **70%** | **30%** |
| How unequal words are in speed of change | 40% | 71% |
| Time passed, counted in word changes | 65% | 48% |
| Speed of the test words | 65% | 48% |
| Everything else: strength of the centre, borders, loans, slow edges, patchy start | 54–59% | 55–60% |

- **Old dialect differences hide a line best,** because they fill the start with other lines.
- **A few very slow words help a lot.** They keep an old line when the rest have lost it.
- **A strong centre barely matters** within the range taught. A far stronger one does (see the stress test).

## What would make the answer more conclusive?
*Added 29 December 2026, after the method was frozen. Invented histories only (`history_gains.py`). Not yet checked by an independent auditor. The frozen method is unchanged.*

**Ancient texts help far more than anything else we tried, but they answer a narrower question:** was the line already there by Ashoka's time?

Smaller networks were taught on about 30,000 histories per column, so compare the rows with each other, not with the tables above. The first three columns show how often a history gets a clear answer on one or two migrations, over 20 to 1 either way. The last shows how often a strong old line, marking over half the words, is recognised as older than about 330 BCE at 20 to 1.

| What the network sees | No burst | Bursts after 330 BCE | Some bursts before 330 BCE | **Old line recognised as old** |
|---|---|---|---|---|
| As now: today's words | 8% | 1% | 0% | 1% |
| Four times as many test words | 13% | 2% | 1% | 3% |
| Slow and fast words judged apart, rough rates | 9% | 1% | 0% | 1% |
| Medieval texts (about 1400 CE), 11 languages | 10% | 2% | 0% | 1% |
| Ancient texts, 3 places, thin and partly copied | – | – | 1% | **20%** |
| Ancient texts, 3 places | 9% | 9% | 1% | **32%** |
| Ancient texts, 6 places | 9% | 14% | 2% | **40%** |
| Medieval and ancient texts | 13% | 15% | 3% | **45%** |

- **False alarms stay low.** A line younger than 330 BCE, or none, is called old at 20 to 1 in under 1% of cases.
- **"Thin" is what Ashoka's inscriptions alone offer:** about 10% of our 152 meanings at each of the best-covered sites, with 40% of the words assumed to be taken over from the eastern original. The other ancient rows assume 30%, which would need Pali and the Prakrits, with their home regions known.
- **Ashoka has no secure local witness for the middle.** There are many inscriptions there, but they are usually classed with the eastern court language ([Ashokan Prakrit](https://en.wikipedia.org/wiki/Ashokan_Prakrit)). Some may be mixed: Rupnath, Gujarra and Panguraria in Madhya Pradesh, and Bairat in Rajasthan, mostly keep *r* where the court language has *l*. So do Sahasram in Bihar and the southern sites, so this need not be local speech. If the middle has no witness, that matters a great deal:

| Strong old line recognised as old | North-west, west and east not all on one side (455 histories) | All three on one side, Braj on the other (90) |
|---|---|---|
| Ashoka alone, thin and partly copied | 24% | **3%** |
| Three places, fuller | 35% | **11%** |
| Six places, one of them in the middle (Braj) | 40% | 41% |

  So for a line round the middle, Ashoka alone is close to useless. What is needed is a datable source for the middle's own speech (`history_witness.py`).
- **No text of 330 BCE can say who made an older line.** A second migration and a burst in Vedic times look alike. In the third column one history in eight has such an early burst, and clear answers nearly vanish.

**So question 3 is best split in two.** *Was the line there by Ashoka's time?* Words can answer that. *Did a second migration make it?* That needs evidence from outside these maps ([note 19](19-other-evidence.md)).

## Rules for the real run, fixed in advance
1. **Data.** The 93 border and 59 test meanings of note `22`, with the corrected groupings of note `21`. Two languages share a meaning if any of their words for it match.
2. **Word origins first.** The origin of the words for all 59 test meanings is checked before the run, so nobody knows which words help which story. Late loans count as unknown.
3. **Are we inside what was tested?** The 12 figures are worked out for the test words too, and compared with the 2,027 histories the method was judged on. If two or more fall outside the middle 99%, no odds are reported. Genuine histories fail this 3% of the time, equally for both stories.
4. **One number.** The average of the ten frozen networks. Its range comes from leaving out a tenth of the test meanings at a time.
5. **Even starting belief, and a bar of 20 to 1 both ways.** Over 20 supports, 3 to 20 leans, less than 3 can't tell. That gives five readings, from "supports one" to "supports two".
6. **When to step down.** The reading moves one step towards "can't tell", whichever story it favours, if any of these holds:
   - three or more of the ten leave-outs fall in a weaker reading
   - two more sets of networks, taught afresh, don't both give the same reading
   - leaving out some single language takes the odds below 3 to 1. For this, new networks are taught without that language's pairs

   So a strong reading will be a little rarer than the table of expectations says.
7. **What the readings may be called.** Both assume no later burst, no widespread sea trade, and unspotted loans in at most 30% of the words.
   - *Supports two:* "there is a line that ordinary spread does not explain".
   - *Supports one:* "ordinary spread is enough". A second migration that marked few words, or whose trace has faded, stays possible.
8. **Reported beside it, without changing it.** Endings and grammar (18 meanings). Late loans scored as if they were test words, to show how much a real late wave looks like an old line here. The table for the chance of a burst.
9. **No changes afterwards.** Anything tried later is reported beside this result, not instead of it.

**The method is frozen.** File fingerprints (SHA-256, first 16 characters): odds `7b206450a14c55ac`, line `f66abd1c38a5f0fb`. The code is `history_frozen.py` and `history_where.py` in `studyC/code`. It rebuilds the method closely but not digit for digit, because the first batch of histories was drawn with an earlier setting for loans.

## The second version, and how both are run
**Why a second version?** You pointed out that the invented histories were too tidy. The second set has lines of any shape, kingdoms that come and go, and later bursts of new words at any date.

**What we learnt about the frozen version**
- **Kingdoms don't fool it.** It called one migration two at 20 to 1 in at most 0.5% of cases, even with real dated states or a strong, long-lived kingdom round the middle (`results/v2_stress.csv`; no bursts in this test).
- **Odd shapes hide a migration.** Along the coast it found 0.5% of real ones, against 21% for the usual shapes.
- **It can't tell a burst from a split.** With only a later burst it still says "two" at 20 to 1 in 8% of cases. With neither, 0.5%.

**The second version asks separate questions of the same words:** (A) was there an old split, (B) was there a later burst, and (C) is there a line of either kind, beyond ordinary spread, centres and kingdoms?

*An audit rejected its first form, before any real word was scored: it had been taught and judged only on settings that suited all four stories at once. It was rebuilt with settings drawn separately for each history.*

Judged on 1,200 new histories, 300 of each kind, "yes" at 20 to 1:

| What really happened | A. Old split? | B. Later burst? | C. Any line? |
|---|---|---|---|
| Neither | 0% | 0% | **0.7%** |
| Burst only | 0% | 0% | 11% |
| Split only | 0% | 0% | 12% |
| Both | 0% | 0% | 19% |

- **A and B can't be settled from today's words,** whatever the real data say. C is the question words can sometimes answer, and history then has to date the line.
- **Strong centres and kingdoms seldom fool it.** In eleven tests with no line, it passed 20 to 1 in at most 1% of cases, and 3 to 1 in 1% to 8%.
- **It doesn't replace the frozen version,** which is a little better at telling a line from no line when there was no burst (`studyC/results/two_stress.csv`).
- **Frozen on 1 January 2027.** Fingerprint: `69c1c21f61a1467c` (`data/two_net_today.pt`).

**Rules for the run, fixed on 1 January 2027 before any test word was scored**
1. Both versions follow the nine rules above, with six networks in the second version instead of ten. The five readings become "supports yes" to "supports no" for each question.
2. The frozen version's reading comes first. The second version is reported beside it and can't replace it.
3. **A frozen "two" means "there is a line"**, never "two migrations" by itself.
4. The main run leaves out loans and book-Sanskrit words where both readers agreed (note `24`), and mends four words that had been entered twice under one spelling. It is repeated with stricter removal, with no removal, and with no mending.
5. Before the run, the whole procedure is rehearsed on invented histories with known answers (`real_run.py rehearse`).

**Rehearsal on 200 invented histories,** with all the checks in place (`studyC/results/real_rehearsal.csv`):

| | No line of any kind (75 histories) | A line, old or from a burst (125) |
|---|---|---|
| Frozen: supports or leans "line" | 0 | 25 |
| Frozen: can't tell | 65 | 99 |
| Frozen: leans "no line" | 10 | 1 |

So "can't tell" was the usual ending, whatever had happened. The second version's question C gave 1 wrong lean in 22 histories without a line, and 24 right answers in 78 with one.

**A second auditor checked the run script** before the run and found nothing that favours either answer. Fixed on its advice: odds are now withheld when rule 3 fails; and for the late loans in rule 8, two languages agree only if both have the loan, and count as unknown if neither has.

**Separate shares for each class of word** were planned but not built: the second class has only 18 endings and phrases, too few to judge on their own. They are scored beside the main result, as rule 8 says.

## The real run on 1 January 2027: stopped, no odds
**Rule 3 stopped it.** The real slow words lie outside what the method had been tested on, for both versions and all four ways of cleaning the words. So no odds were worked out, and nobody has seen any (`studyC/results/real_run.json`).

| | Real slow words | Invented slow words: typical (middle 99%) |
|---|---|---|
| Neighbours share a word | 81% | 68% (57–79%) |
| Languages under 600 km apart, not neighbours | 81% | 65% (51–79%) |
| Different words per meaning | 4.7 | 7.5 (5.1–10.3) |
| Words found in one language only, per meaning | 2.3 | 4.9 (2.8–7.6) |

**The mistake was mine, in the invented histories.** Slow words were made slower at everything: at taking up brand-new words *and* at borrowing from neighbours. But how alike languages end up depends on the balance between the two, so slow words came out as varied as fast ones. Nobody noticed, because only the border words had been compared with real data.

**What is being changed, written before any score**
1. Slow words get their own balance between brand-new words and borrowing (5% to 120% of the fast words' balance), and their own rate of slips. Both matter about equally: new words alone raise the share of fitting draws from 0.5% to 6%, fewer slips alone to 4%, both together to 14%.
2. A history is kept only if its slow words also resemble the real ones on ten overall figures. They are the same for both stories. In a first trial, 80–90% of settings fit for each of the four kinds of history.
3. The two figures that compare middle with edge, or single out a language, are left out of this and were not looked at.
4. Both questions are taught afresh: the frozen version's ("one or two migrations?", assuming no burst) and the second version's A, B and C. Then they are judged, stress-tested, audited and frozen as before.
5. All the rules above stay, including rule 3. **The frozen version's own answer stays "no reading".** The new one is reported as a second attempt, not as the first.

**Does matching the overall figures throw away evidence?** Each history's story is fixed first, so if one story matched the real words more easily, that evidence would be lost. Your fork raised this. A first count found no preference, but it mixed histories with and without bursts. An auditor split them by question and found that an old split without a burst matches somewhat *more* easily than no line at all (about 1.3 times). Counted again with 8,000 settings, it is 1.1 to 1.2 times. The figures for every question are in note `25` and `studyC/results/slow_evidence.csv`.

**A third audit, before the freeze** (1 January 2027), found no error that would reverse a conclusion, and asked for these changes. All were made before any score:
- **A sealed check.** Rule 3 can hardly fail now, because the new histories were chosen to match ten of its twelve figures. So ten *other* properties of the slow words are compared too, such as how their agreement follows that of the border words. If two or more fall outside the middle 99%, no odds are reported. Some of these properties lean towards one story, so only "pass" or "stop" is ever shown (`sealed_check.py`).
- **Evidence from matching is shown beside each answer,** question by question. It isn't folded into the odds, because it depends on how widely the settings were drawn. If it would move a reading over a threshold, the report says so.
- **A new stress case.** In the real border words, languages that share a word often share its second word too (31% of cases, against at most 21% in the invented ones). Histories like that are now tested as well.
- **Endings and late loans** are labelled as outside what was tested.
- **The freeze covers more:** networks, judging histories, code and word lists all get fingerprints.

**How the reteached networks did,** on 1,200 new histories, 300 of each kind, before any real word was scored ("yes" at 20 to 1):

| What really happened | Frozen kind: two migrations? (assumes no burst) | C. Any line? |
|---|---|---|
| Neither | 0.7% | 0.7% |
| Burst only | 13% | 12% |
| Split only | 9% | 9% |
| Both | 19% | 19% |

- **A and B still can't be settled:** neither reached 20 to 1 in any history.
- **Centres, kingdoms, odd shapes and shared second words** don't fool it: with no line, it passed 20 to 1 in at most 0.7% of each of twelve stress cases.
- **Lines along the coast are still missed:** 0% found.
- **The sealed check** stops 1% to 5% of genuine histories, depending on the kind. It is only a partial safeguard: it stopped 62% of histories of the old, mistaken kind.
- *Tables:* `studyC/results/attempt2_judge.csv`, `attempt2_calibration.csv`, `attempt2_stress.csv`.

**A faster way to make the histories,** used for the judging set. Instead of playing out every word change, it starts from today's words and traces back only the changes they descend from. Your fork wrote it. It was compared with the old way on 260 settings and 1.5 million words, half of them stress cases: languages shared a word equally often, to within 0.0003 (`history_back.py`, `history_back_check.py`).

## If a line is found: what history has to rule out
**Evidence that owes nothing to our word maps has to say what could have made the line.** These rules are fixed before any real line is known.

| Rival | How it is vetted | What would rule it out |
|---|---|---|
| Loans from outside (Persian, Arabic, English) | The origin of the words, for every test meaning | Both words are native, with regular sound changes |
| Late burst of native words from the middle | Dated texts; known periods when one power, court or religious movement held the middle | The difference across the line is already found in texts older than the burst |
| Trade along the coast | Records of ports and sea routes | The outer side holds inland languages too |
| An old border that has since vanished | Early states, forests and other barriers | Nothing can, fully: early borders are mostly unrecorded |
| Old words simply kept at the edges | Dictionaries | The outer languages share *new* forms too |

1. **Freeze the line first.**
2. **List the candidates in advance,** each with its area and dates from historical sources. The middle has been held by many empires, so one that seems to fit is easy to find.
3. **What "fits" means.** Count the languages that the candidate's area and the line put on the same side. Do the same for 1,000 random lines of the same size, each time keeping the best score over the whole list of candidates. The real line's best candidate fits if it beats 95% of those. Testing candidates one by one would let some empire explain any line: with ten of them, 40% of the time.
4. **A candidate that fits doesn't disprove an old line.** It raises the chance of a burst, and the table above says what that does to the odds.
5. **If no candidate fits, the line is unexplained.** That is not proof of a migration. A burst nobody recorded can't be ruled out, just as a missing early word proves nothing.
6. **Only finds count in old texts.** The strongest would be a difference in Ashoka's inscriptions (about 250 BCE) that follows the line. It would rule out every burst after that date, but not an earlier one.

**What would earn the words "two migrations"?** All three of these:
- the reading supports two after the chance of a burst is counted
- a dated find puts the difference before the known bursts
- evidence from outside language, as proposed in [note 19](19-other-evidence.md), points to two arrivals rather than one group that split within India

With only the first two, the right words are "an old split".

**Borrowing between neighbouring Indian languages is not a rival.** It is what the border couplings describe.

**Gaps:** our set of state borders is blank before 500 BCE and misses many regional states. Trade routes are not collected yet.

## The equation for sharing a word
It helps to see how lines fade, and it was one of the methods tried. Let $A_{ij}$ be the chance that $i$ and $j$ have the same word, and $r_i = \sum_k C_{ik}$. Then

$$\frac{dA_{ij}}{dt} = -(2 + r_i + r_j)\, A_{ij} + \sum_k C_{ik} A_{kj} + \sum_k C_{jk} A_{ik}, \qquad A_{ii} = 1$$

A shared word is lost when either language changes its word, and gained when either copies from someone who shares it with the other. At the start

$$A_{ij}(0) = \begin{cases} 1 & \text{one migration} \\ 1 - \theta & \text{two, if } i \text{ and } j \text{ are on different sides of the line} \end{cases}$$

The equation is linear, so the two stories differ by a single term: $A^{\text{two}} = A^{\text{one}} - \theta B$, where $B$ is what is left of the old line today. Lines fade by themselves, sooner for fast words.

## How the method got here
Five rounds, each judged on histories it had not learnt from.

| Round | What was wrong | What changed |
|---|---|---|
| 1. Trace every word with the equation | It missed most second migrations | A network was tried |
| 2. First network | It called 73% of one-migration histories two when small groups already differed at the start | Many more conditions in the training |
| 3. Network taught on varied histories | The invented histories did not look like our real border words: 7 of 14 figures were off | – |
| 4. Every single word shown to the network | No gain | Dropped |
| 5. New generator, matched on 12 figures | **An independent auditor found that late loans never separated anyone.** Results from before the fix were withdrawn | Fixed; everything here comes from the corrected version |

After the fix, 13 checks that switch on one ingredient at a time all gave the answer known beforehand (`history_selftest.py`).

## Limits
- **"20 to 1" depends on what was invented.** Another mix of conditions would give somewhat different odds.
- **One correction is left out because it is small.** Two migrations match the real border words slightly more easily than one: 1.06 times as often (range 0.97 to 1.16), or 1.13 times with looser matching. Leaving it out favours one very slightly.
- **The overall level of agreement counts a little, and it depends on how fast we assume words change.** If all test words agreed 5 points less often, the odds for two would rise by 1.4 times. This hardly moves false alarms, but it matters for the other end: how many one-migration histories pass 3 to 1 for one ranges from 11 to 38%.
- **Several broken assumptions at once** were not tested on the final version.
- **The older design** ([PDF](20-dynamic-model.pdf)) described today's maps as an equilibrium with a fading push. This one replaces it.
