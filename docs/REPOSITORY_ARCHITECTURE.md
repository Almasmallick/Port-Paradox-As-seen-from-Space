# Repository architecture (Stage 2, 2026-12-01)

Decisions locked by Almas: keep the existing layout · raw PDFs not in Git · one Kolkata marker (SMP) with KDS/HDC as components · expanded Future Readiness research · release only through `docs/PUBLIC_RELEASE_REGISTER.md` · private GitHub repo `the-port-paradox`, no push without confirmation.

## 1. Folder tree

```
port-paradox/                         Git repo root (branch main, no commits, no remote yet)
├── README.md                         NEW  project overview, reproduce, website, release status
├── .gitignore                        REWRITTEN  commit-only-what-could-be-public rule
├── PROJECT_STATE.md                  research log (append only)
├── data/
│   ├── raw/                          untouched; local only
│   │   └── MANIFEST.csv              NEW  117 files: path, bytes, sha256, source, URL, how to obtain
│   ├── interim/                      untouched; local only
│   └── clean/port_crosswalk.csv      untouched
├── excel/                            untouched; local only (see register)
├── notebooks/01_port_analysis.ipynb  untouched
├── outputs/tables · figures · extension   untouched; website data source
├── src/                              untouched + NEW make_raw_manifest.py
├── audit/                            untouched
├── docs/                             existing docs untouched
│   ├── WEBSITE_STAGE1_AUDIT.md       Stage 1
│   ├── REPOSITORY_ARCHITECTURE.md    NEW  this file
│   └── PUBLIC_RELEASE_REGISTER.md    NEW  release statuses, IMF terms conclusion, approval steps
├── deliverables/report · presentation   untouched (binaries held locally)
└── website/                          NEW  Vite + React + TypeScript app
    ├── scripts/
    │   ├── build_data.py             outputs/tables → src/data/generated (verifies 79 claims first)
    │   ├── run-data.mjs              `npm run data` wrapper (research Python env)
    │   └── check-public.mjs          public-release guard, runs before and after every build
    ├── release/approved-downloads.json   the only allow-list for downloadable files (empty)
    ├── public/downloads/             approved downloads only (empty)
    ├── src/
    │   ├── data/generated/           claims.json, panel.json, ports.json, manifest.json (committed)
    │   ├── pages/                    page components (Stage 3+)
    │   ├── App.tsx                   route shell: 6 sections + /ports/:code
    │   └── index.css                 placeholder tokens (design system in Stage 3)
    ├── vercel.json                   build, output, SPA rewrite, asset caching
    └── package.json                  scripts: data, check:public, build
```

Not created yet, on purpose: `components/`, `assets/`, chart and map libraries (added when Stage 3–4 need them).

## 2. Purpose of each new directory

| Directory | Purpose |
|---|---|
| `website/` | the public site; the only folder Vercel builds |
| `website/scripts/` | data generation and release guard; never served |
| `website/release/` | allow-list of approved downloads with hashes |
| `website/public/downloads/` | the only place a downloadable document may live |
| `website/src/data/generated/` | machine-written JSON; never edited by hand |
| `website/src/pages/` | one component per site section (Stage 3+) |

## 3. Untouched, and why the paths still work

Untouched: everything in `data/raw/` (one file added: `MANIFEST.csv`), `data/interim/`, `data/clean/`, `excel/`, `notebooks/`, `outputs/`, existing `src/*.py`, `audit/`, `deliverables/`, existing `docs/*.md`, the history in `PROJECT_STATE.md` (appended only).

Path safety:
- Nothing was moved or renamed.
- `website/` is a new sibling folder. Existing scripts resolve paths from their own location (`parents[1]` in `src/`, `parents[3]` in `deliverables/report/source/`), and the notebook reads `../excel` and `../outputs`, so none of them is affected.
- `build_data.py` resolves `ROOT = parents[2]` (= `port-paradox/`).
- `claim_checks.csv` MD5 was identical before and after the data build.

