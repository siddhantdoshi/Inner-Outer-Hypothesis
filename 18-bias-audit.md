# Audit: was the study tilted towards one migration?

*Started 2026-12-25 at Siddhant's request, finished 2026-12-26. Sections A to C were pushed before any correction was measured; later additions are marked.*

> **One more error, found 2026-12-27 (F8), after this audit was finished.** The two-migration story learnt its borders from more words than the one-migration story did. *It favoured two wrongly.* In a trial run with that put right, the main list falls from about 100,000 to 1 to roughly 20 to 850 to 1. The 100,000 below is out of date. See the box in `17`.

## Overview
**The question.** Siddhant noticed that results favouring two migrations were searched for flaws, while results favouring one were not. Was that so, and did it change the answer?

**Yes, to both.** The study leaned towards one migration in how results were judged (section A) and in how they were calculated (section B).

**What changed.** The main list went from about 4 to 1 *for one* to about 100,000 to 1 *against one as modelled*. The largest cause was F3: a word brought by a migration could never spread afterwards, though every ordinary word could.

**The verdict is now a lean towards two migrations.** Late loanwords, which no early migration carried, score just as high. That makes the lean much weaker than the raw number, but does not cancel it. It also depends on migration words having survived fairly well. Results: `17` section 1.

**The bias showed up once more at the end.** The first version of this audit concluded "undecided", although 4 to 1 for one had earlier been called a lean, with two checks against it and a failed gate. Siddhant noticed. Rule S7 had been used to set the evidence for two at zero, and nothing similar existed for one.

**Not every error favoured one.** F4, F5 and F6 favoured two. F5 and F6 came in with the repair of F3 and were caught because its results looked too good. That is itself a check set off by a high number, the habit criticised here. The safeguard is that both stories now go through the same steps and the same invented histories.

## A. Unequal scrutiny
| What happened | Why it is unequal |
|---|---|
| Odds of x0.26 to x0.43 were announced as "leans to one". Odds of x6, x111 and x118 were called "undecided" or "not a claim" | Rule 16 in `12` needs x100 to support two but only x1/3 to lean to one |
| Odds for two set off leave-one-out tests, late loans, a strong centre and dates. The low odds set off none of these | Checks were chosen by which answer looked surprising |
| Rules S7 (`17`): falsely finding two was a gate that could be failed. Missing a real second migration was only "reported whatever it is" | Only one kind of error could stop the study |
| "Borders learnt from the same maps" was made the *main* reading in `17` | The code itself has said since the first day that this favours one |
| Outside scores (states, distance, climb, empty land) failed to explain the hard wall round the middle. They were dropped, and the wall stayed | An unexplained wall is a gap in the one-migration story. It was never counted as one |
| Late loans follow a similar wall, so "high odds would not be evidence for two" | A wall can itself be left by an old second migration. The loans show a wall existed after 1000 CE, not what made it |
| "A second migration of 30% is ruled out / very unlikely" | True only if its words survived in about 80% of the group. `14` had found the test nearly blind at 65%. That was left out of the headline |
| `15` section 3 rejects an inner group because *nē*, *sē*, *k-* and *kab* are recorded late | The same mistake Siddhant found in the dating rule |

## B. Errors in the calculation
- **F1. Unequal bookkeeping for selection (a coding error).** List A only holds words that some languages have and some lack. The chance of a map under *ordinary* history was corrected for that (maps where all agree are left out). The chance under *a migration* and under *a centre* was not. So ordinary history got a free bonus on every form. *Expected to favour one wrongly.* Fix: all three are made conditional on the actual rule, at least 3 with and 3 without.
- **F2. No charge for fine-tuned borders.** Each story sets 75 borders at their best values. A story that needs them tuned finely should pay for it. *Expected to favour one wrongly.* Fix: the standard (Laplace) correction, for both stories.
- **F3. A carried word could not spread afterwards.** In the model a word was either ordinary or brought by a migration. Once brought, it could be lost or leak only at random, language by language, and never pass between neighbours or be pushed back by them. Every ordinary word could. That is not what a second migration means, nor what Siddhant asked for (a migration *with* centre and borders on top). *Expected to favour one wrongly.* Fix: a carried word starts from the two groups and then has the same later history as any other word. Survival of about 67%, 80% and 90% is equally likely beforehand.
- **F4. Two got the best of several attempts at learning its borders, one got a single attempt.** *Favours two wrongly.* Fix: same starting points and same number of attempts for both.

