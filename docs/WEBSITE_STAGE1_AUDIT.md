# Website Stage 1: file audit and architecture proposal

2026-12-01. Audit only: no website code written, no files moved. Awaiting Almas's approval (section 10).

## 1. What was inspected, and how deeply

| File (brief name) | Actual location | Read how | Status |
|---|---|---|---|
| `SCOPE_AND_QUESTIONS.md` | `docs/` | Q1–Q14 via the handover's Q-by-Q audit | OK. Scope doc is partly outdated (forecast method, PortWatch window); report is authoritative (handover §18 items 3–5) |
| `PortParadox_RAW_data.xlsx` | `excel/` (v1–v4 exist; **v4** holds lineage, pages, dictionary) | sheet list + sizes | OK. 28 sheets; v4 is the one the site should cite |
| `PortParadox_CLEAN_v4.xlsx` | `excel/` | every sheet structure + sample rows | OK. 8 sheets: ops 15y, finance 15y, capacity/employment/PortWatch 5y |
| `The_Port_Paradox_Research_Report.pdf` | `deliverables/report/` (90 pp) | via its HTML master `source/report.html` (all chapter headings + key passages), not page-by-page PDF | OK. PDF page numbers per chapter still to extract (needed for deep links) |
| `grok insights.docx` | `deliverables/website/` | full text (python-docx missing; read the XML) | OK. External AI advice, not research. Two conflicts with this brief, see §9 |
| `Port_Paradox_Deck_v4_Final.pptx` | `deliverables/presentation/` | all 29 slide titles | OK |
| Supporting | `PROJECT_STATE.md`, `PORT_PARADOX_COMPLETE_PROJECT_HANDOVER.md`, `FINAL_HEADLINE_FINDINGS.md`, `MODULE_F_DELIVERABLE_ARCHITECTURE.md`, `outputs/tables` (80 CSVs), `outputs/extension` (2047 model), `data/clean/port_crosswalk.csv`, PortWatch `ports_database.csv` | read | OK |

Not read: the 1.6 GB `../Research/` library (third-party PDFs) beyond what the report already cites; the 552 MB `data/raw/` PDFs (the audit trail in RAW v4 already ties every value to a page).

## 2. The research in one paragraph

Major-port cargo rose 570 → 855 MT (FY2010-11 → FY2024-25, 2.9%/yr) while their national share fell 64% → 54%. Paradip and Deendayal delivered 57% of the increase. Turnaround halved under the old definition (127 → 66 h) and has stalled under the revised one (51 → 59 h); the two series are never joined. Real revenue per tonne is flat (Rs 248); the operating ratio fell 66% → 43% because real opex per tonne fell 34%, so financial strength came from cost, not price, and did not need growth. Mumbai's FY2024-25 pension and gratuity charge (Rs 2,494 cr) was 1.83× its operating surplus. The system uses ~51% of stated capacity, but Mumbai, Kolkata and JNPA are tight. PortWatch matches official system growth (5.8% vs 5.8%/yr) but agrees on port-year direction only ~70% of the time. FY2029-30: ~946 MT (80% range 884–1,091), conditional. The 2008 plan expected 1,595 MT. Ch. 18–19 add speculative 2047 energy-transition scenarios and a space-resources horizon scan. Headline set: `FINAL_HEADLINE_FINDINGS.md` H1–H13.

## 3. Data the website can use (no new analysis needed)

| Need | Source file | Notes |
|---|---|---|
| Port-year panel, 16 entities × 15 FY | `outputs/tables/port_year_panel.csv` | 21 metrics. Primary feed for profiles and comparison |
| Cargo CAGR, contribution, commodity mix | `A1_*`, `commodity_long.csv` | commodity gaps: CoPA/KPL/MbPA 11 of 15 yrs, PPA 12, MoPA 14 |
| TRT/PBDT/idle/OSBD by period | `A2_*` | old ≤ FY2018-19, revised ≥ FY2019-20, separate series |
| Real revenue/opex per tonne, ratios | `B1_*`..`B6_*` | constant FY2024-25 Rs, WDI deflator |
| Mumbai bridge | `F2_mumbai_fy2025_bridge.csv` | FY2024-25 only |
| Capacity, utilisation | `C1_capacity_utilisation.csv` | FY2020-21..FY2024-25 only |
| PortWatch vs official | `D2_*`, `D3_*`, `D4_anomaly_register.csv` | 10 PortWatch geographies for 12 ports |
| FY2030 forecast, backtest | `E2_*`, `E3_*`, `E5_*`, `E6_integrated_port_outlook.csv` | use 946 MT (not the ch. 18 damped 981) |
| 2008 plan check | `F2_perspective_plan_check.csv` | |
| 2047 scenarios | `outputs/extension/X3_*`, `X4_*` | S1 trend 1,373 MT; S2 transition 1,158; S3 policy path 1,648 (all FY2046-47, scenarios) |
| Problems, recommendations | `F1_*`, `F6_*`, `F7_*` | |
| Coordinates (11 of 12) | PortWatch `ports_database.csv` | Mumbai and JNPA share one point (port776) |

