# Five-step test of 20 forms: rules, sources and the *eṭho* search

> **Replaced by `12-bayesian-method.md` (2026-12-24).** The labels in the rules below are no longer used, and an arc of neighbours no longer settles a form. Kept here: the original rules, the list of forms, the sources, and the *eṭho* search. **The evidence for each form is in `11-verdicts-explained.md`.**

## Rules, fixed 2026-12-23 before any lookup (steps 1-3 proposed by the user, adjusted together)
1. **Map it.** Which varieties have the form, which do not? From Vaani (stock-phrase and standard speech removed where possible) and Turner's lists of modern forms. No groups or centre assumed.
2. **Did the varieties without it ever have it?** Evidence: Turner's medieval forms (Pali, Prakrit, Apabhramsha) and old stages (Old Hindi, Old Awadhi...). A form that was general in the medieval period, or recorded in an old stage of a variety that now lacks it -> **neutral**. No record either way -> **unknown** at this step. Silence is never taken as absence.
3. **Was it already regional in the earliest regional records?** Regional evidence before about 1200 CE counts; the earlier the stronger. Literary languages that are not tied to a place do not count.
4. **Could it have spread, or happened twice?** *Spread:* the varieties that have it form an unbroken chain of neighbours. *Twice:* the change is common across the world's languages (a sound weakening, "stay" > "be", postposition > case).
5. **Do several forms pick out the same varieties?** Only forms that pass 2-4 are compared.

**Verdicts:** *neutral* (the others had it too), *explained* (spread or easy to repeat), *unknown* (records cannot say), *counts* (passes 2-4).
**Guards against bias:** Turner's medieval and ancient evidence is extracted by a script and judged separately from the modern distribution; every historical claim cites an entry or is marked **[memory]**, and a verdict of *counts* may not rest on memory. Claude already knows many of these distributions, so the judging is not truly blind.

## The forms (chosen before lookup: every form the user raised, Southworth's diagnostics, and Study C survivors)
| # | Form | Examples |
|---|---|---|
| 1 | *chh-* as "is" | chhe, aachhe, achhi |
| 2 | *b-* as "is" | baa, baate |
| 3 | *-l-* perfect participle | lagelo, rakhala |
| 4 | *-r-/-d-* perfect participle | lagero |
| 5 | *-tavya* infinitive / *-b-* future | karvu, korbo |
| 6 | *-s-* future | karish, karsi |
| 7 | *-l-* future | karela, jaavla |
| 8 | negative *nath-* | nathi |
| 9 | negative *naikh-* | naikhe |
| 10 | masculine *-o* | kaalo, ghodo |
| 11 | *ghan-* "much" | ghano |
| 12 | *eth-* "leftover food" | ethu, eto |
| 13 | *maati* "soil" (a from r-vowel) | maati vs mitti |
| 14 | *kad-* "ever" | kadi vs kabhi |
| 15 | *bhitar* "inside" | bhitar vs andar |
| 16 | long vowel for old double consonant | laag-, kaal vs lag-, kal |
| 17 | *l* > retroflex l | kaalo with retroflex l |
| 18 | genitive "me" with experience verbs | amar, mare |
| 19 | counting words *-ta/-go* | ekta, ego |
| 20 | *chh/ch* > *s/h* | se for chhe, haalo |

## Outcome
None of the 20 passed every step (10 stopped at step 2, 6 at step 4, 4 for lack of records), so step 5 had nothing to compare. **This is not evidence against Inner-Outer:** the data hold very few regional records from before 1200 CE (Ashokan and Niya; the rest are later or not tied to a place), so almost no form could have passed step 3.

## Sources and limits
- **Modern use:** Vaani, share per speaker, standard-speech speakers set aside, with Assamese, Nepali, Garhwali, Kumaoni, Khortha, Sadri, Surgujia and Surjapuri added. Transcripts, not audio, except *ḷ*. Kumaoni and Garhwali speakers often use Hindi.
- **History:** Turner's dictionary plus old-stage vocabularies, from the open Jambu dataset (the dictionary's own site was unreachable).
- **Not blind:** Claude judged history separately from the maps but knew many of the distributions already.
- **Code:** `studyC/code/five_map.py`, `five_chain.py`, `five_history.py`, `five_history2.py`, `five_turner_modern.py`. Per-speaker data: `studyC/results/five_map_speakers.parquet`.

## Search for *eṭh-* "leftover food" in the gap, 2026-12-24

**Hit, fixed before searching:** a word shaped like *eṭh-/aiṃṭh-/ãṭh-* meaning food left over or polluted by eating. *Aiṃṭhnā* "to twist, be proud" does not count.

