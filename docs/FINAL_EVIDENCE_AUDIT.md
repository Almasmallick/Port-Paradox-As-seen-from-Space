# Final evidence audit (Stage 1)

Date: 2026-11-29. Scope: every finding A1–F7 intended for the report. Method:
1. Recomputed 79 headline numbers from the analytical tables with `deliverables/report/source/audit_claims.py` (read-only). **79 PASS, 0 FAIL** (`claim_checks.csv`).
2. Re-read the two scanned external sources from page images: 2008 Perspective Plan Appendix I (S03 PDF p36); Mumbai Annual Accounts FY2024-25 P&L (PDF p16), Schedule XII (PDF p37), audit comment B.1 (PDF p90). Every value in `F2_perspective_plan_check.csv` and `F2_mumbai_fy2025_bridge.csv` matches the page.
3. Read FINDINGS_REGISTER, F2–F7, Module F methods, decision memo and PROJECT_STATE open questions for contradictions and overstatement.
4. Hashed all 242 files under `outputs/`, `data/raw/`, `excel/`, `notebooks/` before Stage 2, and again after (result in `REPORT_PRODUCTION_LOG.md`).

**Overall verdict: no material contradiction that changes the central conclusions.** Stage 2 proceeded without pausing. The items below are wording corrections, consistency fixes and limitations to carry into the report.

## 1. Verified without change

| Area | Verified claims |
|---|---|
| A1 | 570.1 → 854.9 MT; CAGR 2.94 / 2.39 / 3.93%; share 64.4 → 53.5%; non-major 6.31%; PPA + DPA 57.1% of the increase; KPL, PPA, MoPA, ChPA CAGRs; containers = part of BPS "Others" (FY2024-25 ed. pp. 117, 123); commodity gaps documented, not filled |
| A2 | TRT old period 127.0 → 65.5 h and revised 50.9 → 58.6 h analysed separately; break step −22.3% flagged as a definition change; DPA 61.0 → 125.8 h; PBDT FY2024-25 23.55 h with non-port 19.88 h; OSBD 9,858 → 21,210 t; idle-time exclusions (DPA FY2016-17, KPL FY2019-20) documented |
| B | Real values in constant FY2024-25 Rs (WDI GDP deflator); real income 3.0%/yr; real rev/t 247.7 → 248.5; real opex/t 160 → 105; operating ratio 65.9 → 42.6% (calculated); printed vs calculated discrepancies logged (F-B-06); MbPA 11 loss years |
| C | Utilisation = cargo / end-of-FY capacity (reproduces BPS in 52/62); 50.9% and 826 MT headroom; MbPA 79.7%, SMP 70.1%, JNPA 61.0%; DEA not run, with reasons |
| D | Coverage 1,826 days × 12 geographies; overseas-only comparison; Mumbai + JNPA combined; growth 5.78 vs 5.84%/yr; DPA ratio 0.315; Paradip 92% coastal |
| E | FY2030 = FY2029-30; rolling-origin backtest; selection rule fixed in advance; 946.2 MT (884–1,091); five ports > 60% under static capacity; system 56% |
| F | 16 problems, 11 root-cause issues with status labels, 14 benchmarks, 14 solutions, 8 opportunities, 11 recommendations; F2 support tables match their sources |

## 2. Corrections and wording changes for the report

| # | Issue found | Where | Corrected wording / treatment |
|---|---|---|---|
| C1 | Mixed bases for JNPA utilisation: F7's tension table quotes "JNPA 63%" (single year FY2024-25) next to Mumbai ~80% and Kolkata 70% (2-yr averages) | `F7_INTEGRATED_PROJECT_SYNTHESIS.md` | Report uses 2-yr averages throughout (MbPA 79.7%, SMP 70.1%, JNPA 61.0%) and names FY2024-25 (63.2%) only when labelled as a single year. F7 file left unchanged |
| C2 | Proposed narrative pillar "operational improvements are real but not universal" understates the time pattern | Brief / narrative | The evidence says improvement was **broad before FY2019-20** (9 of 12 ports, old definition) and has **largely stalled since** (only Paradip clear). Pillar reworded (see FINAL_REPORT_NARRATIVE) |
| C3 | "PortWatch corroborates system growth almost exactly" risks implying level agreement | F-D-02 wording | "Growth rates agree (5.8%/yr both); levels do not (PortWatch sees ~75% of official overseas tonnes), and port-level errors offset" |
| C4 | The Mumbai finding title "a retirement-benefit funding story" could be read as covering all loss years | F-F-01 | Report: "In FY2024-25, pension and gratuity charges (Rs 2,494 cr) were 1.83× the operating surplus." Plus a robustness line computed in this audit: removing the Rs 624.77 cr catch-up provisions still leaves a deficit of ~Rs 407 cr. Persistence across years cited to Module B only |
| C5 | The audit's Rs 905.95 cr under-provision covers three funds (pension, gratuity, leave encashment), not pension alone; management's reply gives Rs 678.43 cr | F2 doc says "three funds" correctly; brief says "pension under-provision" | Report names all three funds and gives both figures, the second as a management claim |
| C6 | 2008 plan: the decomposition is assumption-dependent and the all-India total (1,597 MT) is close to the plan's major-port figure (1,595 MT) by coincidence | F2 | Report states the constant-share assumption in the text and exhibit note, calls the 1,597 vs 1,595 closeness a coincidence of levels, explains containers separately, and avoids "planning optimism" |
| C7 | Deliverable architecture numbers the executive summary and limitations as chapters; the Stage 2 brief places them in front and back matter | Architecture vs brief | Brief's 17-chapter order used; all architecture content kept. Recorded in production log |
| C8 | Two coastal-cargo figures for FY2024-25: 197.14 MT (BPS, CLEAN v4) and ~196 MT (S01 Table 3) | F5 O2 vs F-F-04 | Report uses BPS 197.14 MT for project statistics and S01 only for Paradip's 63.7 MT share; difference noted |
| C9 | External TRT claim "60 → 49 h" (S16, FICCI-Kearney) spans the definition break | F1 P02 | Mentioned only as an attributed publisher claim that is not comparable (Decision Q3) |
| C10 | "Containers" in the 2008 plan: unit basis (tonnes) assumed equal to BPS container tonnage | F2 plan check | Added as a limitation in the exhibit note |

