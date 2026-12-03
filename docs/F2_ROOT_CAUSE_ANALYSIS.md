# F2 Root-cause analysis

Table: `outputs/tables/F2_root_cause_analysis.csv` (11 issues). Support tables: `F2_perspective_plan_check.csv`, `F2_mumbai_fy2025_bridge.csv`.
Labels: **PROJECT DATA** (Modules A1–E) · **EXTERNAL EVIDENCE** · **INFERENCE** · **HYPOTHESIS** · **RECOMMENDATION**. Source IDs (S01–S41) are defined in `MODULE_F_SOURCE_REGISTER.md`.

Chain used for every issue: *observed problem → proposed mechanism → evidence → competing explanations → confidence → consequence → potential intervention.*

## What is established, and what is not

| Issue | Status of the cause |
|---|---|
| R02 Mumbai net loss | **Established for FY2024-25** from the official accounts. Persistence across years comes from Module B, not from this bridge |
| R04 Paradip growth | **Established**: coastal bulk (project data + official Committee report) |
| R05 Major vs non-major | **Established** as two measured components (share shift + slower total growth); the split rests on a constant-share assumption |
| R06 Headroom vs local pressure | **Inference** with good support |
| R07 Flat revenue per tonne | **Inference**: landlordisation and cost restraint; revenue-by-source data missing |
| R09 JNPA | **Inference** (scenario-dependent) |
| R03 Kolkata | **Hypothesis** |
| R08 PortWatch gaps | Paradip **established**, others **hypothesis** |
| R10 Vadhavan | **Scenarios only** |
| R11 Efficiency stall | **Inference**, low confidence |
| R01 Deendayal | **Unresolved** |

## Priority issues

### R01 Deendayal: strong finances, deteriorating turnaround (unresolved)
- **PROJECT DATA:** TRT 61.0 → 125.8 h over FY2019-20..FY2024-25 (F-A2-03). Longest waits: FY2024-25 PBDT 68.8 h, of which 60.5 h is non-port account (F-A2-09). Operating ratio 79 → 38%, real revenue per tonne +3.8%/yr (F-B-08). Utilisation ~51%, and across ports fuller years go with shorter TRT (F-C-06). So capacity is **not** the explanation.
- **HYPOTHESES** (none tested): non-port-account delays (cargo readiness, documentation); berth allocation by cargo type; terminal scope (Vadinar). Per the brief, Vadinar is **not assumed**. A data error is unlikely: two editions print the same values.
- **Data that would decide it:** call-level anchorage / berth / post-operation times by terminal and cargo; the port's rule for port vs non-port attribution.
- **Intervention:** diagnostic first (F4 S01), capacity later if at all.

### R02 Mumbai: operating surplus, net loss (FY2024-25 bridge)
Source: S41, Mumbai Port Authority Annual Accounts 2024-25. The P&L and schedules are scanned pages; figures were read from the page images.

| Line (Rs crore) | FY2024-25 | FY2023-24 | Page (printed / PDF) |
|---|---|---|---|
| Surplus from operating section | 1,359.49 | 1,248.82 | p12 / p16 |
| + Finance & misc. income | 370.07 | 273.18 | p12 / p16 |
| − Finance & misc. expenditure (Schedule XII) | 2,761.29 | 1,772.13 | p12, p31 / p16, p37 |
|  of which pension fund contribution | 2,176.50 | 1,579.30 | p31 / p37 |
|  of which gratuity fund contribution | 317.21 | 121.75 | p31 / p37 |
|  of which prior-period items | 203.64 | 51.72 | p31 / p37 (calculated sum) |
|  of which other | 63.94 | 19.38 | p31 / p37 (calculated sum) |
| **Surplus / (deficit) before tax** | **−1,031.73** | **−250.13** | p12, p13, p15 |

