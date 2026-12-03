# Final evidence ledger (Stage 1)

Every number intended for the report, traced to an existing table, chart or source page. Built 2026-11-29 from the A1–F outputs; **no analytical output was changed**. Numbers marked ✔ were recomputed from the underlying tables by `deliverables/report/source/audit_claims.py` (results: `deliverables/report/source/claim_checks.csv`, **79 of 79 PASS**). The two scanned external sources were re-read from rendered page images in this session (S03 PDF p36; S41 PDF p16, p37, p90).

Classification: **PD** project data (reported or calculated from MoPSW BPS / PortWatch) · **EXT** external evidence · **INF** inference · **HYP** hypothesis · **REC** recommendation. Confidence H / M / L. Report location = chapter number in the report (front matter = ES).

Source keys: BPS = MoPSW *Basic Port Statistics of India*, editions FY2010-11..FY2024-25, via CLEAN v4; PW = IMF PortWatch daily ports data (vintage 20 Nov 2026); WDI = World Bank GDP deflator; S-codes = `docs/MODULE_F_SOURCE_REGISTER.md`.

## A1 Cargo growth

| ID | Claim (as published) | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L01 (F-A1-01) | Major-port cargo grew about 2.9% a year, faster after FY2019-20 | `port_year_panel.csv`; `A1_cargo_cagr.csv` | ALL, cargo_handled | 570.1 → 854.9 MT; CAGR 2.94% ✔; pre-COVID 2.39% ✔; recent 3.93% ✔ | FY2010-11..FY2024-25 | PD | H | Recent window contains the COVID dip and rebound | ES, 4 |
| L02 (F-A1-02) | Major ports' share of national cargo fell from 64% to 54% | `port_year_panel.csv` | ALL / INDIA | 64.4% ✔ → 53.5% ✔; non-major CAGR 6.31% ✔; majors took 40.0% ✔ of the national increase | FY2010-11..FY2024-25 | PD | H | Non-major = INDIA − ALL (residual); reasons for share loss not tested | ES, 2, 4 |
| L03 (F-A1-03) | Paradip and Deendayal delivered 57% of the 12-port increase | `A1_growth_contribution.csv` | DPA, PPA rows | +94.4 MT PPA, +68.3 MT DPA of +284.8 MT ✔ = 57.1% ✔ | FY2010-11..FY2024-25 | PD | H | MT contributions favour large ports | ES, 4 |
| L04 (F-A1-04/05) | Kamarajar fastest (small base), Paradip the most robust grower; Mormugao and Chennai shrank | `A1_cargo_cagr.csv` | KPL, PPA, MoPA, ChPA | KPL 11.16% ✔, PPA 7.31% ✔, MoPA −7.00% ✔, ChPA −0.80% ✔ | FY2010-11..FY2024-25 | PD | H | MoPA CAGR endpoint-sensitive (trend −3.23%) | 4 |
| L05 (F-A1-07) | Containers + other cargo and coal drove growth; iron ore fell | `A1_commodity_all_major.csv`; chart A1_4 | ALL | Others +190.6 MT (66.9%), of which containers +79.4 MT; coal +75.0 MT; iron ore −38.4 MT | FY2010-11..FY2024-25 | PD | H | "Other cargo" is an unnamed BPS residual; commodity gaps in some port-years | 4 |
| L06 (F-A1-08, F-D-07) | Paradip's recent growth is coastal bulk | `port_year_panel.csv`; `D5_coastal_overseas_decomposition.csv` | PPA | 92% ✔ of +35.9 MT increase coastal | FY2020-21..FY2024-25 | PD | H | — | 4, 8 |
| L07 (F-F-04) | Major ports handled ~197 MT coastal cargo, 23% of total; Paradip a third of it | `port_year_panel.csv`; S01 Table 3 PDF p15 | ALL; PPA | 197.14 MT (BPS) vs ~196 MT (S01); Paradip 63.7 MT (33%) | FY2024-25 | PD + EXT | H | Two sources differ by ~1 MT (rounding/revision) | 2, 14 |

## A2 Operations