## 4. 12-port data availability matrix (FY2010-11..FY2024-25)

● = full 15 yrs printed · ◐ = partial · C = calculated, not printed · — = not available

| Port | Cargo / overseas / coastal | Container t | Commodity mix | TRT old + revised | Pre-berthing (total / port a/c) | Output/berth-day, idle | Finance (income, opex, ratio, surplus) | Capacity + util. (5 yrs) | PortWatch | FY2030 forecast | Port-specific extra |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Deendayal | ● | ● | ● | ● | ● | ● | ● | ● | ◐ own geography; sees ~1/3 of official overseas t (unresolved) | ● | green-H₂ hub; TRT doubled |
| Mumbai | ● | ● | ◐ 11 yrs | ● | ● | ● | ● | ● | ◐ merged with JNPA | ● | pension bridge FY2024-25 |
| JNPA | ● | ● | ● | ● | ● | ● | ● | ● | ◐ merged with Mumbai | ● | PPP terminal comparison; capex share |
| Mormugao | ● | ● | ◐ 14 | ● | ● | ● | ● | ● | ● (zero-call days unexplained) | ● | |
| New Mangalore | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | |
| Cochin | ● | ● | ◐ 11 | ● | ● | ● | ● | ● | ● | ● | |
| V.O. Chidambaranar | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | green-H₂ hub |
| Chennai | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | |
| Kamarajar | ● | ● | ◐ 11 | ● (TRT = coal only, BPS footnote) | ● | ● | ● | ● | ● | ● | |
| Visakhapatnam | ● | ● | ● | ● | ● | ● | ● | ● | ◐ ratio break FY2023-24 (Gangavaram?) | ● | |
| Paradip | ● | ● | ◐ 12 | ● | ● | ● | ● | ● | ◐ coastal 92% of recent growth is invisible to AIS | ● | green-H₂ hub |
| Kolkata (SMP) | ● SMP printed | C KDS+HDC | ● | C vessel-weighted | C vessel-weighted | by dock only (KDS, HDC) | C KDS+HDC | ● | ◐ KDS+HDC vs SMP | ● | river port |

Six ports sit on the naive (flat) forecast: show "no reliable trend", not "no growth".
Cross-port TRT levels are indicative only (BPS scope footnotes differ); within-port change is valid.
Not available for any port: berth occupancy, capital employed (unusable), PAT, cash flow, cost by nature, terminal-level economics, a capacity definition, per-port shore power / bunkering / electrification status.

## 5. Repository architecture (recommendation: keep the existing layout)

Every build script uses relative paths (`build_figures.py`, the notebook, `model_2047.py`). Re-shuffling into the brief's tree would break reproducibility for no gain, so the proposal maps the brief onto what exists and adds only what is missing.

```
port-paradox/                    ← repo root (git already initialised, 0 commits)
├── README.md                    NEW: project, findings, how to reproduce, live URL
├── LICENSE / DATA_LICENSE.md    NEW: code vs data vs third-party terms
├── data/raw/                    brief: data/raw      (PDFs NOT committed, see below)
│   └── MANIFEST.csv             NEW: url, sha256, size, date for every raw file
├── data/interim/                already git-ignored
├── data/clean/                  crosswalk
├── excel/                       brief: data/cleaned  (RAW v4, CLEAN v4; v1–v3 → excel/archive/)
├── outputs/tables, figures, extension   brief: data/processed + analysis outputs
├── notebooks/01_port_analysis.ipynb     brief: analysis/* (modules A–E as tagged cells)
├── src/                         extraction + cleaning pipeline
├── docs/                        brief: documentation (methodology, limitations, source register exist)
│   └── data_dictionary.md       NEW: consolidated from RAW v4 dictionary + C0/D0 tables
├── deliverables/report, presentation   brief: reports/
├── website/                     NEW: Vite app (below)
└── environment.yml              NEW: export of the conda env (missing today)
```

