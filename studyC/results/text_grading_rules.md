# How each ancient text is graded

*Fixed on 1 January 2027, before any text was scored this way. It replaces the single letters A to D, which were one reader's overall impression.*

**Method.** Two graders work separately. They see the evidence but not the earlier letters, each other's scores, or what the texts will be used to show. For each text they answer six questions, giving the best-supported score, the lowest and highest score the evidence allows, and the evidence itself. "From memory" evidence can never raise a score.

| Question | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| **P. Place** | the text or object names or was found at the place, and there is separate evidence that the writer or speakers were local | found at or naming the place, but the writer's own origin is unknown | placed only by people, rivers or towns it mentions, or by tradition | placed by likeness to modern languages, or disputed between regions |
| **S. Speech** | says or clearly shows that it records everyday speech | ordinary documents or prose in the local language | verse, or a standard language of religion, court or literature | another language, a stage convention, or an imitation |
| **T. Transmission** | the original object survives | copied within about 200 years | later copies only | reworked or added to over centuries |
| **O. Own words** | written there from scratch | original, but following set formulas | translated or adapted from a text from elsewhere | copied from elsewhere |
| **M. Meaning** | the author, or a parallel text of the time, gives the meaning | meanings agreed by scholars from context | many meanings argued from later or related languages | meanings mostly guessed |
| **D. Date** | known within 50 years | within 200 | within 500 | wider |

## From scores to errors
The baseline is measured, not judged. Two independent modern sources for the **same** language agree on 91% of the slow test words and 78% of the fast border words (`source_agreement.csv`), which means about 5% and 12% error in each source. Every text starts with that much. The rest is added from these ranges, drawn afresh in each invented history:

| Score | Speech: words that are not local everyday ones | Place: chance that it speaks for a nearby area | Transmission: words changed by copyists | Meaning: words read wrongly |
|---|---|---|---|---|
| 3 | 0–10% | 0 | 0 | 0–2% |
| 2 | 5–25% | 0–15% | 0–4% | 0–6% |
| 1 | 10–60% | 10–40% | 0–10% | 5–20% |
| 0 | not used | not used | 5–25% | not used |

- **Own words:** a score of 1 means that 0–80% of the words repeat the original it was translated from. A score of 0 means the text is not a separate witness.
- **Date:** the text is read at a date drawn from its whole possible range.
- **If the graders differ,** the range runs from the better score's best case to the worse score's worst case. A text is left out if **either** grader gives a 0 marked "not used", with evidence.
- These added ranges remain a judgement. So the test is also run with all added errors at their worst, and a text or result that only works at the good end is reported as such.
