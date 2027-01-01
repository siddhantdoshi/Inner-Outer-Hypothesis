# Steppe ancestry in South Asia: published group tables, and one arrival against several

Gathered 1 January 2027. Nothing here computes or tests a regional pattern.

**Short answer.** No source I read formally tests one steppe arrival against two. The tables fit both. Most present-day groups fit a mixture that uses one steppe-related source, but that fit cannot count arrivals. Several studies report layered mixture, but not that the layers were separate steppe arrivals.

How I read each source: **[full]** the sections bearing on this question were read in the full text or supplement; **[abstract]**; **[general]** from general knowledge, not checked here.

## 1. Files

| File | Rows | What one row is |
|---|---|---|
| `ancestry.csv` | 521 | one group in one source's table. The same people often appear in several sources |
| `dates.csv` | 205 | one date estimate for one group in one source |
| `r1a.csv` | 145 | one Y-chromosome branch in one group |
| `raw/LISTING.tsv` | 83 files | every download with its size and source link |

Conventions:
- **Shares** are fractions from 0 to 1. Per cents in the source were moved two decimal places, with no rounding.
- **Coordinates** printed as degrees and minutes were converted. Every coordinate says where it came from, including "my estimate".
- **Extra columns** come after the ones requested in `ancestry.csv`: model, p value, remaining errors, overlap with other tables, and notes.
- **`family`** is the source's label. **`branch`** is mine, with a `?` where I doubt the source's label.
- **`social_class`** has its origin in `social_class_from`. Where the source gives no class, I followed broad present-day Indian categories: forward castes = high, other backward classes = middle, scheduled castes = low, scheduled tribes = tribal. Religious, nomadic and occupational groups = other. Older sources' own words win where they exist, so Lodhi is "low" (Reich: lower caste) although it would be "middle" under my rule.
- **Blank** means the source gives nothing.

## 2. Tables obtained

