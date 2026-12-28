# Reading notes

## Overview
Three papers. Cathcart 2020, the closest earlier study, has its own overview [below](#cathcart-2020-main-text-read-in-full-appendix-tables-skimmed).

**Kauhanen and Burridge.** Do two published models of language maps change how we should test one migration against two?

**Answer:** yes, in three ways.
1. Our model lets neighbours influence each other equally. Burridge shows that densely settled areas push their words outwards. That is a way to get a shared middle with *one* migration, and we left it out.
2. Kauhanen's model can be worked out exactly through time, where ours needs an approximation. It could serve as a second, independent model.
3. Neither paper gives a ready method for our problem. Kauhanen measures only *relative* proneness to change, from hundreds of languages, and assumes no migration.

## Kauhanen, Gopal, Galla & Bermúdez-Otero 2021 (read in full, with supplement)
**Model.** At each step a language either changes by itself, or copies the feature of *one* randomly chosen neighbour, sometimes wrongly. This runs until it settles.

**Result.** Two numbers from the map, how common a feature is and how often neighbours differ, give one number: the ratio of changes to faithful copies ("temperature").

**Limits that matter to us**
- It ranks features. It gives no rate per year.
- It assumes the maps have settled, all neighbours count equally, and nothing like a migration happened.
- It uses 35 features of grammar and sound, not words, each in at least 300 languages. We have 31.
- Agreement with an independent method was weak on all 24 shared features (0.37, p = 0.08). It rose to 0.68 only after four outliers were removed. Eastern and Western hemispheres agree at 0.52.

**Useful to us.** Because each copy comes from one neighbour, the average map and the agreement between any two languages follow exact equations through time, if copying errors are equally likely both ways.

## Burridge 2017 (main text read in full, appendices skimmed)
**Model.** Speakers follow the *majority* of what they hear, and hear more from densely settled places.

**Results**
- Dialect lines straighten and shorten, like a surface under tension.
- Lines are pushed away from dense population, and drawn to dents in coasts or borders.
- So lines of different words bundle together with no shared historical cause, and the end state depends little on the early history.
- Starting conditions are "set by the most recent major population upheaval", which is how we now treat a migration.

**Limits that matter to us**
- New words never appear in the model.
- For England, the map was compared with another linguist's *prediction* of future dialects, not with observed ones.
- The tendency to follow the majority was set from one dialect border, and is weak (1.1, where 1 means plain copying).

## Two checks on an invented 7 x 7 grid (`studyC/code/copying_rule_check.py`)
**Does the copying rule decide how long an old line lasts?** Only partly. Both rules were set to give equally patchy maps. K is the strength of following neighbours.

| Contrast left | Follow the majority | Copy one neighbour |
|---|---|---|
| Half, K = 0.6 | 0.7 changes per language | 0.7 |
| Half, K = 0.9 | 0.9 | 0.7 |
| A tenth, K = 0.6 | 1.5 | 2.5 |
| A tenth, K = 0.9 | 1.6 | 1.7 |

**Does a dense middle look like a migration?** In part. Everything starts random, with no migration, at K = 0.6:

| Middle | Middle agrees within itself (8 of 9 or more) | Neighbours differ inside the middle | across its edge | elsewhere |
|---|---|---|---|---|
| Same density | 28% | 0.32 | 0.32 | 0.33 |
| 3 times denser | 39% | 0.27 | 0.30 | 0.35 |
| 10 times denser | 44% | 0.25 | 0.23 | 0.36 |

The middle shares more words, as in our data. But no wall forms at its edge: its words spill outwards. So density alone explains the shared middle better than a sharp line round it.

## What to change in the design
1. Let denser neighbours count for more, by an amount learnt from the words, in **both** stories.
2. Add one-migration histories with a dense middle to the tests. The model must not call them two.
3. Consider a second model that traces each word back in time to where it was copied from.

## Cathcart 2020 (main text read in full, appendix tables skimmed)
*Read from the arXiv version; page numbers are its own. Main text (p1–36) read in full. Appendix tables skimmed (p44–100). Maps read by eye from the PDF. **[Inferred]** marks my reading, not the author's statement.*

### Overview
**Question:** if Indo-Aryan once had two dialect groups, do sound changes recover them, and do they look like Inner and Outer (p2, p8)?

**Answer:** each language draws mostly on one of two groups, far more than in shuffled data (p20–21). The groups match Inner-Outer only partly. The author claims "at least vague support for an areal core and periphery" (p34).

**For us:** it does not test one migration against two. In neither of its maps do Gujarati and Marathi group with Bengali and Assamese (p25–26) **[inferred]**.

### Data
- **Source:** Turner's dictionary of Indo-Aryan. Each modern word is paired with its Sanskrit headword (p11).
- **Size:** 31,157 words, 33 languages (p11). Very uneven: Hindi 3,119 and Marathi 2,520, but Awadhi 420 and Braj 75 (p12).
- **Sound changes** are found automatically, as "A became B between C and D" (p11–13).
- **Kept:** changes to 16 Sanskrit sounds that Southworth or Gair thought telling, if seen more than 5 times. That gives 1,408 outcomes in 535 settings (p13–14).
- **Left out:** grammar, stress, in-between stages (p13–14, p35). Kashmiri and Romani are missing from the table (p12); I found no reason given.

### Model
A **mixed-membership model**: each language is a blend of hidden groups, and each group has its own habits of sound change.
- **Groups:** fixed at two, not tested (p16, p36). They are not told which is Inner.
- **Words:** each word comes whole from one group, so mixing means borrowing words (p10). Sound changes spreading by themselves are not modelled (p10).
- **Two versions.** *Dirichlet:* each setting is separate. *Logistic normal:* similar changes tend to go together (p14–15).
- **Key number, β:** below 1, languages lean on one group; above 1, they blend smoothly (p10–11, p20).
- **Geography** is used only to draw maps (p10–11). **Time, dates, neighbours and migration** do not enter **[inferred from the model, p16–17]**.
- **Fitting:** a fast approximation (variational inference) from four starts (p18–19). Most values agree across starts, not all (p20).
- **Checks:** four shuffles of words among languages (p20–21), firmness of word assignments (p28–29), re-creating the data (p30–34). No held-out words (p28).

### Results
**Cohesion.** β is about 0.05 to 0.15 in real data (read off p22) and mostly above 1 when shuffled (p21).

**Grouping**

| Version | One group | Other group |
|---|---|---|
| Dirichlet (p21, p25) | Marathi, Konkani, Gujarati, Marwari, some Pahari | Nearly all others, from Sindhi and Hindi to Bengali; Odia leans this way |
| Logistic normal (p21, p26) | Hindi, Panjabi, Sindhi, Gujarati, Marathi, Konkani, Bhojpuri, Maithili, "Bihari"; Awadhi and Braj less firmly | Bengali, Assamese, Odia, Nepali, Kumaoni, Sinhala, Maldivian; Pahari is split |

- **How sure:** the second map runs only from about 0.25 to 0.75, not 0 to 1 (p26).
- The second version assigns words more firmly (p33). The author refuses to prefer it for fitting the hypothesis, which would be circular (p23).

**Sound changes**
- ***kṣ > ch*** marks the Outer-like group (p23). But only in some settings: before *o* at the start of a word it is 69% against 36% (p27); before *u*, 23% against 31%, the other way (p70).
- ***n, ṇ, l*:** one group has retroflex *ṇ, ḷ*, the other dental *n, l*. This is the sharpest split, often near 100% against 0% (p23, p27, p91).
- ***r̥ > a* (Outer) or *i* (Inner)**, Southworth's claim (p6): mixed. It fits in one setting (*a* 89% against 26%, p88) and reverses in another (*i* 82% against 58%, p77) **[inferred from the tables]**.
- ***l > n*,** also claimed as Outer (p6): no clear split at the start of a word (p27).

**The author's conclusion:** strong support for cohesion *if* two groups are assumed, vague support for core and edge (p34), and no overwhelming support for Southworth's version (p36).

### Limits
**Stated:** two groups assumed (p36); no stress, in-between stages or grammar (p35); data underused (p35); odd retroflex result, perhaps from the choice of sounds (p34); more checks needed (p34).

**Mine [all inferred]**
1. **The shuffle test is weak evidence for two groups.** Any real difference between languages would pass, including ordinary spread between neighbours.
2. **No one-group or three-group rival was fitted.** Re-creation is 65% against 32% for random settings, but knowing a word's group adds nothing (0.6489 and 0.6490, p30).
3. **The second map and its tables do not fit together.** Group 1 has *kṣ > ch* and almost always *ṇ* between vowels (p27, p91). The text links *ch* to the Outer-like group but *ṇ* to Hindi's group (p23). On the map group 1 is Bengali, Assamese and Nepali, which mostly have dental *n*. Group labels may have been mixed up between runs or figures. The public code (p19) could settle it. Until then, use this map with care.
4. **The sounds were chosen because Southworth thought them telling,** which favours finding those groups.

### For us
**(a) Adopt**
- Let related sound changes count as linked, not as separate witnesses (p15).
- Check which languages and features the model re-creates badly (p30–34).
- Do not choose a model because it gives the hoped-for map (p23).

**(b) Check ours against**
- *ṇ* and *ḷ*: the sharpest split here. Do our maps of them follow the middle, or a west-east line?
- *kṣ > ch*: left out of our List S as too rare or thinly recorded (`13`), so this evidence adds to ours.
- Pairs: Gujarati–Marathi–Konkani together in both maps; Bengali–Assamese together in both; Marathi apart from Bengali in both.
- Not independent: our sound patterns were checked against Turner too (`13`).

**(c) Ours adds** neighbours, border strengths, time, a strong centre, word choice, late loans as a control, and a one-migration rival. **Ours misses** the paper's scale (31 patterns against 535 settings) and partial membership: a language can be 70% one group.

**(d) Against our assumptions**
- **Who is Outer?** The paper's map of Southworth's view puts Awadhi, Bhojpuri, Maithili and Nepali *outside*, and Gujarati, Sindhi and Marwari *inside* (p24). We treat Awadhi as middle and Gujarati as edge. Any comparison must say whose groups it uses.
- **One outer group?** The paper's maps split the western edge from the eastern. So they do not support an old split with both on one side. Nor do they rule it out, since spread between neighbours was not modelled **[inferred]**.
- **Two groups are not two migrations.** Southworth has the Outer group leaving the same north-western homeland first and the Inner later (p7).