- **F5.** *Added after a first look at F3, which moved List A from x0.24 to about x28 with the one story's own borders.* F3 let a carried word spread afterwards, but a *centre* word still could not. That is now unfair to one migration. Fix: a centre word also starts from its ring and then has the same later history. *Expected to favour two wrongly if left out.*

- **F6.** *Added after a first run gave List A about 20 million to 1 for two.* The F2 charge counted only ordinary words as pinning down the borders. Under F3 carried words depend on the borders as well, so the two-migration story was charged too little. Fix: carried words count in the charge, using their own formula. *Expected to have favoured two wrongly.*
- **F7: withdrawn, not an error.** A known-answer check averaged 0.69 to 0.78 where it must average 1, and dropped settings looked like the cause. They were not. With weak and medium pulls the average is 1.00 to 1.04. With the strongest pull, a few very rare maps carry the average and the sample misses most of them. The model is right; the check was too small. 98% of the weight is now kept, which changes little.

**Not corrected, stated as uncertain:** the 10% contact chance in D8; one word followed per meaning; words picked for being near half; the middle's centre modelled as rings; Grierson's one answer per question.

## C. How the corrected result will be read
- **Symmetric:** above x20 or below x1/20 supports a story, above x3 or below x1/3 leans, the rest is undecided. The same words are used in both directions.
- **Symmetric gates:** invented worlds with one migration *and* with two are run through the corrected model. *(Done, 20 of each kind: one migration was wrongly called two in 1 of 20. Two migrations were missed in 1 of 20 when 15% of words were carried, and never at 30%.)* If it misses a planted migration often, a low result is not read as evidence for one.
- **All corrections are applied together** and also one at a time, whichever way they push. *(F1, F2 and F4 were measured singly on the earlier model: `studyC/results/fair_steps.txt`. F3, F5 and F6 were measured only as they were added.)*
- **Added after seeing the main results, before running it: is it the same line as the late loans'?** The old words are cut into random halves. The line for one half is predicted (a) by the other half, (b) by the late loans, each with a 10% chance that any language is on the wrong side. Both are scored as odds against one migration. If the loans predict about as well as the other half does, it is the same line. If they do much worse, the lines differ.
- **Added 2026-12-26, before running: why does the modern list (C) score x0.9 when the main list scores 100,000?** Each weakness of C is put into the main list, one at a time. If the main list's score then falls to near even, that weakness is enough to explain C. *Gaps:* C's missing entries. *Hindi shift:* the measured rate of moving to Hindi's word since 1900 (56% where Hindi is official, 22% elsewhere; 9% move away). *Grammar:* the 14 pronouns, endings and markers are left out, against 14 random forms left out. If none does it, C disagrees with the main list and counts against the lean. *(Done: none did it.)*
- **Added 2026-12-26 at Siddhant's request, before running: how sensitive is the result to the spreading rules?** One rule is changed at a time, on the main list and on the 34 loans: how well carried words survive, how compact the dividing line is expected to be, how unequal borders may be, the starting belief about the share of words affected, and no centre or two centres. Also, 14 random forms are dropped, six times. *Reading:* if the main list stays above x3 throughout, the lean holds under these rules. If it falls to x3 or below anywhere, the lean is said to depend on that rule. *(Done: it falls to about even if only 58% of migration words survive, and stays above x8 in every other run. The first run at 58% gave 5 to 1 for one; two repeats gave 3 to 1 for two. The runs at 67%, 80% and 90% were repeated in the same way.)* Tables for both tests: `17` section 1.
