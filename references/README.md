# References

What each source is for, and how far it has been read. **Nothing counts as evidence here until the full text has been read.** Papers go in `texts/`, which stays on this computer because most are under copyright.

**Read:** *full* = whole text, *summary* = abstract or search summary only, *earlier* = used in an earlier note, which says how.

## The hypothesis itself
| Source | What it is for | Read |
|---|---|---|
| Cathcart 2020, *A probabilistic assessment of the Indo-Aryan Inner-Outer Hypothesis*, J. Historical Linguistics 10(1): 42–86. [Preprint](https://arxiv.org/abs/1912.01957) | The closest earlier study. Bayesian, uses sound changes, finds partial support | earlier (`00`) |
| Kogan 2016, *Genealogical classification of New Indo-Aryan languages and lexicostatistics*, J. Language Relationship 14: 227–258. [Link](https://www.jolr.ru/article.php?id=190) | Published similarity between languages, to check learnt borders | earlier (`13`) |
| Peterson 2017, *Fitting the pieces together*, J. South Asian Languages and Linguistics 4(2): 211–257 | East–west split and Munda influence: a rival explanation | summary |
| Ivani, Paudyal & Peterson 2021, *Indo-Aryan – a house divided?* [Link](https://www.degruyterbrill.com/document/doi/10.1515/jsall-2021-2029/html) | The same, with 217 features | summary |
| Abraham et al. 2012, SIL survey of eight Rajasthani varieties. [Record](https://glottolog.org/resource/reference/id/307248) | Published similarity, for checking. Some of its wordlists may already be in our dictionary | summary |

## Models like ours
| Source | What it is for | Read |
|---|---|---|
| Kauhanen, Gopal, Galla & Bermúdez-Otero 2021, *Geospatial distributions reflect temperatures of linguistic features*, Science Advances 7: eabe6540. [Free copy](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7775759/) | Measures how prone a feature is to change **from its map alone** | **full** ([notes](reading-notes.md)) |
| Murawaki & Yamauchi 2018, *A statistical model for the joint inference of vertical stability and horizontal diffusibility of typological features*, J. Language Evolution 3(1): 13–25 | Same kind of model (autologistic), with descent and neighbours together and missing data | summary |
| Towner, Grote, Venti & Borgerhoff Mulder 2012, *Cultural macroevolution on neighbor graphs*, Human Nature 23: 283–305 | The same idea for cultural traits in 172 societies | summary |
| Burridge 2017, *Spatial evolution of human dialects*, Physical Review X 7: 031008. [Preprint](https://arxiv.org/abs/1703.00533) | Dialect borders as surface tension; why many borders bundle together **without** a migration | **main text** ([notes](reading-notes.md)) |

## Rates of change and borrowing
| Source | What it is for | Read |
|---|---|---|
| Pagel, Atkinson & Meade 2007, *Frequency of word-use predicts rates of lexical evolution*, Nature 449: 717–720. [Link](https://doi.org/10.1038/nature06176) | Replacement rate for each of 200 meanings in Indo-European | summary |
| Pagel & Meade, correction to *The deep history of the number words*. [Link](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12590160/) | States the average rate: 0.20 ± 0.10 replacements per 1,000 years | summary |
| Greenhill et al. 2017, *Evolutionary dynamics of language systems*, PNAS. [Record](https://eprints.soton.ac.uk/438041/) | In 81 Austronesian languages, grammar changed **faster** than vocabulary. Warns against assuming that grammar is stable | summary |
| Haspelmath & Tadmor 2009, *Loanwords in the World's Languages*, and the [World Loanword Database](https://wold.clld.org/) | How often each of 1,460 meanings is borrowed, in 41 languages | summary |
| Seifart 2017, *Patterns of affix borrowing in a sample of 100 languages*, J. Historical Linguistics 7(3): 389–431, and [AfBo](https://afbo.info/) | Endings are borrowed rarely, but not never. Case endings about as often as plural endings | summary |

## Sorting meanings by rule
| Source | What it is for | Read |
|---|---|---|
| [Concepticon](https://concepticon.clld.org/), with [Grierson's 168 items](https://concepticon.clld.org/contributions/Grierson-1928-168) | Published identity for each questionnaire meaning, made by others | page seen |
| [NoRaRe](https://norare.clld.org/) | Ties those identities to published rates and ratings | page seen |

Genetic and archaeological sources are in note `19`; sources on borders in note `16`.

## Local copies (downloaded 28 December 2026)
| Folder in `texts/` | What it holds |
|---|---|
| `kauhanen-2021`, `burridge-2017`, `cathcart-2020` | arXiv versions of the three papers (44, 27 and 100 pages). Cathcart not read in full yet |
| `concepticon` | Published identity, semantic field and type for each meaning, and Grierson's 168 items matched to them |
| `norare` | Published ratings of meanings. Holds the replacement rates of Pagel & Meade 2018 for 200 meanings, and only a *ranking* from the 2007 paper |
| `wold` | Borrowing score, age score and part of speech for 1,460 meanings |
| `afbo` | Borrowed endings, version 2.0.2 (CC BY 4.0). Checksum matches the publisher's |

**First look at what they cover**
- Of Grierson's 168 items, 102 have a published identity. The 66 without one are all inflected phrases ("to a father", "he went") or derived forms ("daughters", "female deer"), so grammar largely separates from vocabulary by itself.
- 86 of the 102 have a borrowing score.
- Average replacement rate over the 200 meanings: 0.20 per 1,000 years, spread 0.10.
- The key `Pagel-2018-200.tsv` links all 200 rates to meanings. 44 of Grierson's items have a rate; 26 of the 62 test forms and 59 of the 71 modern words do, matching by name (`studyC/code/label_coverage.py`).
- **No word in either list is known to change fast** (above 0.5 per 1,000 years); only one of the 200 published rates is.
- **Replacement and borrowing are nearly unrelated** (rank correlation 0.16 over 181 meanings), so they can be treated as two separate scales.
