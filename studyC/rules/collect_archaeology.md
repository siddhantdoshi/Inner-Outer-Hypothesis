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
