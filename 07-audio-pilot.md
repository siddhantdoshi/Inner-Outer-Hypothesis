# Audio pilot: can we measure retroflex l directly from sound?

## Rules, fixed 2026-12-23 before any result
**Idea:** transcripts are used only to find WHERE a word is spoken, never as evidence of how it sounded.
- **Learning material:** Marathi and Gujarati speakers saying common words where the standard language fixes the sound between two vowels (retroflex: *kaala, pivala, maale* with retroflex l; plain: *aala, kelaa, nilo*). A word qualifies if it is in at least 50 of 30,000 web documents and its l/retroflex twin is in fewer than 5% as many. At most 3 tokens per word per speaker.
- **Finding the sound:** automatic alignment (MMS forced aligner). Retroflex and plain l are both given to the aligner as "l", so it cannot know which is expected.
- **Measurements, two independent ways:** (a) acoustic: resonances F1-F4 at the consonant and just before/after it, relative to that clip's own average, plus length and loudness dip; (b) speech model: `facebook/mms-300m`, layer 12, averaged over the consonant.
- **Pass mark 1:** AUC of at least 0.80 on speakers not used in learning, and when learning on one language and testing on the other (0.5 = guessing, 1 = perfect).
- **Pass mark 2:** AUC of at least 0.80 on the user's listening-kit judgements (part B; "guess" and rejected clips left out), without any retraining.
- **If either fails, the method is not used.** Limits known now: Marathi and Gujarati speakers may themselves vary; the user's clips number about 17, from one listener.

**Added 2026-12-23, before any result was seen:** the user offered more judgements. Kit 3 (about 45 single words, blind: new Rajasthan words, Gujarati words with known answers, repeats from kit 1) is used only for testing, never for learning. The repeats and Gujarati items measure the listener's own consistency; the method cannot be expected to agree with the listener better than the listener agrees with themselves.

## Results, 2026-12-23 (code: `studyC/code/audio_l_fetch.py`, `audio_l_measure.py`, `audio_l_test.py`)
1,660 consonants from about 830 Marathi and Gujarati speakers (455 retroflex, 1,205 plain). AUC with 95% interval; 0.5 = guessing, 1 = perfect.

| Test | (a) resonances etc. | (b) speech model |
|---|---|---|
| Marathi, new speakers | 0.87 (0.84-0.90) | 1.00 (0.99-1.00) |
| Gujarati, new speakers | 0.87 (0.84-0.90) | 1.00 (1.00-1.00) |
| Same neighbouring vowels only | 0.88 / 0.82 | 0.99 / 1.00 |
| Words never seen in learning | 0.84 / 0.85 | 0.99 / 1.00 |
| Learnt on one language, tested on the other | 0.84 / 0.85 | 0.99 / 0.99 |
| **Listening kit 1, Marwari (17 clips)** | **0.76 (0.50-1.00)** | **0.97 (0.88-1.00)** |

- **(b) passes both marks. (a) fails mark 2 and is not used on its own.**
- **Why (b) is not just reading the transcript:** the aligner was given the same letter for both sounds; the Marwari clips were mostly spelled with plain l; and the listener's judgements were never used in learning.
- **Limits:** 17 clips and one listener for mark 2; "retroflex" means "like the Marathi/Gujarati sound spelled with that letter", whatever its exact articulation; the model is hard to interpret, so what it hears is not known.

## Independent test: listening kit 3, 2026-12-23 (44 words; `studyC/code/kit3_score.py`, `studyC/audio_check/kit3_scored.csv`)
All 16 kit speakers who were in the learning material were removed before scoring. "Not plain" = heard as retroflex l or like Tamil zh.
| Test | Result |
|---|---|
| New Rajasthan words (20 speakers) | model agrees with the listener on **20 of 20** at the natural cut-off (0); only 4 of the 20 were heard as retroflex |
| All answered, not guessed or rejected (40) | 95% agree, AUC 0.99 (0.98-1.00) |
| Gujarati and Marathi vs the standard pronunciation (13) | model 13 of 13, listener 12 of 13 |
| Same clip judged twice by the listener (8) | same answer 8 of 8 |

- **The scale is meaningful:** both clips the listener noted as "slight darkening of l" scored just below the cut-off (-0.21, -0.13).
- **Disagreements:** B18/F02 *kaalaa* (heard retroflex twice, score -0.2); G03 *mali* (heard plain, score +0.15; the listener notes that some speakers near Junagadh use plain l in this verb). Both are borderline. H04 *malaa* (rejected as scripted): heard like Tamil zh, model says clearly plain.
- **Rule from here on:** scores between -0.5 and +0.5 count as unclear, not as either sound.
- **Marathi:** of the 5 retroflex-l words the listener could judge, 3 were heard as "like Tamil zh" (*nilaa, shaalaa, kaalaa*) and 2 as retroflex l (*dole, pivalaa*); none of the Gujarati ones were. The model cannot separate these two, having learnt only "l" vs "retroflex l".
- **Limits:** one listener; few retroflex cases from Rajasthan (4 new).