- Retirement-benefit charges = **1.83×** the operating surplus in FY2024-25 (1.36× in FY2023-24). There is **no interest-on-borrowings line**, so debt is not the driver this year.
- Audit (printed p84): pension liability Rs 13,061.43 cr per actuarial valuation vs a fund balance of Rs 11,742.17 cr. Total under-provision across the three funds is Rs 905.95 cr per audit (Rs 678.43 cr per management). Audit says this has been flagged since 2012-13.
- Management reply (printed p85): the board resolved to put 75% of asset-monetisation proceeds into the pension fund. This is a **management claim**.
- **Not claimed:** that FY2024-25's composition explains all 11 loss years. FY2024-25 includes catch-up provisioning (Rs 600 cr) and prior-period items.

### R05 Major vs non-major ports: the 2008 plan
Verified from the page image of S03, Appendix I (PDF p36), and its text on p2. Details in `F2_perspective_plan_check.csv`.
- Plan: major ports 519.16 MT (2007-08 actual) → **1,595.07 MT in 2025-26**, implying 6.43%/yr.
- Actual FY2024-25: major ports **854.86 MT** (2.98%/yr since 2007-08); all ports **1,597.27 MT** (4.64%/yr, from 739.16 MT).
- **Like-for-like:** the plan covers the same 12 authorities, and the actual is one year earlier than the plan year. The all-India total is **not** like-for-like with a major-port forecast. Its closeness to 1,595 MT is a coincidence of levels: the national base was larger (739 vs 519 MT).
- **Decomposition** (assumes major ports had kept their 2007-08 share of 70.2%): of the 740 MT gap, **~267 MT (36%)** is the share shift to non-major ports and **~473 MT (64%)** is the whole market growing slower than the plan's major-port path.
- By commodity, the largest misses are containers (680 vs 194 MT) and iron ore (140 vs 49 MT).
- Capacity reached **81%** of the plan (1,681 of 2,074 MT) while cargo reached **54%**. It overshot at Paradip (177%) and Kandla (111%) and fell short at JNPT (37%), Kolkata (42%) and Mumbai (52%). Plan and BPS capacity definitions may differ.
- **Correction to the earlier framing (Decision Q2):** "the national total matched and only the distribution differed" is only partly true. Both components matter, and slower total growth is the larger one. This is not evidence that the plan was irrational. Its container assumption is where it went most wrong.

### R10 Vadhavan (scenarios, kept outside the 12-port data)
- **Evidence:**
  - S02 (PIB, 30 Jul 2026): 164 MTPA by 2030-31. That is **planned**; the release gives no construction status.
  - S05 (2016): proposed as a JNPT satellite with ~20 m draft, near NH8 and on the proposed Western DFC (PDF p243).
  - MAKV 2047 via F-E-05: 300 MTPA by 2047.
- **Status:** announced/planned. No library source confirms approved, under-construction or commissioned capacity.
- **Scenarios, not findings:**
  1. New deep-draft capacity attracts larger ships and possibly transshipment.
  2. It competes for JNPA's container hinterland.
  3. It relieves JNPA **only if** cargo shifts.
  4. It adds rail and road requirements.
- It does not relieve Mumbai, whose cargo is POL and bulk.

## Other issues (short)
- **R03 Kolkata:**
  - Draft limits, legacy costs and competition are a hypothesis.
  - SMP's FY2024-25 accounts are in `Research/` and could get the same bridge as Mumbai. That has not been done; it is out of scope under Q5.
- **R04 Paradip:** S01 Table 3 (p15) shows 63.7 MT coastal, 33% of the major-port total. Project data show 92% of the FY2020-25 increase was coastal.
- **R06 Capacity:** capacity followed bulk growth, not container growth.
- **R07 Revenue per tonne:**
  - The mechanism is an inference: cost restraint plus a growing PPP cargo share. S04 shows 44% of capacity was PPP/captive in 2020; S16 says private terminals handle 66% of cargo.
  - The deflator is not a port-price index.
- **R08 PortWatch:** polygon and AIS hypotheses remain open (F-D-05/06).
- **R09 JNPA:**
  - Container growth (6.1%/yr) is outpacing capacity growth (1.0%/yr).
  - The Western DFC was commissioned 31 Mar 2026 (S16 p10).
  - The FY2030 interval is wide: 94.8–145.9 MT.
- **R11 Efficiency stall:**
  - Easy gains were captured before FY2019-20; the remaining waiting is non-port.
  - Confidence is low because the revised definition itself is not fully understood (F-A2-11).