| ID | Claim | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L08 (F-A2-01) | Under the old definition, system TRT roughly halved | `A2_TRT_period_change.csv`; chart A2_1 | ALL, old | 127.0 → 65.5 h ✔; −7.2%/yr ✔; 9 of 12 ports sustained improvement | FY2010-11..FY2018-19 | PD | H | Start year of revised definition contested in BPS (FY2018-19 vs FY2019-20); 3 classes change | ES, 5 |
| L09 (F-A2-07) | The FY2019-20 definition change is a break, not an improvement | `A2_TRT_break_step_diagnostic.csv` | ALL + ports | Step −22.3% ✔; DPA −45.7%, ChPA +1.0% | FY2018-19→FY2019-20 | PD | H | Step mixes definition and one year of real change | 5 |
| L10 (F-A2-02) | Since FY2019-20 system TRT has stopped falling | `A2_TRT_period_change.csv` | ALL, revised | 50.9 → 58.6 h ✔ (+1.9%/yr, n.s.); excl. DPA 49.2 → 46.1 h | FY2019-20..FY2024-25 | PD | M | 6 points; printed ALL FY2022-23 conflicts across editions | ES, 5 |
| L11 (F-A2-03) | Deendayal's TRT doubled while its cargo grew 22% | `A2_TRT_period_change.csv` | DPA, revised | 61.0 ✔ → 125.8 h ✔; cargo 122.6 → 150.2 MT | FY2019-20..FY2024-25 | PD | H (symptom) | Cause not identified | ES, 5, 11 |
| L12 (F-A2-05) | Paradip and JNPA kept improving; JNPA fastest every revised year | `A2_TRT_period_change.csv` | PPA, JNPA | PPA 56.2 → 44.9 h ✔; JNPA 29.5 → 26.4 h ✔ | FY2019-20..FY2024-25 | PD | M | p = 0.06 with 6 points | 5 |
| L13 (F-A2-09/10) | The recent rise in waiting is non-port-account | `port_year_panel.csv`; chart A2_4 | ALL, DPA | ALL PBDT 14.14 → 23.55 h ✔ (non-port 8.39 → 19.88 h); DPA 68.8 h ✔ (60.5 h non-port) | FY2023-24→FY2024-25 | PD | M | Port/non-port attribution undefined in BPS and inconsistent across ports | 5 |
| L14 (F-A2-14) | Berth productivity more than doubled to FY2018-19, then slowed | `port_year_panel.csv`; chart A2_7 | ALL OSBD | 9,858 ✔ → 21,210 t ✔ per ship-berth-day (2-yr avgs); recent +2.3%/yr n.s. | FY2010-12..FY2017-19 | PD | H | Numerator/denominator unpublished; cargo-type effects | 5 |
| L15 (F-A2-15) | Before FY2019-20 operational improvement was broad; since then only Paradip combines growth and improvement | `A2_operational_summary.csv`; `A2_growth_efficiency_comparison.csv` | 12 ports | Long run: 8 ports improving; recent: PPA only | both windows | PD | M | Rule-based classes; short recent window | ES, 5 |

## B Finance (Rs crore; real = constant FY2024-25 Rs, WDI GDP deflator)

