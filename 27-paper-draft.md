# A middle that agrees with itself: testing the Inner–Outer hypothesis of Indo-Aryan in 31 languages

*First draft, 1 January 2027. Not reviewed by a historical linguist. Still to settle: author line, journal, and the points listed at the end. Numbers in brackets are notes in this repository, which hold the full methods and tables.*

## Summary
The Inner–Outer hypothesis says that the Indo-Aryan languages at the edges of the region, such as Marathi, Odia and Bengali, share features that the languages of the middle lack. In its older form it adds a cause: two migrations. We kept these claims apart and asked three questions.

1. **Do outer languages share things the middle lacks?** Yes, a few. Of 399 word forms and sound patterns in 31 languages, the clearest are *bais-* "sit", and the pair *pūt* "son" and *dhī* "daughter".
2. **How strong is the pattern?** Weak as a whole. Eight forms meet our rules, against about three by luck, but that count changed as word groupings were corrected, and the excess goes away under most other ways of drawing the middle. The reverse pattern is stronger: the middle shares 19 forms, against about four by luck.
3. **One migration or two?** Today's words can't tell. A method tested on invented histories gives odds of 1.0 to 1. This is not evidence for one migration, because the method would miss most real second ones.

The most striking fact is therefore a middle that agrees with itself, not a ring that does. We explain why maps of present-day words can rarely date such a pattern, and what evidence could.

## 1. The question
**The claim has two parts.** One is about the map: the edges share something the middle lacks. The other is about history: Indo-Aryan speakers came in two waves, and the second pushed the first outwards (Hoernle 1880; Grierson). Evidence for the map is not by itself evidence for the history.

**The usual objections** are that the shared features cross each other instead of following one line (Masica 1991), and that many of them are recent (Chatterji 1926). Southworth (2005) revived the idea with a narrower list of shared innovations. Cathcart (2020) tested it with a statistical model of sound changes from Turner's dictionary, and found at least vague support for a core and a periphery, but no overwhelming support for Southworth's version. His model assumes two groups and does not ask about migrations. By our reading of his maps, neither puts Gujarati and Marathi together with Bengali and Assamese.

**What we do differently**
- No published grouping is used to decide which languages are "inner".
- Every form is counted, not only those known to fit.
- The same forms are tested in reverse: what does the *middle* share?
- The one-or-two question is put to a method whose error rates are known.

## 2. Data
- **Languages:** 31, from Kashmiri to Assamese and Konkani.
- **Word lists:** Grierson's 1928 questionnaire, which asked every language the same 168 items; modern published lists and field surveys; and sound patterns drawn from Grierson's list. Together they give 399 forms for the catalogue [13, 21].
- **Word origins:** words were grouped by descent, using Turner's dictionary where possible. Late loans from Persian, Arabic and English count as unknown.
- **Recordings:** everyday speech from across the region was used for one sound, retroflex *ḷ*. Transcripts only located the words, and the sound itself was classified from the audio [07, 08].

## 3. Questions 1 and 2: what the outer languages share
### How it was tested
**The middle was learnt from the data.** Each of 148 forms was given its own best boundary. A language is "inner" if it falls inside those boundaries more often than in invented maps. When a form is judged, that form and its relatives are left out first, so none helps to draw the middle it is judged by.

**An outer similarity** must be found in at least three outer languages, in areas at least 90 degrees apart as seen from the middle, and in at most a quarter of the inner ones. It must also show a gap between outer and inner that luck gives in at most 5% of cases. "Luck" means maps whose answers were shuffled between languages [21].

These rules were fixed before the table was computed, but after 148 of the maps and a first table of words shared by the edges had been seen. They are not blind.

### The middle
It has 19 languages, centred on Braj, Bundeli, Kannauji, Bagheli and Awadhi, and it reaches Rajasthan, Bihar and the central hills. The other 12 are Sindhi, Kutchi, Gujarati, Marathi, Konkani, Odia, Bengali, Assamese, Punjabi, Lahnda, Dogri and Kashmiri. Gujarati, Garhwali, Kumaoni and Nepali lie close to the line.

