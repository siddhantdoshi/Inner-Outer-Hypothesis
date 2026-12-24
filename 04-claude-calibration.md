# Calibration: Claude's recall vs Turner's dictionary (CDIAL)

*Started 2026-11-21. Purpose: measure how reliable Claude's from-memory knowledge of Indo-Aryan word history is, so we know how much to trust what it drafts for the feature table.*

## Method

- **Task:** given an Old Indo-Aryan headword, predict its modern forms in **Hindi (H.), Gujarati (G.), Bengali (B.) and Marathi (M.)**, from memory, *before* looking anything up.
  - Marathi stands in for Marwari, which CDIAL rarely lists separately.
  - "—" means Claude predicts no form of this word is listed for that language.
- **Two sets:**
  - **Part A (15 items):** basic vocabulary chosen by Claude. This is likely *easier* than average.
  - **Part B (15 items):** headwords drawn by a neutral rule (random dictionary pages, the first entry with forms in at least two of H/G/B). Claude sees only the headword and gloss before predicting.
- **Order:** all predictions are written in this file *before* the lookup, and are not edited afterwards.
- **Scoring per language-cell:**

| Score | Meaning |
|---|---|
| ✓ match | the predicted form is listed, allowing for small spelling differences (length marks, nasal vowels, final short vowels, Bengali *s/ś*) |
| ~ partial | the right word, but a wrong vowel, consonant or ending |
| ✗ wrong | a different form, or a form predicted where none is listed |
| ○ correct absence | "—" predicted, and none listed |
| ⊘ missed | "—" predicted, but a form is listed |

- **Confidence** is given per item (H/M/L), to check whether Claude's confidence tracks its accuracy.

---

## Part A: predictions (written before lookup)

| # | OIA headword (gloss) | H. | G. | B. | M. | Confidence |
|---|---|---|---|---|---|---|
| A1 | *hásta* (hand) | hāth | hāth | hāt | hāt | H |
| A2 | *kárṇa* (ear) | kān | kān | kān | kān | H |
| A3 | *jihvā́* (tongue) | jībh | jībh | jibh | jībh | H |
| A4 | *dugdhá* (milk) | dūdh | dūdh | dudh | dūdh | H |
| A5 | *agní* (fire) | āg | āg | āg (also āgun) | āg | M |
| A6 | *pānīya* (water) | pānī | pāṇī | pāni | pāṇī | H |
| A7 | *mṛttikā* (earth, clay) | miṭṭī, maṭṭī | māṭī | māṭi | mātī | M |
| A8 | *sarṣapa* (mustard) | sarsõ | sarsav | sarṣe | — | L |
| A9 | *karpāsa* (cotton) | kapās | kapās | kāpās | kāpūs | M |
| A10 | *bhaginī* (sister) | bahin | bahen, ben | bahin, bon | bahīṇ | M |
| A11 | *śváśura* (father-in-law) | sasur | sasro | śaśur | sāsrā | M |
| A12 | *kṣétra* (field) | khet | khetar | khet | śet | M |
| A13 | *vṛ́ścika* (scorpion) | bicchū | vīchhī | bichā | vĩchū | M |
| A14 | *úṣṭra* (camel) | ūṭ | ūṭ | uṭ | ūṭ | H |
| A15 | *sūcī́* (needle) | sūī | soy | sũc | suī | M |

---

## Part B: headwords drawn by rule

**Draw:**
- Random pages from a fixed seed (`random.seed(20261121)`, 30 pages from 1–830).
- A separate agent applied the rule mechanically and reported only the headword, gloss, and which languages have forms listed (yes/no). No forms were shown.
- Page 80 had no qualifying entry.
- Two borderline cases were **counted** (decided before the lookup):
  - 4625: G. appears only in a parenthetical "→ G."
  - 5227: G. appears only in the Addenda.

**A leak:** the yes/no information tells Claude which languages have forms. So for Part B, "—" predictions aren't informative, and **Part B is scored only on cells where a form is listed.** Claude predicted forms for the listed languages only.

**Predictions (written before lookup):**

