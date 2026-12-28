# Reading notes

## Overview
**Question:** do two published models of language maps change how we should test one migration against two?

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
