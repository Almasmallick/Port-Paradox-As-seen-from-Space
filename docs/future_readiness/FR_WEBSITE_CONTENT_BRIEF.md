# Future Readiness: website content brief

Route: `/future`. Data: `website/src/data/generated/future_readiness.json`, built by `website/scripts/build_data.py` from the two CSVs in this folder. The page never holds its own copy of the facts.

| Section | Content | Form | Why this form |
|---|---|---|---|
| 1. India's maritime transition | The Harit Sagar targets (2030 and 2047), each labelled *policy ambition*; the original study's coal-and-oil share of cargo | Two-column ledger of targets; one line from claims | Targets are not outcomes, so they are set apart from evidence |
| 2. Green energy and alternative fuels | Matrix rows for the Green energy and Alternative fuels themes | Filterable evidence ledger: port, initiative, status badge, evidence date, source link | Tables carry dated, sourced facts better than charts |
| — | Status count per theme | One stacked bar of row counts by status | Shows how much is operational vs announced, without ranking ports |
| 3. Automation and digital | National platforms + per-port "No verified evidence identified" | Same ledger | Makes the evidence gap visible |
| 4. Infrastructure and climate | INCOIS evidence, the Diamond Harbour trend, cyclone recovery from the original study | Ledger + note | No port-level flood study exists, so no map overlay |
| 5. Future cargo | Fossil-fuel exposure per port (coal + POL share of FY2024-25 cargo, calculated from `commodity.json`) + opportunity rows | Horizontal bars (zero-based) + ledger | Exposure is the original study's data; opportunities are new research |
| 6. India and the space economy | Established / plausible / speculative timeline; Kulasekarapattinam distance as a hypothesis | Four-band timeline table | The brief requires separating horizons |
| 7. Implications to 2030 and 2047 | Strategic synthesis answers 8–10; link to Exhibit G and the original 2047 scenarios | Short text | Keeps the forecasts separate |

**Rules**
- Every row shows its status and its evidence date.
- No score, ranking or composite.
- Badge colours: teal for operational and under implementation; neutral for contracted, announced and policy; amber for hypothesis and speculative.
- The page says when research was done (1 December 2026) and that missing evidence is not proof of absence.
- A map overlay was considered and rejected: the evidence is not geographic enough to justify it.
