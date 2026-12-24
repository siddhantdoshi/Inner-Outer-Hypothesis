# Listening check: do the transcripts match what was said?

**Why:** in Vaani, speakers labelled Marwari or Rajasthani in Churu and Nagaur produce transcripts that look mostly like Hindi: *hai* in about 83% of utterances, very few Marwari forms. Either they really spoke that way, or the transcribers standardised what they heard. That decides how far the Rajasthani data can be trusted (see `../../06-studyC-results.md`, §5).

**What to do** (about 20 minutes): play each clip in `clips/` and fill in `listening_sheet.csv`:
- `what_you_hear_for_copula_or_participle`: e.g. *hai*, *sē/sai*, *chhai/chhe*, *-ēṛō*, *-ēlō*, or "not present".
- `matches_transcript(Y/N)`: does the transcript faithfully show what you heard for that form?
- `notes`: anything else that's dialectal but missing from the transcript.

**The clips** (sampled at random within each group, with a fixed seed):

| Prefix | Group | What to listen for |
|---|---|---|
| `raj_hai` | 14 clips from Churu/Nagaur whose transcript contains *है* | The copula as actually spoken |
| `guj_el` | 8 Gujarati clips whose transcript contains an *-ēl-* participle | Whether the *-ēl-* form is really spoken |
| `haryana_any` | 2 Haryana clips | General check |
| `raj_l_vs_ḷ` | 5 Churu/Nagaur/Jaipur clips whose transcript has *kāl-, pīl-, nīl-, dhōl-, sagal-, mēl-* etc. | Is the *l* spoken as plain *l*, retroflex *ḷ*, or *ṛ*? (Tests whether transcripts flatten Marwari *ḷ*.) |

Only about 7% of the downloaded audio has transcripts, which is why the kit is small.