**Compared with the published groups,** after the catalogue was finished (`studyC/results/published_maps.csv`):

| Group | Same side as ours | Random patches that match as well: placed anywhere, grown round Braj | We say outer, they say inner | We say inner, they say outer |
|---|---|---|---|---|
| Grierson | 20 of 27 | 12%, 19% | Gujarati, Punjabi, Dogri | Maithili, Magahi, Bhojpuri, Sadri |
| Southworth | 23 of 30 | 5%, 9% | Punjabi, Lahnda, Dogri | Maithili, Magahi, Bhojpuri, Sadri |

*Languages that a scheme leaves open are not counted: the Awadhi group and Kashmiri for Grierson, Kashmiri for Southworth. Southworth's groups are taken from a summary on Wikipedia. Cathcart's map of his view is different: it puts Gujarati, Sindhi and Marwari inside. Against a rough coding of that version, our match is no better than luck (18 of 30). His book has to be read before this comparison is used.*

So the match is no better than a compact middle round Braj could give by luck. **The clearest disagreement is Bihar,** which both schemes put outside.

### The outer similarities
| Form | Outer | Inner | Grade |
|---|---|---|---|
| *bais-* "sit" | 11 of 11 | 4 of 20 | firm |
| *pūt* "son" | 9 of 10 | 4 of 19 | firm |
| *dhī* "daughter" | 8 of 12 | 0 of 18 | firm |
| *th-* "from" | 3 of 12 | 0 of 19 | likely |
| *mūl* "root" | 5 of 11 | 0 of 19 | likely |

*Firm: luck gives as large a gap in 1% of shuffled maps or fewer. Likely: 1 to 5%. Totals differ because some languages have no answer, and because the middle is redrawn without the form being judged. Three weaker forms also pass: "how", "here", and au > ō. With 399 forms tried, a few would pass by luck.*

- **Only *bais-* holds under every way of drawing the middle** that we tried (11 of 11). *Dhī* holds in 7, *pūt* in 5.
- **The two "likely" ones are shaky.** *Mūl* leans on Bengali, where it may be a learned word. *Th-* counts only because Gujarati falls outside.
- **Most are old words that the middle has replaced.** Sharing an old word doesn't show that languages once formed a group. Shared *new* features would be better evidence, and none of our firm cases is new. *Th-* "from" is a candidate.
- **The middle once had most of them too.** Older texts or dialects of the middle have *bais-*, *pūt*, *dhī* and *mūl*.
- **Several well-known features miss our rules,** and others could not be tested (see Limits). The past in *-l-* fails because Bihar falls inside our middle. If Bihar and Sadri are counted as outer, it stands at 9 of 16 against 0 of 15. But four of the eight forms then drop out, and five are left, against three by luck. That was tried after seeing the data, so it is a lead, not a result.

### Is it more than luck?
| Test | Outer similarities | By luck |
|---|---|---|
| The rule fixed in advance | 8 | 3; as many in 2.3% of shuffled sets |
| Without the question words, which are hard to match | 6 | 3; as many in 11.9% |
| Only the strictest grade | 4 | under 1; as many in 0.2% |
| Only forms that at most 15% of the middle has | no longer above luck | as many in 16.4% |
| Ten other ways of drawing the middle | above luck in 1 of 10 | |
| Invented maps of smooth random patches | 8 | 8 |

Our split also gives more outer similarities, relative to luck, than 99% of patchy and 97% of ring-shaped splits of the same languages. That favours an outer group, but it leans on a middle learnt from the same lists.

**The count moved as errors were fixed.** The first run gave five, no more than luck. Eight came after an independent check regrouped 613 words, for inner and outer languages alike. One known case, *rūpā* "silver", was expected to pass and did not.

