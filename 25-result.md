# One migration or two: the result

*1 January 2027. The method is in [note 23](23-new-method.md), and the tests of ancient texts in [note 24](24-ancient-texts.md).*

## The answer
**The word maps can't tell. The odds are 1.0 to 1,** the same as before looking: a 50% chance of each, if you start from even.

- **What was asked:** do today's words for 59 slow-changing meanings, in 31 languages, show a very old line between two groups of languages? Such a line is what a second migration would leave.
- **What "1.0 to 1" means:** maps like the real ones come up about equally often with and without an old line, in invented histories where the answer is known.
- **What it doesn't mean:** it is not evidence for one migration. In the same test, half of the real old lines also gave an answer this low or lower.

**This replaces the earlier "leaning towards two"** in [note 17](17-centre-and-dates.md). That came from a method with a known error, and late Persian and Arabic loans set it off as well.

## The numbers
| Question | Odds for "yes" | Range when words are left out | Reading |
|---|---|---|---|
| **One migration or two?** (assuming no later burst of new words) | **1.0 to 1** | 0.9 to 1.2 | **can't tell** |
| A. Was there an old split? (bursts allowed) | 1.0 to 1 | 0.9 to 1.1 | can't tell |
| B. Was there a later burst? | 1.0 to 1 | 0.8 to 1.1 | can't tell |
| C. Is there a line of any kind? | 0.7 to 1 | 0.4 to 0.8 | can't tell |

**It is steady.**
- Cleaning the words in four different ways gives 0.96 to 1.06 for the first question.
- Two fresh sets of networks give 1.04 and 1.05.
- Leaving out any single language gives 0.7 (without Kashmiri) to 1.7 (without Bengali).

*Tables:* `studyC/results/real_run_attempt2.csv`, `real_run_attempt2.json`.

**How easily each story matches the real words overall** is a separate, weaker kind of evidence. It isn't included in the odds, because it depends on how widely the settings were drawn. Including it would change no reading:

| Question | Matches this many times more easily if "yes" (loose and strict matching) | Odds if included |
|---|---|---|
| **One migration or two?** | 1.1 to 1.2 | **1.1 to 1.2** |
| A. Old split? | 1.0 | 1.0 to 1.1 |
| B. Later burst? | 0.8 to 0.9 | 0.8 to 0.9 |
| C. Any line? | 0.9 to 1.0 | 0.6 to 0.7 |

*Counted on 8,000 settings, and finished shortly after the run:* `studyC/results/slow_evidence.csv`.

## This was the second attempt
1. **The first run gave no odds.** The real slow words were more alike everywhere than the invented ones, so a rule fixed in advance stopped it.
2. **The mistake was in the invented histories,** which gave slow words too many brand-new words and too many one-off answers. It was corrected before anyone saw any odds.
3. **The second attempt is weaker evidence than a clean first run would have been.** Its histories were matched to ten overall figures of the real slow words. To make up for that, a sealed check compared ten other properties. The real words passed.

## What the result rules out
**Very little.** This table is for question C, and was worked out after the run. It compares lines of different strength with no line at all:

| Share of the words that carried the line | How well it fits our result, against no line |
|---|---|
| 10–30% | 1.1 times (0.9–1.3) |
| 30–50% | 0.9 times (0.7–1.1) |
| 50–70% | 0.7 times (0.5–0.9) |
| 70–90% | 0.8 times (0.6–1.0) |

A strong line is a little less likely than before, and a weak one is as likely as ever. *Table:* `studyC/results/what_is_left.csv`.

## Two rough looks, not results
Both lie outside what was tested, so they carry no weight.
- **18 endings and grammar words:** 1.6 to 1 for two migrations, and 5 to 1 for a line of some kind.
- **34 late Persian and Arabic loans:** 1.4 to 1, and 3.5 to 1. They came far too late for an old migration, so scores like these can arise without one.

## Why words alone fall short
- **Time.** About half of an old line's mark on slow words is gone by today.
- **Look-alikes.** A later burst of new words leaves almost the same map as an old split.
- **The line is unknown.** Told where it runs, the method finds far more real lines. But picking the best-looking line from the same words mostly rewards luck ([note 24](24-ancient-texts.md)).
- **Lines along the coast** are missed almost completely.

**No line was found, so no kingdom, empire or trade route was tested against one.** The 177 candidate causes stay on file (`studyC/results/causes.csv`).

## What could settle it
1. **A line fixed beforehand from outside the words,** from archaeology, genetics or an earlier scholar's map. Then test that one line, with the ancient texts included. In the auditor's trial, this raised clear and correct answers from 3% to 25%.
2. **Evidence from outside language** for two separate arrivals ([note 19](19-other-evidence.md)).
3. **More slow-changing words and endings** for all 31 languages.

## What still stands
The first two questions don't depend on this. A few outer similarities are clear, such as *bais-* "sit", and *pūt, dhī* "son, daughter" ([catalogue](21-outer-similarities.md)). What is open is why they are there.