| ID | Claim | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L16 (F-B-01) | Revenue grew with volume, not with revenue per tonne | `B1_revenue_trends.csv`; `B1_revenue_per_tonne.csv` | SUM12 | Income Rs 7,577 ✔ → 21,243 cr ✔ (7.6%/yr nominal ✔, 3.0% real ✔); real rev/t Rs 247.7 ✔ → 248.5 ✔ | FY2010-11..FY2024-25 | PD | H | GDP deflator is not a port-tariff index | ES, 6 |
| L17 (F-B-02) | Real revenue per tonne fell at two of the fastest growers (Paradip, Kamarajar) and rose at Deendayal and Mormugao | `B1_revenue_per_tonne.csv`; chart B2 | ports | PPA 218 → 167; DPA 121 → 190 Rs (2-yr avgs) | FY2010-12..FY2023-25 | PD | M | Commodity mix not decomposed | 6 |
| L18 (F-B-03) | Gains came from cost control | `B3_operating_ratio.csv` + deflator | SUM12 | Real opex/t Rs 160 ✔ → 105 ✔ (−34%) | FY2010-11..FY2024-25 | PD | H | Cost by nature not published | ES, 6 |
| L19 (F-B-05) | Operating ratio fell from 66% to 43% | `B3_operating_ratio.csv`; chart B4 | SUM12 | 65.9 ✔ → 42.6% ✔ (2-yr avgs, calculated) | FY2010-12..FY2023-25 | PD | H | Calculated ratio; printed ratio differs > 1 pp in 22 entity-years | ES, 6 |
| L20 (F-B-09) | Financial improvement did not depend on cargo growth | `B5_cargo_financial_comparison.csv` | 12 ports | Spearman cargo CAGR vs ratio change −0.19 (p = 0.56); vs real income 0.92 | FY2010-11..FY2024-25 | PD | M | 12 observations, association only | ES, 6 |
| L21 (F-B-04) | A rising share of cost sits below the operating line | `B2_expenditure_trends.csv`, `B2_cost_structure.csv` | SUM12 | Non-operating share 33% → 43% | FY2010-12..FY2023-25 | PD | M | Indicative; 3.2.9/3.2.10 reconcile poorly | 6 |
| L22 (F-B-07) | Mumbai made a net loss in 11 of 15 years despite operating surpluses | `B4_surplus_and_profitability.csv` | MbPA | 11 loss years ✔ | FY2010-11..FY2024-25 | PD | H | NSBT only; no PAT/cash flow in BPS | 6 |
| L23 (F-F-01) | In FY2024-25 Mumbai's pension and gratuity charges were 1.83× its operating surplus | `F2_mumbai_fy2025_bridge.csv`; S41 P&L printed p12 (PDF p16), Sched. XII printed p31 (PDF p37) — page images re-read | MbPA | Op. surplus Rs 1,359.49 cr; pension 2,176.50 + gratuity 317.21 = 2,493.71 ✔; 1.83× ✔; deficit before tax −1,031.73 ✔; no interest-on-borrowings line | FY2024-25 | EXT (official accounts) | H (FY2024-25) | One year; includes Rs 624.77 cr catch-up provisions; does not explain other loss years | ES, 6, 11 |
| L24 | Even without the FY2024-25 catch-up provisions, Mumbai would show a deficit | as L23 | P&L PDF p16 | 1,359.49 + 370.07 − (2,761.29 − 624.77) = −406.96 (calculated in this audit) | FY2024-25 | PD (calc. from EXT) | H | Arithmetic only; provisions are real obligations | 6 |
| L25 | Auditors report a Rs 905.95 cr under-provision across pension, gratuity and leave funds, flagged since 2012-13; management puts it at Rs 678.43 cr | S41 audit comment B.1 printed p84 (PDF p90) — page image re-read | MbPA | as stated | 31 Mar 2025 | EXT | H | Management figure is a claim | 6 |

## C Capacity

| ID | Claim | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L26 (F-C-02) | The system uses about half its stated capacity | `C1_capacity_vs_cargo_growth.csv` | SUM12 | 50.9% ✔; headroom 826 MT ✔; cargo 3.93%/yr vs capacity 1.83%/yr | FY2024-25; FY2019-20..FY2024-25 | PD | H | BPS capacity basis undefined | ES, 7 |
| L27 (F-C-03) | Pressure is local: Mumbai, Kolkata, JNPA | same; chart C2 | MbPA, SMP, JNPA | 79.7% ✔, 70.1% ✔, 61.0% ✔ (2-yr avgs) | FY2023-25 | PD | H | 60% is a reference band, not a congestion threshold | ES, 7 |
| L28 (F-C-04) | Four ports have large apparent spare capacity | same | MoPA, VOCPA, ChPA, NMPA | 30.6% ✔, 35.5%, 39.2%, 39.9% | FY2023-25 | PD | H | Stated capacity may not all be usable | 7 |
| L29 (F-C-06) | No congestion signal at observed utilisation | `C2_capacity_productivity_correlations.csv`; chart C3 | 60 port-years | within-port TRT ρ −0.25 (−0.41 excl. FY2020-21) | FY2020-21..FY2024-25 | PD | M | Association; 5 years | 7 |
| L30 (F-C-08) | DEA not run: input scope excludes PPP terminals | `C4_DEA_feasibility_assessment.csv` | 12 DMUs | cargo per employee 19,104–504,271 t (26×) | FY2024-25 | PD | H | — | 3, App. B |

## D PortWatch

