# PORT PARADOX: COMPLETE PROJECT HANDOVER

**Project:** *The Port Paradox, Seen from Space: India's Major Ports, Growth, Efficiency, Financial Strength and the Road to 2030*
**Author of the research:** Almas Uddin Mallick (independent study; Google Data Analytics capstone and MSc Maritime Economics / SCM application portfolio)
**Handover prepared:** 1 December 2026, by auditing the project folder `port-paradox/` and `Research/` on the author's machine.
**Purpose of this file:** give another AI system (ChatGPT) everything it needs to help design a *simplified presentation* that complements the 90-page report, without access to the original files.

---

## How to read this file (evidence labels)

| Label | Meaning in this handover |
|---|---|
| **VERIFIED** | Checked during this audit against the actual project file (CSV, script, workbook, folder, or the report PDF text). |
| **REPORTED** | Stated in the final report or project logs; consistent with the files but not re-computed in this audit. |
| **CALCULATED-HERE** | Computed during this audit from a project output table, to fill a gap the report does not state. |
| **INFERENCE** | A reasoned interpretation the data support but do not prove. |
| **HYPOTHESIS** | A candidate explanation that was never tested. |
| **NOT IMPLEMENTED** | Planned in the scope but not done. |
| **NOT VERIFIED** | Could not be confirmed from the files. Needs human confirmation. |

Authoritative source for published findings: `deliverables/report/The_Port_Paradox_Research_Report.pdf` (90 pages, revision of 30 Nov 2026). Page numbers below refer to that PDF.

---

## 1. Executive project overview

**One sentence:** India's 12 major ports grew bigger and leaner between FY2010-11 and FY2024-25, but not more competitive. They lost market share, their efficiency gains stopped after FY2019-20, their profits came from cutting costs rather than growth, and satellite ship-tracking data confirm the national growth but not every port's story.

**The answer the report gives (p. 8, p. 73):** *"Partly, and mostly not through growth."*
- Cargo growth: real (570 → 855 MT), and confirmed from space at system level.
- Operational efficiency: improved strongly up to FY2018-19, stalled since.
- Financial strength: improved almost everywhere, through cost control, and did not depend on growth.
- Strategic position: major ports' share of India's cargo fell from 64% to 54%.
- Satellite check: confirms the growth premise; cannot test efficiency or finance.

**Headline numbers (all VERIFIED against the report text and output tables):**

| Number | What it is | Period |
|---|---|---|
| 570 → 855 MT | Cargo at 12 major ports (2.9% a year) | FY2010-11 → FY2024-25 |
| 64.4% → 53.5% | Major ports' share of all-India port cargo | FY2010-11 → FY2024-25 |
| 57% | Share of the cargo increase delivered by Paradip + Deendayal | same |
| 127 → 66 h | System turnaround time, old definition (halved) | FY2010-11 → FY2018-19 |
| 51 → 59 h | System turnaround time, revised definition (stalled) | FY2019-20 → FY2024-25 |
| 61 → 126 h | Deendayal turnaround (doubled) | FY2019-20 → FY2024-25 |
| Rs 248 → Rs 248 | Real revenue per tonne (flat) | FY2010-11 vs FY2024-25 |
| 66% → 43% | Operating ratio (cost per rupee of operating income) | 2-yr avgs, FY2010-12 → FY2023-25 |
| −34% | Real operating cost per tonne | same |
| 1.83× | Mumbai pension + gratuity charges vs its operating surplus | FY2024-25 only |
| 50.9% | System capacity utilisation | FY2024-25 |
| 5.78% vs 5.84%/yr | Official overseas cargo growth vs satellite (PortWatch) trade estimate growth | FY2020-21 → FY2024-25 |
| 70% | Port-years where official and satellite growth agree on direction | same |
| 946 MT (884–1,091) | FY2029-30 cargo forecast, 80% range | forecast |
| 5 ports > 60% | Ports passing 60% utilisation by FY2029-30 if capacity is frozen | forecast |
| 1,595 vs 855 MT | c.2008 Perspective Plan forecast vs actual | 2025-26 plan vs FY2024-25 actual |

**What the project produced (VERIFIED):**
- Research report PDF, 90 pages, 19 chapters, 24 exhibits, 22 tables, 46 references (`deliverables/report/The_Port_Paradox_Research_Report.pdf`) and a DOCX version (71 pages).
- One analysis notebook (`notebooks/01_port_analysis.ipynb`, 258 cells), 80 output CSV tables, 35 charts.
- A cleaned, audited Excel dataset (`excel/PortParadox_CLEAN_v4.xlsx`) and a detailed lineage workbook (`excel/PortParadox_RAW_data_v4.xlsx`).
- A supplementary evidence brief (`Research/SUPPLEMENTARY_RESEARCH/report/Port_Paradox_Supplementary_Evidence_Brief.pdf`).
- A 2047 extension model (`outputs/extension/model_2047.py`).
- **No presentation exists yet.** `deliverables/presentation/` and `deliverables/website/` were empty before this file.

**Transparency note on authorship (VERIFIED from `PROJECT_STATE.md` and memory notes):** Almas set the research question, scope decisions and every methodological rule listed in the "Decisions" log, and reviewed each module. Data extraction scripts, the notebook code and the report build were written by an AI assistant (Claude Code) at Almas's explicit request, with each step explained (what/why/formula/limitation) so that Almas can defend it. Almas's own hand-cleaning file is `analysis/clean V1.xlsx` (one Deendayal row). If the presentation is assessed for individual skill, Almas should decide how to describe this division of work.

---

## 2. Research question and scope

**Central research question (p. 11):** *Are India's major ports converting cargo growth into operational efficiency and financial strength, and does independent satellite-derived activity data corroborate official reporting?*

**Origin:** a finance internship at Visakhapatnam Port Authority, where revenue grew about 13% but costs rose faster. If a growing port can become financially weaker, then cargo growth alone says little about competitiveness.

**Pretend client:** Ministry of Ports, Shipping and Waterways (MoPSW) / a port authority board. **Decision supported:** where to direct the next round of investment and reform (capacity? operations? pricing/cost? data?).

**In scope (VERIFIED, `docs/SCOPE_AND_QUESTIONS.md`, report ch. 3):**
- **Ports:** the 12 major port authorities: Deendayal (Kandla, DPA), Mumbai (MbPA), Jawaharlal Nehru (JNPA), Mormugao (MoPA), New Mangalore (NMPA), Cochin (CoPA), V.O. Chidambaranar (Tuticorin, VOCPA), Chennai (ChPA), Kamarajar (Ennore, KPL), Visakhapatnam (VPA), Paradip (PPA), Syama Prasad Mookerjee (Kolkata, SMP = Kolkata Dock System KDS + Haldia Dock Complex HDC).
- **Years:** FY2010-11 → FY2024-25 (15 years, 14 growth years) for operations and finance; FY2019-20/FY2020-21 → FY2024-25 for capacity; FY2020-21 → FY2024-25 (5 years) for PortWatch.
- **Unit of analysis:** port × financial year (India FY = April–March).
- **All-India total** (major + non-major ports) used only for market-share calculations.

**Out of scope:** non-major/private ports in depth (only the share comparison), trade partners by country, black-box machine learning, project NPV/IRR, stock market, raw AIS vessel tracks.

**Five analytical layers (planned) and what happened to each:**

| Layer | Plan | What was actually done |
|---|---|---|
| 1 Operations | Trends in TRT, PBDT, idle, OSBD | Done (Module A) |
| 2 Finance | Operating ratio, revenue/cost per tonne | Done (Module B) |
| 3 Efficiency | DEA with `deapack` (BCC/CCR/Malmquist) | **NOT IMPLEMENTED by decision**: DEA judged not defensible; partial productivity used instead (Module C) |
| 4 From space | PortWatch vs official | Done (Module D) |
| 5 Looking forward | Backtested FY2030 forecast; risk scenarios; speculative horizon scan | Done (Module E; ch. 9, 18, 19) |
| + Strategy | Problems, root causes, benchmarks, solutions, recommendations | Done (Module F; ch. 10–16) |

---

## 3. Q1–Q14 research question audit

