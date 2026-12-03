# Final deliverable architecture: website, report, presentation

Architecture only. Nothing here has been built. Figures referenced exist in `outputs/figures/`, tables in `outputs/tables/`.

## 1. Interactive research website

| # | Page | Purpose | Charts / tables | Key findings |
|---|---|---|---|---|
| 1 | Home | The paradox in one screen | Headline KPIs: cargo +2.9%/yr, operating ratio 66 → 43%, share 64 → 54%, TRT stalled; A1_1 | Answer to the RQ (F7) |
| 2 | Executive Overview | 10 findings, 11 recommendations | F6 tier table; F7 tension table | F-A1-02, F-A2-15, F-B-09, F-C-03, F-D-02, F-E-02 |
| 3 | Cargo and Growth | Who grew, on what | A1_1–A1_4; F2 plan-check chart (new) | F-A1-01..08; P06 |
| 4 | Operational Performance | TRT, PBDT, idle, OSBD, definition break | A2_1–A2_9 | F-A2-01..16; Deendayal spotlight |
| 5 | Financial Performance | Revenue, costs, ratios, below the line | B1–B6; Mumbai FY2024-25 bridge (new waterfall) | F-B-01..10; R02 |
| 6 | Capacity and Productivity | Pressure vs spare capacity | C1–C5 | F-C-01..09 |
| 7 | From Space: PortWatch | What satellites confirm and miss | D1–D5 | F-D-01..09 |
| 8 | FY2030 Outlook | Forecast ranges, capacity scenarios, Vadhavan as a separate box | E1–E6 | F-E-01..08 + 2008 plan caveat |
| 9 | Problems and Root Causes | Problem map + causal chains | F1 register (filterable), F2 chains | P01–P16, R01–R11 |
| 10 | International Benchmarks | Practice cards with REPLICATE / ADAPT / AVOID | F3 table | B01–B14 (source status shown) |
| 11 | Opportunities | 8 opportunities, qualitative | F5 table | O1–O8 |
| 12 | Strategic Recommendations | Playbook, port pages | F6, F7; port cards | REC01–REC11 |
| 13 | Methodology and Data | Rules, definitions, limitations | Validation checks; METHODS doc | All decisions in PROJECT_STATE |
| 14 | Research Library | 40+ sources with tier and flags | MODULE_F_SOURCE_REGISTER | — |

Build notes (next stage): one data file per page from the existing CSVs. Port pages generated from the same templates. Evidence labels shown as badges.

## 2. Research report outline

Style is modelled on the multilateral and research reports in the library: World Bank *Developing China's Ports* and *Connecting to Compete 2025*, DNV *Maritime Forecast to 2050*, the WEF briefing, and FICCI-Kearney.

**Conventions borrowed from those reports:**
- Front matter: foreword, acknowledgements, abbreviations, numbered contents.
- A 2-page executive summary with key-findings boxes.
- Numbered chapters with chapter-opening "key messages".
- Exhibits numbered by chapter, each with a source line ("Source: MoPSW BPS; author calculations").
- Methodology boxes; a "what this does not show" limitation box per chapter.
- Endnotes with page references; a reproducibility note (the World Bank LPI 2025 links a reproducibility package).

| # | Chapter | Content source |
|---|---|---|
| — | Cover, foreword, contents, abbreviations | — |
| 1 | Executive Summary | F7 answer + F6 tier table |
| 2 | Introduction and Research Question | SCOPE_AND_QUESTIONS |
| 3 | Indian Maritime Sector Context | S01, S02, S16, S04; 2008 plan |
| 4 | Data Sources and Methodology | PROJECT_STATE decisions; CLEAN v4; METHODS |
| 5 | Cargo Growth and Composition | A1 |
| 6 | Operational Performance | A2 (definition-break box) |
| 7 | Financial Performance | B + Mumbai bridge box |
| 8 | Capacity and Productivity | C (DEA decision box) |
| 9 | Satellite/AIS Validation | D |
| 10 | FY2030 Outlook | E + Vadhavan box + 2008 caveat |
| 11 | Problems and Root Causes | F1, F2 |
| 12 | International Benchmarking | F3 |
| 13 | Opportunities | F5 |
| 14 | Strategic Recommendations | F6, F7 |
| 15 | Limitations | METHODS_AND_LIMITATIONS |
| 16 | Conclusion | F7 |
| 17 | References and Appendices | Source register; data dictionary; validation checks |

**Cover direction.** From the reference folder `Research/cover page refernce image/`:
- Top-down aerial and satellite views of dense harbours.
- Deep teal and ocean blues; strong title over the image; a clean India port map as a secondary motif.

This matches "Seen from Space". **Licensing:** the reference images are web/social images (one carries a coaching-institute watermark). Use them as mood references only. For the actual cover, use licensed imagery:
- Copernicus Sentinel-2 scenes of an Indian port (free with attribution, and on-theme), or
- a Pexels image under its licence, or
- a self-made port map.

## 3. Strategic presentation (14 slides)

Narrative: the paradox → evidence → what is going wrong → what India can learn → what India should do → outlook.

| # | Slide | Message | Visual |
|---|---|---|---|
| 1 | Title | The Port Paradox, Seen from Space | Satellite port image |
| 2 | The paradox | More cargo, leaner ports, smaller share | 3 KPI tiles |
| 3 | Cargo | Growth concentrated in Paradip, Deendayal, JNPA; non-major ports winning | A1_3 + share line |
| 4 | Operations | Big gains to FY2019, stall since; Deendayal doubled | A2_1 (break marked) |
| 5 | Finance | Margins from cost control; flat revenue per tonne | B1 / B4 |
| 6 | Mumbai | Operating surplus wiped out by legacy pensions (FY2024-25) | Waterfall |
| 7 | Capacity | Half full overall, tight in Mumbai–JNPA and Kolkata | C2 heatmap |
| 8 | From space | Satellites confirm the system, not every port | D2 |
| 9 | FY2030 | 946 MT central (884–1,091); five ports past the 60% band | E2 + E5 |
| 10 | Lessons from 2008 | Forecast 1,595 vs actual 855: why | Plan-check bars |
| 11 | Root causes | Known, inferred, unknown | Three-column chart |
| 12 | What India can learn | Replicate / adapt / avoid | Benchmark matrix |
| 13 | What India should do | Tier 1 and 2 recommendations | Priority table |
| 14 | Outlook and evidence gaps | What to watch; what data to publish | Checklist |

## 4. Skills and connectors to use in the build stage

Not used in Module F, because nothing was built. Available in this environment:
- **Report:** `report-craft-and-editor` for structure and editing. `anthropic-skills:docx` or `anthropic-skills:pdf` for the final file. The Claude Docs connector, if a shared editable doc is wanted.
- **Presentation:** `ppt-designer` and `anthropic-skills:pptx`. Gamma and Google Slides connectors as alternatives.
- **Charts:** `dataviz` (palette and chart rules). `infographic-builder` for the Mumbai waterfall and the plan-check visual.
- **Website:** `hallmark` / `frontend-design` / `design-taste` / `no-ai-design-slop` for the site. The Artifact tool for a private hosted version.
- **Writing:** `humanizer` for a final prose pass.
