# Phase 2 Recommendation: Is the Port Paradox feasible?

*Based on the audit of `PortParadox_RAW_data_v2.xlsx` (not modified). Deliverables in `audit/`:*
*`DATA_DICTIONARY.xlsx` · `DATA_QUALITY_AUDIT.xlsx` (53 issues: 14 High, 33 Medium, 6 Low) · `PORT_YEAR_COVERAGE.xlsx` · `DEA_FEASIBILITY_REPORT.md` · `PORTWATCH_METHODOLOGY_REVIEW.md`*

## Bottom line
**The project is feasible, with one redesign and one blocking fix.**
1. **Blocking fix:** the audit found **5 extraction errors in RAW v2** (container TOTAL rows mis-filed, capacity rows mis-attributed, a capacity series only partly parsed, plus 3 smaller duplicate-row bugs). They must be fixed in the parser and the RAW file regenerated as **v3** before cleaning starts. Cleaning v2 by hand would waste time and hide the cause.
2. **Redesign:** DEA shrinks to a small, well-justified model (capacity + real opex → cargo, VRS) with employment only as a sensitivity check. The annual-report layer becomes a hand-verified case study, not a 12-port panel.

## Layer by layer
| Layer | Verdict | Evidence | What's needed |
|---|---|---|---|
| **1 Operations** | **Feasible** | cargo, overseas/coastal: all ports, FY2005-06..2024-25 (20 yrs). TRT, PBDT, OSBD, idle %, vessels sailed, PBDT port a/c: FY2009-10..2024-25 (16 yrs). Berth occupancy: 2013-14..2024-25 (12 yrs). | convert days→hours (FY≤2019-20 rows are in days); flag the TRT definition change; container tonnes after v3 |
| **2 Finance (BPS)** | **Feasible** | revenue, expenditure, operating income/expenditure/surplus, operating ratio: all ports, 20 yrs | deflate rupees (choose WPI or GDP deflator); handle Kolkata split |
| **2 Finance (annual reports)** | **Redesign** | one report per port, latest year only; 2,823 keyword lines, not structured; 4 of 13 OCR'd | build a small hand-verified table for **VPA + 2–3 contrast ports** (e.g. Paradip, Chennai, Kolkata); use it to explain *why* costs move |
| **3 DEA** | **Feasible in restricted form** | output cargo (20 yrs), opex (20 yrs), capacity (needs v3), employment (9 yrs, not comparable across landlord/service ports) | v3 capacity fix; window DEA; sensitivity tests (see DEA report) |
| **4 PortWatch** | **Feasible** | 6 full FYs (2019-20..2024-25); API = web export; calls agree with official vessels at 7 of 12 ports | match like with like; aggregate MbPA+JNPA and Kolkata; present tonnage gaps as findings |

## The 10 questions after the audit
| Q | Status | Change |
|---|---|---|
| Q1 cargo growth by port | ✅ feasible (20 yrs) | - |
| Q2 share lost to private ports | ⚠️ partly | BPS non-major traffic not extracted; PortWatch now has Mundra, Kakinada, Vizhinjam (FY2019-20+ only) |
| Q3 ships handled faster as cargo grew? | ✅ feasible (16 yrs) | unit conversion + definition flag |
| Q4 capacity ahead of demand | ⚠️ after v3 | capacity extraction fix |
| Q5 real revenue per tonne | ✅ feasible | add a deflator series (new external data: RBI/MoSPI) |
| Q6 costs rising faster than revenue | ✅ feasible | deflate; use operating ratio as printed + recomputed |
| Q7 DEA ranking | ⚠️ restricted | Model A only (see DEA report) |
| Q8 scale vs management, Malmquist | ⚠️ after Q7 | - |
| Q9 PortWatch vs official | ✅ feasible (6 FYs) | calls vs vessels; trade t vs overseas t |
| Q10 monthly view | ✅ feasible | check zero-call runs (Mormugao, Kolkata) first |
| Q11 FY2030 forecast (added) | ✅ feasible | backtest on FY2019-25; capacity side after RAW v3; add MAKV 2047 targets as a benchmark (new source) |
| Q12 disruptions & long-run forces (added) | ✅ as scenarios + epilogue | literature-based; label speculative parts |

## Remove or park
- **Capital employed** as a DEA input: negative values, only ~4 years.
- **Berths** as a DEA input: not extracted; only extract if the DEA needs it.
- **Performance indicators FY2005-06..2008-09**: only in scanned editions. Parked (hand transcription only if essential).
- **`portcalls_cargo`**: undefined subset. Don't use until the PortWatch FAQ defines it.
- ~~New Research PDFs on asteroid/space mining and maritime-accident prediction: out of scope.~~ **Amended 2026-11-27 (Almas's decision): kept.** They feed the new **Layer 5** (`docs/SCOPE_AND_QUESTIONS.md`): accident and climate-risk papers go into 5b (risk scenarios), space-mining and future-trade reports into 5c (a short, clearly speculative epilogue). The 5a forecast is data-backed: backtest on FY2019-20..2024-25 before forecasting to FY2030. Feasibility: **5a feasible** (20-year cargo series; capacity after RAW v3), **5b feasible as scenarios**, **5c feasible as cited literature review**.

## Important cautions
- **Extracted ≠ verified.** Only 35 checks were run (all passed or were explained). During cleaning, verify a random sample of at least 2 values per port per key table against the PDF page in `Master_Long` and log it.
- **28+ port-years differ by more than 5% between editions** (provisional vs revised, or the unit switch). Use the latest edition consistently, and say so.
- **Kolkata double counting:** never mix SMP with KDS/HDC in the same series.

## Recommended next steps (in order)
1. **Regenerate RAW v3** (Claude: plumbing): fix the 5 parser bugs listed in `DATA_QUALITY_AUDIT.xlsx` → "EXTRACTION ERROR/GAP" rows, write `PortParadox_RAW_data_v3.xlsx` (v2 stays untouched), and re-run this audit. Expected: container tonnes and capacity become available, and duplicates fall to 0.
2. **Decide (Almas, in the data journal):** the Kolkata unit (SMP vs KDS+HDC), the deflator, PBDT total vs port account, the employment table (3.2.12), and Model A vs fallback benchmarking.
3. **Cleaning phase (Almas):** build staging tables in Excel/BigQuery, one per grain: port-year operations, port-year finance, port-day PortWatch, port reference table. Apply unit conversions and flags; never overwrite raw values.
4. Only then: SQL analysis, DEA Model A, dashboards.