**Kept out of git:** `data/raw/` PDFs (552 MB, all public government/IMF files: manifest + existing fetch scripts instead), `../Research/` (1.6 GB of third-party copyrighted papers; the source register with links is published instead), installers, `grok insights.docx`, `NEXT_SESSION_PROMPT.md`.
**Public website directory:** only `website/public/downloads/` (approved files) and `website/src/data/*.json` (generated). Nothing else from the repo is served.

## 6. Frontend architecture

| Choice | Pick | Why |
|---|---|---|
| App | React + Vite + TypeScript, static build | your preference; output is plain static files, so no backend (also what grok's "no backend" advice was protecting against) |
| Styling | plain CSS with custom-property tokens | one small token file; no Tailwind dependency |
| Charts | Recharts | React-native; reference lines, gaps (`connectNulls=false`) for the TRT break, area bands for the forecast fan, stacked bars for the Mumbai waterfall |
| Map | d3-geo + topojson-client, rendered as SVG | own boundary file (§8); no tile basemap, because tile providers draw India's northern boundary their own way |
| Routing | react-router, 6 routes + `/ports/:id` | shareable port links; `vercel.json` SPA rewrite |
| Data | `website/scripts/build_data.py` reads `outputs/tables/*.csv` → JSON | no number typed by hand; a check script compares site JSON with `claim_checks.csv` / headline numbers before each build |
| Hosting | Vercel (CLI 64.7 installed), GitHub as source of truth | root directory = `website/` |

## 7. Information architecture

1. **Home**: title, subtitle, **Almas Uddin Mallick** in the hero, FY2010-11–FY2024-25 · 12 major ports, the research question, map preview, downloads menu top-right (report PDF, deck PPTX, CLEAN Excel, data dictionary), the paradox in three numbers (cargo +50%, share 64→54%, opex/t −34%), buttons to Explore Ports and Future Readiness.
2. **Explore Ports**: map + circular regional inset + searchable selector; profile panel (overview, cargo, operations with the break, finance, capacity vs 60%, PortWatch, interpretation + relevant recommendations); compare 2–4 ports (small multiples, no score).
3. **The Paradox**: 9 exhibits, one chart each, with headline, numbers, explanation, source, caveat, report page link: share loss · TRT break · revenue vs opex per tonne · Mumbai bridge · Deendayal rich-but-slow · official vs PortWatch · uneven utilisation · 2008 plan vs actual · (forecast teaser → Outlook).
4. **Outlook to 2030**: fan chart 946 (884–1,091), backtest explainer (train → test on unseen years → WAPE), port forecasts with "flat = no reliable trend", utilisation vs 60%, FY2025-26 first out-of-sample check (supplementary data).
5. **Future Readiness**: every item badged *Announced · Under implementation · Emerging · Scenario · Speculative · Hypothesis*. Energy: S1/S2/S3 2047 paths, coal+oil exposure per port from commodity mix (shown as shares, not a score), the three hydrogen-hub ports. Space: 2025–2047+ timeline with confidence per step; "hardware through container ports" vs "mining cargo" made explicit. Opportunity explorer = port × evidence-type grid (what is announced vs hypothesised), no ranking.
6. **Data & Methodology**: methods, dictionary, cleaning rules, calculations, forecast + validation, PortWatch method, limitations, source register, downloads.

## 8. Map implementation

- **Boundary.** Candidates, to be verified in Stage 4 before use: (1) Survey of India official outline map (primary authority; download may need your registration on the SoI portal, which I can't do for you); (2) Natural Earth's "India point of view" admin-0 file (public domain) for the national outline; (3) datameet community files said to follow SoI, for state boundaries (licence to confirm). Checks: full J&K and Ladakh as in the SoI depiction, Ladakh as a UT, Andaman & Nicobar and Lakshadweep present. Provenance and licence go in `docs/sources.md` and on the map itself.
- **Projection:** Lambert conformal conic fitted to India (SoI's convention).
- **Coordinates:** PortWatch for 11 ports; Mumbai Port needs its own point. Proposal: take all 12 from the NGA World Port Index (US public domain), cross-check each against PortWatch (flag any > 5 km apart).
- **Markers:** circle area ∝ FY2024-25 cargo (Paradip 150.4, Deendayal 150.2 … Mormugao 18.1 MT), soft glow via SVG filter, size legend. Clusters (Mumbai/JNPA, Chennai/Kamarajar, Kolkata/Haldia) get leader-line labels at national zoom and separate at port zoom.
- **Selection:** animated zoom to the port (d3-zoom transition, off under `prefers-reduced-motion`), others dimmed but clickable, profile loads, URL updates.
- **Regional inset:** circular clip-path lens, top-left, showing the port's state highlighted with neighbours faded (Gujarat, Maharashtra ×2, Goa, Karnataka, Kerala, Tamil Nadu ×3, Andhra Pradesh, Odisha, West Bengal). Mobile: map full width, inset shrinks into the profile header, profile becomes a bottom sheet.
- Keyboard: markers are buttons; the searchable selector is the accessible path.

## 9. Missing assets, conflicts and risks

| # | Item | Impact | Needed |
|---|---|---|---|
| 1 | Report cover photos: licence unconfirmed (handover §18 #17) | **blocks public PDF download** | confirm licences or swap cover, rebuild PDF |
| 2 | CLEAN v4 sheet 05 holds 21,913 rows of IMF PortWatch daily data; IMF redistribution terms not checked | blocks public Excel / public repo | check terms; else publish CLEAN without sheet 05 + link to PortWatch |
| 3 | Official boundary file | blocks map | §8 |
| 4 | Mumbai Port separate coordinate | map | WPI |
| 5 | Per-port green initiatives (shore power, electrification, bunkering) beyond the 3 H₂ hubs and Kandla electrolyser | Future Readiness depth | new, sourced research, labelled as such; or keep to what the report has |
| 6 | Report PDF page numbers per chapter | exhibit deep links | extract from PDF (Stage 6) |
| 7 | Consolidated public data dictionary | Data room | Stage 8 |
| 8 | `environment.yml` | reproducibility | export in Stage 2 |
| 9 | GitHub: `gh` CLI not installed; repo name, visibility, account unknown | Stage 2/9 | your choice; I can install `gh` on E: or give commands |
| 10 | AI-assistance disclosure wording (handover §18 #2) | site credit | your wording |
| 11 | Grok advised against React and to postpone 2047 content | none | this brief overrides; static build keeps grok's "no backend" point |
| 12 | Number variants: FY2030 946 vs 981; rev/t 248 single-year vs 245→252 two-year avg; util 50.9 vs 50.6 | consistency | site uses report body figures and states which |

## 10. Decisions for Almas

1. Keep the existing repo layout (recommended) or restructure to the brief's tree?
2. Raw PDFs: manifest + fetch scripts (recommended) or commit 552 MB?
3. Kolkata on the map: one SMP marker with Haldia shown as a dock (recommended) or two markers?
4. Future Readiness per-port initiatives: collect new sourced evidence, or only what the report contains?
5. Public downloads: which files, after items 1–2 are resolved?
6. GitHub repo name and visibility (private first is safer).

## 11. Implementation sequence

| Stage | Output | Check before moving on |
|---|---|---|
| 2 Repo | README, MANIFEST, .gitignore, env export, `website/` scaffold, `vercel.json`, data build script | `npm run build` passes; nothing private under `website/public` |
| 3 Foundation + Home | tokens, nav, hero, downloads menu | downloads open; 375 px and desktop |
| 4 Map | boundary verified, 12 markers, zoom, inset, selector | boundary provenance documented; keyboard + mobile |
| 5 Profiles + compare | 12 profiles, 2–4 compare | every value traced to a CSV; "not available" shown, never blank |
| 6 Paradox + Outlook | 9 exhibits, fan chart, backtest | numbers match `claim_checks.csv` |
| 7 Future Readiness | energy, space, opportunity grid | every item has an evidence badge + source |
| 8 Data room | dictionary, methods, sources, downloads | all links resolve |
| 9 Ship | push to GitHub, connect Vercel, live URL in README | Lighthouse, a11y pass, production + preview deploys |
