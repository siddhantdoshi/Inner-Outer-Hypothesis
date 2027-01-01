# 24. Ancient texts as witnesses: sources and rules

**In one paragraph.** Today's words alone can rarely tell an old split from ordinary spread. Old texts could help, because they show what some places said long before today. This note lists which texts can speak for which place, and fixes how they may be used. It was written on 31 December 2026, **before any ancient word was collected for this purpose**.

**Main findings so far**
- **Nobody recorded everyday speech around Mathura, Delhi and Kannauj before about 500 CE,** and up to 1300 CE there are only scraps. The nearest thing is Vedic prose from Haryana and the Doab. Its places are fairly secure, but it is priests' language.
- **Banaras has an excellent witness from the 12th century:** Damodara's *Uktivyaktiprakarana*, which teaches Sanskrit through the everyday speech of the town.

**Why later texts are worth having** (Siddhant's point): in our invented histories, an old difference in the test words is still 66% visible at 600 CE and 62% at 1000 CE, against 45% today. A line already there by then can't be the work of the Delhi Sultanate, the Mughals or modern Hindi.

## Result: the texts can't settle the big question
**They fail the pass marks by a wide margin,** even with generous coverage. So they are used only to date single words. Each version was judged on 2,428 invented histories that include later bursts of new words at any date.

| Words given to the method | Clear and correct answers (needed: 10%) | Strong old lines shown to be older than Ashoka (needed: 20%) |
|---|---|---|
| Today's words only | 0.2% | 0% |
| + Banaras | 0.2% | 0% |
| + medieval texts | 0.3% | 0% |
| + Ashoka, the north-west, the Deccan | 0.6% | 5% |
| + Vedic prose | 0.9% | 13% |
| **+ all texts** | **1.0%** | **14%** |
| All texts complete and perfectly local (impossible) | 1.6% | 29% |

- **Why so low?** An old split and a later burst leave much the same map. A text helps only with places it speaks for, and there are few.
- **False alarms stayed at or below 0.1%,** so the method says "can't tell" and rarely gets it wrong.
- *Table:* `studyC/results/texts_try.csv`.

**An independent audit accepts this result, with one limit.** It tried larger and smaller networks, more data and perfect texts, and none came near 10%. But it found that texts help much more **when the line is fixed beforehand**:

| A reader that studies each word, with all texts | Clear and correct answers |
|---|---|
| Not told where the line runs | 3% |
| Told the true line | 25% (11% from today's words alone) |
| Told a line with 4 of 31 languages on the wrong side | 16%, with about 3% clear mistakes |

So testing one line proposed by someone else, such as a published one, is a different and easier question than finding a line. It would need its own rules, real coverage of the texts and a fresh pass mark. It has not been done.

**Could we try many lines and keep the best?** You asked this, so it was tested on the same 2,428 histories, with all the texts. "Found" means odds of at least 20 to 1:

| How the line is chosen | Real second migration found | Found when there was none |
|---|---|---|
| Best of 200 lines | 47% | 22% |
| Best line, then adjusted one language at a time | 93% | 80% |
| Either of these, corrected for luck | 0.1% or less | 0% |
| Average over the 200 lines | 0.5% | 0.1% |
| Told the true line | 26% | 0.6% |

The harder the search, the more often it finds a line that isn't there. The winning line is also hardly better than a random one: it typically misplaces 10 or 11 of the 31 languages, against 12. So the line has to come from somewhere other than the words being tested.

**And finding the line from the slow words alone?** Also your idea, tested on today's words in about 10,000 other histories. The bar for "found" was set so that 1% of histories without a line pass it:

| Line chosen from | Scored on | Real lines found | Languages misplaced (of 31) |
|---|---|---|---|
| Slow words | the same words | 10% | 9 |
| Fast border words | slow words | 9% | 10 |
| Half the slow words | the other half | 9% | 10 |
| Told the true line | slow words | 40% | 0 |
| None chosen: the frozen classifier | all words | 25% | – |
| A random line | slow words | 1% | 12 |

Slow words point to the line a little better than fast ones, but 59 meanings are too few to place it. The frozen classifier does far better by never committing to one line. *Table:* `studyC/results/line_from_slow.csv`.

**And finding the line from ancient texts, with stronger evidence counting for more?** Your idea again, tested on about 10,000 histories without later bursts. The bar is the same: 1% of histories without a line pass it.

| Evidence | Best line: real lines found | Languages misplaced (of 31) | A network that weighs all the evidence and picks no line |
|---|---|---|---|
| Today's words | 9% | 9 | 19% |
| Ancient texts alone | 8% | 9 | 17% |
| **Texts and today together** | 9% | 9 | **22%** |
| Perfect, complete texts and today | 12% | 8 | 30% |
| All 31 languages recorded in 300 BCE (impossible) | 20% | 7 | 42% (with today's words) |

- **The idea is sound.** About ten patchy texts carry nearly as much as all 31 languages do today, and weighing both together beats either.
- **The gain is small because the texts speak for so few places.** They can't say on which side most languages lay.
- *Table:* `studyC/results/line_from_texts.csv`.

**A first use for single words:** the Banaras text has *bais-* "sit" five times. *Baiṭh-* didn't turn up, which proves nothing about its absence. Today Bhojpuri has both, and Awadhi and Magahi have *baiṭh-*. So *bais-* was at home in 12th-century Banaras, which fits an old, wider spread of *bais-* before the middle turned to *baiṭh-* (`21`).

## The witnesses
The full reports, with links, are in [ancient_sources.md](studyC/results/ancient_sources.md) and [ancient_sources_later.md](studyC/results/ancient_sources_later.md). The letters below were a first impression, and the scores of rule 8 replace them. They come from a researcher who did not see our maps and was asked to use only evidence from outside: where a text was found, who is named in it, which rivers and places it mentions. A is local speech of a known place and date, B a regional standard, C home uncertain, D not usable. Where scholars argue for a home *because* a text resembles a modern language, that argument was not counted, since it would make our reasoning circular.

| Witness | Speaks for | Date | Grade | Use |
|---|---|---|---|---|
| Maitrayani prose | Haryana (Haryanvi) | about 900–500 BCE | B, priestly | yes |
| Taittiriya and Jaiminiya prose | the Doab, old Panchala (Kannauji) | about 900–500 BCE | B, priestly | yes |
| Shatapatha Brahmana | Kosala and Videha (Awadhi) | about 800–500 BCE | B, priestly | yes |
| Ashoka at Shahbazgarhi and Mansehra, with Gandhari inscriptions and Niya | the north-west (Lahnda) | 3rd c. BCE–3rd c. CE | B | yes |
| Ashoka at Girnar | Kathiawar (Gujarati) | 3rd c. BCE | B | yes |
| Ashoka's court language: Dhauli, Jaugada, Kalsi, the pillars | Patna only (Magahi) | 3rd c. BCE | B, **one witness, not many** | yes |
| Gathasaptasati | the Deccan (Marathi) | about 1st–5th c. CE | B/C | yes, and once without it |
| *Uktivyaktiprakarana* | Banaras (Bhojpuri area) | about 1114–1155 | **A**, one manuscript | yes |
| Old Punjabi, Marathi, Gujarati, Marwari, Awadhi | their own areas | about 1200–1600 CE | B | yes |
| Ashoka's Minor Rock Edicts in UP, MP and Rajasthan (Rupnath, Gujarra, Bairat, Ahraura) | nowhere certain: one text, sent out from the court | 3rd c. BCE | D | no |
| Mathura inscriptions | Mathura | 150 BCE–3rd c. CE | B/C | no: a few kin words and numbers, mostly Sanskritised |
| *Kuvalayamala* (779, words quoted from 16 countries), *Raulavela* (Dhar, 11th–12th c.) | each region they imitate | | C: about 25 words, and poets' imitations; some regions were identified from modern languages | no, only for single words |
| Romani and Domari | | left India about 500–1000 CE, or unknown | C: their Indian home is argued from modern languages | no |
| Pali, Ardhamagadhi, Jain Maharashtri, the Sauraseni of plays, Turner's plain "Prakrit" | home uncertain or a stage convention | | C/D | only for "this word existed by then" |

**On the *r* kept at Rupnath and Gujarra:** it did not come from the court's original. But the same *r* appears in the far south, where Indo-Aryan was not the local speech, so it may be a scribe's habit. It stays unproven.

## The scores
Two graders scored 26 texts on the six questions. They gave the same score 79% of the time, and were within one point 99% of the time. Scores run from 0 to 3; "1, 2" means they differed. Details: [first grader](studyC/results/text_scores_grader1.csv), [second grader](studyC/results/text_scores_grader2.csv).

| Text | Place | Speech | Copying | Own words | Meaning | Date |
|---|---|---|---|---|---|---|
| **Banaras, everyday phrases** | 3 | 3 | 2 | 3 | 3 | 1114–1155 |
| Banaras, verb list | 2, 3 | 2 | 2 | 2 | 3 | 1114–1300 |
| Gandhari inscriptions (north-west) | 3 | 2 | 3 | 2 | 2 | 200 BCE–350 CE |
| Ashoka at Girnar | 2 | 2 | 3 | 1 | 2, 3 | 260–250 BCE |
| Ashoka's court language | 2 | 1 | 3 | 3 | 2, 3 | 260–232 BCE |
| Old Punjabi (Guru Nanak's hymns) | 2, 3 | 1 | 2 | 3 | 2 | 1500–1675 |
| Old Awadhi | 2 | 1 | 1, 2 | 2, 3 | 2 | 1500–1650 |
| Old Gujarati | 1, 2 | 1, 2 | 1 | 2 | 2 | 1200–1600 |
| Old Marwari | 1 | 1 | 0, 1 | 2, 3 | 2 | 1300–1700 |
| Vedic prose (three schools) | 1 | 1 | 0–2 | 2 | 2 | 1100–300 BCE |
| Gathasaptasati | 1 | 1 | 1 | 2, 3 | 2 | 1–640 CE |

**Left out**
- *By the rules:* Pali, Ardhamagadhi, stage Sauraseni, the Minor Rock Edicts, *Kuvalayamala*, *Raulavela*, and Niya, whose home one grader found not established.
- *Old Marathi,* although it scores well. Its dictionary generally leaves out words that are unchanged in modern Marathi, so it would show differences that weren't there. The second grader noticed this; it was decided before any test result.

## Rules for using them
1. **Home comes from outside evidence only,** never from which modern languages a text resembles.
2. **Copies of one text are one witness.**
3. **Only finds count.** A word that is missing from a text is unknown, never "absent".
4. **At most two words per meaning and witness:** the commonest, and a second only if it is at least a third as common. This is the rule used for modern languages.
5. **A word matches a modern one only if both continue the same old word.** If modern languages differ only in which *form* of that word they continue (as with *bais-* and *baiṭh-*, "sit"), the text cannot decide and counts as unknown.
6. **Whoever matches words sees the meaning, the ancient form and the names of the modern word groups, but not which languages use them.** A second reader repeats the work without seeing the first answers.
7. **Copying and priestly style are part of the test, not wished away.** In the invented histories, a regional Ashokan version repeats the court's word with some unknown chance between 0 and 80%, and Vedic prose gives the word of one shared priestly norm, instead of the local one, with some unknown chance between 0 and 80%.
8. **A text's quality counts, and is scored by checkable questions, not by one overall impression** (Siddhant's demand). Two graders separately score place, closeness to speech, copying history, originality, certainty of meanings and date. Fixed ranges turn the scores into errors in the invented histories, and the baseline error is measured from modern sources that describe the same language. Full rules: [text_grading_rules.md](studyC/results/text_grading_rules.md). *Fixed on 1 January 2027, before any text was scored this way or any test result was seen.*
9. **A text dated only to a range** (such as the 1st to 5th century) gets one date from that range in each invented history.

## When the texts earn a place in the method
The first test uses **generous** coverage. If the texts fail even then, collecting them is pointless. If they pass, the words are collected and the test is repeated with exactly the gaps the real texts have. The texts join the method only if, on histories the method has not seen:
- the share of clear answers (at least 20 to 1 either way, and correct) is **at least 10%, and at least 1.5 times** the share without texts, **and**
- fewer than 1% of histories with one migration are called two at 20 to 1.

A separate question is whether they can show a line to be **older than Ashoka**. That needs at least 20% of strong old lines recognised at 20 to 1, with fewer than 1% false alarms.

If they fail, the texts are used only to date single words, and we say so.

## Learned Sanskrit and loans among the 59 test words
Decided before any effect on the result was looked at, from a word-by-word check by someone who was not told what the words were for.
- **A loan from Persian, Arabic, Portuguese or English counts as unknown,** as before.
- **A word taken from book Sanskrit counts as unknown too** (*mukh* beside inherited *muh*, *varṣā* beside *baras*): it says nothing about what people there inherited. This applies only where that is the language's *only* form for the word group and the evidence is of high or medium confidence.
- **Two readers did this check, and disagreed on 61 forms, in both directions.** So a word is removed in the main result only if both call it borrowed. The run is repeated with everything removed that either of them doubts, and once with nothing removed.
