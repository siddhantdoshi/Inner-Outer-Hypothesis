# Word sets and rates of change for the new model

*28 December 2026. Preparation for question 3 (one migration or two). No real word map was tested here.*

## In short
- **Two separate sets of meanings are ready:** 93 teach the borders, 59 test the two stories. They share no meanings.
- **The rule for sorting them is simple and was checked:** meanings that are replaced quickly teach the borders, slow ones do the testing. Published replacement rates do predict how much our own languages differ.
- **A much broader set is not worth building.** Sorting 258 more survey words by hand would not make the test any sharper.
- **How fast words change is uncertain by a factor of four or five.** The new model has to allow for that.

## Which meanings go where
| Set | Rule | Meanings |
|---|---|---|
| **Borders** | Published replacement rate at or above our median (0.185 per 1,000 years), or no published rate | 93 |
| **Test** | Published rate below the median | 59 |
| **Second test** | Endings and phrases, which have no published rate. Reported separately | 18 |

- A meaning needs at least 20 of the 31 languages. Late loans count as unknown.
- **The rule uses published labels only.** So striking words fall where the rule puts them: "sit" and "root" test, "son" and "daughter" teach borders.
- The corrected word groupings of note `21` are used.
- Full list: [word_sets.csv](studyC/results/word_sets.csv). Labels and their sources: [meaning_labels.csv](studyC/results/meaning_labels.csv).

**Why slow words test.** A line left by an ancient migration survives longest in words that are rarely replaced. Fast words show how easily words cross each border now.

## Do the published labels mean anything here?
For each meaning we counted how often neighbouring languages use different words. Then we tried to predict that count for meanings held back.

| Label | Differences explained in held-back meanings | Shuffled labels do as well |
|---|---|---|
| Replacement rate (125 meanings) | **23%** | never in 2,000 tries |
| Borrowing score (159) | none | 53% |
| Grammar or vocabulary (179) | none | 9% |

- **Replacement rate is kept.** It works in both lists, Grierson's and the modern one.
- **Borrowing score is dropped as a class label.** A meaning that is often borrowed elsewhere does not vary more here.
- **Grammar is not treated as more stable than words.** In Grierson's list, neighbours differ in 40% of grammar items and 33% of words.

## How fast do words change?
| Source | Changes per 1,000 years | 90% range |
|---|---|---|
| Published, same meanings, Indo-European | 0.18 | |
| Our dated records, all | 0.92 | 0.70 to 1.18 |
| Old Marathi, about 1300 | 0.89 | 0.45 to 1.57 |
| Old Punjabi, about 1550 | 0.69 | 0.27 to 1.41 |

- **Ours is an upper limit.** An old text often shows only one of several words in use. A "change" may then be a word that was there all along.
- **The true rate probably lies between the two.** Over 3,500 years that is between 0.6 and 3 changes per meaning. At the fast end, little of an ancient line would be left.
- Slow and fast published meanings differ in the expected direction in our records (0.78 against 1.00), but the ranges overlap.
- Dates of the texts are approximate. The records number 119.

## Is a broader word set needed?
**You asked for borders learnt from a much broader set than the test words.** We counted what is available, then tested on invented histories whether it would help ([method](23-new-method.md)).

- **What exists:** 258 more meanings from field surveys. They cover only 30 of the 75 borders, none in the west or south-west. About 9,000 answers would need sorting by hand.
- **What it would bring:** the learnt borders get slightly closer to the true ones (correlation 0.49 instead of 0.40). The test itself gets no sharper. Even *knowing* the true borders does not help. This was checked with the word-tracing method only.

**So the broad set is not built.** The method of judging the maps matters far more, as the trial of the new model shows.