| Source | What it gives | Main limit |
|---|---|---|
| [Narasimhan et al. 2018 preprint](https://www.biorxiv.org/content/10.1101/292581v1), Data S3 **[full table]** | 246 groups with family, state, town, coordinates and priestly yes/no; 140 with steppe, Indus and AASI shares; 77 with dates | Preprint version. The published 2019 model uses somewhat different sources |
| [Narasimhan et al. 2019](https://doi.org/10.1126/science.aat7487), supplement PDF **[full, relevant sections]** | Published steppe shares for the 13 groups that fit the cline worst | The published spreadsheet S1–S5 was behind a bot check, so I did not get it |
| [Moorjani et al. 2013](https://doi.org/10.1016/j.ajhg.2013.07.006) **[full]** | 45 groups with ANI share and caste words; 18 dates; 11 tests of a single pulse | ANI mixes steppe and older Iranian-related ancestry |
| [Reich et al. 2009](https://doi.org/10.1038/nature08365) **[full, tables and methods]** | 18 groups with ANI share; Y counts for 25 groups | Y branch is only "R1", not R1a |
| [Biddanda et al. 2024](https://doi.org/10.1016/j.xhgg.2024.100305) **[tables]** | 54 share rows, 45 dates, Y branches for five southern groups | Mostly reuses earlier samples |
| [Urban Aragon et al. 2025](https://doi.org/10.1016/j.cub.2025.04.039) **[tables]** | 39 groups with shares, 44 dates, including Sinhalese | Shares transcribed by eye from page images; rows checked to sum to 100% |
| [Jain et al. 2026, Thar Desert](https://doi.org/10.1016/j.xhgg.2026.100623) **[full]** | 8 Rajasthan groups, plus coded Indian groups | Codes hide group names. Steppe errors are about ±0.03–0.05 |
| [Debortoli et al. 2020, Maharashtra](https://doi.org/10.1038/s41598-020-66953-3) **[full]** | 4 tribes and 2 castes, with shares | No sample size in the table. The Deshastha Brahmin model fits poorly (p 0.008) |
| [Kumar et al. 2023](https://doi.org/10.1093/gbe/evad225), [Mukhopadhyay et al. 2025](https://doi.org/10.1038/s42003-025-08073-0) **[tables]** | South-west coast and Coorg groups, with northern comparisons | No sample sizes in the tables |
| [Underhill et al. 2015](https://doi.org/10.1038/ejhg.2014.50) **[table; article in abstract only]** | R1a sub-branches for 14 South Asian samples | Broad regions only: no state, caste or language |
| [Poznik et al. 2016](https://doi.org/10.1038/ng.3559) **[full text; list]** | R1a sub-branches in five 1000 Genomes samples | I counted groups from the published haplogroup list. Three of the five were sampled abroad |
| [Nakatsuka et al. 2017](https://doi.org/10.1038/ng.3917) **[table]** | Places and founder scores | No ancestry shares, so not in the CSVs |
| [Silva et al. 2017](https://doi.org/10.1186/s12862-017-0936-9), [Yelmen et al. 2019](https://doi.org/10.1093/molbev/msz037), [Kerdoncuff et al. 2025](https://doi.org/10.1016/j.cell.2025.04.027) **[full, relevant sections]** | Text evidence | No group table of steppe shares. Kerdoncuff gives ranges and figures for about 2,700 people |

**Not obtained.** Access checks, paywalls or timeouts stopped these, and I did not work round them: the published Narasimhan S1–S5 spreadsheet; Pathak et al. 2018 **[abstract]**; Basu et al. 2016; Sengupta et al. 2006; Mondal et al. 2017; the Underhill 2015 article. Three Pathak groups (Ror, Gujjar, Kamboj) do appear through the Thar study.

## 3. Coverage of Indo-Aryan-speaking groups

These are the 78 groups with steppe shares in the 2018 preprint table. That single source avoids double counting. It leaves out Pathan (Iranic) and nine groups whose language label I doubt.

| State, as the source labels it | High | Middle | Low | Tribal | Other | Unknown | All |
|---|---|---|---|---|---|---|---|
| Uttar Pradesh | 6 | 7 | 7 | 0 | 4 | 0 | 24 |
| Gujarat | 1 | 2 | 0 | 9 | 1 | 0 | 13 |
| Madhya Pradesh | 0 | 2 | 0 | 3 | 1 | 1 | 7 |
| Haryana | 3 | 1 | 2 | 0 | 0 | 0 | 6 |
| Gujaratis sampled in the USA | 0 | 0 | 0 | 0 | 0 | 4 | 4 |
| Bihar | 1 | 1 | 0 | 0 | 1 | 0 | 3 |
| Chhattisgarh | 1 | 0 | 2 | 0 | 0 | 0 | 3 |
| Jammu and Kashmir | 1 | 0 | 0 | 0 | 1 | 1 | 3 |
| Punjab | 1 | 1 | 0 | 0 | 0 | 1 | 3 |
| Rajasthan | 0 | 1 | 0 | 1 | 1 | 0 | 3 |
| Karnataka | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| Maharashtra | 0 | 0 | 0 | 2 | 0 | 0 | 2 |
| Delhi, Goa, Nepal | 1 each | 0 | 0 | 0 | 0 | 0 | 3 |
| Pakistan (Kalash) | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| State not given | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **All** | **20** | **15** | **11** | **15** | **10** | **7** | **78** |

- **Class labels are mostly mine.** The source's own words settle 12 of the 78, a name match in Reich or Moorjani settles 8, I assigned 51, and 7 are unknown.
- **The east is nearly missing.** West Bengal, Odisha, Assam and Jharkhand have no Indo-Aryan group with shares in this table. Another 40 Indo-Aryan groups are listed without shares because they fall off the cline, including all from Uttarakhand and Jharkhand.
- **Other sources add:** West Bengal Brahmins, Bangladeshis, Sinhalese, Mahar, two Pune castes and four Maharashtra tribes, eight Rajasthan groups, Gujjar, Ror and Kamboj.
- **Samples are small.** 38 of the 78 have fewer than five people.
- **Ten of the 78** have a model p value below 0.01.

## 4. One arrival or several

### Findings that lean towards more than one
| Finding | Why it is weaker than it looks |
|---|---|
| Moorjani 2013 rejects a single pulse of mixture in 8 of 11 groups, and suggests a second wave in many northern groups | ANI is not steppe ancestry alone. The authors say the test cannot separate two pulses from gradual mixing, tends to reject too easily, and is only suggestive |
| Indo-European-speaking groups have younger average dates than Dravidian-speaking ones (72 against 108 generations, Moorjani) | These date mixture inside India, not arrival. Later mixing at home gives the same result |
| Silva 2017 counts at least three R1a founder lineages and reads them as several waves | The same paper says the lineages are closely related and probably came from one Central Asian pool. One mixed group can carry three lineages |
| Yelmen 2019 finds the West Eurasian part is not one uniform population | This covers all West Eurasian ancestry, including much older Iranian-related ancestry |
| Narasimhan 2019 finds too much steppe ancestry for the simple cline in Brahmins, Bhumihars and Sikh Jatts, and shows that neither ancestral population was uniform | The authors explain this by uneven ancestry inside one broad population, kept by marrying within the group. They do not claim a second arrival |
| In ancient Swat, steppe ancestry came mainly through women; in present-day groups it came more through men (Narasimhan 2019) | This shows different local histories. It does not show different dates of arrival from the steppe |

### Findings that lean towards one
| Finding | Why it is weaker than it looks |
|---|---|
| Most present-day groups fit one three-way model with a single Middle-to-Late Bronze Age steppe source (Narasimhan 2019) | Two arrivals from the same or similar source would fit equally well. Nine groups fit very badly, five of them in the north-west |
| Steppe ancestry appears in Swat within a limited window. Mixture is dated 26 ± 3 generations before people who lived around 919 BCE | It is one valley, and one average date. A later arrival elsewhere would not show |
| Later steppe peoples (Scythians, Kushans, Huns) are ruled out as main sources because they carried too much East Asian ancestry (Narasimhan 2019) | This rules out large late arrivals, not two arrivals between 2000 and 800 BCE |
| South Asian R1a branches expanded in a short burst about 4,000–4,500 years ago (Poznik 2016) | Lineage growth is not arrival. The expansion could have begun before entry, and two streams could carry the same branches |

**My reading.** The evidence supports steppe ancestry arriving mainly in the second millennium BCE, followed by uneven mixing. It does not favour one arrival over two, or two over one. "Waves" in this literature often means all West Eurasian ancestry, or mixing within India.

## 5. Ancient samples and gaps

- **Swat and Chitral, Pakistan:** 117 people, about 1400 BCE to 1700 CE (Narasimhan 2019). This is the only large series near the right place and time.
- **Indus Periphery people and Rakhigarhi:** no steppe ancestry. Rakhigarhi is one person ([Shinde et al. 2019](https://doi.org/10.1016/j.cell.2019.08.048)) **[abstract]**.
- **Ladakh 2026:** two studies of ancient people with Tibetan-related and South Asian mixture ([Patterson et al.](https://doi.org/10.1126/sciadv.aeb3636), [Rai et al.](https://doi.org/10.1126/sciadv.aeh9008)) **[full, relevant sections]**. Useful for the Himalaya, not for the plains.
- **Gap:** I found no published genome-wide data from 2000–800 BCE for Punjab in India, Haryana, the Ganges plain, Rajasthan, Gujarat, Maharashtra or the east. Searches of Europe PMC and the web to the end of 2026 may have missed something. News reports mention unpublished work.

Without plains samples from about 1500 and 1000 BCE, one and two arrivals cannot be separated directly.

## 6. Caste and region are tangled

- Gujarat's groups in the main table are 9 of 13 tribal, and both Maharashtra groups are tribal. Uttar Pradesh has no tribal group with shares. A raw "west against Ganges" comparison would partly compare tribes with castes.
- The five priestly groups with the clearest extra steppe ancestry (Narasimhan 2019, Table S86) are all from the north or Nepal.
- Some named groups moved. Brahmin_Tiwari was sampled in Chhattisgarh, and Saurashtra Brahmins mostly live in Tamil Nadu **[general]**. Place of sampling is not place of origin.
- Comparing like with like needs the same class in several regions. High and middle groups are spread across several states, but thinly. Low-caste Indo-Aryan groups come only from Uttar Pradesh, Haryana and Chhattisgarh.

## 7. What the tables cannot show

- **Shares:** amount of ancestry, not route, number of arrivals or date. Numbers from different studies use different source populations, so they should not be pooled. The f4-ratio steppe values in the Thar notes are far higher than its qpAdm values for the same groups.
- **Dates:** an average time of mixture in the group's ancestors, in generations before the sampled people. Dates for one group differ between studies: Sikh Jatt is 58, 60 and 45 generations in three overlapping datasets. Converting to years depends on 28, 29 or 30 years per generation.
- **Single-pulse tests:** exist for 11 groups, all in Moorjani. Every other date assumes one pulse.
- **R1a:** regional samples without caste or state, and often small. Underhill's M780 marker and Poznik's L657/Y7 labels resolve the tree differently.
- **Language:** sources give a family, almost never a language.

## 8. Errors and oddities in the sources, left as printed

- Chamar_Haryana has a town and coordinates that look like Uttar Pradesh. Halba (Chhattisgarh) has Karnataka coordinates. Sindhi_Pakistan is labelled Punjab. Sonkar is labelled Chhattisgarh, but its town is in Damoh district, Madhya Pradesh.
- Vishwabrahmin is labelled Indo-European, Uttar Pradesh and priestly, but was sampled at Guntur, Andhra Pradesh. Brahmin_Vaidik (Andhra Pradesh) is labelled Indo-European.
- Seven groups labelled Dravidian are usually described as Indo-Aryan-speaking, or may be: Lambadi, Sugali, Hakki_Pikki, Narikuruvar, Gaud_Karnataka, Maratha, Kunabi **[general]**.
- The Z score changes sign between versions. Positive means more steppe than expected in the preprint, and less in the 2019 supplement.
- Some Moorjani coordinates are ambiguous. The Tamil Nadu "Scheduled caste/tribe" point falls in Odisha. For Sindhi and Pathan I read the printed figures as ranges and used midpoints.
- Kumhar (Uttar Pradesh) has an unusually low steppe share for the state; check it before use.

## 9. Checks run

The three main shares sum to 0.99–1.01 in every row that has all three. Parsed row counts match the source tables. Underhill's branch counts sum to its R1a totals. Biddanda's garbled date table was re-aligned, and generations × 28 reproduces its years for all 20 Indo-European rows. Coordinates marked as my estimate are good only to the region.