Priorities are from `docs/SCOPE_AND_QUESTIONS.md` (Claude's recommendation, accepted by Almas). Final status is from report Table 1 (p. 11–12) and Table 16 (p. 73–74). **Report verdict: 6 answered (Q1, Q2, Q3, Q4, Q5, Q9), 8 partly (Q6, Q7, Q8, Q10, Q11, Q12, Q13, Q14), none unanswered.** Note: Q2, Q8 and Q13 were originally "Stretch / no data", and were upgraded on 30 Nov 2026 after a supplementary evidence stage.

### Q1. Cargo growth and its drivers — MUST — ANSWERED
1. **Question:** How much has cargo grown at each major port, and which ports/commodities drove it?
2. **Investigates:** whether growth is real, how fast, and whether it is broad or concentrated.
3. **Data:** MoPSW Basic Port Statistics (BPS) Table 3.2.2 (cargo, MT) and 3.2.3 (commodity, '000 t). Tables: `outputs/tables/A1_cargo_cagr.csv`, `A1_cargo_yoy.csv`, `A1_growth_contribution.csv`, `A1_commodity_all_major.csv`, `A1_port_commodity_drivers.csv`, `commodity_long.csv`.
4. **Variables:** cargo handled (MT) by port; commodity tonnes (POL, iron ore, coal, fertiliser, foodgrains, containers, other); overseas vs coastal cargo; all-India total (BPS 3.1.1).
5. **Period:** FY2010-11 → FY2024-25; sub-windows pre-COVID FY2010-11→FY2019-20 (9 yrs) and recent FY2019-20→FY2024-25 (5 yrs).
6. **Method:** CAGR, log-linear trend, year-on-year %, contribution to growth (port's MT change ÷ system MT change), commodity decomposition.
7. **Tools:** Python (pandas, numpy), Jupyter.
8. **Result (VERIFIED):** 570.1 → 854.9 MT, CAGR 2.94% (log-trend 3.19%); pre-COVID 2.39%, recent 3.93%. Paradip +94.4 MT (33%), Deendayal +68.3 MT (24%) = 57.1%; with Kamarajar (+37.4 MT) = 70%. Kamarajar fastest (11.2%/yr from 11 MT). Mormugao −31.9 MT (−7.0%/yr, tracks iron-ore collapse); Chennai −0.8%/yr. Commodities: "Others" +190.6 MT (containers +79.4, unnamed residual +111.2), coal +75.0 MT (share 13.2% → 17.6%), POL +54.5 MT, iron ore −38.4 MT (share 15.4% → 5.8%). 92% of Paradip's increase since FY2020-21 is coastal cargo.
9. **Simple meaning:** cargo grew by half, but two big bulk ports did most of the growing, mainly coal and oil.
10. **Status:** Answered.
11. **Limits:** "Other cargo" is an unnamed BPS residual. Commodity data missing for some port-years (Cochin, Kamarajar, Mumbai FY2013-14 to FY2016-17). MT contribution favours large ports. Goa mining ban and coal shifting from Chennai to Kamarajar are HYPOTHESES, not tested.
12. **Presentation:** Core slide.

### Q2. Losing share to non-major ports — originally STRETCH — ANSWERED
1. **Question:** Are major ports losing share (especially higher-value/container cargo) to non-major ports?
2. **Investigates:** competitive position of the 12 authorities in the national market.
3. **Data:** BPS Table 3.1.1 (all-India total), BPS 2024-25 Table 3.3.2 (non-major ports by state and commodity). Supplementary datasets `Q2_major_vs_nonmajor_container_tonnes.csv`, `Q2_nonmajor_state_commodity_BPS2425_T3.3.2.csv`; `port_year_panel.csv`.
4. **Variables:** major-port cargo, all-India cargo, non-major cargo (= all-India − major, calculated), container tonnes.
5. **Period:** FY2010-11 → FY2024-25 (total); FY2012-13 → FY2024-25 (containers).
6. **Method:** share = major ÷ all-India; CAGR of each group; share of national increase.
7. **Tools:** Python.
8. **Result (VERIFIED in report):** share 64.4% → 53.5%; all-India 885 → 1,597 MT (4.3%/yr); non-major 6.3%/yr vs major 2.9%; non-major took 60% of national increase; major share fell in 8 of 14 years. Container-tonne share 82.8% (FY2012-13) → 55.0% (FY2024-25); Gujarat's non-major ports hold 93% of non-major container tonnes.
9. **Simple meaning:** the whole Indian port market is growing faster than the government ports; private/state ports are winning, especially in containers.
10. **Status:** Answered.
11. **Limits:** tonnes, not TEUs (TEU split not published); non-major = residual; **why** non-major ports win (tariff freedom, location, captive cargo) is NOT tested.
12. **Presentation:** Core slide (pair with Q1 as the "growth but losing share" story).

### Q3. Faster ship handling as cargo grew — MUST — ANSWERED
1. **Question:** As cargo grew, were ships handled faster, and did pre-berthing detention and idle time improve too (not just average TRT)?
2. **Investigates:** whether growth was converted into operational efficiency.
3. **Data:** BPS Table 2.1.14 (TRT), 2.1.24 (pre-berthing detention, port vs non-port account), idle time, output per ship-berth-day. Tables `A2_TRT_*.csv`, `A2_PBDT_*.csv`, `A2_idle_time_*.csv`, `A2_OSBD_*.csv`, `A2_operational_summary.csv`, `A2_growth_efficiency_comparison.csv`, `A2_growth_efficiency_correlations.csv`.
4. **Variables:** TRT (hours), PBDT (hours, port/non-port account), idle time at berth (% of time at berth), OSBD (tonnes per ship-berth-day), ship calls.
5. **Period:** old TRT definition FY2010-11→FY2018-19; revised FY2019-20→FY2024-25 (never joined).
6. **Method:** two-period analysis; log-linear trend; Kendall trend test; pre-set classification (sustained = |trend| ≥ 2%/yr and Kendall p < 0.10); 2-yr average start vs end; vessel-weighting for Kolkata; synthesis rule (improving = ≥ 2 of 4 indicators improving, none deteriorating).
7. **Tools:** Python (pandas, scipy `kendalltau`, `spearmanr`).
8. **Result (VERIFIED):** Old period: system TRT 127 → 66 h (−48%, −7.2%/yr), 9 of 12 ports sustained improvement. Revised period: 50.9 → 58.6 h (+1.9%/yr, not significant); excluding Deendayal 49.2 → 46.1 h. Deendayal 61.0 → 125.8 h. Paradip 56.2 → 44.9 h, JNPA 29.5 → 26.4 h (fastest), VOCPA 40.1 → 55.5 h. PBDT fell 44% in old period (52.4 → 29.2 h); FY2024-25 jump 14.1 → 23.6 h driven by non-port account (8.4 → 19.9 h). OSBD 9,858 → 21,210 t (FY2010-12 → FY2017-19), then ~2.3%/yr. Idle time 28.4% → 21.7% in recent period. Only Paradip combines strong growth with clear improvement in the recent period.
9. **Simple meaning:** ships were turned around twice as fast by 2019; since then progress has stopped, and one port (Deendayal) got much worse.
10. **Status:** Answered.
11. **Limits:** definition break at FY2019-20 (and BPS itself is contradictory on whether it starts FY2018-19 or FY2019-20); only six annual points in the revised period; BPS does not define port vs non-port account (VPA books 100% as port, KPL ~0%); cross-port TRT levels are indicative only (scope footnotes differ). Two BPS tables disagree >3× in 4 port-years. Deendayal cause unresolved.
12. **Presentation:** Core slide (the "definition break" must be shown visually).

### Q4. Utilisation vs productive capacity — MUST — ANSWERED
1. **Question:** Is reported utilisation ahead of or behind productive capacity (output per ship-berth-day, berth occupancy)?
2. **Investigates:** whether ports are short of capacity, and whether fuller ports perform worse.
3. **Data:** BPS Table 1.6 (capacity, end of FY). Tables `C1_capacity_trends.csv`, `C1_capacity_utilisation.csv`, `C1_capacity_vs_cargo_growth.csv`, `C2_capacity_operational_comparison.csv`, `C2_capacity_productivity_correlations.csv`, `C5_capacity_productivity_summary.csv`.
4. **Variables:** stated capacity (MTPA), cargo (MT), TRT, PBDT, idle, OSBD.
5. **Period:** FY2019-20 (opening) → FY2024-25.
6. **Method:** utilisation = cargo ÷ end-of-FY capacity; reference bands (≥ 60% approaching pressure, < 40% substantial spare; set before results); Spearman correlations across ports and within ports (deviation from each port's own mean), with an excluding-FY2020-21 sensitivity.
7. **Tools:** Python.
8. **Result (VERIFIED):** system 50.9% in FY2024-25 (826 MT headroom); Mumbai 79.7%, Kolkata 70.1%, JNPA 61.0% (2-yr avgs FY2023-25). Cargo +150 MT vs capacity +146 MT since FY2019-20. Mormugao 30.6%. Within ports, fuller years go with better berth use, not more waiting (within-port TRT ρ = −0.41, p = 0.004 excl. FY2020-21), up to ~80% utilisation.
9. **Simple meaning:** the system has lots of spare room; the problem is where the room is, not how much.
10. **Status:** Answered.
11. **Limits:** BPS never says whether "capacity" is rated, design or installed, or how PPP terminals are counted; two editions print the previous year's capacity; berth occupancy NOT analysed (dropped because not available for all ports/years).
12. **Presentation:** Core slide (utilisation map/heatmap).

### Q5. Real revenue per tonne and operating ratio — MUST — ANSWERED
1. **Question:** Has real revenue per tonne and the operating ratio kept pace with cargo growth, and how does cargo mix affect it?
2. **Investigates:** whether ports earn more per tonne (pricing power) or simply handle more.
3. **Data:** BPS Table 3.2.10 (operating income, operating expenditure), World Bank WDI GDP deflator. Tables `B1_revenue_trends.csv`, `B1_revenue_per_tonne.csv`, `B3_operating_ratio.csv`, `B5_cargo_financial_comparison.csv`.
4. **Variables:** operating income (Rs crore), operating expenditure, cargo (MT), deflator.
5. **Period:** FY2010-11 → FY2024-25.
6. **Method:** real value = nominal × (deflator FY2024-25 ÷ deflator year); revenue per tonne = 10 × Rs crore ÷ MT; operating ratio = opex ÷ operating income × 100 (calculated, printed ratio kept alongside); Spearman correlations.
7. **Tools:** Python.
8. **Result (VERIFIED):** operating income Rs 7,577 cr → Rs 21,243 cr (7.6%/yr nominal, 3.0% real); about two-thirds of nominal growth is inflation. Real revenue/t Rs 247.7 → Rs 248.5. Operating ratio 65.9% → 42.6% (2-yr avgs); 10 of 12 improved (Cochin 96 → 45, Deendayal 79 → 38, Mumbai 81 → 45); Kamarajar 19 → 24 (still lowest), Kolkata ~69% (highest). Paradip real rev/t Rs 218 → 167, Kamarajar 284 → 238 (bulk mix).
9. **Simple meaning:** ports did not start charging more per tonne; they just handle more tonnes at the same real price.
10. **Status:** Answered (mix effect described, not decomposed).
11. **Limits:** GDP deflator is economy-wide, not a port-tariff index; income by source is not published, so the landlord-model explanation is INFERENCE; printed vs calculated operating ratio differ > 1 pp in 22 entity-years.
12. **Presentation:** Core slide (combine with Q6).

### Q6. Costs vs revenue; operating vs capital intensity — MUST — PARTLY
1. **Question:** Are costs rising faster than revenue, and is it operating or capital intensity?
2. **Investigates:** the original VPA observation tested across all ports.
3. **Data:** BPS 3.2.9, 3.2.10; Mumbai Port Authority Annual Accounts 2024-25 (P&L p. 16, Schedule XII p. 37, audit p. 90–91); BPS "capital employed" (supplementary `Q6_capital_employed_*.csv`). Tables `B2_cost_structure.csv`, `B2_expenditure_trends.csv`, `B4_surplus_and_profitability.csv`, `F2_mumbai_fy2025_bridge.csv`.
4. **Variables:** operating and non-operating expenditure, net surplus before tax, pension/gratuity contributions, depreciation.
5. **Period:** FY2010-11 → FY2024-25; Mumbai bridge FY2024-25 only.
6. **Method:** real cost per tonne; CAGR of income vs opex (45° chart); bridge from operating surplus to surplus before tax.
7. **Tools:** Python; manual reading of scanned accounts pages.
8. **Result (VERIFIED):** operating side: NO — real opex flat (−0.1%/yr), real opex per tonne Rs 160 → Rs 105 (−34%); income outgrew opex at every port except Kamarajar and Kolkata. Below the line: non-operating expenditure 33% → 43% of total; operating margin 33% → 57% but net margin 24% → 37%. Mumbai net loss before tax in 11 of 15 years; FY2024-25 operating surplus Rs 1,359.49 cr, pension Rs 2,176.50 cr + gratuity Rs 317.21 cr = Rs 2,493.71 cr (1.83×), deficit before tax Rs 1,031.73 cr. Capital intensity: BPS capital employed unusable (12 of 143 values negative; restated between editions, e.g. Mumbai FY2022-23 −86 vs +1,674 cr).
9. **Simple meaning:** day-to-day costs did not run away; old pension bills did, at Mumbai.
10. **Status:** Partly (capital-intensity side not measurable).
11. **Limits:** Mumbai bridge is one year; the cause of other loss years is untested; no cost-by-nature, PAT, cash flow or ROCE in BPS.
12. **Presentation:** Combined slide with Q5 (Mumbai bridge chart is a strong visual).

### Q7. Relative efficiency (DEA or partial) — MUST — PARTLY
1. **Question:** Which ports are relatively efficient (DEA or partial productivity), and is inefficiency managerial or scale?
2. **Investigates:** benchmark ports against each other.
3. **Data:** capacity, cargo, employment, opex. Tables `C3_capacity_financial_productivity.csv`, `C4_DEA_feasibility_assessment.csv`, `C5_capacity_productivity_summary.csv`; `audit/DEA_FEASIBILITY_REPORT.md`.
4. **Variables:** cargo per tonne of capacity, real operating surplus per tonne of capacity, cargo per employee.
5. **Period:** FY2020-21 → FY2024-25.
6. **Method:** DEA feasibility test, then partial productivity indicators.
7. **Tools:** Python. `deapack` installed but **DEA NOT IMPLEMENTED** (decision).
8. **Result (VERIFIED):** DEA rejected because authority staff and costs exclude PPP terminals whose cargo is counted; cargo per employee ranges ~19,000 t (Mormugao) to ~504,000 t (Kamarajar), a 26× spread driven by outsourcing. One-input DEA on capacity would just equal utilisation. Partial indicators: Mumbai and JNPA high utilisation and earnings per tonne of capacity; Chennai, VOCPA, Mormugao weak productivity despite spare capacity. Real operating surplus per tonne of capacity vs utilisation ρ = 0.80.
9. **Simple meaning:** we could not fairly rank ports with one efficiency score, so we compared them on separate simple measures.
10. **Status:** Partly (managerial vs scale cannot be separated).
11. **Limits:** no efficiency frontier; partial indicators cannot rank overall efficiency.
12. **Presentation:** Methods slide (explain *why* no DEA; it shows judgement).

### Q8. PPP vs public terminals — originally STRETCH/literature — PARTLY
1. **Question:** Has private/PPP terminal participation improved productivity vs publicly operated berths?
2. **Investigates:** whether private operation explains productivity differences.
3. **Data:** CAG Report No. 49 of 2015 para 4.4.1; JNPA Operating Performance Profile FY2024-25/FY2025-26; PIB 2026b/c. Supplementary `Q8_CAG2015_JNPT_terminal_comparison_2010_15.csv`, `Q8_JNPA_terminal_benchmark_FY25_FY26.csv`.
4. **Variables:** output per ship-berth-day, TRT, PBDT, TEU, average parcel size, berth occupancy by terminal.
5. **Period:** 2010-15 (CAG); FY2023-24 → FY2025-26 (JNPA).
6. **Method:** within-port comparison (same channel, hinterland, customs); before/after JNPCT privatisation (now NSFT, Feb 2023).
7. **Tools:** manual extraction + Python charts.
8. **Result (REPORTED, p. 34–36):** 2010-15: PPP terminals 42,257 t (GTI) and 30,015 t (NSICT) per ship-berth-day vs 20,461 t at port-run JNPCT; port-account TRT 0.92/1.19 vs 1.91 days; PBDT 1.4/2.4 vs 10.6 h. After privatisation NSFT TRT 2.95 → ~1.15 days, TEU 562,154 → 837,121. CAG found mixed results at Deendayal, Visakhapatnam, Kamarajar. PPP share of major-port cargo ~44% (2013-14) → 66% (2025-26), target 85% by 2030 (ministry).
9. **Simple meaning:** at JNPA, private terminals moved cargo faster, but they also had newer berths and bigger ships, so we cannot say privatisation *caused* it.
10. **Status:** Partly (one port, containers only, not causal).
11. **Limits:** ship size and terminal age not controlled; FY2025-26 JNPA figures are unaudited port data; no public comparator left at JNPA after 2023.
12. **Presentation:** Appendix (or one-line mention in a capacity slide).

### Q9. PortWatch vs official — MUST — ANSWERED
1. **Question:** How closely do PortWatch calls and volumes track official figures, and what do the gaps suggest?
2. **Investigates:** independent corroboration ("seen from space").
3. **Data:** IMF PortWatch Daily Ports Data (12 PortWatch IDs, vintage 20 Nov 2026); BPS overseas cargo and vessels sailed. Tables `D0`–`D5` (12 CSVs), `data/clean/port_crosswalk.csv`.
4. **Variables:** PortWatch imports + exports (modelled tonnes), port calls; official overseas cargo, vessels sailed.
5. **Period:** FY2020-21 → FY2024-25 (1,826 days per geography, no gaps).
6. **Method:** daily → FY aggregation; like-for-like matching; CAGR comparison; YoY direction agreement; PortWatch/official ratio; Spearman; pre-set classification (corroborated = |CAGR gap| ≤ 3 pp and ≥ 3 of 4 directions agree).
7. **Tools:** Python (`requests` download, pandas).
8. **Result (VERIFIED):** system 5.78% (official) vs 5.84% (PortWatch) a year; calls 4.68% vs 6.58%. PortWatch sees ~75% of official overseas tonnes; ratio 0.32 (Deendayal) to 1.31 (Visakhapatnam). Direction agreement 70% of port-years; Spearman of growth rates 0.16 (p = 0.31) across 44 cells. Best: Mumbai+JNPA (10.0% vs 11.8%, 4/4). Worst: Deendayal (7.0% vs 0.1%), Visakhapatnam (ratio 1.59 → 1.00), Mormugao (−9.6% vs +3.7%). Paradip untestable (92% coastal growth). 48 anomalies flagged, 35 unattributable.
9. **Simple meaning:** satellites agree with the government on how fast India's major ports are growing overall, but disagree about several individual ports.
10. **Status:** Answered.
11. **Limits:** five years; international trade only; AIS-equipped ships only; modelled volumes; Mumbai + JNPA one geography; polygons not checked (HYPOTHESES for Deendayal offshore terminals and Gangavaram next to Vizag).
12. **Presentation:** Core slide (the "from space" hook of the title).

### Q10. What high-frequency data reveal — STRETCH — PARTLY
1. **Question:** What does higher-frequency PortWatch data reveal that annual statistics hide?
2. **Investigates:** seasonality, closures, shocks.
3. **Data:** PortWatch daily; MoPSW monthly bulletins Jan–Oct 2025/26 (supplementary `Q10_*.csv`).
4. **Variables:** daily port calls, daily trade estimate.
5. **Period:** FY2020-21 → FY2024-25.
6. **Method:** count of zero-call days and days with calls but no trade.
7. **Tools:** Python.
8. **Result (REPORTED, p. 73):** zero-call runs of 92–163 days a year at Mormugao and 45–89 at KDS; 490 days with calls but no estimated trade.
9. **Simple meaning:** daily data show some ports go quiet for weeks (possibly monsoon or tracking gaps), which yearly totals hide.
10. **Status:** Partly.
11. **Limits:** monthly seasonality NOT analysed; named shocks (COVID, Red Sea) NOT analysed as planned; Mormugao zero-call cause (monsoon vs AIS gap) unresolved.
12. **Presentation:** Appendix (or one callout inside the Q9 slide).

### Q11. Hinterland evacuation as a constraint — STRETCH — PARTLY (proxies + literature)
1. **Question:** How far do hinterland evacuation and post-clearance logistics, rather than quay capacity, constrain throughput?
2. **Investigates:** whether the bottleneck is outside the port gate.
3. **Data:** non-port-account PBDT (proxy); FICCI–Kearney 2026 citing the national Time Release Study (secondary); LDB dwell data and modal split (supplementary `Q11_*.csv`).
4. **Variables:** non-port waiting hours; share of export time after clearance.
5. **Period:** FY2024-25 mainly.
6. **Method:** proxy + cited studies. **No rail/road evacuation data.**
7. **Tools:** Python; literature.
8. **Result (REPORTED):** non-port waiting 8.4 → 19.9 h in FY2024-25; industry report puts post-approval interval at ~84% of measured export time (secondary).
9. **Simple meaning:** probably a big problem, but the project cannot measure it.
10. **Status:** Partly (answered with proxies and literature).
11. **Limits:** proxies only; secondary citation.
12. **Presentation:** Combined slide (one line inside the operations or recommendations slide). Do not present as a finding.

### Q12. FY2030 cargo and capacity outlook — MUST — PARTLY
1. **Question:** Where will each port's cargo be by FY2030, will capacity (and connectivity) be enough, and how sensitive is that to evacuation improvements?
2. **Investigates:** forward-looking payoff of Q1 + Q4.
3. **Data:** BPS cargo FY2010-11 → FY2024-25, capacity FY2024-25. Tables `E1`–`E6` (13 CSVs).
4. **Variables:** cargo (MT), capacity (MTPA).
5. **Period:** training FY2010-11 → FY2024-25; forecast FY2025-26 → FY2029-30.
6. **Method:** see Section 10.
7. **Tools:** Python (statsmodels Holt, numpy).
8. **Result (VERIFIED):** 946.2 MT in FY2029-30 (80% range 884–1,091), 2.05%/yr. Five ports > 60%: Mumbai 79%, JNPA 70%, Kolkata 69%, Kamarajar 64%, Paradip 63%; system ~56%.
9. **Simple meaning:** cargo will probably keep growing slowly; only a few ports will feel tight.
10. **Status:** Partly (connectivity/evacuation sensitivity NOT modelled).
11. **Limits:** conditional extrapolation, static capacity, no drivers.
12. **Presentation:** Core slide (plus a methods slide on backtesting).

### Q13. Capex composition and return — STRETCH — PARTLY
1. **Question:** What is the composition of recent capex (core vs non-core), and what productivity return is visible?
2. **Investigates:** whether investment goes into productive assets.
3. **Data:** BPS 2024-25 Table 5.6 (from Notes on Demands for Grants); ET Infra 2026 (press report of a non-public ministry review); PIB 2026a. Supplementary `Q13_*.csv`.
4. **Variables:** approved outlay, actual expenditure by port, capacity added, cargo added.
5. **Period:** FY2018-19/FY2020-21 → FY2024-25.
6. **Method:** totals and rank correlations.
7. **Tools:** Python.
8. **Result (REPORTED, p. 36, 74):** actual capex of 12 ports Rs 19,504 cr FY2020-21→FY2024-25 (97% of outlay); JNPA 36% of it while adding 7 MT capacity; Spearman capex vs capacity added 0.37, vs cargo added 0.44. Press report: 280 of 681 projects (Rs 12,549 cr, 11.4% of Rs 1.10 lakh crore) non-core.
9. **Simple meaning:** spending has jumped, mostly at JNPA, but we cannot see what it bought.
10. **Status:** Partly.
11. **Limits:** central plan spending only (PPP investment excluded); composition from a press report; JNPA FY2024-25 spike possibly Vadhavan-related, NOT VERIFIED; productivity return not identifiable.
12. **Presentation:** Appendix.

### Q14. Disruptions and long-run forces — STRETCH / EPILOGUE — PARTLY
1. **Question:** What disruptions or long-run forces (chokepoints, climate, accidents, trade shifts, space resources) could change the FY2030 picture?
2. **Investigates:** risks to the forecast.
3. **Data:** UNCTAD RMT 2026, WTO Oct 2026, PortWatch disruptions database, IPCC AR6, accident-prediction papers, space-mining sources. Supplementary `Q14_portwatch_event_windows.csv`; `outputs/extension/X1`–`X5`.
4. **Variables:** alert counts; daily calls around cyclones; scenario tonnages.
5. **Period:** Dec 2018 → Oct 2024 (alerts); to FY2046-47 (scenarios).
6. **Method:** descriptive counts; event windows; literature review; 2047 scenarios (ch. 18).
7. **Tools:** Python, statsmodels.
8. **Result (REPORTED):** UNCTAD projects 0% world seaborne trade growth in 2026; 12 PortWatch red alerts involving major-port geographies (7 cyclones, 3 floods, 2 droughts); Paradip in 8, Kolkata docks in 6. Cyclones cut daily calls by a median 40% and calls recovered within a week in 10 of 12 cases. Space resources: not a factor before 2030 (labelled SPECULATIVE).
9. **Simple meaning:** storms and shipping-route disruption are the real near-term risks; space mining is science fiction for port planning.
10. **Status:** Partly (no quantified risk scenarios for FY2030).
11. **Limits:** alert = port in alert area, not proof of cargo loss; no Indian-port accident or climate model exists in the sources.
12. **Presentation:** Combined (one "risks" slide); space resources: optional closing curiosity, clearly labelled speculative.

---

## 4. Complete research methodology (chronological pipeline)

### Stage 1: Data collection (26–27 Nov 2026)
- **What:** downloaded 20 BPS editions (FY2005-06 → FY2024-25) from shipmin.gov.in into `data/raw/ministry/bps/` (links in `_links.txt`); 14 port annual reports/accounts into `data/raw/annual_reports/`; PortWatch daily data for 12 port IDs via the ArcGIS FeatureServer (`src/fetch_portwatch.py` → `data/raw/portwatch/daily_port*.csv`, row-count logged); PortWatch website exports (`data/raw/portwatch_web/`); World Bank WDI deflator JSON (`data/raw/deflator/`).
- **Why:** BPS is the only long, consistent port-level official series.
- **Checks:** download logs; all 20 BPS links re-checked (HTTP 206); PortWatch row counts verified (12 IDs, 2019-01-01 → 2026-11-20); API files equal website exports 100%.
- **Problem:** 5 BPS editions are scanned images (FY2005-06 → FY2008-09, FY2018-19); OCR digits unusable.
- **Decision:** dataful.in (a secondary copy) not used; MoPSW PDFs cited as primary.

### Stage 2: Raw extraction (RAW workbook v1 → v4)
- **What:** PDF text dump (`src/dump_pdf_text.py`, pypdfium2) → table parser (`src/parse_bps.py`) → long table `data/interim/bps_long.csv` with edition + page provenance per cell → annual-report keyword scan (`src/extract_ar_lines.py`) → `src/build_raw_workbook.py` → `excel/PortParadox_RAW_data*.xlsx`. OCR attempted with Tesseract (`src/ocr_pages.py`).
- **Checks:** 31 → 43 validation checks (`docs/validation_checks.csv`); audit `src/audit_phase2.py` → `audit/` (53 issues, 14 High in RAW v2).
- **Problems found and fixed:** 5 "parser bugs" investigated: 3 were real parser bugs (fixed), 2 were printing errors in the PDF itself (FY2009-10 operating surplus printed twice; Chennai "2004-05" printed twice) → kept as printed with a `source_note`, not corrected. SMP rows mislabelled KDS/HDC; OSBD rows filed under wrong heading; Mormugao PDF font shifted +29 (decoded).

### Stage 3: Cleaning (CLEAN v1 pilot → v4 final)
- v1 pilot (Visakhapatnam only, 211 checks PASS) → v2 (13 sheets, over-engineered per Almas) → v3 (simplified) → **v4 final (29 Nov 2026)**.
- **CLEAN v4 rules (VERIFIED in PROJECT_STATE):** only values *printed* in machine-readable public reports; every value re-found on its cited PDF page by an independent text reader (16,255 PASS, 1,111 EXCLUDED as calculated/scanned, 6 FAIL not used); unit conversion only (days × 24 → hours; '000 t ÷ 1,000 → MT); a metric kept only if all 12 ports have it every year (berth occupancy and capital employed dropped); scanned FY2005-09 values excluded → window shrank from 20 to 15 years.
- **CLEAN v4 sheets (VERIFIED):** 00_README, 01_OPERATIONS (154 rows), 02_FINANCE (111), 03_CAPACITY (24), 04_EMPLOYMENT (27), 05_PORTWATCH (21,913 daily rows), 06_PORT_DIMENSIONS, 07_DATA_QUALITY.
- **RAW v4 (detail/lineage) sheets:** 00_README … 08_METRIC_DICTIONARY (75 metrics), 09_VALIDATION (4,404 checks), 10_CLEANING_LOG, 11_LINEAGE_LONG (17,372 values with source, page, conversion).

### Stage 4: Transformation (notebook Stage 1)
- `notebooks/01_port_analysis.ipynb` loads CLEAN v4 read-only; wide → long (`ops_long.csv` 2,100 rows, `fin_long.csv` 1,470); port-year panel `port_year_panel.csv` (240 rows = 16 entities × 15 FY); asserts: long rows = non-empty cells, no duplicate entity×metric×FY.
- Checks: 12 ports sum to printed ALL for cargo, income, expenditure (0 years > 0.5% off); net surplus before tax off in 9/15 years → **use port rows (SUM12), never the printed ALL row, for finance totals.**

### Stage 5: Analysis (Modules A–F, 29 Nov 2026)
- A1 cargo; A2 operations; B finance; C capacity & productivity; D PortWatch; E forecast; F strategy (problem register, root causes, benchmarks, interventions, opportunities, recommendations, evidence map).
- **Discipline:** each module appended to the notebook; after each run, all earlier CSVs and PNGs checked byte-identical (MD5), 0 errors; independent recomputation of key results.
- Findings logged in `docs/FINDINGS_REGISTER.md` (66 findings F-A1-01 … F-F-06).

### Stage 6: Visualisation
- matplotlib charts in `outputs/figures/` (35 PNGs, A1_1 … E6); report-only exhibits built by `deliverables/report/source/build_figures.py` and `build_figures_ext.py`.

### Stage 7: Interpretation and evidence audit
- `docs/FINAL_EVIDENCE_LEDGER.md` (every headline number: file, period, classification, confidence, limitation); `docs/FINAL_EVIDENCE_AUDIT.md` (10 wording corrections, no material contradiction); `docs/FINAL_HEADLINE_FINDINGS.md` (13 headlines H1–H13).
- 79 headline numbers recomputed from tables by `audit_claims.py` → `claim_checks.csv`, **all PASS**.

### Stage 8: Forecasting (Module E + 2047 extension) — see Section 10.

### Stage 9: Supplementary research (30 Nov 2026)
- `Research/SUPPLEMENTARY_RESEARCH/`: 30 register entries (67 documents), 26 downloads, 17 CSV datasets (all reconciled to printed totals); this upgraded Q2, Q8, Q13 and added evidence to Q6, Q10, Q11, Q12, Q14.

### Stage 10: Final report
- One HTML master (`deliverables/report/source/report.html` + `report.css`) printed to PDF by headless Microsoft Edge (`build_report.py`); DOCX via pandoc + Word (`make_docx.py`). Quarto was installed but **not used**. Previous versions kept in `deliverables/report/_previous_2026-11-30/`.

### Data lineage table

| Stage | Input | Process | Tool | Output | Validation |
|---|---|---|---|---|---|
| Collect BPS | shipmin.gov.in PDFs | download | Python/manual | `data/raw/ministry/bps/` (20 editions) | links re-checked HTTP 206 |
| Collect PortWatch | IMF ArcGIS FeatureServer | paged API download | `src/fetch_portwatch.py` (requests, pandas) | `data/raw/portwatch/daily_port*.csv` | row counts vs API; = website exports |
| Collect deflator | World Bank API | download | Python | `data/raw/deflator/*.json` | metadata FY basis; FY2020-21 −5.8% check |
| Extract text | BPS PDFs | page text dump / OCR | pypdfium2 / pytesseract | `data/interim/bps_text/*.jsonl` | page-level provenance |
| Parse tables | page text | regex table parser | `src/parse_bps.py` | `data/interim/bps_long.csv` | 43 checks; duplicates 702 → 0 |
| RAW workbook | bps_long + AR lines + PortWatch | assemble | `src/build_raw_workbook.py` (openpyxl) | `excel/PortParadox_RAW_data_v4.xlsx` | 4,404 validation checks |
| CLEAN workbook | RAW v4 + original PDFs | keep printed values only, unit conversion | `src/build_clean_simple.py` | `excel/PortParadox_CLEAN_v4.xlsx` | 16,255 PASS / 1,111 excluded / 6 FAIL unused |
| Long tables | CLEAN v4 | wide → long, panel | notebook Stage 1 | `ops_long`, `fin_long`, `port_year_panel` | asserts on row counts/duplicates |
| Analysis | long tables + deflator + PortWatch | Modules A–E | notebook (pandas, scipy, statsmodels) | 80 CSVs, 35 PNGs | MD5 unchanged after reruns; recomputation |
| Strategy | A–E outputs + 40 library docs | registers | notebook / docs | F1–F7 CSVs, `docs/F*.md` | source register |
| 2047 model | BPS T3.2.1 (FY1991-92 →) | long-horizon backtest + scenarios | `outputs/extension/model_2047.py` (statsmodels) | X1–X5 CSVs | backtest from FY2009-10 and FY2014-15 |
| Report | tables + figures | HTML → PDF | `build_report.py`, headless Edge | 90-page PDF | 79/79 claim checks PASS; QA checklist |

---

## 5. Data sources and data lineage

### 5.1 MoPSW, Basic Port Statistics of India (BPS) — CORE
- **Publisher:** Ministry of Ports, Shipping and Waterways (Transport Research Wing). Annual.
- **Editions used:** FY2010-11 → FY2024-25 (20 downloaded, FY2005-06 → FY2024-25).
- **Tables used:** 1.6 (capacity), 2.1.14 (TRT/performance), 2.1.24 (PBDT port/non-port), idle time, OSBD, 3.1.1 (all-India total), 3.2.1 (long-run major-port total from FY1991-92), 3.2.2 (cargo), 3.2.3 (commodity), 3.2.9 (expenditure by activity), 3.2.10 (operating income/expenditure/surplus), 3.3.2 (non-major by state/commodity), 5.6 (capex outlay/expenditure), employment (2.1.32 area).
- **Coverage:** 12 major ports + KDS/HDC docks + All-major total; all-India total.
- **Obtained:** PDF download; text extraction; scanned editions transcribed by eye for some early tables (later **excluded** from CLEAN v4).
- **Known limitations:** TRT definition change (revised = pilot boarding to pilot de-boarding from FY2019-20; one BPS note says FY2018-19); days → hours unit switch (FY2020-21 edition); idle-time label changes ("days"/"hours"; verified labels only); capacity basis undefined; Table 9 in FY2020-21 and FY2022-23 editions prints previous-year capacity; printed operating ratios differ from income/expenditure; printed All net surplus ≠ sum of ports (9/15 yrs); "-" = Nil; some printing errors.

### 5.2 IMF PortWatch — "SEEN FROM SPACE"
- **Publisher:** International Monetary Fund (sources as stated by PortWatch: Kpler; UN Global Platform; IMF PortWatch). Daily.
- **Dataset:** Daily Ports Data (ArcGIS FeatureServer), Ports database, Disruptions database; website exports (arrivals, incoming/outgoing shipments, Trade Nowcast).
- **Variables:** port calls by vessel type; import and export volume estimates (tonnes).
- **Coverage:** 12 PortWatch IDs for the major ports (KDS port207, HDC port442, PPA port883, VPA port1367, KPL port534, ChPA port235, VOCPA port1331, CoPA port583, NMPA port811, MoPA port709, Mumbai+JNPA port776, DPA port540); plus Mundra, Kakinada, Vizhinjam, Port Blair, India totals in web exports. Data from 1 Jan 2019; vintage 20 Nov 2026. Analysis uses FY2020-21 → FY2024-25.
- **Limitations:** international trade only (coastal invisible); AIS-equipped vessels only; volumes modelled; publisher says read relative changes, not levels; Mumbai+JNPA one geography; **raw data likely may not be redistributed** under IMF terms (flagged in `docs/REPO_REVIEW.md`, NOT VERIFIED against the IMF terms).

### 5.3 World Bank WDI GDP deflator
- Indicator NY.GDP.DEFL.ZS (India, fiscal-year basis; underlying MoSPI data). WDI year t = FY t to t+1 (checked by metadata and the FY2020-21 −5.8% contraction). Rebased to constant FY2024-25 rupees.
- **Limitation:** economy-wide, not a port-tariff index (WPI alternative considered, not used).

### 5.4 Port annual reports and accounts
- 14 documents in `data/raw/annual_reports/` (ChPA, CoPA, KPL, MoPA, PPA, SMPA, VOCPA, NMPA, VPA FY2023-24/24-25, DPA, MbPA, JNPA). Text in `data/interim/ar_text/`.
- **Actually used in findings:** Mumbai Port Authority Annual Accounts 2024-25 (P&L p. 16, Schedule XII p. 37, audit comment and reply p. 90–91) for the Mumbai bridge. Chennai report matched BPS on 8/8 figures (validation). JNPA administration reports used for capex check (FY2023-24 Rs 769.32 cr matches BPS T5.6).

### 5.5 Indian Ports Association (IPA)
- Used only via the c.2008 *Perspective Plans for Major Ports* (Ministry of Shipping / IPA, Port of Rotterdam as adviser; Appendix I p. 36 verified from page image). **No IPA statistical dataset was used** (NOT IMPLEMENTED).

### 5.6 Planning, institutional and research documents
- MAKV 2047 (Table 46, p. 287; pp. 13–14), Maritime India Vision 2030 (via PIB 2026b), Sagarmala 2016, MoPSW Committee on Coastal Shipping 2026, CAG Report 49 of 2015, NITI Aayog National Monetisation Pipeline 2021, World Bank 2013 and 2022, ICRA 2026, FICCI–Kearney 2026, UNCTAD RMT 2026, WTO 2026, IPCC AR6, Kader & Tantri 2023 (ISEC WP 564), several PIB releases, ET Infra 2026, academic papers (accident prediction, climate risk, space mining). Full list: report References p. 84–85 (46 items) and `docs/MODULE_F_SOURCE_REGISTER.md`.
- **Limitation:** read at cited sections, not cover to cover; international benchmarks are **secondary** sources only (5 primary benchmark downloads awaited Almas's approval and were not done).

### 5.7 Port standardisation and special cases
- **Crosswalk:** `data/clean/port_crosswalk.csv` maps official codes to PortWatch IDs (report Appendix A, Table 20).
- **Kolkata (KDS/HDC/SMP):** BPS reports operations per dock and sometimes SMP. Additive values (cargo, money, calls, container tonnes) = KDS + HDC, labelled *calculated*. TRT and PBDT for SMP = ship-call-weighted KDS + HDC, used **only because it reproduces the printed all-ports value** (TRT within 0.15 h in 11/15 yrs; PBDT within 1% in 13/15). Idle time and OSBD kept by dock (weighting failed to reproduce). Finance = KDS + HDC (no printed SMP row). One CAPUTIL row labelled "Kolkata Dock System # Included SMP HDC" keyed to SMP. PortWatch: KDS + HDC compared with official SMP; calls compared dock by dock.
- **Mumbai/JNPA:** separate authorities in all official analysis; summed **only** for the PortWatch comparison (one PortWatch geography, port776). Vadhavan (planned 164 MTPA greenfield port by 2030-31) excluded from all 12-port numbers.
- **System total:** "SUM12" (sum of 12 ports) for finance; printed all-major total for cargo (they match).

### 5.8 Missing data, definition changes, exclusions
- FY2005-06 → FY2009-10 excluded (scanned/OCR-unreliable); performance tables in text only from FY2009-10.
- Berth occupancy, capital employed, per-tonne printed ratios dropped from CLEAN v4.
- Idle-time zeros at DPA FY2016-17 and KPL FY2019-20 excluded as implausible (open question for Almas).
- Commodity gaps: CoPA/KPL/MbPA 11 of 15 yrs, PPA 12, MoPA 14; no interpolation.
- No values estimated to fill gaps anywhere (project rule).

---

## 6. Data cleaning and validation

| Check | Result | File |
|---|---|---|
| Every CLEAN value re-found on its PDF page | 16,255 PASS, 1,111 excluded, 6 FAIL (unused) | `audit/clean_v4_audit.csv` |
| RAW v2 audit | 53 issues (14 High) → fixed in v3 | `audit/DATA_QUALITY_AUDIT.xlsx` |
| Duplicate cells | 702 → 0 | `audit/v3/` |
| Double-printed port-years (two editions) | 154 TRT pairs agree except ALL FY2022-23 (49.04 vs 51.48 h) | notebook A2.1 |
| 12 ports vs printed ALL | cargo/income/expenditure: 0 years > 0.5% off; net surplus off 9/15 years | `check_ports_vs_all.csv` |
| Utilisation reproduces official | 52 of 62 port-years (10 = previous-year capacity editions) | Module C |
| Commodity sum vs cargo | within 0.006 MT in complete port-years | A1 |
| Deflator year alignment | FY2020-21 contraction −5.8% matches | `data/raw/deflator/_download_log.md` |
| PortWatch completeness | 1,826 days × 12 geographies, no gaps | Module D |
| Notebook reproducibility | earlier CSV/PNG outputs MD5-identical after each full rerun | PROJECT_STATE log |
| Forecast look-ahead | look-ahead test passed; non-Holt forecasts recomputed independently | Module E |
| Report claims | 79/79 recomputed, PASS | `deliverables/report/source/claim_checks.csv` |
| Supplementary datasets | 17 reconciled to printed totals; protected files MD5 manifest | `Research/SUPPLEMENTARY_RESEARCH/validation/` |

**Key cleaning decisions (Almas's, VERIFIED in Decisions log):** printed values only; PDF printing errors not corrected but flagged; latest edition wins when a year is printed twice; "-" = Nil → 0 in volume tables; definition breaks never bridged; nominal and real money both shown; label each value reported / calculated / assumed.

---

## 7. GitHub repository and code architecture

### 7.1 Is there a project GitHub repository?
**No public or remote GitHub repository was found. Status: NOT VERIFIED / does not appear to exist.**
- VERIFIED: `port-paradox/` is a local git repository (`.git` folder, `.gitignore` excluding `__pycache__`, checkpoints, `.env`, `data/interim/`) with **zero commits** and **no remote configured** (`git remote -v` empty; `git log` reports "branch 'main' does not have any commits yet").
- No repository URL, owner, commit or release exists in any project file or in the report.
- **Do not cite a GitHub URL in the presentation unless Almas creates and confirms one.**
- **Before any public upload:** IMF PortWatch raw data may not be redistributable (check IMF terms); cover photographs have unrecorded licences; DEAPack (if ever added) is GPL-3.

### 7.2 External GitHub repositories (reference only, not the project's code)
Stored as zips in `Research/pipeline github repos/`, `Research/github repo/`, `Research/newer repos/`. Reviewed as text only; **nothing copied or run** (`docs/REPO_REVIEW.md`, `docs/NEW_REPO_REVIEW.md`).

| Repo | Licence | Influence on the project |
|---|---|---|
| pandas, statsmodels | BSD-3 | Used as installed libraries |
| DEAPack (`deapack`) | GPL-3.0 | Installed; DEA not run |
| pyDEA, Pyfrontier | MIT | Possible DEA cross-check; not used |
| skforecast | BSD-3 | Not used (hand-written backtest loop instead) |
| freight-radar | MIT | Idea: row-count completeness check (already done), disruption detection (not implemented) |
| watching_trade_public | none | Idea only: pre-committed comparison window, rank correlation of official vs PortWatch |
| Microsoft forecasting-master | — | Idea only: naive benchmark, rolling-origin evaluation (adopted as discipline) |
| pointblank, dlt, pandera | MIT/Apache | Not used |
| Maritime-Port-Performance-Analysis, Maritime-Port-Efficiency-Analysis, berth-allocation-problems, port-dwell-analytics, AIS-Pipeline, arima-forecasting, Maritime_Vessel_Tracking, Excel | various/none | Not relevant or layout ideas only |

### 7.3 Project code architecture (local folder `port-paradox/`)
```
port-paradox/
├─ PROJECT_STATE.md          handoff log: status, decisions, open questions, session log
├─ CLAUDE.md                 session rules (data rules, roles)
├─ data/raw/                 never modified: BPS PDFs, annual reports, PortWatch CSVs, deflator JSON
├─ data/interim/             extracted text, parsed long table, OCR, scan transcriptions
├─ data/clean/port_crosswalk.csv
├─ excel/                    RAW v1–v4 and CLEAN v1–v4 workbooks (CLEAN v4 = final analysis input)
├─ src/                      extraction & cleaning scripts (below)
├─ audit/                    data quality audits, DEA feasibility, PortWatch methodology review
├─ notebooks/01_port_analysis.ipynb   ALL analysis (Modules A–F), 258 cells
├─ outputs/tables/           80 CSV result tables
├─ outputs/figures/          35 PNG charts
├─ outputs/extension/        model_2047.py + X1–X5 CSVs
├─ docs/                     scope, findings register, evidence ledger/audit, F-module docs, repo reviews
├─ deliverables/report/      final PDF/DOCX + source (HTML master, build scripts, claim checks)
├─ deliverables/presentation/  (this file)   deliverables/website/ (empty)
├─ sql/  tableau/  report/   EMPTY (planned, not used)
└─ graphify-out/             auto-generated knowledge map of the project (navigation aid)
```

| Script | What it does |
|---|---|
| `src/fetch_portwatch.py` | Downloads PortWatch daily data for the 12 IDs; logs row counts |
| `src/load_portwatch_web.py` | Loads PortWatch website chart exports into tidy tables |
| `src/dump_pdf_text.py` | Dumps each PDF page's text to JSONL (page provenance) |
| `src/ocr_pages.py` | OCR (Tesseract) of scanned PDFs, two-pass |
| `src/parse_bps.py` | Parses BPS page text into a long table with edition/page per value |
| `src/extract_ar_lines.py` | Keyword scan of annual reports → candidate lines with pages |
| `src/intriguing.py` | List of numbers worth a second look, with sources |
| `src/build_raw_workbook.py` | Assembles the RAW Excel workbook |
| `src/audit_phase2.py` | Read-only data quality audit of a RAW workbook |
| `src/build_clean_v1.py` / `build_clean_v2.py` | Superseded CLEAN builds (v2 also builds RAW v4 detail) |
| `src/build_clean_simple.py` | Builds final CLEAN v4 and re-checks each value against the PDF page |
| `notebooks/01_port_analysis.ipynb` | Stage 1 data load + Modules A1, A2, B, C, D, E, F |
| `outputs/extension/model_2047.py` | Long-range backtest and 2047 scenarios |
| `deliverables/report/source/build_figures*.py`, `build_report.py`, `audit_claims.py`, `make_docx.py` | Report exhibits, PDF build, claim checks, DOCX |
| `Research/SUPPLEMENTARY_RESEARCH/validation/scripts/*.py` | Supplementary extraction (Q2, Q10, Q14) and analysis |

**Dependencies (VERIFIED versions in env `E:\tools\conda-envs\portparadox`):** Python 3, pandas 2.3.3, numpy, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2, openpyxl, pypdfium2, pytesseract, requests, BeautifulSoup (bs4). Environment gotcha: set `MKL_THREADING_LAYER=SEQUENTIAL` or numpy linear algebra crashes.

**Reproducibility limits:** absolute Windows paths (E: drive, Edge path, pandoc path); no `requirements.txt`/`environment.yml` exported (NOT VERIFIED that one exists); some early notebook cells were generated by scratch scripts that were not kept; FY2018-19 scanned values and OCR steps were partly manual; the code is not version-controlled (no commits).

**Plain-language explanation for a non-technical audience:** *"All the calculations live in one Python notebook on the author's computer. It reads a cleaned Excel file built from government PDFs, runs each analysis step in order, and saves every table and chart. Re-running it from the start produced identical results each time. There is no public online code repository yet."*

---

## 8. Software and tools inventory

| Tool | Used? | Why / what | Outputs | Essential? |
|---|---|---|---|---|
| Python (conda env, Miniconda/conda-forge) | YES | extraction, cleaning, all analysis, forecasting, charts | scripts, CSVs, PNGs | Essential |
| Jupyter Notebook | YES | the single analysis workspace | `01_port_analysis.ipynb` | Essential |
| pandas / numpy | YES | data handling | all tables | Essential |
| scipy | YES | Kendall trend test, Spearman correlation | A2, B, C, D tables | Essential |
| statsmodels | YES | Holt damped trend (E); OLS log trend, ETS, ARIMA (2047) | E, X tables | Essential |
| matplotlib | YES | all charts | `outputs/figures/` | Essential |
| openpyxl | YES | building Excel workbooks | RAW/CLEAN xlsx | Essential |
| pypdfium2 | YES | PDF text extraction, page images | `data/interim/` | Essential |
| Tesseract (pytesseract) | YES, limited | OCR of scanned editions (mostly failed) | `data/interim/ocr/` | Supplementary |
| requests | YES | PortWatch API download | raw PortWatch | Essential |
| Microsoft Excel | YES | workbook review; Almas's own cleaning pilot (`analysis/clean V1.xlsx`) | CLEAN/RAW xlsx | Supplementary (inputs built by Python) |
| HTML/CSS + headless Microsoft Edge | YES | report layout and PDF printing | report PDF | Essential for report |
| pandoc (shipped with Quarto) + Word | YES | DOCX version | report DOCX | Supplementary |
| graphify | YES | project knowledge map for navigation | `graphify-out/` | Supplementary |
| Claude Code (AI assistant) | YES | code writing, extraction, report build at Almas's request | — | Supplementary (see authorship note) |
| SQL / Google BigQuery | **NO** (NOT IMPLEMENTED) | planned for panel building; `sql/` folder empty; made optional on 29 Nov | — | — |
| Tableau Public | **NO** (NOT IMPLEMENTED) | planned dashboard; `tableau/` empty; replaced by website plan (not built) | — | — |
| Power BI | **NO** | never planned | — | — |
| Quarto | Installed, **NOT USED** for the report | replaced by HTML → Edge | — | — |
| DEAPack (`deapack`) | Installed, **NOT RUN** | DEA rejected as not defensible | — | — |
| Zotero | Installed; use NOT VERIFIED | reference manager | — | — |
| R | NO | — | — | — |

---

## 9. Analytical calculations and formulas

All implemented unless marked otherwise. Units: MT = million tonnes; Rs crore (1 crore = 10 million rupees).

**9.1 CAGR (compound annual growth rate)**
- Plain: the steady yearly growth rate that takes the start value to the end value.
- Formula: `CAGR = (V_end / V_start)^(1/n) − 1`, n = number of years between (14 for FY2010-11→FY2024-25; 9 pre-COVID; 5 recent).
- Example: `(854.9 / 570.1)^(1/14) − 1 = 1.4996^(0.0714) − 1 = 2.94%`.
- Caveat: depends only on two endpoints; recent CAGR starts at FY2019-20 (pre-COVID), not FY2020-21 (COVID trough).

**9.2 Log-linear trend growth**
- Formula: fit `ln(V_t) = a + b·t` by OLS; trend growth = `e^b − 1`. Example: system 3.19%/yr. Used alongside CAGR because it uses every year.

**9.3 Contribution to growth**
- Formula: `contribution_p = (V_p,end − V_p,start) / (V_sys,end − V_sys,start)`.
- Example: Paradip `94.4 / 284.8 = 33%`; Deendayal `68.3 / 284.8 = 24%`; together 57.1%.
- Caveat: tonnes favour large ports.

**9.4 Major vs non-major share**
- Formulas: `non-major = all-India − major` (calculated); `share = major / all-India`.
- Example: FY2024-25 `854.9 / 1,597 = 53.5%`; FY2010-11 `570.1 / 885 = 64.4%`.

**9.5 Turnaround time (TRT)**
- Plain: average hours a ship spends from arrival to departure (revised definition: pilot boarding to pilot de-boarding).
- Reported by BPS; converted days × 24 to hours for editions to FY2020-21. SMP: `TRT_SMP = Σ(TRT_dock × calls_dock) / Σ calls_dock`.
- Trend class (pre-set): sustained if |log-trend| ≥ 2%/yr AND Kendall p < 0.10; stable if |trend| < 2%/yr; else mixed.
- Caveat: two periods never joined; the FY2019-20 changeover dropped the system value 22.3%.

**9.6 Pre-berthing detention (PBDT)**
- Plain: hours a ship waits before getting a berth; split into port account (port's fault) and non-port account (shipper, cargo readiness, etc.).
- Reported (BPS 2.1.24); SMP vessel-weighted. Change measured as 2-yr average end vs start.
- Caveat: port vs non-port is not defined by BPS and is booked very differently by ports.

**9.7 Idle time at berth** — % of berth time with no cargo work. Reported. Old period 23.5% → 29.0%, recent 28.4% → 21.7%. Not aggregated for Kolkata.

**9.8 Output per ship-berth-day (OSBD)** — tonnes handled per day a ship occupies a berth. Reported (numerator and denominator not published). 9,858 → 21,210 t (2-yr avgs FY2010-12 → FY2017-19). Caveat: depends on cargo type and parcel size.

**9.9 Non-TRT trend class** — improving/deteriorating if Kendall p < 0.10 AND |2-yr-average change| ≥ 10%. **Synthesis:** improving = ≥ 2 of 4 indicators improving and none deteriorating.

**9.10 Capacity utilisation**
- Formula: `utilisation = cargo / end-of-FY stated capacity × 100`.
- Example: Deendayal FY2029-30 central `174.5 / 295.77 = 59.0%`. Bands: ≥ 60% approaching pressure; < 40% substantial spare (reference only, not engineering limits).
- Headroom: `capacity − cargo`.

**9.11 Berth occupancy** — **NOT IMPLEMENTED** (not available for all ports/years; dropped from CLEAN v4). JNPA terminal berth occupancy appears only in Q8's Table 3 (port's own data).

**9.12 Real vs nominal**
- Formula: `real_t = nominal_t × (deflator_FY2024-25 / deflator_t)` (constant FY2024-25 rupees).
- Example: operating income 7.6%/yr nominal vs 3.0%/yr real.

**9.13 Revenue (or cost) per tonne**
- Formula: `Rs per tonne = 10 × Rs crore / cargo MT` (because 1 crore / 1 million = 10).
- Example: FY2024-25 `10 × 21,243 / 854.9 = Rs 248.5`.
- Caveat: "revenue" = BPS operating income (includes vessel, estate and royalty income, not only cargo charges).

**9.14 Operating ratio**
- Formula: `operating expenditure / operating income × 100` (calculated; printed ratio kept alongside).
- Example: system 65.9% → 42.6% (2-yr avgs). Lower is better; 100% = costs equal income.
- Caveat: differs from printed BPS ratio > 1 pp in 22 entity-years.

**9.15 Operating cost per tonne** — same as 9.13 with real opex: Rs 160 → Rs 105 (−34%).

**9.16 Cost and revenue growth** — nominal CAGR of operating income vs operating expenditure per port, plotted against a 45° line (Exhibit 10).

**9.17 Margins and Mumbai bridge**
- Operating margin = operating surplus ÷ operating income; net margin = surplus before tax ÷ total income.
- Bridge (FY2024-25, Rs cr): operating surplus 1,359.49 + finance & misc income 370.07 − finance & misc expenditure 2,761.29 (incl. pension 2,176.50 + gratuity 317.21) ≈ deficit before tax 1,031.73. Ratio `2,493.71 / 1,359.49 = 1.83`.

**9.18 Partial productivity** — cargo per tonne of capacity (= utilisation), real operating surplus per tonne of capacity, cargo per employee (shown only to explain why DEA fails).

**9.19 DEA** — **NOT IMPLEMENTED** (feasibility test only, `C4_DEA_feasibility_assessment.csv`).

**9.20 Correlation** — Spearman rank correlation ρ (scipy); across ports n = 11–12, with leave-one-out ranges; within ports uses deviations from each port's own mean. Examples: real income growth vs cargo growth ρ = 0.92; operating-ratio change vs cargo growth ρ = −0.19 (p = 0.56).

**9.21 PortWatch vs official comparisons**
- Ratio = PortWatch trade estimate ÷ official overseas cargo (levels, indicative).
- CAGR gap = CAGR_PortWatch − CAGR_official.
- YoY direction agreement = count of years both growth rates have the same sign (of 4).
- Classification (pre-set): corroborated = |CAGR gap| ≤ 3 pp AND ≥ 3 of 4 directions agree.
- Example: system 5.78% vs 5.84% → gap 0.06 pp.

**9.22 2008 plan decomposition**
- Counterfactual = all-India FY2024-25 × FY2007-08 major share = `1,597.27 × 70.24% = 1,121.9 MT`.
- Share effect = `1,121.9 − 854.9 = 267 MT (36%)`; growth effect = `1,595.1 − 1,121.9 = 473 MT (64%)`; total gap 740 MT.
- Caveat: assumes constant share; plan year FY2025-26 vs actual FY2024-25.

**9.23 Forecast error metrics** — see Section 10: `WAPE = Σ|actual − forecast| / Σ actual`; `MAPE = mean(|error| / actual)`; bias = Σ(forecast − actual)/Σ actual.

---

## 10. Forecasting methodology and worked examples (Module E)

### A. Objective
- **What:** cargo handled (MT) by each of the 12 major port authorities.
- **Level:** port level; system = **bottom-up sum** of port forecasts. No commodity-level forecast.
- **Horizon:** FY2025-26 → FY2029-30 (h = 1–5). "FY2030" = FY2029-30.
- **History used:** FY2010-11 → FY2024-25 (15 annual points).

### B. Data preparation
- Source: `port_year_panel.csv` from CLEAN v4 (BPS Table 3.2.2). SMP = KDS + HDC.
- No missing cargo values in the window; no imputation.
- **COVID:** FY2020-21 kept as observed (not removed or dummied). A separate sensitivity (`E1_covid_sensitivity.csv`) fitted pre-COVID, full and post-COVID trends: system = "temporary disruption, recovered to prior trajectory"; CoPA, VOCPA, KPL, PPA, SMP below pre-COVID path (persistent change); ChPA above; JNPA, MoPA, VPA no stable pre-COVID trend.
- Ports forecast individually.

### C. Models actually tested (VERIFIED, `E2_model_selection.csv`)
1. **Naive** (no change): `F_{T+h} = Y_T`.
2. **Drift** (random walk with drift): `F_{T+h} = Y_T + h × (Y_T − Y_1)/(T − 1)`.
3. **CAGR extrapolation**: `F_{T+h} = Y_T × (1 + CAGR)^h`.
4. **Linear trend** (OLS on time): `F = a + b × (T + h)`.
5. **Holt damped trend** exponential smoothing (statsmodels `Holt(damped_trend=True)`).
- Mormugao: drift excluded (non-positive forecasts). **Not used** for the FY2030 answer: ARIMA, ML, regression on drivers. (ARIMA and log-linear ETS appear only in the 2047 extension.)

### D. Backtesting
- **Rolling origin:** forecast origins FY2017-18 → FY2023-24, horizons 1–5, no look-ahead (25 forecasts per model and series).
- **Fixed holdout (the scope's original design):** train to FY2018-19, predict FY2019-20 → FY2024-25.
- **Metric:** WAPE over h = 1–5 (primary); also MAE, RMSE, MAPE, bias.
- **Selection rule (fixed before seeing results):** lowest WAPE; then the *simplest* model within 1 percentage point of it; naive if nothing beats naive by > 1 pp. Simplicity order: naive < drift < CAGR < linear < Holt.
- **Results (VERIFIED):** system rolling-origin WAPE: naive 9.2%, linear 5.3%, CAGR 5.7%, drift 6.0%, Holt 6.0% → every trend model beats naive (report: "5.3–6.0% vs 9.2%"). Bottom-up combination WAPE 5.3%.
- **Fixed holdout, system series (CALCULATED-HERE from `E2_backtest_results.csv`):** MAPE over FY2019-20 → FY2024-25: CAGR 4.2%, linear 4.4%, drift 4.7%, Holt 5.6%, naive 8.6%; error in FY2024-25: naive −18.2%, drift −6.9%, CAGR −4.7%. (The report does not quote these holdout figures; they agree with the rolling-origin conclusion.)
- **Port-level selection:** Deendayal drift (WAPE 4.7% vs naive 10.3%), JNPA drift, Kamarajar drift, New Mangalore linear, Cochin linear, Paradip linear (4.1% vs 13.8%); **naive** for Mumbai, Mormugao, VOCPA, Chennai, Visakhapatnam, Kolkata (no model beat naive by > 1 pp).
- **Meaning:** simple trends are reliable for the system and for 4–6 ports with strong trends; for six ports, no trend could be detected. A flat forecast means "no reliable trend detected", **not** "no growth expected". Naive under-forecast VPA, VOCPA and Mumbai in the backtest.
- **Model-choice sensitivity:** using each port's lowest-WAPE model instead gives 945.4 vs 946.2 MT (−0.08%), so the rule does not matter at system level (VOCPA would differ by 13.7%).

### E. Final forecast (VERIFIED, `E3_*.csv`, report Table 22)

| Port | Model | FY2029-30 MT | 80% interval | Hist. CAGR FY11–25 | Fcst CAGR FY25–30 | Util. FY30 (static cap) |
|---|---|---|---|---|---|---|
| Deendayal | drift | 174.5 | 161.7–198.8 | 4.4% | 3.1% | 59% |
| Mumbai | naive | 68.6 | 58.8–90.0 | 1.6% | 0.0% | 79% |
| JNPA | drift | 102.0 | 94.8–145.9 | 2.6% | 2.1% | 70% |
| Mormugao | naive | 18.1 | 11.8–25.0 | −7.0% | 0.0% | 29% |
| New Mangalore | linear | 48.0 | 37.2–54.0 | 2.7% | 0.8% | 42% |
| Cochin | linear | 46.2 | 42.7–54.0 | 5.5% | 4.1% | 57% |
| V.O. Chidambaranar | naive | 41.7 | 36.5–56.1 | 3.5% | 0.0% | 34% |
| Chennai | naive | 55.0 | 44.9–67.5 | −0.8% | 0.0% | 40% |
| Kamarajar | drift | 61.8 | 39.0–101.5 | 11.2% | 5.0% | 64% |
| Visakhapatnam | naive | 82.6 | 81.9–103.6 | 1.4% | 0.0% | 53% |
| Paradip | linear | 183.6 | 166.4–205.0 | 7.3% | 4.1% | 63% |
| Kolkata (SMP) | naive | 64.0 | 57.4–77.3 | 2.1% | 0.0% | 69% |
| **All 12** | bottom-up | **946.2** | **884–1,091** | 2.9% | 2.1% | **56%** |

- Path: FY2025-26 870.1, FY2026-27 889.2, FY2027-28 908.2, FY2028-29 927.2, FY2029-30 946.2 MT.
- Cross-checks: direct drift on total 957 MT; each port's lowest-WAPE model 945 MT; continued 15-year log trend 1,000 MT (inside the range).
- Paradip + Deendayal = 63% of the forecast increase.
- **Capacity assumption:** FY2024-25 stated capacity held fixed (what-if). Required capacity to stay ≤ 60%: Mumbai +27.9 MT, JNPA +24.2, Paradip +16.3, Kolkata +13.6, Kamarajar +5.9. High case: Mumbai, JNPA, Kamarajar reach ≥ 100%. System headroom 735 MT. MAKV 2047 targets exceed need at Paradip, Kolkata, Kamarajar but not Mumbai (96 vs 114 MT needed) or JNPA (160 vs 170 MT).
- **Vadhavan** excluded (planned 164 MTPA by 2030-31, construction status not confirmed in sources).
- **PortWatch role:** confidence diagnostic only (`E4_portwatch_forecast_diagnostics.csv`), no corrections applied.

### F. Worked examples
1. **Drift (Deendayal):** Y_FY11 = 81.9, Y_FY25 = 150.2, n − 1 = 14. Slope = (150.2 − 81.9)/14 = 4.88 MT/yr. FY2029-30 (h = 5): 150.2 + 5 × 4.88 = **174.6 ≈ 174.5 MT** ✔.
2. **Naive (Mumbai):** FY2029-30 = FY2024-25 = **68.6 MT**.
3. **Prediction interval (system):** from backtest log errors, 10th percentile = −0.0304 per √h, 90th = +0.0636 per √h. At h = 5, √5 = 2.236. Lower = 946.2 × e^(−0.0304 × 2.236) = 946.2 × 0.934 = **884 MT**. Upper = 946.2 × e^(0.0636 × 2.236) = 946.2 × 1.153 = **1,091 MT** ✔.
4. **Utilisation (JNPA):** 102.0 MT ÷ FY2024-25 capacity ≈ 145.9 MTPA → **70%** (capacity back-calculated from the table, rounded).
5. **Required capacity (Mumbai):** to be at 60%: 68.63 ÷ 0.60 = 114.4 MTPA; current 86.5 → **+27.9 MT** ✔.
6. **Forecast CAGR:** (946.2 / 854.9)^(1/5) − 1 = **2.05%/yr**.

### G. Out-of-sample check after the fact (supplementary, REPORTED)
- FY2025-26 provisional (MoPSW March-2026 bulletin): actual 914.7 MT vs forecast 870.1 → **−4.9%**, inside the 80% interval; 10 of 13 series inside their intervals (misses: New Mangalore, Cochin, Kolkata). Six "naive" ports all grew, confirming that flat ≠ no growth. (`Research/SUPPLEMENTARY_RESEARCH/datasets/Q12_E_forecast_vs_FY2025_26_provisional.csv`.) The report's ch. 18 quotes only the damped-trend national model's FY2025-26 check (880 vs 915, −3.8%).

### H. 2047 extension (ch. 18; `outputs/extension/model_2047.py`)
- National series FY1991-92 → FY2024-25 (BPS T3.2.1). Models: log-linear trend, damped trend ETS on logs, ARIMA(0,1,1) with drift.
- Long backtest: from FY2009-10 all three over-forecast FY2024-25 by 74–90%; from FY2014-15 the damped trend's 10-year error was 7.4% with all actuals inside its 80% range → damped trend chosen as central model.
- Scenarios FY2046-47: S1 trend 1,373 MT (1,082–1,743); S2 energy transition + green ammonia 1,158 MT; S3 policy target path (MIV 2030 share) 1,648 MT. All below 1,728 MTPA capacity in place in 2026. Coal/oil transition removes ~240 MT; green ammonia adds ~28 MT. S2/S3 adjustments are **assumptions**, not forecasts. FY2029-30 from this model = 981 MT (differs from ch. 9's 946 MT; ch. 9 is the official FY2030 answer).

### I. Limitations
- A **conditional extrapolation** ("if the past continues"), not a prediction of policy outcomes.
- Univariate; no GDP, commodity price, trade policy or capacity drivers; 15 annual points.
- Intervals assume errors grow with √h and that FY2017–25 errors are representative.
- Static capacity is a what-if; capacity additions after FY2024-25 not modelled.
- Connectivity/evacuation sensitivity (part of Q12) NOT modelled.
- Can tell: plausible range and where pressure appears first. Cannot tell: what will actually happen after new berths, shocks, or policy changes.

---

## 11. PortWatch and satellite-AIS methodology (explained simply)

**What is PortWatch?** A free IMF website that watches the world's ports using ship-tracking signals. It estimates how many ships visit each port every day and how much cargo they bring in or take out.

**What is AIS?** Every large ship carries a radio transponder (Automatic Identification System) that broadcasts its name, position, speed and how deep it sits in the water (draught). Satellites and coastal stations pick up these signals, like a phone's location ping.

**How does it estimate cargo?** When a heavy ship unloads, it rises in the water; when it loads, it sinks. PortWatch compares the ship's draught on arrival and departure and, knowing the ship's size and type, estimates the tonnes loaded or unloaded. Counting arrivals at a berth gives "port calls".

**What was extracted (VERIFIED):** daily port calls and import/export estimates for 12 PortWatch port areas covering the 12 major ports (1 Jan 2019 → 20 Nov 2026), plus website exports and the disruptions database.

**How it was matched to official data:**
- PortWatch only sees **international** trade → compared with official **overseas** cargo (not total, because coastal cargo is invisible).
- PortWatch port calls compared with official **vessels sailed** (a proxy, not identical).
- Mumbai + JNPA = one PortWatch area → compared with the sum of both official figures.
- Kolkata's two docks summed for cargo; calls compared dock by dock.
- Daily data summed into financial years (April–March).

**Period compared:** FY2020-21 → FY2024-25 (5 years, 1,826 days per area, no gaps).

**Calculations:** CAGR of each series, the gap between them, ratio of levels, and whether year-on-year changes go the same way. Growth agreement is the main test because PortWatch itself says relative changes are its most reliable signal.

**What it showed:**
- **System:** almost perfect agreement on growth (official 5.78%/yr, satellite 5.84%/yr).
- **Levels:** satellite sees about three-quarters of official tonnes overall; from about a third (Deendayal, 0.32) to more than official (Visakhapatnam, 1.31).
- **Ports:** directions agree 70% of the time. Strong at Mumbai+JNPA, VOCPA, New Mangalore. Weak at Deendayal (official +7.0%/yr, satellite +0.1%), Visakhapatnam, Mormugao. Paradip cannot be tested (growth is coastal).

**Why they may differ (mostly HYPOTHESES, not tested):** the satellite's port boundary (polygon) may miss offshore oil terminals (Deendayal's Vadinar) or include a neighbouring private port (Gangavaram next to Vizag; Kattupalli next to Kamarajar); ships without AIS; draught-based volume is a model, not a measurement; coastal cargo excluded; differences in how official data define "overseas". Cargo mix (container or oil share) does **not** explain the level gaps (tested, weak correlations).

**What PortWatch can validate:** activity trends (ship visits, international volumes), especially at system level and for growth rates.
**What it cannot validate:** waiting times, berth productivity, turnaround, revenue, costs, finances, coastal cargo, exact port-level tonnes.

**Key sentence for slides:** *"From space, the system checks out; several ports do not."* (report ch. 8 title).

---

## 12. Key findings and their implications (ranked by importance to the research question)

| Rank | Finding | Number | Period | Source | Why it matters | Type |
|---|---|---|---|---|---|---|
| 1 | Financial strength came from cost discipline, not pricing, and did not depend on growth | real rev/t Rs 248 → 248; real opex/t −34%; op. ratio 66% → 43%; ratio change vs growth ρ = −0.19 | FY2010-11 → FY2024-25 | B1, B3, B5 tables; ch. 6 | This *is* the paradox: profit did not need growth | Measured (association) |
| 2 | Operational gains stalled after FY2019-20 | TRT 127 → 66 h (old def.); 51 → 59 h (revised) | FY2010-19 / FY2019-25 | A2_TRT tables; ch. 5 | Easy gains are used up; next gains are port-specific | Measured (6 recent points) |
| 3 | Major ports grow, but lose market share | 570 → 855 MT; share 64.4% → 53.5%; container share 82.8% → 55.0% | FY2010-25 (containers FY2012-25) | panel; Q2 dataset; ch. 2, 4 | Growth ≠ competitiveness | Measured |
| 4 | Satellites confirm the system, not every port | 5.78% vs 5.84%/yr; 70% direction agreement | FY2020-25 | D2 tables; ch. 8 | Independent check of the cargo premise; limits of AIS | Measured |
| 5 | Deendayal: strong finances, collapsing operations, half-empty capacity | TRT 61 → 126 h; op. ratio 79% → 38%; ~51% utilisation | FY2019-25 | A2, B3, C1; ch. 5 | Finance ≠ efficiency; not a capacity shortage | Measured symptom; cause unresolved |
| 6 | Capacity pressure is local | system 50.9%; Mumbai 80%, Kolkata 70%, JNPA 61% | FY2023-25 | C1; ch. 7 | Invest where pressure is; "use before build" elsewhere | Measured (capacity basis undefined) |
| 7 | FY2030: slower growth, local pressure | 946 MT (884–1,091); 5 ports > 60% | FY2029-30 | E3, E5; ch. 9 | Plan on ranges and triggers | Conditional forecast |
| 8 | Legacy liabilities eat operating gains (Mumbai) | pension + gratuity = 1.83× operating surplus; deficit Rs 1,032 cr | FY2024-25 only | Mumbai accounts; ch. 6 | Operating efficiency does not reach the balance sheet | Measured (one year) |
| 9 | Long-range plans missed badly | 2008 plan 1,595 MT vs 855 actual; ~64% slower national growth, ~36% share loss; containers 680 vs 194 MT | 2007-08 → 2024-25 | F2_perspective_plan_check; ch. 11 | Why to plan on ranges | Measured + assumption-dependent decomposition |
| 10 | Growth is concentrated in two bulk ports | Paradip + Deendayal = 57% of increase; Paradip 92% coastal | FY2010-25 | A1; ch. 4 | System averages describe two ports | Measured |
| 11 | At JNPA, PPP terminals out-produced the port-run terminal | 30–42k vs 20.5k t/ship-berth-day | 2010-15 | CAG 2015; ch. 7 | Supports private operation, but not causal | External evidence (association) |
| 12 | Recommendations: measure first, fix operations and legacy finance, build only where it binds | 11 recommendations, 5 low-cost Tier 1 | — | F6; ch. 15 | Policy payoff | Recommendation |

**Strategic synthesis (report ch. 16, Table 15):** each port has a different binding constraint: **capacity** binds in Mumbai–JNPA, then Kolkata, Kamarajar, Paradip; **operations** bind at Deendayal; **cargo** (not berths) at VOCPA and Mormugao; **legacy cost** at Mumbai and Kolkata. No composite "port score" was built, deliberately.

**Recommendations (report Table 12, REPORTED):** Tier 1 (0–2 yrs): REC01 publish definitions, bridges, correction log, PPP/authority split (MoPSW); REC02 Deendayal call-level diagnostic before new capacity; REC03 berth windows and cargo-readiness rules to cut non-port waiting; REC05 "use before build" at low-utilisation ports; REC06 ring-fence Mumbai's legacy liabilities. Tier 2 (2–5 yrs): REC04 trigger-based Mumbai–JNPA capacity plan with Vadhavan as a separate scenario; REC07 Kolkata restructuring; REC08 coastal berths and rail-sea-rail; REC09 commercial strategy and revenue-source reporting; REC10 port-to-gate time at container gateways. Pilot: REC11 shore power where dwell is long.

---

## 13. Limitations and unresolved questions

**What the project does NOT prove:**
- Why Deendayal's turnaround doubled (unresolved; capacity ruled out).
- Why non-major ports win share (not tested).
- That privatisation *causes* higher productivity (association only, one port).
- That Mumbai's losses in other years have the same cause as FY2024-25.
- Any causal link between growth and efficiency or finance (all associations; n = 11–12 ports).
- Overall efficiency ranking of ports (no DEA).
- What capex bought (return not identifiable).
- The FY2030 or 2047 future (conditional extrapolations and assumption-based scenarios).

**Data limitations:** TRT definition break (and contradictory start year); port vs non-port delay undefined; capacity basis undefined and two editions print previous-year capacity; conflicting tables (operating ratio 22 entity-years; PBDT tables > 3× in 4 port-years; ALL net surplus 9/15 years); commodity gaps and "other cargo" residual; no cost by nature, PAT, cash flow, ROCE; capital employed unusable; economy-wide deflator; PortWatch international-only, 5 years, modelled; external sources read at cited sections; international benchmarks secondary.

**Planned but not completed (NOT IMPLEMENTED):** DEA (BCC/CCR/scale/Malmquist); BigQuery SQL panel; Tableau dashboard; Quarto report; monthly PortWatch seasonality and named-shock analysis (COVID, Red Sea); connectivity/evacuation sensitivity in the forecast; berth occupancy analysis; 5 primary international benchmark sources; PortWatch polygon checks (Deendayal/Vadinar, Vizag/Gangavaram); presentation; website; public GitHub repository.

**Open questions logged for Almas (PROJECT_STATE, selected):** keep the "simplest within 1 pp" rule (6 naive ports)? GDP deflator vs WPI? Calculated vs printed operating ratio? Idle-time zero exclusions? TRT break year FY2019-20 vs FY2018-19? Capacity definition? Licence of cover photos before public release.

---

## 14. Presentation-readiness assessment

Audience: students and non-specialists (Class 10 level) without losing accuracy. The deck should complement the report: tell the story, show 1 number per slide, push detail to the report.

### 14.1 Classification of Q1–Q14

| Q | Class | Reason |
|---|---|---|
| Q1 Cargo growth | **Core slide** | The starting fact of the whole story |
| Q2 Market share | **Core slide** (or combined with Q1) | Turns "growth" into "losing ground"; very clear chart |
| Q3 Operations | **Core slide** | Shows the stall and the definition break; key to the paradox |
| Q4 Capacity | **Core slide** | "Where, not how much" is a simple, memorable message |
| Q5 Revenue/ratio | **Core slide** (with Q6) | The heart of the paradox: profit from cost cuts |
| Q6 Costs/legacy | **Combined** with Q5 | Mumbai bridge as a "below the line" callout |
| Q7 Efficiency/DEA | **Methods slide** | Explains a key judgement (why no single score) |
| Q8 PPP terminals | **Appendix** | One port, not causal; optional one-liner in Q4 slide |
| Q9 PortWatch | **Core slide** | The "seen from space" hook in the title |
| Q10 Daily data | **Appendix** | Partial; one callout at most |
| Q11 Hinterland | **Combined** (recommendations/operations) | Proxies only; never a headline |
| Q12 FY2030 | **Core slide** + **Methods slide** | The forward payoff; needs backtest explanation |
| Q13 Capex | **Appendix** | Partial, press-sourced composition |
| Q14 Risks/space | **Combined** (one risks slide); space = optional closing curiosity | Qualitative; label "speculative" |

### 14.2 Findings with the highest explanatory impact (5–8)
1. Major ports grew 570 → 855 MT but share fell 64% → 54%.
2. Turnaround halved by 2019, then stopped improving (two definitions, not joinable).
3. Profit came from cost cuts: real revenue per tonne flat at Rs 248; operating ratio 66% → 43%.
4. Financial improvement did not need growth (ρ = −0.19).
5. Deendayal: rich but slow (turnaround doubled, half-empty capacity).
6. Satellites agree on national growth (5.8% vs 5.8%) but only 70% of port-years agree.
7. FY2030: ~946 MT (884–1,091), pressure in Mumbai–JNPA, Kolkata, Kamarajar, Paradip.
8. (Optional) The 2008 plan expected 1,595 MT; reality 855 MT.

### 14.3 Methodological details the audience must understand (3–5)
1. **Definition break:** the government changed how it measures turnaround in FY2019-20; the two lines cannot be joined.
2. **Real vs nominal money:** inflation removed with the GDP deflator; otherwise revenue looks like it tripled.
3. **Like-for-like satellite comparison:** satellite sees international cargo only, so compared with official overseas cargo; growth rates, not levels.
4. **Backtesting:** models were tested on years they had not seen before being trusted; rules fixed before results.
5. **No single efficiency score (no DEA):** because private terminals' cargo is counted but their staff and costs are not.

### 14.4 Forecasting calculations to explain visually
- A timeline showing "train on past → predict years the model did not see → compare with what happened" (backtest).
- Bar chart of WAPE: naive 9.2% vs trend models 5.3–6.0% (system).
- Simple drift arithmetic with Deendayal (81.9 → 150.2 → 174.5).
- Fan chart: 870 → 946 MT with the 884–1,091 band (Exhibit 19 / `E2_aggregate_forecast.png`).
- Utilisation = cargo ÷ capacity for FY2029-30 (Exhibit 20 / `E5_projected_utilisation.png`) with the 60% reference line.
- Callout: "flat forecast = no reliable trend, not no growth" and the FY2025-26 check (−4.9%, inside the band).

### 14.5 Most useful existing visual assets
| Asset | File | Use for |
|---|---|---|
| Major vs non-major + share line (Exhibit 1) | `deliverables/report/assets/fig_share.png` | Q1/Q2 |
| Port map (Exhibit 2) | `deliverables/report/assets/fig_port_map.png` | Intro: where the 12 ports are |
| Growth contribution (Exhibit 3) | `outputs/figures/A1_3_growth_contribution.png` | Paradip + Deendayal 57% |
| Commodity mix (Exhibit 4) | `outputs/figures/A1_4_commodity_mix_all_major.png` | coal up, iron ore down |
| TRT by period with break (Exhibit 5) | `outputs/figures/A2_1_trt_trends_definition_break.png` | Q3 |
| PBDT port vs non-port (Exhibit 6) | `outputs/figures/A2_4_pbdt_port_vs_nonport.png` | Q3/Q11 |
| Revenue per tonne (Exhibit 8) | `outputs/figures/B2_revenue_per_tonne.png` | Q5 |
| Operating ratio trends (Exhibit 9) | `outputs/figures/B4_operating_ratio_trends.png` | Q5 |
| Mumbai bridge (Exhibit 11) | `deliverables/report/assets/fig_mumbai_bridge.png` | Q6 |
| Utilisation heatmap (Exhibit 12) | `outputs/figures/C2_utilisation_heatmap.png` | Q4 |
| Official vs PortWatch panels (Exhibit 16) | `outputs/figures/D1_official_vs_portwatch_cargo.png` | Q9 |
| Agreement matrix (Exhibit 17) | `deliverables/report/assets/fig_growth_agreement_matrix.png` | Q9 |
| Backtest accuracy (Exhibit 18) | `outputs/figures/E1_backtest_accuracy.png` | Methods |
| Aggregate forecast fan (Exhibit 19) | `outputs/figures/E2_aggregate_forecast.png` | Q12 |
| Projected utilisation (Exhibit 20) | `outputs/figures/E5_projected_utilisation.png` | Q12 |
| 2008 plan vs actual (Exhibit 21) | `deliverables/report/assets/fig_plan_2008.png` | planning lesson |
| PPP terminals (Exhibit 14) | `deliverables/report/assets/fig_q8_ppp.png` | appendix |
| Capex vs capacity (Exhibit 15) | `deliverables/report/assets/fig_q13_capex.png` | appendix |
| 2047 fan / transition (Exhibits 22–23) | `deliverables/report/assets/fig_2047_fan.png`, `fig_2047_transition.png` | optional |
| Space timeline (Exhibit 24) | `deliverables/report/assets/fig_space_timeline.png` | optional closing |
| Integrated outlook table (Table 15) | `outputs/tables/E6_integrated_port_outlook.csv` | "each port has a different problem" |

Note: the existing charts are analyst-style; for a Class-10 audience, simplify (fewer ports, bigger labels, one message per chart).

### 14.6 Keep in the report/appendix, not the main deck
Kendall/Spearman p-values; WAPE tables by port; interval formula; SMP vessel-weighting; capacity table editions; printed vs calculated ratio discrepancies; CAG terminal tables; capex correlations; PortWatch anomaly register (48 anomalies); 2047 scenario parameters; problem register and benchmark matrices (16 problems, 14 practices, 15 interventions, 8 opportunities).

### 14.7 Do NOT present as findings (insufficient evidence)
- Any cause of Deendayal's deterioration (unresolved).
- "Privatisation causes productivity" (association, one port).
- Why non-major ports win share (untested).
- Hinterland as "the" bottleneck (proxies only; the 84% figure is secondary).
- Capex "wasted" or non-core share as fact (press report of a non-public document).
- JNPA FY2024-25 capex spike = Vadhavan (NOT VERIFIED).
- PortWatch gap explanations (polygons not checked).
- Long-run TRT "60 → 49 h" type claims crossing the definition break.
- Any 2047 number as a forecast (scenarios only).
- Space mining effects on ports (speculative).
- Kolkata weakness causes (hypotheses).
- International benchmarks as proven lessons (secondary sources only).

---

## 15. Recommended evidence and visual assets (suggested deck spine, not a design)

A possible 12–14 slide storyline that complements the report:
1. Title + one-line answer ("bigger and leaner, not yet more competitive").
2. Why this question (VPA internship story: revenue +13%, costs faster).
3. The 12 ports on a map + the three evidence sources (government statistics, satellites, accounts).
4. Q1+Q2: growth vs share (Exhibit 1).
5. Q1: who grew (Paradip + Deendayal 57%).
6. Q3: turnaround halved then stalled (definition break visual).
7. Q5+Q6: the paradox: flat price, falling cost; Mumbai bridge callout.
8. Deendayal spotlight (rich, slow, half-empty).
9. Q4: capacity is local (heatmap).
10. Q9: seen from space (system agreement + port matrix).
11. Methods: backtesting in one picture.
12. Q12: FY2030 fan + utilisation dots.
13. What must change (5 Tier 1 recommendations).
14. Limits + what would change the conclusion.

Every slide should carry its source line (e.g., "Source: MoPSW Basic Port Statistics; author's analysis") and the evidence label where it matters.

---

## 16. Glossary of technical terms

| Term | Simple meaning |
|---|---|
| Major port | One of 12 government (central) port authorities |
| Non-major port | Ports regulated by state governments, often private (e.g. Mundra) |
| MT / MTPA | Million tonnes / million tonnes per year (capacity) |
| FY | Indian financial year, 1 April to 31 March |
| BPS | Basic Port Statistics of India, MoPSW's annual statistics book |
| MoPSW | Ministry of Ports, Shipping and Waterways |
| IPA | Indian Ports Association |
| CAGR | Average yearly growth rate between two years |
| TRT (turnaround time) | Total time a ship spends at the port |
| PBDT (pre-berthing detention) | Time a ship waits before it gets a berth |
| Port / non-port account | Whether the waiting is blamed on the port or on others (shipper, cargo not ready) |
| Idle time | Share of time at berth with no cargo work |
| OSBD | Output per ship-berth-day: tonnes handled per day a ship occupies a berth |
| Capacity utilisation | Cargo handled ÷ capacity |
| Operating income / expenditure | Money earned / spent on running the port |
| Operating ratio | Rupees of cost per 100 rupees of operating income (lower is better) |
| Nominal vs real | Real = adjusted for inflation (constant FY2024-25 rupees) |
| GDP deflator | A price index used to remove inflation |
| Landlord model | Port authority owns land; private firms run terminals and pay royalties |
| PPP | Public-private partnership (private terminal operator under concession) |
| DEA | Data envelopment analysis: a method that ranks units by output per input (not used here) |
| AIS | Ship radio transponder that broadcasts position and draught |
| Draught | How deep a ship sits in the water (deeper = heavier = more cargo) |
| PortWatch | IMF platform estimating port activity from AIS data |
| Port call | A ship's visit to a port |
| Overseas vs coastal cargo | International trade vs cargo between Indian ports |
| Backtest | Testing a forecast model on past years it did not see |
| Naive / drift / linear / Holt | Simple forecasting models: no change / continue average change / straight line / smoothed trend that flattens |
| WAPE / MAPE | Forecast error measures in % (lower is better) |
| 80% prediction interval | The range the true value should fall in 8 times out of 10 |
| Spearman ρ | Rank correlation from −1 to +1 (association, not cause) |
| Kendall test | Statistical test of whether a series consistently rises or falls |
| SUM12 | Sum of the 12 major ports (calculated) |
| SMP / KDS / HDC | Kolkata port / its Kolkata Dock System / its Haldia Dock Complex |
| MAKV 2047 / MIV 2030 | Government long-term maritime plans (Maritime Amrit Kaal Vision 2047; Maritime India Vision 2030) |
| Vadhavan | Planned new deep-water port near Mumbai (not in the data) |

---

## 17. File inventory and reproducibility guide

**Root:** `E:\internship\certification courses\coursera\google analytics\chapter 8 capstone\`

| What | Path |
|---|---|
| Final report (PDF, 90 pp) | `port-paradox/deliverables/report/The_Port_Paradox_Research_Report.pdf` |
| Final report (DOCX, 71 pp) | `port-paradox/deliverables/report/The_Port_Paradox_Research_Report.docx` |
| Report source | `port-paradox/deliverables/report/source/` (report.html, report.css, build_*.py, claim_checks.csv) |
| Report figures | `port-paradox/deliverables/report/assets/` |
| Supplementary brief | `Research/SUPPLEMENTARY_RESEARCH/report/Port_Paradox_Supplementary_Evidence_Brief.pdf` |
| Analysis notebook | `port-paradox/notebooks/01_port_analysis.ipynb` |
| Final clean data | `port-paradox/excel/PortParadox_CLEAN_v4.xlsx` |
| Lineage/detail data | `port-paradox/excel/PortParadox_RAW_data_v4.xlsx` |
| Output tables (80) | `port-paradox/outputs/tables/` |
| Charts (35) | `port-paradox/outputs/figures/` |
| 2047 model | `port-paradox/outputs/extension/` |
| Scope & questions | `port-paradox/docs/SCOPE_AND_QUESTIONS.md` |
| Findings register (66) | `port-paradox/docs/FINDINGS_REGISTER.md` |
| Evidence ledger / audit / headlines | `port-paradox/docs/FINAL_EVIDENCE_LEDGER.md`, `FINAL_EVIDENCE_AUDIT.md`, `FINAL_HEADLINE_FINDINGS.md` |
| Project log & decisions | `port-paradox/PROJECT_STATE.md` |
| Raw data | `port-paradox/data/raw/` |
| Literature library | `Research/` |

**To reproduce the analysis:**
1. Activate `E:\tools\conda-envs\portparadox` and set `MKL_THREADING_LAYER=SEQUENTIAL`.
2. (Optional) rebuild data: `src/fetch_portwatch.py` → `src/dump_pdf_text.py` → `src/parse_bps.py` → `src/build_raw_workbook.py` → `src/build_clean_v2.py` (RAW v4) → `src/build_clean_simple.py` (CLEAN v4).
3. Run `notebooks/01_port_analysis.ipynb` top to bottom (kernel "Python (portparadox)") → `outputs/tables/`, `outputs/figures/`.
4. Run `outputs/extension/model_2047.py`.
5. Build report: `deliverables/report/source/build_figures.py`, `build_figures_ext.py`, `build_report.py` (needs Microsoft Edge), `audit_claims.py`; DOCX via `make_docx.py` (pandoc).

---

## 18. Verification gaps and items requiring human confirmation

| # | Item | Status / action |
|---|---|---|
| 1 | GitHub repository | **None found.** Local git with 0 commits, no remote. Confirm whether Almas created one elsewhere; do not cite a URL otherwise. |
| 2 | Authorship description | Confirm how Almas wants to describe AI-assisted coding vs own analysis decisions. |
| 3 | Scope vs final method for the forecast | Scope planned training FY2005-06→FY2018-19 with MAPE and ETS/CAGR/linear; actual used FY2010-11→FY2024-25, rolling origin + fixed holdout, WAPE, 5 models. Report is consistent with the actual method; scope doc is outdated. |
| 4 | PortWatch window | Scope says FY2019-20→FY2024-25 overlap; analysis uses FY2020-21→FY2024-25 (CLEAN v4 5-year rule). |
| 5 | Study window | Almas chose 20 years (FY2005-25) on 29 Nov, then CLEAN v4 reduced it to 15 years (scanned editions excluded). Report uses 15. |
| 6 | Operating-ratio discrepancy count | Logs say 16/195 (Stage 1 check), 34 (CLEAN v2), report says 22 entity-years. Report figure is authoritative; counts differ by data version/threshold. |
| 7 | Revenue per tonne | Headline "Rs 248 both ends" = single years (247.7 → 248.5); Appendix Table 21 shows 2-yr avgs 245 → 252. Not a contradiction; state which is used. |
| 8 | System utilisation | 50.9% = FY2024-25 single year; 50.6% = FY2023-25 avg (Table 21). |
| 9 | FY2030 number | Ch. 9 = 946 MT (port bottom-up, official answer); ch. 18 damped national model = 981 MT. Use 946 for FY2030. |
| 10 | FY2025-26 check | Supplementary: forecast −4.9% vs provisional; report ch. 18 quotes damped model −3.8%. Both valid, different models. |
| 11 | TRT definition start year | BPS contradictory (FY2018-19 vs FY2019-20). Project uses FY2019-20; sensitivity changes 3 port classes, no conclusions. |
| 12 | Capacity definition | BPS basis (rated/design/installed; PPP inclusion) unknown. |
| 13 | Deendayal PortWatch polygon (Vadinar) & Vizag (Gangavaram) | Not checked. |
| 14 | JNPA FY2024-25 capex spike linked to Vadhavan | Not verified. |
| 15 | Vadhavan construction status | Not confirmed in sources. |
| 16 | PortWatch data redistribution terms | Check IMF terms before any public upload of raw data. |
| 17 | Cover photographs | Locations, photographers, licences not recorded; replace or confirm before public use. Do not reuse in slides without checking. |
| 18 | International benchmarks | Secondary only; 5 primary sources never downloaded (awaiting approval). |
| 19 | Pre-2010 figures (e.g. 2008 plan base) | From scanned plan page verified by image; BPS scanned editions excluded from panel. |
| 20 | Environment file | No exported `environment.yml`/`requirements.txt` found; reproduction depends on the local conda env. |
| 21 | Idle-time zeros (DPA FY2016-17, KPL FY2019-20) | Excluded as implausible; awaiting Almas's confirmation. |
| 22 | ET Infra non-core capex figures | Press report of a non-public ministry document; cannot be verified. |
| 23 | Zotero use | Installed; whether used for references not verified. |

*End of handover.*