| # | Entry | Headword (gloss) | Listed | H. | G. | B. | M. | Confidence |
|---|---|---|---|---|---|---|---|---|
| B1 | 94 | *agrēgū́* (going in front) | H G B | agvā | āgevo | āguā | | L |
| B2 | 1660b | *\*ujjaṭa-* (uprooted, laid waste) | H G B M | ujāṛ | ujaḍ | ujāṛ | ujāḍ | M |
| B3 | 1767 | *úttara* (upper, northern) | H B M | utar | | utor | utar | L |
| B4 | 1842 | *\*ut-śakna-* (gone up) | H B M | ucaknā | | ucakā | ucakṇẽ | L |
| B5 | 2462 | *ḗka* (one) | H G B M | ek | ek | ek | ek | H |
| B6 | 2998 | *\*kākka* (senior male relative) | H G B M | kākā | kāko | kākā | kākā | H |
| B7 | 3223 | *kuñca¹* (curve, bend) | H B | kũc | | kũcā | | L |
| B8 | 3286 | *kuddāla¹* (spade, mattock) | H G B M | kudāl | kodāḷī | kodāl | kudaḷ | M |
| B9 | 3378 | *kusúmbha* (safflower) | H G M | kusum | kasumbo | | kusumbā | M |
| B10 | 3451 | *kṛṣṇá* (dark, black) | H B M | kānh | | kānu | kānhā | M |
| B11 | 3584 | *krayāṇaka* (goods for sale) | H G M | kirānā | kariyāṇũ | | kirāṇā | M |
| B12 | 4625 | *caturvēda* (containing the 4 Vedas) | H G M | caube | cobe | | caube | L |
| B13 | 5227 | *jiyā́* (bowstring) | H G | jī | jī | | | L |
| B14 | 5884 | *tulayati* (lifts, weighs) | H B M | tolnā | | tolā | toḷṇẽ | M |
| B15 | 6068 | *\*trupyati* (pierces) | H G B M | ṭopnā | ṭopvũ | ṭopā | ṭopṇẽ | L |

---

## Results (lookup and scoring 2026-11-21)

*Forms below are as printed in CDIAL, retrieved from DSAL by two separate lookup agents. Claude did the scoring; it is open to your audit, since self-scoring can be biased.*

### Part A: chosen basic vocabulary (60 cells)

| # | CDIAL entry | H. | G. | B. | M. | Score (H/G/B/M) |
|---|---|---|---|---|---|---|
| A1 | 14024 hásta | hāth | hāth | hāt | hāt | ✓✓✓✓ |
| A2 | 2830 kárṇa | kān | kān | kāṇ | kān | ✓✓✓✓ |
| A3 | 5228 jihvā́ | jīb(h) | jībh, jibhṛī | jib | jībh | ✓✓~✓ |
| A4 | 6391 dugdhá | dūdh | dūdh | dud(h) | dūdh | ✓✓✓✓ |
| A5 | 55 agní | āg, āgī | āgⁱ | āg | āg | ✓✓✓✓ |
| A6 | 8082 pānī́ya | pānī | pāṇī | pāni | pāṇī | ✓✓✓✓ |
| A7 | 10286 mŕ̥ttikā | māṭī, mā̃ṭī, maṭṭī, miṭṭī | māṭī, mā̃ṭī | māṭi | mātī | ✓✓✓✓ |
| A8 | 13281 sarṣápa | sarsõ, sarso | sarsav, sarsiyũ | sarisā, sarsā | śirīs, śiras, śirśī | ✓✓~⊘ |
| A9 | 2877 karpā́sa | kapās | kapās | kāpās | kapās, kāpūs, kap(h) | ✓✓✓✓ |
| A10 | 9349 bhaginī | bahin, bahan | bahεn, bεn, bεnī | bain, buin, bon, bhain | bahīṇ | ✓✓✓✓ |
| A11 | 12753 śváśura | sasur, susar, susrā | sasrɔ | sasar | sāsrā | ✓✓~✓ |
| A12 | 3735 kṣḗtra | khet | khetar, khet | khet | śet | ✓✓✓✓ |
| A13 | 12081 vŕ̥ścika | bīchī, bīchā, bicchū, bīchū | vīchī, vĩchī, vīchu | bichā | vīċũ, vĩċū… | ✓~✓✓ |
| A14 | 2387 úṣṭra | ū̃ṭ | ū̃ṭ, ūṭṛɔ | uṭ | *none* | ✓✓✓✗ |
| A15 | 13551 sūcī́ | sūī, sūā, chū̃chī | soy, soyɔ | sui, sũi, sũc… | sū, sūī | ✓✓✓✓ |

**Part A total:** ✓ 54 (90%), ~ 4 (7%), ✗ 1, ⊘ 1 (3% together).

Three of the misses are cases where CDIAL records an older or dialect form that differs from the modern standard word Claude gave. These are arguably disagreements with CDIAL's coverage rather than plain errors, but they are scored strictly:
- Bengali *jibh* vs CDIAL *jib*
- Bengali *śośur* vs CDIAL *sasar*
- Marathi *ūṭ*, which is in use but not listed

### Part B: drawn by rule (48 scored cells)

