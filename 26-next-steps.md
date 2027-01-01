# Better evidence for question 3: plan and rules

*1 January 2027. The plan and the rules for step 1 were written and published before any of its results were seen.*

## In short
**We stopped before the final run, as the plan's own rule requires.** No evidence we could realistically add would give a clear answer often enough. The published answer to question 3 stays **"can't tell", 1.0 to 1** ([note 25](25-result.md)). This is not evidence for one migration or for two.

| Step | What we did | Outcome |
|---|---|---|
| **1** | Three cheap checks | **Grammar:** a weak pass. **Archaeology and genetics:** no usable dividing line, and neither can tell one arrival from two |
| **2** | Chose the route | Grammar alone, with no outside line. We rehearsed it before collecting anything |
| **3** | Collecting grammar items | Not done, because step 4 failed first |
| **4** | Rehearsed on invented histories | **At most 24% of real old splits got a clear, correct answer with grammar as we measured it. The mark was 33%** |
| **5** | Final run | **Not done. No real word was scored** |

**Judging each source alone was itself a weakness.** The three are combined in [note 28](28-combined-test.md), which also fell short.

**What would reopen it:** a nearly error-free line that owes nothing to our words, or ancient DNA from the plains between 2000 and 800 BCE.

**Why we looked for new kinds of evidence:** more words of the same kind would hardly help. In simulations, going from 152 to 632 raised clear answers only from 17% to 24%.

**The stopping rule,** fixed beforehand: stop if fewer than a third of real old splits get a clear, correct answer, or if false alarms reach 1%. A final run would have been reported beside the published result, never instead of it.

## Step 1A. Does grammar keep old splits as well as words do?
**Why ask.** Endings are often said to be the most lasting part of a language. If so, they should show an old split better than words. If an old split marks endings only half as often as words, adding them makes our test worse.

**Data.** Grierson's list of 1928 asks the same 168 items in Dravidian, Iranian and Munda languages. Their main branches are known.

**Rules**
- **G1. Branches, fixed now.** Kolami is left out of the second Dravidian split, and Ormuri out of the Iranian one, because their place is disputed.

