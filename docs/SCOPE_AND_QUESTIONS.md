# Scope & questions (DRAFT: Almas to challenge and rewrite in own words)

## The one question
**Are India's major ports turning cargo growth into efficiency and financial strength, and does independent satellite data agree with what they report?**

**Stakeholder (pretend client):** Ministry of Ports, Shipping & Waterways / a port authority board.
**Decision it supports:** where to direct the next round of investment and reform. More capacity? Better operations? Pricing and cost control? Better data?

## Scope: in
| Dimension | In scope | Why |
|---|---|---|
| Ports | 12 major port authorities (KDS and HDC kept separate for operations, combined as SMP for finance) | same governance and reporting → comparable |
| Official years | **FY 2010-11 → FY 2024-25 (15 years)** for operations and finance; **FY 2020-21 → FY 2024-25 (5 years)** for capacity, employment and PortWatch. Almas 2026-11-29: only values printed in machine-readable public reports, all 12 ports, every year | 20 years was not possible without typing values from scanned PDFs (FY2005-09) or calculating; the 2007-09 crisis can only be discussed from the all-port narrative, not the panel |
| PortWatch years | FY 2019-20 → FY 2024-25 (6 full FYs) | PortWatch starts Jan 2019; FY 2025-26 is incomplete |
| Overlap for reconciliation | FY 2019-20 → 2024-25 | both sources present |
| Unit of analysis | port × financial year (port × month for PortWatch only) | |

## Scope: out (say no to these)
Non-major/private ports in depth (they appear only as the share comparison in Q2) · trade partners & commodities by country · black-box ML (forecasting stays simple and explainable, see Layer 5) · project NPV/IRR (that's the Vizag website project) · stock market · raw AIS vessel tracks.

## Layer 5: looking forward (added 2026-11-27, Almas's decision)
The history (Layers 1–4) becomes the test bed for a forecast: *if the past is understood, what happens next?* Three tiers, from most to least data-driven:

| Tier | What | Data | Method | Rigor rule |
|---|---|---|---|---|
| **5a Forecast** (core) | Cargo per port to FY2030, and whether capacity keeps up | BPS 3.2.2 (20 yrs), capacity (after RAW v3), PortWatch monthly | **Backtest first:** fit on FY2005-06..2018-19, predict FY2019-20..2024-25, measure the error (MAPE). Then forecast FY2025-26..2029-30 with prediction intervals (CAGR, linear trend, exponential smoothing; Python `statsmodels`). PortWatch FY2025-26 year-to-date = a live check. | report the error and the intervals, never a single "will be" number; COVID year flagged |
| **5b Risk outlook** | What could knock the forecast off: chokepoint disruption, climate-driven incident risk, accidents | PortWatch disruption periods (e.g. Red Sea 2024), Research PDFs (Azadnia 2026 climate incident risk; AutoML accident-risk papers; UNCTAD RMT 2026) | scenario table (base / disruption / upside); literature synthesis | scenarios are conditional ("if X, then"), not predictions |
| **5c Horizon scan** (epilogue, 1–2 pages) | Long-run forces: trade fragmentation, future trade flows, and a speculative look at **space resources** (asteroid/lunar mining) and what they could mean for critical-mineral trade and port cargo mix | Research PDFs (space-mining market and regulation, Future Maritime Trade Flows, Future of Maritime Shipping, WTO/UNCTAD outlooks) | qualitative, cited literature review | clearly labelled **speculative**; no numbers presented as forecasts |

New questions:
| # | Question | Layer | Decision it informs | Priority |
|---|---|---|---|---|
| Q11 | Where will each major port's cargo be by FY2030, how wrong would the same method have been on 2019–25, and will capacity be enough? | 5a | where capacity investment is (not) needed | **Must** (it's the payoff of Q1 + Q4) |
| Q12 | What disruptions or long-run forces (chokepoints, climate risk, accidents, trade shifts, even space resources) could change that picture? | 5b + 5c | resilience planning | Stretch (5b) / Epilogue (5c) |

Extra data Layer 5 will need later (not in RAW v2): government targets, e.g. *Maritime Amrit Kaal Vision 2047* (shipmin.gov.in) and port master plans, as a benchmark for the forecasts.

