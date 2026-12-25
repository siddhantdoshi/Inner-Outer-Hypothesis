# How hard was each border to cross?

*Started 2026-12-25. Why this is needed: `14` section 1. The idea of pricing each step by geography, politics, society and culture is Siddhant's; the full plan is in `12` section 5. This note holds the scoring rules and the scores.*

## 1. Rules, written before the data was opened
**General**
1. **Mechanical measures only.** Claude already knows which borders came out hard in the word maps. So every score must be computed by a fixed rule from published data, with no judgement about single borders.
2. **Scores are pushed to GitHub before they are compared with any word map.**
3. **Eight periods,** cut at usual turning points in Indian history, not at anything seen in the words: 1500-500 BCE, 500-200 BCE, 200 BCE-300 CE, 300-700, 700-1200, 1200-1525, 1525-1750, 1750-1900.
4. **Unknown stays unknown.** A gap in the historical record is never read as "separate".
5. **No factor is weighted by hand.** Weights are learnt later from late words only (`12` section 5, step 3).

**Shared states**
- **P1. Source:** Cliopatria v0.2.2, state borders from 3400 BCE to 2024.
- **P2. Areas:** each language's area on our shaded maps (`15` section 6), as a grid of points. These are today's areas, and approximate.
- **P3. Score for one year:** take a random point in each of the two areas. The score is the chance that both lie in the same state. Points in no recorded state are left out.
- **P4. When a year counts:** at least half of both areas must lie in some recorded state. Otherwise that year is unknown for that border.
- **P5. Score for a period:** the average over every tenth year. At least a third of those years must be known, otherwise the period is unknown for that border.
- **P6. Empires held together loosely** count the same as tight kingdoms. That is a weakness, not a choice about any border.
- **P7.** *Added after opening the data, before any border was scored.* Entries in brackets, such as "(Mahajanapadas)" and "(Delhi Sultanate)", are umbrella labels laid over the separate states or dynasties they contain. They are left out, and so are "relations" (alliances, nominal overlords). Only single states count.