## 4. Data pipeline

```
MoPSW BPS PDFs ─┐
port accounts ──┼─► src/ pipeline ─► excel/CLEAN v4 ─► notebook ─► outputs/tables (80 CSV)
IMF PortWatch ──┘                                                     │
                                                                      ▼
                       website/scripts/build_data.py  (local, `npm run data`)
                         1. re-run deliverables/report/source/audit_claims.py in memory
                            → all 79 claims must PASS with the same recomputed values
                              as the committed claim_checks.csv (else stop, nothing written)
                         2. export whitelisted tables verbatim → src/data/generated/*.json
                         3. cross-check exported values against claims (A1-1, A1-2, F-9, A2-11, A2-12)
                         4. manifest.json: every input file + sha256, attribution lines
                                                                      │
                                                                      ▼
                       React pages import the JSON; numbers quoted in text come from
                       claims.json by check_id; chart data from the exported tables.
```

**Rules**
- No analytical number is typed into page code.
- A missing value is exported as `null` and shown as "not available".
- Each later stage adds its tables to the step-2 whitelist (A1/A2/B/C/D/E/F, `outputs/extension`). The claim gate covers them automatically.

**Current exports**

| File | Contents |
|---|---|
| `panel.json` | 240 rows: 12 ports + KDS, HDC, ALL, INDIA × 15 FY |
| `ports.json` | 12 ports. Name, state and coast from CLEAN v4 sheet 06. Coordinates from IMF PortWatch; Mumbai and JNPA are `null`, pending Stage 4. SMP has components KDS and HDC |
| `claims.json` | the 79 report claims |

**Tests run**
- Clean run: 79/79 claims.
- A tampered claim (A1-7) stops the build with no output written.
- A dummy `report.pdf` and a dummy `PortParadox_RAW_data_v4.xlsx` placed in `public/` both fail the guard.

## 5. Vercel build and deployment

| Setting | Value |
|---|---|
| Root Directory (project setting, dashboard) | `website` |
| Framework | Vite (also in `vercel.json`) |
| Install | `npm ci` |
| Build | `npm run build` = guard → `tsc -b` → `vite build` → guard on `dist/` |
| Output | `dist` |
| Node | ≥ 20 (`engines`) |
| Routing | SPA rewrite to `index.html` (deep links like `/ports/PPA` work) |
| Env vars | none |
| Production | pushes to `main`; every other branch/PR gets a preview URL once the GitHub repo is connected |

Vercel does not run Python. The generated JSON is committed, and `npm run data` is run locally whenever `outputs/` change.

**GitHub setup** (manual, because `gh` is not installed; do this only after Almas confirms):
1. On github.com → New repository → name `the-port-paradox`, **Private**, no README, .gitignore or licence.
2. Locally, from `port-paradox/`: `git add .` → `git commit -m "Initial research archive and website scaffold"` → `git remote add origin https://github.com/<user>/the-port-paradox.git` → `git push -u origin main`. Git Credential Manager (bundled with Git for Windows) opens a browser sign-in.
3. Vercel → Add New Project → Import `the-port-paradox` → Root Directory `website` → Deploy (Stage 9).

## 6. Remaining dependencies

| Dependency | Blocks | Stage |
|---|---|---|
| Official India boundary (Survey of India / NE India-view / datameet): source, licence, J&K + Ladakh check | map | 4 |
| Separate Mumbai and JNPA coordinates (NGA World Port Index, public domain), cross-checked with PortWatch | map | 4 |
| Report cover-photo licences | report download | before 8 |
| Presentation image audit | deck download | before 8 |
| Public CLEAN workbook without daily PortWatch rows | Excel download | 8 |
| PortWatch FAQ read in a browser (third-party terms) | final IMF conclusion | any |
| Code licence (MIT or other); AI-assistance statement | public repo | 9 |
| Future Readiness evidence collection (new, sourced, tiered A–F) | Future Readiness | 7 (can start earlier) |
