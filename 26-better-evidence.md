# Could a better method settle question 3?

*1 January 2027. This follows the [result](25-result.md), which was "can't tell", 1.0 to 1. Nothing here changes that result: everything below was measured on invented histories, and no real test word was scored.*

## The answer
**Better evidence could help. A cleverer program probably wouldn't.**

- **Best prospects:** a line between the two groups that comes from outside these words, and items that change very slowly, such as endings and grammar words. Together they could give a clear answer two to three times as often as today's words do.
- **The catch:** the gain from slow items depends on an assumption we haven't tested. If it's wrong, they don't help at all.
- **Even in the best case, more than half of real splits would be missed.** "Can't tell" would stay a likely outcome.

## How it was measured
We made 27,000 invented histories where the answer is known. Half have an old split, and half have a later burst of new words, in every combination. The method learnt from most of them and was judged on the rest.

**The main figure is "clear yes":** how often a history that really has an old split gets odds above 20 to 1. A **false yes** is the same odds for a history without one. The present method scores 16% here, against 9% in note 25, probably because these histories are matched less strictly to the real words. So compare the rows with each other, not with note 25.

## Which evidence helps
**Case 1: no later burst.** This is the same question as in note 25.

| Evidence | Clear yes |
|---|---|
| Today's words (93 that teach the borders, 59 test words) | 16% |
| + age of each word, and languages that left early | 16% |
| + 20 very slow items | 21% |
| + 480 more slow words | 22% |
| + a line from outside, with 3 of the 31 languages on the wrong side | 24% |
| + 120 very slow items | 32% |
| **+ 20 very slow items and the line** | **33%** |
| **+ 120 very slow items and the line** | **45%** |

*False yes: 0.4% or less in every row. These are the auditor's figures, from judging all 13,500 histories without a burst.*

**Case 2: later bursts allowed.** Now the question is "is there a line older than 300 BCE?"

| Evidence | Clear yes for a real split |
|---|---|
| Today's words | 0.3% |
| + word ages and early leavers | 18% |
| + 20 very slow items as well | 23% |
| + a line from outside as well | 35% |

*False yes: 0.7% or less. Each row comes from one run on 5,400 histories.*

- **Word ages** ask whether a form is found in texts from before 300 BCE. In an old split, the words on both sides are old. A later burst puts a new word on one side.
- **Early leavers** are Sinhala, Romani and Domari. A form they share with a language back home is probably older than their departure.
- **Both mainly rule out a later burst.** If there was none, they add almost nothing. Their value depends on how likely a burst was. Here it was 50%; at 10%, today's words alone reach 4%.

## What the gains depend on
1. **Very slow items must carry the old line as often as ordinary words do.** This matters most.

   | If the split marked... | Clear yes with 20 items | With 120 items |
   |---|---|---|
   | as many slow items as ordinary words (assumed) | 22% | 36% |
   | half as many | 12% | 12% |
   | a quarter as many | 8% | 3% |

   Today's words alone give 15% on these histories. So if the split marked half as many, adding the items makes things worse. The program had been taught that the assumption holds. One taught to doubt it should lose less, but we haven't tried that.
2. **Slow items must really be slow.** We assumed about a third of the speed of our slow words. At twice that, 120 items give 26% instead of 36%. We have only 18 such items now.
3. **The line must owe nothing to these words.** If someone drew it because the words seemed to show it, false yes rises from about 0.3% to 3–4%.
4. **Word ages must be right.** People often give an old word a new meaning, which makes a late change look old. If that happens in 30–50% of late changes, the 18% in case 2 falls to about 9%.
5. **Dating must be sharp.** Our old texts and the question both used 300 BCE as the cut. Asking about 500 BCE with the same texts gives 10%, not 19%.

## Other kinds of program
**None beat the present one,** a small network that reads averages for each pair of languages.

| Program | Compared with the present network |
|---|---|
| Linear rule, nearest-shape matching | Clearly worse |
| Decision trees | Worse: 12% clear yes, against 16–17% |
| Transformer, which reads every word in every language | Undecided: a tie at best |

- **The transformer's test was not quite fair.** It was one copy against the network's four, and learnt from at most 12,000 histories. It gained more from extra histories than the network did, but combining the two added almost nothing.
- **The limit seems to be the evidence.** Very different programs reach much the same score on the same words.

## What the audit caught
An independent auditor tested the first version of these figures. Claude had already reported some of them, and they were too high.
- **The line gave the answer away.** Histories without a split were given rarer line shapes than histories with one. This was fixed and rerun, and "20 items and the line" fell from 37% to 33–34%.
- **The slow-item assumption was not tested.** The table above is the auditor's.
- **The other programs were given poorer data than the network.** The auditor retested them with fuller data. The order didn't change, but trees came closer.

## What to do next
1. **Test the slow-item assumption** on a language family whose splits are already known. Do endings and grammar words change slowly, and do they carry old splits as often as ordinary words?
2. **If they do,** collect more of them for all 31 languages. **If they don't,** put the effort into an independent line from archaeology, genetics or earlier scholars.
3. **Date each word in the meaning we use,** and measure how often the dictionary's dates mislead.
4. **Fix the rules before looking.** It would be a third look at much the same words, and should be reported as one.

*Tables:* `studyC/results/evidence_trial.csv`. *Scripts:* `studyC/code/evidence_trial/`, with the auditor's in `audit/`. They are kept as a record: `TRIAL` stands for the working folder they ran in, and they need a copy of `history_v2.py` that also saves the years 500 BCE, 300 BCE, 700 CE and 900 CE.
