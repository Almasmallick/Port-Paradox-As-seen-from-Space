# Module F methods, limitations and validation

## Method
1. **Foundation:**
   - Findings F-A1-01..F-E-08 (FINDINGS_REGISTER) were used as given. No A1–E figure was recalculated.
   - New numbers are limited to the two support tables (`F2_perspective_plan_check.csv`, `F2_mumbai_fy2025_bridge.csv`). They are simple arithmetic on reported values and labelled reported / calculated / assumed.
2. **External sources:**
   - Selected from `MODULE_F_SOURCE_REGISTER.md`. Relevant sections were read before citing.
   - Page numbers are PDF page (and printed page where they differ).
   - Scanned pages were read from rendered page images: Mumbai accounts p16–19 and p37; Perspective Plan p36.
3. **Decisions applied:** Q1–Q5 (PROJECT_STATE, 2026-11-29).
4. **Labels:** PROJECT DATA, EXTERNAL EVIDENCE, INFERENCE, HYPOTHESIS, RECOMMENDATION in every table.
5. **Ratings:** qualitative classes (High / Medium / Low; Short / Medium / Long). No numerical scores and no composite index.
6. **Tables:** generated from hand-authored content by a script that asserts a fixed schema, no blank fields, and cross-references (every recommendation → problems and solutions; F7 covers every recommendation).

## Limitations
- **F3 is secondary.** No primary foreign source has been reviewed yet (Q4 approval pending). Singapore/Tuas, Busan and US benchmarks are classed AVOID-until-evidenced.
- **The Mumbai bridge covers FY2024-25 only** (Q5). The pension-fund line is inferred to include the Rs 600 cr provision because the totals reconcile. Management's statements (75% of monetisation to pensions; gap "nearly eliminated") are claims, not audited facts.
- **2008 plan comparison:**
  - The plan year is FY2025-26; the actual is FY2024-25.
  - The decomposition assumes a constant share.
  - Plan and BPS capacity definitions may differ.
  - All-India vs the major-port forecast is a context comparison, not like-for-like.
- **Deendayal's cause is unresolved.** No source explains it.
- **Revenue-per-tonne mechanism** (landlordisation) is inference: authority income by source is not in the data.
- **Partly reviewed sources:** several were only keyword-searched in the source review. Where cited here, only the specific section read is relied on (e.g. S05 p243, S09 background, S28 p7–9). The World Bank China "lessons" chapter was read at contents level only.
- **Internal inconsistency in S01:** JNPA coastal berths are listed as non-mechanised in Table 58 but "all mechanised, ~71.2 MTPA" in s9.2.
- **No market sizes** (F5 qualitative).
- **Excluded from evidence:** S31, S32, S34, S39 (promotional). S14 and S17 (near-duplicates) were replaced by originals. S11 (AidData zip) not used. S40 described only as expired.
- **External TRT claims** (e.g. S16 60 → 49 h) are quoted only as publisher claims that cross the A2 definition break (Q3).

## Validation checklist

| # | Check | Result |
|---|---|---|
| 1 | Every problem has an evidence reference | PASS: 16/16 have a project finding or an external source (non-project problems say "not measured" and cite the source) |
| 2 | Root-cause claims distinguish evidence from hypothesis | PASS: each F2 row is labelled; summary table in F2 doc |
| 3 | Every recommendation connects to a problem | PASS: asserted in script (11/11). P13 and P16 deliberately have no top-tier recommendation (F4 / F5 only) |
| 4 | International practices have source references | PASS: 14/14; pending-primary status shown |
| 5 | Transferability justified | PASS: reason column in F3 doc |
| 6 | Promotional sources excluded | PASS: none of S31/S32/S34/S39 cited as evidence |
| 7 | Expired policies not presented as active | PASS: S40 cited as expired (P16, S15, O4) |
| 8 | Mumbai FY2024-25 not over-generalised | PASS: one-year caveat in F1, F2, F6, F7 |
| 9 | 2008 plan correctly interpreted and sourced | PASS: page image verified; decomposition shows both components. **Exception:** this refines the wording of Decision Q2 (see F2 doc) |
| 10 | Vadhavan separate | PASS: not in any 12-port number; scenarios labelled |
| 11 | No unsupported market sizes | PASS |
| 12 | Recommendations do not contradict A1–E | PASS: e.g. no capacity rec for DPA (F-C-06), none for low-utilisation ports |
| 13 | Unresolved questions stay unresolved | PASS: R01, Kolkata, Vadhavan outcomes |
| 14 | CSV schemas consistent, rows valid | PASS: script assertions (fixed fields, no blanks) |
| 15 | A1–E outputs unchanged | See MODULE_F_SESSION_LOG (MD5 before/after of 117 files) |