| ID | Claim | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L31 (F-D-02) | Satellite-derived trade grows at the same rate as official overseas cargo | `D2_cargo_growth_agreement.csv` | ALL 11 GEOGRAPHIES | 5.78% ✔ vs 5.84% ✔ /yr; level ratio 0.75 | FY2020-21..FY2024-25 | PD | H (system) | Growth agrees, levels do not; offsetting port errors | ES, 8 |
| L32 (F-D-03) | Port-year agreement is weak | `D2_overseas_cargo_comparison.csv` | 44 port-years | same direction 70%; Spearman 0.16 | same | PD | M | 4 YoY steps per port | 8 |
| L33 (F-D-05) | Deendayal is the largest unresolved discrepancy | `D2_cargo_growth_agreement.csv` | DPA | PW/official ratio 0.315 ✔; CAGR 0.1% vs 7.0% | same | PD; HYP (Vadinar polygon) | H (gap) / L (cause) | Polygon not checked | 8 |

## E Outlook

| ID | Claim | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L34 (F-E-01) | Simple trend models beat "no change" for the system, not for six ports | `E2_model_accuracy_summary.csv`, `E2_model_selection.csv` | system, ports | WAPE h1-5: naive 9.2%, linear 5.3%; 6 ports naive | backtest origins FY2017-18..FY2023-24 | PD | H | 25 overlapping forecasts per series | 9 |
| L35 (F-E-02) | FY2029-30 central path 946 MT (80% range 884–1,091) | `E3_aggregate_cargo_forecast.csv` | FY2029-30 | 946.2 ✔ (884 ✔–1,091 ✔); 2.05%/yr ✔ | FY2024-25..FY2029-30 | PD (model) | M | Conditional extrapolation; no macro/policy drivers | ES, 9 |
| L36 (F-E-05) | With static capacity, five ports pass the 60% band by FY2029-30 | `E5_capacity_adequacy.csv`; chart E5 | MbPA, JNPA, SMP, KPL, PPA | 79/70/69/64/63% central ✔; high 104/100/83/105/71% ✔ | FY2029-30 | PD (scenario) | M | Static capacity what-if; band is reference only | ES, 9 |
| L37 (F-E-06) | No system-wide shortfall | same | SUM12 | 56% ✔ (high 65%) | FY2029-30 | PD | M | as above | 9 |

## F Strategy and external evidence

| ID | Claim | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L38 (F-F-02) | The c.2008 plan expected 1,595 MT at major ports by 2025-26; they handled 855 MT | `F2_perspective_plan_check.csv`; S03 Appendix I PDF p36 (page image re-read) | Traffic table | 1,595.07 vs 854.86 MT; gap 740.2 ✔ | plan FY2025-26 vs actual FY2024-25 | EXT + PD | H | One-year period mismatch | ES, 10, 11 |
| L39 | Even the national market grew slower (4.6%/yr) than the plan assumed for major ports (6.4%/yr) | same | calc. | 6.43% ✔, 4.64% ✔, majors 2.98% ✔ | FY2007-08 base | PD (calc.) | H | All-India is context, not like-for-like | 11 |
| L40 | Assuming majors kept their FY2007-08 share, ~64% of the gap is slower market growth and ~36% share loss | same | calc. | share 70.24% ✔; counterfactual 1,121.9 MT ✔; 473/267 MT ✔ | FY2024-25 | INF (assumption-dependent) | M | Constant-share counterfactual is illustrative | ES, 11 |
| L41 | Containers were the largest single forecast miss | S03 p36; `port_year_panel.csv` | containers | 679.97 vs 193.52 MT ✔ | as L38 | EXT + PD | H | Plan's container tonnage basis not stated | 11 |
| L42 (F-F-03) | Capacity reached 81% of the plan; cargo 54% | `F2_perspective_plan_check.csv` | capacity rows | 1,680.94 / 2,073.50 MT | end FY2024-25 | EXT + PD | M | Capacity definitions may differ | 7, 11 |
| L43 (F2 R01) | Deendayal's turnaround rise is unexplained; capacity is ruled out | `F2_root_cause_analysis.csv` | R01 | — | — | PD; HYP | L (cause) | Needs call-level data | 11 |
| L44 (F3) | International practices are lessons to adapt, not templates; evidence is secondary | `F3_international_benchmarks.csv` | B01–B14 | 14 practices: 2 REPLICATE (B02, B14), 9 ADAPT (B11 partly), 3 AVOID / AVOID-until-evidenced (B04, B10, B12) | — | EXT (secondary) | L–M | No primary foreign source reviewed (approval pending) | 12 |
| L45 (S02) | Vadhavan is planned at 164 MTPA by 2030-31 | S02 (PIB, 30 Jul 2026) | — | planned, not built | 2030-31 | EXT | M | Construction status not in library | 9, 14 |
| L46 (F6) | Tier 1 priorities: measurement, Deendayal diagnostic, non-port waiting, use-before-build, Mumbai liabilities | `F6_strategic_recommendations.csv` | REC01–REC11 | 5 Tier 1, 5 Tier 2, 1 pilot | — | REC | M | Rest on secondary benchmarks for transferability | ES, 15 |

