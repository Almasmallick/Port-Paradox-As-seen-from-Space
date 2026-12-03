# Public release register

Every file that could reach the public (GitHub if made public, or a website download) is listed here with its status. **Almas approves; nothing is released by default.**

Statuses: **PUBLIC-READY** (committed, may be public) · **HELD** (local only until the action is done) · **PRIVATE** (never released) · **NOT IN GIT** (re-obtainable from the source; see `data/raw/MANIFEST.csv`)

## Register

| Item | Location | Status | Why / action needed |
|---|---|---|---|
| Website source code | `website/` | PUBLIC-READY | licence for the code still to be chosen (e.g. MIT) |
| Generated site data | `website/src/data/generated/` | PUBLIC-READY | derived outputs only; guard blocks raw/daily data |
| Analytical outputs (80 tables, 35 figures) | `outputs/` | PUBLIC-READY | derived statistics; PortWatch-based tables (D*, E4) need the attribution line below |
| Notebook, pipeline scripts, report/deck source | `notebooks/`, `src/`, `deliverables/*/source/` | PUBLIC-READY | notebook outputs checked: yearly aggregates only, no daily PortWatch rows |
| Research docs, audit files, project log | `docs/`, `audit/`, `PROJECT_STATE.md` | PUBLIC-READY | Almas to add an AI-assistance statement to the README before going public |
| Research report PDF / DOCX | `deliverables/report/` | **HELD (cover fixed, awaiting Almas's approval)** | 2026-12-01: cover replaced with a Pixabay photograph (zlapane_chwile, image 10088999, Pixabay Content License, credited on the cover and in Appendix E); the unlicensed cover and inset photos are no longer used. Remaining images are the author's own charts. Almas to approve before release |
| Report cover images | `deliverables/report/assets/cover_main.jpg`, `cover_inset.jpg` (old, unused) | PRIVATE | unlicensed; no longer used by the report. `cover_main_pixabay.jpg` (Pixabay Content License) is the current cover. iStock and Shutterstock previews in `assets/free images/` are NOT licensed and must not be used |
| Presentation v4 PPTX (and v1–v3) | `deliverables/presentation/` | **HELD** | audit embedded images/icons/fonts before release |
| CLEAN v4 workbook | `excel/PortParadox_CLEAN_v4.xlsx` | **HELD** | sheet `05_PORTWATCH` = 21,912 daily IMF rows. Stage 8: build a public CLEAN without daily rows (FY aggregates kept) |
| CLEAN v1–v3 | `excel/` | **HELD** | superseded; also contain PortWatch rows |
| RAW workbooks v1–v4 | `excel/` | PRIVATE | working files |
| PortWatch raw downloads | `data/raw/portwatch*`, `excel/portwatch_daily_12ports_RAW.csv` | NOT IN GIT | re-download with `src/fetch_portwatch.py` |
| BPS PDFs, port annual reports | `data/raw/ministry/`, `data/raw/annual_reports/` | NOT IN GIT | 511 MB; URLs + sha256 in the manifest |
| World Bank deflator | `data/raw/deflator/` | PUBLIC-READY | WDI, CC BY 4.0, attribution |
| `grok insights.docx` | `deliverables/website/` | PRIVATE | external AI advice, not research |
| Literature library | `../Research/` (outside the repo) | PRIVATE | third-party copyright; cite with links instead |
| Map geometry (Stage 4) | `website/src/data/generated/india_map.json` | PUBLIC-READY (attribution) | India outline from Survey of India / Census 2011 boundary via DataMeet `india-soi`, CC BY-SA 2.5 / ODbL: credit on the map page, and the derived file stays under the same share-alike terms. Context land: Natural Earth, public domain. Sources (`data/raw/boundary/`) NOT IN GIT; URLs + sha256 inside the JSON |
| Future readiness research | `docs/future_readiness/`, `website/src/data/generated/future_readiness.json` | PUBLIC-READY (attribution) | author's research notes and evidence matrix; third-party facts quoted briefly with source links, no third-party documents copied |
| Provenance manifest | `website/src/data/generated/manifest.json` (bundled) | PUBLIC-READY, Almas to confirm | lists input file names and SHA-256 hashes, including private workbook names; no contents |

## IMF PortWatch terms: conclusion (checked 2026-12-01)

**What was checked**
- The Daily Ports Data item's own licence field (ArcGIS item `83b1bbc7b3354c5fb1f40673bb8f852e`, owner IMF-portwatch). It points only to the general IMF terms (`imf.org/external/terms.htm`, now "Copyright and Usage", effective 11 October 2024).
- Those terms have a special section on IMF statistical data. It allows downloading, copying, creating derivative works, publishing and distributing the data, on four conditions:
  - attribute the IMF as the source;
  - do not alter the data in a way that affects its accuracy;
  - state explicitly when the data have been materially transformed;
  - make reasonable efforts to have your own users follow these terms.

**Two open caveats**
1. The same section notes that some statistical products incorporate third-party information and may carry separate terms. PortWatch is built on commercial AIS data (it credits Kpler and the UN Global Platform). No PortWatch-specific terms were found: the PortWatch FAQ page did not render for the automated check and should be read once in a browser.
2. The general terms forbid automated bulk download without permission. The project used the public API that PortWatch itself offers (`src/fetch_portwatch.py`).

**Decision rule, applied until Almas decides otherwise**
- **Derived statistics, charts, FY aggregates and growth rates** may be published with the attribution line below. This covers the D/E tables, the report charts and the site.
- **Original daily observations are not republished** (raw CSVs, CLEAN sheet 05, web exports). People are pointed to PortWatch and the fetch script instead. Conservative, because of caveat 1.
- This supersedes the earlier reading in `docs/REPO_REVIEW.md`, which came from a third party's README ("attribution but no redistribution") and is not what the IMF terms text says.
- To settle caveat 1 for good: read the PortWatch FAQ/About page in a browser, or email copyright@imf.org.

**Attribution line:** "Source: IMF PortWatch (portwatch.imf.org), Daily Ports Data, accessed 2026-11-20; aggregated to Indian fiscal years and compared with MoPSW statistics by the author (materially transformed)."

## How a file is approved for website download

1. Resolve the action in the register above; record the evidence (licence page, permission, replacement image).
2. Almas changes the status here to **APPROVED** (date + initials).
3. Copy the file to `website/public/downloads/`.
4. Add an entry to `website/release/approved-downloads.json`:
   `{"path": "downloads/<file>", "sha256": "<hash>", "status": "APPROVED", "approved": "<date>", "note": "<licence basis>"}`.
   Get the hash with `(Get-FileHash <file> -Algorithm SHA256).Hash.ToLower()`.
5. `npm run build`. The guard (`website/scripts/check-public.mjs`) fails the build if:
   - a document or data file in `public/` or `dist/` is not listed, or its hash differs;
   - a file name matches a restricted pattern (RAW, grok, daily PortWatch, project notes);
   - generated data read a raw file, contain daily-level fields, or exceed 2 MB.