**So the outer pattern is suggestive, not established.** The test also misses real cases: a layer of 10 to 20 shared old words could go unnoticed.

**The middle is another matter.** It shares 19 forms, among them *baiṭh-* "sit", *bēṭī* "daughter" and *k-* "of", against about four by luck and about ten in smooth invented maps. This holds however the middle is drawn. Two things temper it: the middle was learnt from these lists, and 8% of ring-shaped splits share as many, because compact groups share words anyway. The modern lists may also make the middle look more alike than it was.

### One sound, from recordings
Retroflex *ḷ* was heard in "black" and "yellow" in nearly all samples from Gujarati, Marathi, Konkani and Odia, in about two thirds from Rajasthan (labelled Marwari or Rajasthani) and in half from Punjab. It was not found in Bengali, Chhattisgarhi or Halbi, and only once in 33 Bhojpuri words. In Haryana (3 of 31) and western Uttar Pradesh (0 of 34) standard Hindi may hide it. It therefore follows none of the published groupings. Each area has 15 to 45 words, and the classifier was checked against one listener.

## 4. Question 3: one migration or two?
### The idea
If a second migration took place, some meanings started with different words on the two sides of a line. Since then, words have been replaced and copied between neighbours, which blurs the line. The question is whether enough of it is left to see.

**We invented histories where the answer is known.** In each one, languages make new words and copy neighbours for 3,500 years. Copying depends on how easy a border is to cross, on population, and on centres of power. These settings are unknown, so they were varied widely, and in the same way for both stories. Strong centres, hard borders and kingdoms occur in both.

**A small neural network learnt to tell the two kinds apart,** and gives odds. Two separate sets of meanings were used: 93 that change fast and show how easily words cross each border, and 59 that change slowly and carry the test. Published replacement rates sorted them, not their maps. Meanings without a published rate went to the first set [22, 23].

### The result
| Question | Odds for "yes" | Range when a tenth of the words is left out |
|---|---|---|
| **Two migrations rather than one?** (assuming no later burst of new words) | **1.0 to 1** | 0.9 to 1.2 |
| Is there a line of any kind, old or recent? | 0.7 to 1 | 0.4 to 0.8 |

Neither comes near our bar of 20 to 1, in either direction. Leaving out any one language, cleaning the words in four ways, or training fresh networks changes no reading [25].

**This was the second attempt.** In the first, a rule fixed in advance stopped the run before any odds were worked out, because the real slow words were more alike everywhere than the invented ones. The fault was in the invented histories, and it was corrected before any odds were seen. The second attempt is weaker evidence than a clean first one would have been, because its histories were matched to ten overall figures of the real test words.

### Why it can't tell
- **The method often misses.** With a real old split and no later burst, it reaches 20 to 1 in 9% of invented histories. With neither a split nor a burst, it raises a false alarm in 0.7%. So "can't tell" was always the likeliest outcome, whichever story is true.
- **The trace fades.** About half of an old line's mark on slow words is gone by today.
- **A later burst looks the same.** If one centre spread many new words over the middle at a later date, the map is nearly the same as after an old split. In histories with only such a burst, the method wrongly says "two" in 13%.
- **Searching for the line rewards luck.** Picking the best of 200 lines finds one in 47% of histories that have one and in 22% of those that don't. Adjusting the line to fit better makes it 93% and 80% [24].

**Earlier versions of this study leaned first to one migration and then to two.** Both leans were withdrawn after errors were found [18, 25].

## 5. What could settle it
These figures come from invented histories without a later burst. They compare kinds of evidence, and use looser matching than the main test [26].

| Evidence added to today's words | Real old splits clearly found |
|---|---|
| Nothing | 16% |
| 20 items that change very slowly, such as endings | 21% |
| A line fixed from outside, with 3 of 31 languages misplaced | 24% |
| Both | 33% |