| Variety | Word for leftover / eaten-from food | Source |
|---|---|---|
| Sindhi, Dhatki, Gujarati | *āṭho*, *eṭho*, *eṭhũ* | Turner 1067; Jambu |
| Mewari | *ẽṭāṛo* | Mewari dictionary, via Jambu |
| **Malvi** | ***aiṃṭho***: "...*jūṭhan*" listed as one sense | [Hindwi](https://www.hindwidictionary.com/meaning-of-aintho) |
| Haryanvi, Kannauji, Bundeli, Bagheli, Braj | *jūṭh-* only; *aiṃṭh* there (not checked for Bagheli) means twist or pride | [Hindwi](https://www.hindwidictionary.com/meaning-of-ainth), Turner |
| Awadhi, Chhattisgarhi | *jūṭh-* only: see the next section | next section |
| **Bhojpuri** | ***niraiṭh*** "not yet eaten from": *khāek abahī niraiṭh bā*. The plain word was not found | [Hindwi](https://www.hindwidictionary.com/meaning-of-nirith) |
| **Magahi** | ***aiṭh*** "*jūṭhā*, that which is not *niraiṭh*"; also *juṭṭhā* | [Hindwi](https://www.hindwidictionary.com/meaning-of-aith) |
| Maithili, Bengali, Odia | *aiṃṭh*, *ẽṭo*, *aiṃṭhā* | Turner; Hindwi; one Vaani speaker each for Bengali (Jamtara) and Odia (Khordha) |
| Marathi | *uṣṭā*, a different word | one Vaani speaker, Nagpur |

**What this shows**
1. The gap is smaller than Turner suggests. The word reaches Malwa from the west and Bhojpuri from the east.
2. Bhojpuri keeps the opposite, and the plain word was not found there. That is what a retreating word looks like.
3. *Jūṭh-* is found nearly everywhere, including Gujarati, Bengali, Odia and Magahi, beside *eṭh-*. So it could have replaced *eṭh-* in the middle. This is possible, not shown.

**Weak or misleading evidence, not relied on**
- [Rekhta](https://www.rekhtadictionary.com/meaning-of-aithaa) and Hindwi list *aiṭhā* "*jūṭhā*" as Hindi, but the only example is credited to "Prithiraj", probably the 16th-century poet of Bikaner **[memory]**, which would make it Rajasthani.
- *Aṭhvāṛo* "leftover food" in Marwari comes from a [Jaipur website](https://www.jaipurlive.com/post/aathwado-thali-ka-sabse-sacha-shabd) and has a different first vowel.
- Vaani is almost silent: 5 clear uses of any word for leftovers in about 346,000 utterances (the languages added on 2026-12-23 were not searched).
- Hindwi compiles other dictionaries; the originals were not seen. The Malvi entry mixes several senses in one line.

### Awadhi and Chhattisgarhi checked, 2026-12-24

Same rule for a hit, plus the opposite (*niraiṭh*). **Neither has it. Both use *jūṭh-*.**

| | Dictionaries | Web writing (FineWeb-2) |
|---|---|---|
| **Awadhi** | [Wiktionary's Awadhi-Hindi dictionary](https://hi.wiktionary.org/wiki/विक्षनरी:अवधी–हिंदी_शब्दकोश), about 8,400 entries: *juṭhail, juṭhihā*. [Dwivedi's Avadhi Kosh, 1955](https://archive.org/details/loxd-avadhi-kosh-by-ramagya-dwivedi-sameer-hindi-dictio), machine-read scan: *jūṭh, juṭhārab, juṭhihā*. Every *aiṭh-* entry means twist, pride or grab | 1,925 documents: *jūṭh-* 32, *eṭh-* "leftover" 0 |
| **Chhattisgarhi** | none could be searched. The [Gurtur Goth dictionary](https://dictionary.gurturgoth.com/) refuses automated requests and was left alone | 12,969 documents: *jūṭh-* 148, *eṭh-* "leftover" 0. The unclear cases were read one by one: twisting, pride, grabbing money, bangles |

**The search can find the word where it exists:** the same search turns up Maithili *aiṃṭh khāe lel* "to eat (someone's) leavings".

**Bhojpuri *niraiṭh* has drifted:** in web writing it means "pure" (a "*niraiṭh* language"; staying *niraiṭh* for the Chhath fast). That fits an old word whose base has gone.

**What changes**
1. The gap is now shown for the modern language: *jūṭh-* and no *eṭh-* in Haryanvi, Braj, Kannauji, Bundeli, Bagheli, Awadhi and Chhattisgarhi. It is not just a hole in Turner.
2. Unlike *-l-*, no southern route is known: Marathi has *uṣṭā*, and nothing was found in Halbi. This part is thinly checked.
3. Bhojpuri suggests a retreat at the eastern edge, but nothing shows the word was ever in the middle.

**Still open:**
- **Is it one word?** Turner derives all the forms from an unattested *\*ācaṣṭa* "tasted". The Maithili dictionary on Wiktionary gives a different source, *apamṛṣṭa*. If west and east have different sources, there is no link to explain.
- **Older texts from the middle** (Old Awadhi, Braj) may have it. Not searched.

Code: `studyC/code/ethu_search.py`, `ethu_corpus.py`, `ethu_corpus2.py`.

**Prakrit:** the deśī words for "leavings" do not include anything like *eṭho* (`12` section 9).
