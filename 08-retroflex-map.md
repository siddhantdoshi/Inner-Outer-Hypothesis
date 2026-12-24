# Map of retroflex l, measured from audio

## Rules, fixed 2026-12-23 before any new clip was scored
- **Question:** where is retroflex l actually spoken, and is the gap between the western area and Odia real?
- **Method:** the audio classifier from `07-audio-pilot.md`. Transcripts only locate the word. Score > +0.5 = retroflex, < -0.5 = plain, in between = unclear and left out (its share is reported).
- **Same everyday words everywhere:** "black", "yellow", "cloud", "blue". Main comparison = black + yellow; blue is reported apart (Gujarati has plain l there, Marathi and Odia retroflex). Odia uses its own words with the same source or sound ("black", "blue", "turmeric-yellow").
- **Comparison words** with an expected plain l between vowels (*khali, gulabi, khula, pahila, thaila*...), to measure false alarms in every language separately.
- **One word per speaker**, about 30 speakers per area, chosen at random. Stock-phrase speakers excluded. Haryana: speakers with local words first, since most are labelled Hindi.
- **Marathi and Gujarati** come from the pilot recordings, each speaker scored by a model that never heard them.
- **The map is valid only if** Odia is mostly retroflex, and Bengali and Bhojpuri are at most 10% retroflex.
- **Reported:** share of retroflex among clear cases, 95% interval (Wilson). Areas with fewer than 10 clear cases are not interpreted.
- **Known limits:** Odia words are found through a spelling that already marks the sound; standard-Hindi speech in Haryana, UP and Rajasthan can hide local pronunciation, so plain l there is not proof of absence.

## Results, 2026-12-23
Code: `studyC/code/map_l_fetch.py`, `map_l_measure.py`, `map_l_score.py`, `map_l_plot.py`. Data: `studyC/results/map_l.csv`, `map_l_tokens.csv`; figure `studyC/results/map_l.png`. 637 new words; 15 dropped for bad alignment.

**Controls pass:** Odia 28/28, Bengali 0/18, Bhojpuri 1/33. False alarms on plain-l words: 0-17% everywhere (2/12 in Marwari is the highest).

| Area | "black" + "yellow" retroflex | 95% interval | Plain-l words |
|---|---|---|---|
| Gujarati (mostly Valsad) | 45/45 | 92-100% | 2/185 |
| Konkani | 15/15 | 80-100% | 0/3 |
| Odia | 28/28 | 88-100% | 0/14 |
| Marathi | 27/28 | 82-99% | 6/371 |
| Rajasthan, Marwari label | 20/29 | 51-83% | 2/12 |
| Rajasthan, Rajasthani label | 18/28 | 46-79% | 1/12 |
| **Punjab** | **14/31** | 29-62% | 1/13 |
| Haryana | 3/31 | 3-25% | 0/13 |
| Bhojpuri | 1/33 | 1-15% | 1/14 |
| Bengali | 0/18 | 0-18% | 0/14 |
| **Chhattisgarhi** | **0/33** | 0-10% | 0/14 |
| **Halbi (Bastar)** | **0/22** | 0-15% | 0/8 |
| Rajasthan, Hindi label (Jaipur, Bikaner) | 0/16 | 0-19% | 0/14 |
| Western UP | 0/34 | 0-10% | 0/14 |

1. **The user's point about Marwari is confirmed from sound.** 37 of 56 Rajasthan words spelled with plain l were spoken with a retroflex sound. Among clearly local speakers: 20/25 and 18/28.
2. **Punjabi has it too,** though not one of these Punjabi words was spelled with it.
3. **Standard Hindi hides it in Haryana:** 3 of 3 clearly local speakers have it, 0 of 28 others. Three speakers is very few. Western UP cannot be read as absence, for the same reason.
4. **The gap in Chhattisgarh and Bastar is real in speech, not a spelling effect,** and not explained by standard Hindi: 0/27 and 0/22 among clearly local speakers.
5. **But the gap is narrow and may not isolate Odia.** Chandrapur (Maharashtra, 3/4) and Malkangiri/Nuapada (Odisha, 10/10) are about 300 km apart, with Bastar between. The Telugu-speaking area just to the south was not measured; Dravidian languages there have a retroflex l, so contact on that side is possible.
6. **It is lexically patterned:** "blue" is retroflex in Marathi (21/21), Konkani (5/5) and Odia (7/8) but plain in Rajasthan (1/15) and Punjab (0/8). Gujarati also writes it plain.
7. **It does not follow any published Inner-Outer map:** present in Punjabi and Rajasthani, absent in Bengali and Bhojpuri. (Compared only after the results were fixed.)

**Not interpreted:** "cloud" (3-11 cases per area; the l is often word-final, where the method was never tested; Halbi 2/5 and Bengali 1/2 look like false alarms).
**Limits:** two words; one listener behind the validation outside Marathi and Gujarati; Odia words were found through a spelling that marks the sound; some Chhattisgarhi areas and Haryanvi speakers are thinly covered.

**Older records** (Pali, Prakrit, Old Marathi, Old Marwari): `11-verdicts-explained.md`, form 17.
