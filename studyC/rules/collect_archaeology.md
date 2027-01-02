# Collecting archaeological features

*Fixed on 2 January 2027, before collecting.*

**One row = one trait at one site in one period.** Describe what was found. Don't interpret who the people were.

## Sites
- **Area:** within about 150 km of any of the 31 reference places in `places.csv`.
- **Which:** up to 5 dug sites for each place, chosen only for **how well they are published**, never for what was found. A site may serve several places.
- **Needed:** excavated layers somewhere between 2500 and 1 BCE. Surface finds alone don't count.
- If a place has no such site, say so. That is a result.

## Periods
| Code | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| BCE | 2500–2000 | 2000–1600 | 1600–1200 | 1200–800 | 800–400 | 400–1 |

## Traits
| Kind | Code | Trait |
|---|---|---|
| **Pottery** | P1 | Ochre-coloured pottery |
| | P2 | Painted grey ware |
| | P3 | Black-and-red ware |
| | P4 | Northern black polished ware |
| | P5 | Late Harappan kinds, including Cemetery H |
| | P6 | Cord- or mat-impressed ware |
| | P7 | Black-painted red or cream ware of Ahar, Kayatha, Malwa or Jorwe kind |
| | P8 | Plain or burnished grey ware |
| **Burial** | B1 | Body buried in a plain pit |
| | B2 | Cremation, or ashes in a pot |
| | B3 | Stone-built grave: cist, cairn, circle, megalith |
| | B4 | Burial in a pot |
| | B5 | Cart or weapons in a grave |
| **Metal** | M1 | Copper hoard types |
| | M2 | Iron |
| **Animals, transport** | A1 | Horse, identified by a bone specialist |
| | A2 | Wheeled vehicle: remains, model or picture |
| **Crops** | C1 | Rice |
| | C2 | Wheat or barley |
| | C3 | Millets |
| **Houses** | H1 | Round or pit houses |
| | H2 | Rectangular houses of mud, brick or stone |
| | H3 | Built hearth described as ritual |

## Status
- **P** present: reported from that period at that site.
- **A** absent: the period was dug, *that kind* of evidence was found, and this trait isn't among it. (Burial traits need graves; crops need plant remains; A1 needs studied animal bones.)
- **U** unknown: everything else. Use it freely.

## Columns
`site, lat, lon, nearest_places, period, trait, status, evidence, source, url, how`

- `evidence`: a few of your own words. No long quotations.
- `how`: `read` (the source itself), `summary` (abstract or another work's summary), `memory`. Rows from memory will be thrown away, so look for a source.
- Also one table of sites: `site, lat, lon, periods_dug, dated_by (radiocarbon, pottery, both), number_of_dates, size_of_dig, main_source, url, how`

---

# Change of source, before coding
*2 January 2027. Made after a first try at collecting, and before any entry was read from the new source.*

**Why:** in the first try, 158 of 162 rows from the western and northern places rested on summaries, often encyclopedias and course pages. That table isn't used.

**New source:** *Indian Archaeology: A Review*, the yearly record of the Archaeological Survey of India. We have 47 volumes, 1953–54 to 2000–01 (1990–91 is missing).

**What changes**
- **Every reported dig counts,** not five chosen sites per place. An entry is kept if it reports a dig and names at least one early kind of find. Entries that mention only Northern Black Polished Ware or later finds are left out, so **P4 and T6 are under-counted and can't be used as "absent".**
- **Area:** all districts outside the Dravidian-speaking south. Sites are matched to language areas afterwards.
- **One row = one phase of one site, as the report describes it.** The reader lists the traits found, and which *kinds* of evidence were seen: pottery, graves, animal bones, plant remains, metal, houses.
- **"Absent" is worked out by rule, not judged:** the kind of evidence was seen in that phase, and the trait isn't among the finds. It means "not reported", and is weaker than a true absence. The chance that a dig misses or omits a trait is estimated from sites dug in several seasons.
- **Periods are assigned afterwards,** by one published table from phase names to dates, the same for every site. Dates given in the report are recorded separately.
- **About one entry in ten is read twice,** by readers who don't know which.
- **Outside India** (Sindh, western Punjab, Nepal) the yearly record says nothing. Those places need other sources or stay unknown.

**Known weaknesses:** most entries are short first reports, and some were later corrected. A phase dated by its pottery can't then be used to date that pottery.

---

# Changes after the audit
*2 January 2027. Made after an independent check of the table, before any comparison with words.*

- **Digs that had been lost were read:** three whole volumes (1982–83 to 1984–85), others with misprinted headings or districts, and the ends of long entries.
- **Digs that mention only Northern Black Polished Ware or later finds are now included.** Leaving them out made early wares look more common than they were, mostly in the east. Because those digs were chosen by that ware, they don't count towards P4. Elsewhere "absent" can now be used for P4 (800–1 BCE) and for 400–1 BCE.
- **Dates: one exception to the single table.** Where a phase has no name the table knows, the report's own dates are used.
- **Animals:** clay or painted bulls no longer count as cattle, and bones count as "seen" only if an animal is named.
- **P7** counts only if the report names one of those cultures. Finds listed for a whole site are "doubtful" in each phase.