No analytical output was altered for any of these. All are report-level wording or presentation decisions.

## 3. Unsupported causal claims removed or labelled

| Claim | Status in report |
|---|---|
| Deendayal's TRT rise is caused by Vadinar terminals / non-port delays / berth allocation | Listed as **untested hypotheses**; cause stated as unresolved |
| Mumbai's losses in every year are pension-driven | Only FY2024-25 is evidenced; other years labelled hypothesis |
| Flat revenue per tonne is caused by landlordisation | **Inference**, with S04/S16 PPP shares as context |
| Mormugao's decline is caused by Goa mining restrictions | Hypothesis (not tested) |
| PortWatch gaps at Deendayal / Visakhapatnam are polygon effects | Hypotheses |
| 60% utilisation = congestion threshold | Reference band only; project data show no congestion signal up to ~80% |
| Non-major ports won share because of tariff freedom / speed | Not tested; listed as an evidence gap |

## 4. Weakest evidence areas

1. **F3 international benchmarks**: secondary sources only (World Bank, CSIS, GPIP, USTR, Kearney summary). No primary foreign source reviewed; 5 downloads awaiting owner approval. Report labels the chapter "secondary-source review" and makes no comparative productivity claims.
2. **Recent operational trends**: six annual points under the revised TRT definition; most port classes are "mixed".
3. **Port-level PortWatch agreement**: 4 YoY steps per port; 35 of 48 cargo and call anomalies unresolved (plus 16 long zero-call runs).
4. **Cost structure**: no staff/pension split in BPS; non-operating cost analysis is indicative.
5. **Port-level forecasts**: six ports default to flat (naive) paths; KPL interval spans 39–102 MT.

## 5. Items requiring project-owner attention

These are open methodological choices already listed in PROJECT_STATE. The report adopts the current project choice and discloses it; none changes the central answer.

| # | Item | Current treatment in report |
|---|---|---|
| O1 | Approve or decline the 5 primary international sources (F3 §3) | F3 marked secondary; no claim depends on them |
| O2 | Deflator: WDI GDP deflator vs WPI / services deflator | GDP deflator, disclosed |
| O3 | Calculated vs printed operating ratio; SUM12 vs printed ALL | Calculated and SUM12, disclosed with discrepancy count |
| O4 | Start year of the revised TRT definition (FY2019-20 vs FY2018-19) | FY2019-20; sensitivity disclosed (3 classes change) |
| O5 | 60% / 40% utilisation bands | Kept as reference bands, explicitly not thresholds |
| O6 | Deendayal PortWatch polygon check | Unresolved, disclosed |
| O7 | PortWatch terms of use before public release | Report shows only derived annual aggregates and cites IMF PortWatch; confirm terms before publishing the website |
| O8 | Cover image | Built from PortWatch port coordinates (no third-party image). A Sentinel-2 scene can replace it if the owner approves a download |

## 6. Material limitations carried into the report
- BPS capacity basis (rated / installed, PPP treatment) is not defined.
- Port vs non-port delay attribution is not defined and varies by port.
- The TRT series cannot be bridged across FY2019-20.
- PortWatch excludes coastal cargo and measures activity, not accounts or waiting times.
- Forecasts are historical-trend extrapolations without macro, commodity or policy drivers; capacity is held static.
- External sources were read at the sections cited, not cover to cover.

## 7. Revision 2026-11-30: coverage of the 14 scope questions

The first build answered the main research question but did not map back to Q1–Q14 in `SCOPE_AND_QUESTIONS.md`, and left out the Q14 risk/space angle. Corrected in the report (Table 1 in Ch. 1; Table 11 in Ch. 17; risk section in Ch. 9; space epilogue in Ch. 17).

| Status | Questions | Treatment |
|---|---|---|
| Answered | Q1, Q3, Q4, Q5, Q9 | From A1–D findings |
| Partly answered | Q2 (no non-major container data), Q6 (no capital-intensity data), Q7 (DEA not defensible), Q10 (daily zero-call runs only), Q11 (proxies + secondary NTRS citation), Q12 (no connectivity sensitivity), Q14 (cited outlooks, descriptive disruption count, literature scan) | Scope narrowed in the text; no numbers estimated |
| Not answerable | Q8 (no terminal-level data), Q13 (no primary capex source) | Context only, labelled |

New external numbers (L47–L56) are all attributed. The space-mining market figures are a commercial estimate and labelled so; a promotional vendor article (K-MINE) is excluded. Forecasting (Ch. 9), problems (Ch. 10–11) and opportunities (Ch. 14) were already in the first build; their scope links are now explicit in Table 1.