*If later bursts are allowed, today's words alone find 0.3% instead of 16%.*

- **A line from outside** would have to come from archaeology, genetics or some other source that owes nothing to these words.
- **Endings and grammar words** help only if they change slowly *and* carry old splits as often as ordinary words do. That is untested. In one study of other languages, grammar changed faster than words (Greenhill et al. 2017).
- **Ancient texts** help little by themselves, because they speak for few places. Nobody recorded everyday speech around Mathura, Delhi and Kannauj before about 500 CE [24].
- **Genetics and archaeology** could look for two arrivals directly. We have a plan for this, but no results [19].

## 6. Discussion
**The pattern on the map is mainly a middle that agrees with itself.** How it came about is open. The Ganges plain and its neighbours may have copied from each other over a long time, or an incoming group may have started out alike.

**Every clear outer similarity can be told either way.** With *bais-* "sit", one story says that everyone had it and the middle moved to *baiṭh-*. The other says that the two words came with two groups. The first has to explain why most of the middle moved and none of the edge. The second has to explain why old texts of the middle have both.

**A missing early record proves nothing.** We never treat a word as young because no old text has it. Chatterji's objection, that features first recorded after 1000 CE can't be old, is weaker than it looks, because so little early speech of these places was written down.

## 7. Limits
- **Some of the classic evidence was not tested:** the futures in *-b-*, *-s-* and *-g-*, the verb endings for "I" and "you", and pronouns attached to verbs and nouns. So this is not a verdict on Grierson's or Southworth's full lists.
- **The middle is not sharp.** Moving Gujarati across the line lowers the count of outer similarities to 6 or 7.
- **The modern lists are uneven.** Ten languages, mostly outer, come from published lists and not from field surveys.
- **Word histories** rest on a digital copy of Turner's dictionary and need checking by a historical linguist.
- **Sinhala, Dhivehi, Romani and Domari were not tested,** though they left early and could matter most.
- **The one-or-two method misses lines along the coast** almost completely, and assumes that hidden loans are few.
- **The invented histories are simpler than real ones.** We checked them against the real border words, not against known histories of other language families.

## Help from AI
The design, analysis and writing were done by Siddhant working with an AI assistant, Claude. Separate AI readers audited the main steps and found several errors, which are on record in the notes. Who contributed which idea is listed in [09](09-ideas-and-credits.md). No human specialist has checked the work yet.

## Sources
**Read in full or in the main part:** Cathcart, C. (2020), *A probabilistic assessment of the Indo-Aryan Inner–Outer Hypothesis*, Journal of Historical Linguistics 10(1): 42–86. Turner, R. L. (1962–1966), *A Comparative Dictionary of the Indo-Aryan Languages*, was used as a database.

**Used for data, to be cited in full:** the published replacement rates of Pagel and Meade, the digital etymological database Jambu, and the other sources of the modern word lists, including Kogan (2016) [13, references].

**Known to us only through summaries, and to be read before submission:** Hoernle (1880); Grierson, *Linguistic Survey of India* (1903–1928), apart from the 1928 word list; Chatterji (1926), *The Origin and Development of the Bengali Language*; Masica (1991), *The Indo-Aryan Languages*; Southworth (2005), *Linguistic Archaeology of South Asia*; Greenhill et al. (2017), *Evolutionary dynamics of language systems*, PNAS.

## Before this can be submitted
1. Read the sources known only through summaries, Southworth first, and check every claim made about them here.
2. Have a historical linguist check the histories of *bais-*, *pūt*, *dhī*, *th-* and *mūl*.
3. Decide whether to add the grammar and archaeology checks or publish without them.
4. Choose figures. The [sixteen maps](studyC/results/outer_maps.png) and the [map of *ḷ*](studyC/results/map_l.png) are ready.
5. Settle the author line, and the journal's rules on AI help.
6. Confirm the licences and credits of all data sources.