| # | Entry | CDIAL forms (H. / G. / B. / M.) | Claude's predictions | Score |
|---|---|---|---|---|
| B1 | 94 agrēgū́ | aguwā, agwā / aguwɔ, agwɔ / āgu / – | agvā / āgevo / āguā | H✓ G~ B~ |
| B2 | 1660b \*ujjaṭa- | ūjaṛ, ujāṛ / ujaṛ, ujāṛ / ujaṛ, ujāṛ / uj̈āḍ | ujāṛ / ujaḍ / ujāṛ / ujāḍ | ✓✓✓✓ |
| B3 | 1767 úttara | ūtar / – / utar / uttar | utar / – / utor / utar | H✓ B✓ M~ |
| B4 | 1842 \*ut-śakna- | usaknā / – / uskāna / usakṇẽ | ucaknā / – / ucakā / ucakṇẽ | H✗ B✗ M✗ |
| B5 | 2462 ḗka (under \*ēkka-) | ek / ek / ek / ek | ek ×4 | ✓✓✓✓ |
| B6 | 2998 \*kākka | kākā / kākɔ / kākā / kākā | kākā / kāko / kākā / kākā | ✓✓✓✓ |
| B7 | 3223 kuñca¹ | kū̃c ("hough") / – / kũcki ("groin") / – | kũc / kũcā | H✓ B~ |
| B8 | 3286 kuddāla¹ | kudāl… / kɔdāḷɔ, kɔdāḷī / kudāl / kudā̆ḷ | kudāl / kodāḷī / kodāl / kudaḷ | H✓ G✓ B~ M✓ |
| B9 | 3378 kusúmbha | kusumbh…, kusum / kasumbɔ / – / kusũb, kusũbā | kusum / kasumbo / kusumbā | ✓✓✓ |
| B10 | 3451 kr̥ṣṇá | kānh / – / kāna / kānhī, kānhū | kānh / kānu / kānhā | H✓ B~ M~ |
| B11 | 3584 krayāṇaka | kariānā, kirānā / kiriyāṇũ / – / kirāṇā | kirānā / kariyāṇũ / kirāṇā | H✓ G~ M✓ |
| B12 | 4625 caturvēda | caube, caubā / cobɔ / – / ċaubā | caube / cobe / caube | H✓ G~ M~ |
| B13 | 5227 jiyā́ | jeuṛī, jeuṛā / jevrī (addenda) | jī / jī | H✗ G✗ |
| B14 | 5884 tulayati | tulnā / – / tulā / tuḷṇẽ | tolnā / tolā / toḷṇẽ | H~ B~ M~ |
| B15 | 6068 \*trupyati | turupnā / ṭupvũ / turpā / ṭupṇẽ | ṭopnā / ṭopvũ / ṭopā / ṭopṇẽ | H✗ G~ B✗ M~ |

**Part B total (48 cells):** ✓ 26 (**54%**), ~ 15 (31%), ✗ 7 (**15%**).

### Does Claude's confidence track its accuracy?

| Confidence | Part A ✓ | Part B ✓ | Part B ✗ |
|---|---|---|---|
| H | 22/24 (92%) | 8/8 (100%) | 0 |
| M | 30/32 (94%) | 13/20 (65%) | 0 |
| L | 2/4 | 5/20 (25%) | **7/20, all the ✗ cells** |

**Yes, it does.** Every outright error in Part B came from an item Claude marked low-confidence.

### How Claude goes wrong

1. **Substituting a familiar word that looks right.** Claude gave the better-known Hindi word in place of the actual descendant:
   - *ucaknā* for *usaknā*
   - *tolnā* for *tulnā*
   - *ṭopnā* for *turupnā*
   - *jī* for *jeuṛī*

   This is the **most dangerous error for the study**, because it means assigning a word to the wrong source, and that corrupts the old/new marking.
2. **Vowels and endings in Gujarati, Bengali and Marathi** (*āgevo* vs *agwɔ*, *kānu* vs *kāna*, *cobe* vs *cobɔ*). The right word, but with inexact details.
3. **Meaning drift that goes unnoticed:** CDIAL's *kū̃c* means "hough" (the back of the knee), not "bend".
4. **Over-predicting from the modern standard language** (Marathi *ūṭ*). A form exists today, but CDIAL doesn't count it as a descendant (it may be a borrowing).

### What this means for the study

- **On a typical (random) entry**, Claude's draft is exactly right about half the time, the right word but inexact about a third of the time, and wrong about one time in seven. On very common vocabulary it is about 90% right.
- **Every value drafted by Claude that goes into the tests must be checked against a source.** Checking a sample is not enough: a 15% error rate, concentrated in exactly the less common items that carry the most weight in the analysis, would blur the signal.
- **Claude's confidence labels are useful for triage**, e.g. which items to check first or where to bring in the user's judgement. They don't replace checking.

**Limits of this test**
- Small: 30 entries, 108 cells.
- Part A was chosen by Claude.
- In Part B, the draw revealed which languages have forms.
- Claude scored itself.
- CDIAL is the reference, but its forms are sometimes older or from dialects rather than the modern standard.
- The cell-level tables above allow re-scoring.