| Family | One side | Other side |
|---|---|---|
| Dravidian | Kurukh, Malto, Brahui | all others |
| Dravidian without the north | Telugu, Gondi, Kui | Tamil, Irula, Malayalam, Kannada, Badaga, Kodagu, Kota, Toda, Tulu |
| Iranian | Persian, Balochi | Pashto, Ishkashimi, Munji, Sarikoli, Shughni, Wakhi, Yidgha |
| Munda | Santali, Mundari, Korku | Kharia, Juang, Sora, Gutob (Grierson's "Gadaba") |

- **G2. Every slot is used.** The grammar slots are listed in `studyC/code/grammar_slots.py`, not picked for being famous. Words are all the other items.
- **G3. Two readers sort the forms independently.** They don't know the purpose, the branches or which language is which: the languages are relabelled at random for every item. Loans from outside the family count as unknown.
- **G4. Measure.** For each item: how much more often two languages of the *same* branch agree than two of *different* branches. The score **R** is the average for grammar divided by the average for slow words, the kind our test relies on. All words are reported as well. The four splits count equally, and the 90% range comes from redrawing items.
- **G5. Verdict.** Grammar **fails** if R is below 0.6, or if the whole range is below 1. Otherwise it passes to step 3, and step 4 uses the measured speed and the measured share of items that a split marks.
- **Known weakness:** some of these branches were first recognised partly from grammar. That favours grammar, so a fail is more trustworthy than a pass.

### Result of 1A: a pass, but grammar isn't slow
**By rule G5 grammar passes, but weakly: R = 0.92.** R compares how clearly grammar and slow words show a known split: 1 means equally well, and 0.5 half as well. The range is 0.66 to 1.31 if items are treated as separate. It is **0.55 to 1.43** if whole verb and noun tables are (the auditor's fairer count, because endings in one table change together). **So we can't tell whether grammar is better or worse than slow words.**

| Known split | Kind of item | Agree inside a branch | Agree across | Gap |
|---|---|---|---|---|
| Dravidian: north against the rest | endings | 37% | 33% | 4 |
| | slow words | 64% | 47% | 17 |
| Dravidian: Telugu group against Tamil group | endings | 52% | 40% | 12 |
| | slow words | 71% | 61% | 11 |
| Iranian: west against east | endings | 47% | 38% | 9 |
| | slow words | 82% | 71% | 11 |
| Munda: north against south | endings | 43% | 22% | 22 |
| | slow words | 72% | 57% | 15 |

*Gap is in percentage points: the bigger, the more clearly that kind of item shows the split.*

- **Endings change roughly 1.5 to 4 times *faster* than slow words,** judging by how often languages of one branch still agree. The simulations that promised a large gain had assumed they change three times *slower*.
- **So a grammar item is probably worth about one more slow word,** not several. The 35 slots come from about 19 separate tables and words, so they count as 10 to 19 independent items.
- **It depends on the family and on one doubtful call.** Without Munda, R falls to 0.63. Without the northern Dravidian split it rises to 1.13. If two Munda plural markers (*-ko, -ki*) are one and the same, it is 0.72, with a range of 0.47 to 1.15.
- **The blind sorters agreed** on 91% to 99% of pairs. Each felt surer about words (80% to 90%) than about endings (65% to 75%).
- *Tables:* `studyC/results/grammar_keeps.csv`. *Check on planted answers:* `studyC/code/grammar_keeps_check.py`.

## Step 1B. What does archaeology show?
**Two uses:** as evidence in its own right, and as the source of a line that owes nothing to our words.

- **A1. Every culture counts.** All those listed in note [19](19-other-evidence.md) are recorded, plus any the researchers add, whether or not they suit either story.
- **A2. Two researchers work separately,** without access to our word maps, results or languages. Each says, for 31 *places*, whether a culture was present, absent or unexplored, with a source.
- **A3. A culture can give a line only if** (a) it began between 2000 and 800 BCE; (b) a published, independent argument ties it to newcomers, not just to a pottery style; (c) both researchers agree on at least 27 of the 31 places; and (d) at least 4 places lie on each side.
- **A4. At most three lines are kept,** ranked by the strength of (b) before any word is compared with them. Lines drawn by linguists are not used, because they came from language.
- **A5. As evidence in its own right,** each finding is marked as favouring one arrival, two, or neither, with its strength and the best counter-argument. No odds are made up for it.

### Result of 1B: no line, and no verdict on one or two
**No culture gives a usable line.** Each fails rule A3(b): nothing but pottery, weak finds or the Vedic texts ties it to newcomers. Coverage is thin as well. Painted Grey Ware, the best, could place only 20 of the 31 languages on a side.

*Corrected after the audit:* this note first said the cultures fail rule A3(c), agreement on 27 places. As the rule was written, shared answers of "unexplored" count as agreement, and then Painted Grey Ware just passes with 27. So do Ochre-Coloured Pottery (29) and Malwa (28). The reason to reject them is (b).

| Culture | Places both researchers put on the same side (of 31) | Present | Absent |
|---|---|---|---|
| Painted Grey Ware | 20 | 13 | 7 |
| Neolithic-chalcolithic of Bihar, Bengal and Odisha | 19 | 9 | 10 |
| Early Northern Black Polished Ware | 18 | 15 | 3 |
| Ochre-Coloured Pottery | 17 | 7 | 10 |
| Copper Hoards | 12 | 12 | 0 |
| Carts in burials | 5 | 2 | 3 |

**As evidence in its own right, archaeology can't tell one arrival from two.** Both researchers reached this separately.

| Story | Strength | Why |
|---|---|---|
| **People arrived** | strong, but from DNA, not from digging | Ancient DNA from Swat dates the mixing to about 1900–1500 BCE. Present-day DNA shows that it spread into the plains. This is the same evidence as in step 1C, so it counts once |
| **They came once** | not shown | An average date of mixing can't separate one wave from several |
| **They came twice** | weak to moderate | Parpola's case rests on the cart burials at Sinauli (one cemetery, no horse bones, loose dates), copper swords like one from Bactria, and a bull-cart from Daimabad |
| **Nobody new** | fits most digs in the plains, but refuted in the north-west | The DNA shows that people can arrive and leave little trace in pots |

- **Two well-known two-wave arguments don't count as independent evidence.** Allchin's starts from Grierson's and Hoernle's theories of the languages, and Parpola's is tied to the Vedic texts.
- **The known cultures don't look like a middle with a ring round it.** Painted Grey Ware is one block in the north. Around it lie several unrelated cultures.
- **Most entries are inferences.** About three quarters rest on distance or general knowledge, not on a source about that place. That is a further reason not to draw a line from them.
- *Files:* `studyC/results/archaeology_places_1.csv`, `_2.csv`, `archaeology_report_1.md`, `_2.md`, `archaeology_line_rule.csv`.

## Step 1C. What does genetics show?
- **N1. Published tables of groups only,** no individual genomes.
- **N2. Three questions, from note 19.** Does ancestry from the steppe fall off smoothly from the north-west, or jump? Did mixture happen in one pulse or two? Do the male lines (R1a) have different branches in different regions?
- **N3. Like with like.** Social groups differ more than regions do, so groups are compared within the same broad social position. If there are too few to do that, the result is "can't tell".
- **N4. Jump or slope.** Any jump is compared with the best jump found in 1,000 shuffled maps, since some jump always looks best. It counts at 1 in 20.
- **N5. A genetic line** may be used in step 4 only if it passes N4 and was drawn without our word maps.
- **N6. Power first.** If planted jumps of a realistic size are usually missed, "no jump" counts for nothing.

### Result of 1C: can't tell, and no line we trust
**No study we found tests one arrival against two, and the published figures fit both.**

| Finding | Leans towards | Why it isn't decisive |
|---|---|---|
| Most groups fit a mixture with one steppe source | one | Two arrivals of similar people would fit as well |
| Later steppe peoples are ruled out as main sources | one | That doesn't rule out two arrivals between 2000 and 800 BCE |
| A single pulse of mixing is rejected in 8 of 11 groups | two or more | The authors call the test only suggestive: it can't separate two pulses from gradual mixing, and covers more than steppe ancestry |
| At least three R1a founder lines | two or more | They probably came from one pool of people, and could have come together |
| No ancient genomes from the plains, 2000–800 BCE | – | These are what could decide it |

**Is there a jump in steppe ancestry?** We tested 73 groups from one study (72 speak Indo-Aryan languages, and the Pathan speak an Iranian one), compared within the same broad social class.

- **By the letter of rule N4, yes.** Groups within about 450 km of Himachal have 8 points *less* steppe ancestry than a smooth fall from the north-west predicts. Only 1.2% of shuffled maps did as well.
- **So it passed the rule, but it isn't usable.** The auditor agreed, and gave better reasons than ours:
  - *It depends on who is counted.* Without the mixed class "other" (religious, travelling and unplaced groups), chance does as well 22% of the time. With high and middle castes only, 14%.
  - *The line won't stay put.* When groups are redrawn at random, more than a quarter of them change sides in 37% of the redraws.
  - *A smooth curved surface predicts groups left out of the fit about as well* as a jump does.
  - *It leans on the Kalash and the Pathan.* Without both, chance does as well 4% to 96% of the time, depending on the smooth curve. Without only one of them it still passes.
- **This was decided after seeing the result,** which the rules should have prevented. The rules allowed a line that passed but didn't require its use.
- **The opposite can't be claimed either.** The test finds a real jump of 5 points less than half the time, so it doesn't show a smooth slope.
- **Caste and region are tangled:** 9 of Gujarat's 13 groups are tribal, and Uttar Pradesh has none. Bengal, Odisha and Assam have no figures in the main table.
- *Files:* `studyC/results/genetics_report.md`, `genetics_jump.csv`, `genetics_jump_checks.csv`. The tables copied from the papers stay local; the report lists their sources.

## Steps 2 to 5. Why we stopped
**Step 2: the route.** Grammar passed and no outside line did, so the only route left was today's words plus grammar. Collecting grammar for 31 languages is slow, so we swapped the order and first rehearsed a best case: every slot filled, no gaps and no sorting mistakes.

**Step 4: the rehearsal.** We made invented histories that resemble our real words, half of them with an old split. The method learnt from about 30,000 and was judged on others. A **clear yes** means odds of at least 20 to 1 for a split that is really there. An independent auditor then tried to beat our method. These are the auditor's figures, which are better than ours:

| Evidence | No line | True line given | Line with 4 of 31 languages wrong |
|---|---|---|---|
| Today's words | 16% | 23% | 21% |
| + 16 grammar items, as measured | 22% | 37% | 28% |
| + 32 grammar items, as measured | 24% | 42% | 32% |
| + 32 items on kinder terms: changing only 1.5 times faster than slow words, spreading half as often, and marked by the split 1.5 times as often | 29% | – | – |
| + 32 items, three times *slower* than slow words (the original hope) | 25% | 44% | 35% |

*False yes: 0.7% or less. Each figure can be off by 2 to 3 points.*

- **Without a line, nothing reached 33%.** The nearest, 29%, needs 32 independent items. We have 10 to 19.
- **With a perfect line, even 16 items would do.** With 4 languages on the wrong side they wouldn't. Step 1 found no line at all, so this route is closed for now.

**Corrections from the audit**
- **Our first rehearsal was unfair to grammar.** It gave 15%, as if grammar added nothing. We had made endings spread between neighbours two to four times faster, as well as change faster. Invented endings then agreed across languages as often as slow words (69% against 68%), while the real ones agree much less.
- **The auditor's version lets endings change fast but spread rarely.** It fits better, but how rarely they spread is an assumption: step 1A didn't measure it.
- **Our method also used the line too weakly:** 19% became 23% for today's words.
- **None of this changes the decision.** Both versions stay below the mark.

**Limits**
- **These are not ceilings.** Learning from more histories helped, and a reader that looks at each item separately gained 2 to 4 points in a small trial with a true line. We haven't tested how much either would add without a line.
- **The stop rests on the one-third mark,** which was our choice. At a mark of one fifth, grammar would have gone ahead, with about three in four real splits still missed.
- *Files:* `studyC/code/rehearse_more.py`, `studyC/results/rehearse_more.csv` (ours); `studyC/code/rehearse_audit_*.py`, `studyC/results/rehearse_more_audit.txt` (the auditor's).

## For all steps
- **Both directions get the same checks.** "Nothing found" is not evidence for one migration unless the check could have found two.
- **Everything tried is reported,** including what matches nothing.
- **The stopping mark of one third** is Claude's suggestion, and Siddhant's to change.