## Scope update 2026-11-27 (from `Research/scope updates.docx`, industry-informed review)
Working question set is now **Q1–Q14** below. Q1–Q13 = the doc's "revised final set" (sharpened wording); **Q14 keeps Layer 5b/5c** (Almas's 2026-11-27 decision), which the doc's set had silently dropped.
Feasibility is checked against what RAW v3 actually holds, not against what the doc says is available.

| # | Question | Layer | Data in RAW v3? | Priority (Claude's recommendation, Almas decides) | Was |
|---|---|---|---|---|---|
| Q1 | How much has cargo grown at each major port, and which ports/commodities drove it? | Ops | Yes: 3.2.2 (MT), 3.2.3 commodity ('000 t), 20 yrs | **Must** | Q1 |
| Q2 | Are major ports losing share (esp. higher-value/container cargo) to non-major ports? | Ops | **No** non-major data in RAW v3 (needs BPS state/port traffic) | Stretch | Q2 |
| Q3 | As cargo grew, were ships handled faster, and did pre-berthing detention and idle time improve too (not just average TRT)? | Ops | Yes: PERF TRT, PBDT (port/non-port a/c), idle time, OSBD, 2009-10+. **3 definition breaks** (days→hours 2020-21; idle-time definition 2014-15 and 2020-21) | **Must** | Q3 (deepened) |
| Q4 | Is reported utilisation ahead of or behind productive capacity (output per ship-berth-day, berth occupancy)? | Ops | Yes: CAPUTIL/CAPSERIES, OSBD 2009-10+, berth occupancy 2013-14+ | Must (was Stretch) | Q4 (refined) |
| Q5 | Has **real** revenue per tonne and the operating ratio kept pace with cargo growth, and how does cargo mix affect it? | Finance | Yes, except the **deflator** (not downloaded yet) | **Must** | Q5 + Q6 mix |
| Q6 | Are costs rising faster than revenue, and is it operating or capital intensity? | Finance | Operating: yes (3.2.9, 3.2.10). Capital intensity: thin (capital employed only FY2021-22+) | **Must** (capital part = limitation) | Q6 |
| Q7 | Which ports are relatively efficient (DEA or partial productivity), and is inefficiency managerial or scale? | Efficiency | Model A inputs yes (capacity + real opex → cargo) | **Must** (Q8-old scale part = stretch) | Q7 + Q8 |
| Q8 | Has private/PPP terminal participation improved productivity vs publicly operated berths? | Efficiency | **No** terminal-level data in RAW v3 | Stretch / literature-only; or drop | new |
| Q9 | How closely do PortWatch calls and volumes track official figures, and what do the gaps suggest? | Space | Yes | **Must** | Q9 |
| Q10 | What does higher-frequency PortWatch data reveal that annual stats hide? | Space | Yes | Stretch | Q10 |
| Q11 | How far do hinterland evacuation and post-clearance logistics, rather than quay capacity, constrain throughput? | Ops/system | **No** rail/road evacuation data. Only *proxies* (idle time at berth, non-port-account detention) + cited studies (e.g. National Time Release Study) | Stretch; answer qualitatively, proxies labelled as proxies | new |
| Q12 | Where will each port's cargo be by FY2030, will capacity (and connectivity) be enough, and how sensitive is that to evacuation improvements? | Forward 5a | Cargo + capacity yes. Connectivity sensitivity = **assumed** scenario inputs | **Must** (sensitivity part = scenario, clearly assumed) | Q11 |
| Q13 | What is the composition of recent Capex (core vs non-core), and what productivity return is visible? | Finance/Efficiency | **No** project-level Capex in RAW v3. Ministry review figures (681 projects, 280 non-core) come from press reports, **not yet verified** against a primary document | Stretch; case-study only if a primary source is found | new |
| Q14 | What disruptions or long-run forces (chokepoints, climate, accidents, trade shifts, space resources) could change the FY2030 picture? | Forward 5b + 5c | PortWatch disruption periods + Research PDFs | Stretch (5b) / Epilogue (5c) | Q12 |

**Claude's challenges (open, for Almas):**
1. 14 questions is a lot for a solo capstone. 8 Musts (Q1, Q3–Q7, Q9, Q12) already answer the main question. Q2, Q8, Q11 and Q13 need data you don't have; adding them as Musts would push you towards unsupported claims.
2. The industry claims in the doc (FICCI–Kearney "84 of 294 connectivity projects", "~84% of export time post-clearance", the Ministry Capex review, "private terminals ~2/3 of cargo") came from an AI research pass. Each needs its primary source opened and the page noted before it goes in the report.
3. Years: "Scope: in" above says official years FY2014-15→FY2024-25, but RAW v3 holds FY2005-06→FY2024-25 and the forecast backtest trains on FY2005-06→2018-19. Suggest: CLEAN v1 keeps all 20 years; each question states its own analysis window.
4. Tools: the doc lists pointblank and dlt as options. Recommend skipping both; plain pandas checks and BigQuery console CSV upload are enough and simpler to defend.

## Previous sub-questions Q1–Q10 (superseded 2026-11-27, kept for traceability; mapping in the "Was" column above)
Must-have = answers the main question on its own. Stretch = do it only if the must-haves are solid.

| # | Question | Layer | Decision it informs | Data | Method / tool | Priority |
|---|---|---|---|---|---|---|
| Q1 | How much has cargo grown at each major port FY15→FY25, and which ports drove it? | Ops | where growth is happening | BPS traffic (20779) | CAGR, share. Excel → SQL | **Must** |
| Q2 | Are major ports losing share to non-major (private) ports? | Ops | is the system competitive? | BPS state/port traffic (20775) | share trend. SQL | Stretch |
| Q3 | As cargo grew, did ships get handled faster (TRT, PBDT, OSBD)? | Ops | operations reform vs capacity | BPS TRT/PBDT/OSBD | trend + growth-vs-efficiency scatter. SQL, Tableau | **Must** |
| Q4 | Is capacity running ahead of demand (utilisation)? | Ops | stop or continue capacity build-out | BPS capacity (*find it*) | utilisation %. Excel | Stretch |
| Q5 | Has **real** revenue per tonne kept pace, or are ports growing volume at lower value? | Finance | pricing / cargo mix | BPS rev-exp (20784) + traffic + a deflator (*you choose: WPI or GDP deflator, and say why*) | nominal and real ratio trend. SQL | **Must** |
| Q6 | Are costs rising faster than revenue (operating ratio, cost per tonne)? *(your VPA finding, tested across all ports)* | Finance | cost control | BPS rev-exp (20784) | operating ratio. Excel → SQL | **Must** |
| Q7 | Which ports are efficient relative to their peers, and how much input could the others save? | Efficiency | benchmarking targets | inputs: berths/employees/capacity; output: cargo | **Go/no-go first:** DEA only if 2–3 inputs exist for every port-year and ports ≥ 3×(inputs+outputs). Else fall back to partial productivity benchmarking (cargo/employee, cargo/berth). Python (`deapack`) | **Must** |
| Q8 | Is inefficiency about management (pure technical) or size (scale)? Did productivity improve over time? | Efficiency | management fix vs restructuring | same as Q7, panel | CCR vs BCC, Malmquist. Python | Stretch |
| Q9 | How closely do PortWatch calls and volumes track official figures, port by port? Which documented reasons explain the gaps? | Space | can the Ministry trust and use independent data? | PortWatch + BPS ships handled (20783) + overseas traffic | match like with like: calls ↔ ships handled, volume ↔ **overseas** tonnes. % gap, rank correlation. SQL, Tableau. *Limit: corroborates activity only, never the financial accounts.* | **Must** |
| Q10 | What does PortWatch's monthly view show that annual stats hide (seasonality, COVID 2020, Red Sea 2024)? | Space | monthly early-warning indicator | PortWatch daily → monthly | time series. SQL, Tableau | Stretch |

**The final synthesis (not a question, it's the answer):** a 2×2 that places each port by *growth* vs *efficiency/financial health*, plus 3–5 recommendations with limitations, then the forward look (Q11–Q12): where each port is heading, and what could change it.

## Decisions Almas must make (write your reasoning in the data journal)
1. **KDS/HDC:** one DMU or two in DEA? (Finance is reported for SMP as a whole. Operations are reported per dock.)
2. **Mumbai + JNPA:** for Q9 you must add them together. Do you also merge them elsewhere, or only in Q9?
3. **PBDT total or port-account?** (One measures the whole wait; the other only the wait the port is responsible for.)
4. **DEA inputs:** pick 2–3 that exist for *every* port and year. Rule of thumb: ports ≥ 3 × (inputs + outputs). With 12–13 ports, what's your maximum?
5. **Cut a question?** If time runs short, which stretch question goes first, and why?