## Revision 2026-11-30: Q1–Q14 coverage, risks (Q14) and space horizon

New claims added when the report was revised to answer the scope questions Q1–Q14 (`docs/SCOPE_AND_QUESTIONS.md`). Sources were read in this session from the project library; URLs are in the report's reference list.

| ID | Claim | Evidence file | Location | Statistic | Period | Class | Conf | Limitation | Report |
|---|---|---|---|---|---|---|---|---|---|
| L47 | World seaborne trade: zero growth projected for 2026, +3.2% in 2027; 12.3 bn tons in 2025 (+1.9%); ton-miles +1.5% in 2026 | UNCTAD press release PR/2026/020 | PDF p1 (page image read) | as stated | 2025–2027 | EXT | M | Projection; global, not India-specific | 9, 17 (Q14) |
| L48 | WTO forecasts world merchandise trade volume +3.9% (2026) and +4.1% (2027), conditional on a timely resolution of the Middle East conflict | WTO Global Trade Outlook, Oct 2026 | p3 | as stated | 2026–2027 | EXT | M | Projection; differs in measure from UNCTAD | 9 |
| L49 | 12 red-alert PortWatch disruption events (Dec 2018–Oct 2024) list a major-port geography: 7 cyclones, 3 floods, 2 droughts; Paradip in 8, Kolkata docks in 6, Mumbai–JNPA in 3, Mormugao in 1 | `Research/portwatch_disruptions_database_-3978591324501330360.csv` + `data/clean/port_crosswalk.csv` | all rows; descriptive count run in session | counts | 2018–2024 | PD (descriptive) | M | Extract holds 132 events only; alert area ≠ cargo impact | 9, 17 (Q14) |
| L50 | Accident/climate risk models exist but none covers Indian ports | Azadnia & Miller-Hooks 2026; Munim et al. 2024; Demir et al. 2024; Lan et al. 2024 | abstracts | — | — | EXT | M | Literature scan, abstracts only | 9 (Q14) |
| L51 | Space mining: AstroForge Odin launched 27 Feb 2025, then lost reliable communication; sceptics doubt near-term return of metals to Earth | Sims 2025, BBC Future | pp1–3 | — | 2025 | EXT (news) | M | Journalism | 17 (Q14) |
| L52 | Space mining market USD 1.44 bn (2025) → USD 4.07 bn (2034); water/ice largest segment; in-space use main purpose | Fortune Business Insights 2026 (summary page) | p1 | as stated | 2025–2034 | EXT (commercial estimate) | L | Market-research firm, not official | 17 (Q14) |
| L53 | Outer Space Treaty only binding instrument; Moon Agreement 17 ratifications (Apr 2024); US 2015 Act; Russia/China dispute ownership | Conrad, Taylor & Wells 2024, The Regulatory Review | pp2–3 | — | 2024 | EXT | M | Secondary legal summary | 17 (Q14) |
| L54 | Q10: daily data show zero-call runs (MoPA 92–163 days/FY, KDS 45–89) and 490 days with calls but no estimated trade | F-D-01, F-D-08 (`D0_portwatch_data_dictionary.csv`, `D4_anomaly_register.csv`) | as in register | as stated | FY2020-21..FY2024-25 | PD | M | Monthly seasonality not analysed | 17 (Q10) |
| L55 | Q11: post-approval interval ~84% of measured export time (NTRS 2025, cited by FICCI–Kearney) | F1 P03; S16 p12 | — | ~84% | 2025 | EXT (secondary) | L | Secondary citation of an official study | 17 (Q11) |
| L56 | Q13: no project-level capex source; NMP lists 31 port projects, Rs 12,828 cr, FY2022-25 (monetisation, not capex) | S04 PDF p181 | — | as stated | FY2022-25 | EXT | M | Pipeline value only | 17 (Q13) |
