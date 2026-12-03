# Release checklist (Stage 8, 2026-12-01)

Status: **ready for Almas's review. Nothing is committed, pushed or deployed.**
The repository stays private until Almas explicitly authorises otherwise.

## 1. Checks run on 2026-12-01

| Check | Command | Result |
|---|---|---|
| Data generation (79 report claims re-verified, all exports and asserts) | `npm run data` | PASS |
| JSON validity (no NaN; `allow_nan=False` at write) | built into `build_data.py` | PASS |
| Site figures vs claims (41 claim ids, 12 derived values) | `npm run check:home` | PASS |
| Release guard on `public/` and `dist/` | part of `npm run build` | PASS (0 approved downloads) |
| Lint | `npm run lint` | clean |
| Type-check + production build | `npm run build` | PASS |
| Design lint (Hallmark) | `sloplint.mjs` | 0 FAIL, 2 dismissed on record |
| 28 routes: no NaN/undefined text, no 404 | browser sweep | PASS |
| Internal links | 51 unique, browser sweep | all resolve |
| Horizontal overflow at 375 / 768 / 1280 / 1920 px | browser sweep | none |
| Page titles | one per route | 25 distinct titles |

## 2. Bundle review

| Chunk | Size (gzip) | Loaded on |
|---|---|---|
| main (`index-*.js`) | ~113 KB | every page (includes `panel.json`) |
| map (`Ports-*.js`) | ~154 KB | `/ports` only (boundary geometry) |
| research data | ~26 KB | profiles, compare, exhibits |
| Future readiness | ~16 KB | `/future` |
| CSS | ~6 KB | every page |

- Total `dist/` is 1.3 MB.
- There are no images apart from the favicon. Fonts load from Google Fonts with `display=swap`.

## 3. Things to know before going public

- **Provenance manifest.** `manifest.json` (bundled) lists the names and SHA-256 hashes of the input files, including `excel/PortParadox_CLEAN_v4.xlsx`. It contains names and hashes only, never the contents. Decide whether file names may be public.
- **Audit workbooks.** Git would include six `audit/*.xlsx` workbooks. `PUBLIC_RELEASE_REGISTER.md` marks `audit/` as public-ready. Confirm they contain no daily PortWatch rows before the repository is made public.
- **Sitemap.** `sitemap.xml` is generated only when `SITE_URL` is set, because it needs the final domain. `robots.txt` allows all.

## 4. Git change summary (dry run, nothing staged)

`git add --dry-run -A` would add **299 files**, by folder:

| Folder | Files |
|---|---|
| `outputs/tables` | 80 |
| `website/src` | 38 |
| `deliverables/report` (source only) | 36 |
| `outputs/figures` | 35 |
| `deliverables/presentation` (source only) | 8 |
| `data/raw` (MANIFEST, deflator, literature figures) | 7 |
| `website/scripts` | 6 |
| `outputs/extension` | 6 |
| `docs/future_readiness` | 6 |
| Remaining docs, src, audit and config files | rest |

- Excluded by `.gitignore`: raw PDFs, `data/raw/boundary`, PortWatch raw files, Excel RAW/CLEAN workbooks, report/deck binaries.
- The branch `main` has no commits yet and there is no remote.

## 5. Vercel deployment (only after approval)

1. Create the private GitHub repository `the-port-paradox` and push `main`. This needs Almas's go-ahead.
2. In Vercel, import the repository:
   - **Root Directory:** `website`
   - Framework: Vite
   - Install: `npm ci`
   - Build: `npm run build`
   - Output: `dist`
   - All of these are already in `website/vercel.json`.
3. Environment variables: none are required. Optionally set `SITE_URL=https://<final-domain>` so the build writes `sitemap.xml`.
4. Node 20 or later.
5. SPA routing is handled by the rewrite in `vercel.json`. Static files (`robots.txt`, `sitemap.xml`) are served first.
6. Vercel does not run Python. Run `npm run data` locally whenever `outputs/` change, and commit the regenerated JSON.

## 6. Known limitations

- **Future readiness research.** Port-specific digitalisation is not evidenced for any port. Some rows rest on trade press (marked Low or Medium confidence). Three space facts (Space Policy 2023, Artemis Accords, Chandrayaan-4) were recorded from prior knowledge and not re-opened in this session. The Firecrawl connector ran out of credits during the research.
- **Map.** The boundary comes via DataMeet (Survey of India / Census 2011 data); it is not an official Survey of India map product. Harbour coastlines are coarse.
- **Analytical limits.** As stated on `/data`: the turnaround definition break, Kolkata docks, five years of capacity data, PortWatch covering overseas cargo only, univariate forecasts.

## 7. Outstanding licence and release decisions (Almas)

| # | Decision | Default until decided |
|---|---|---|
| 1 | Report PDF and deck: confirm or replace the cover photographs and embedded images | HELD, not downloadable |
| 2 | Code licence for `website/` and `src/` (e.g. MIT) | none stated |
| 3 | Data and derived-output licence (third-party terms preserved) | none stated |
| 4 | IMF PortWatch caveat 1 (third-party AIS terms): read the PortWatch FAQ or email copyright@imf.org | derived statistics published; daily rows held |
| 5 | Map geometry share-alike (CC BY-SA 2.5 / ODbL) applies to `india_map.json` | attributed on the map page and `/data` |
| 6 | AI-assistance statement in the README (register action) | not written; this is the author's statement to make |
| 7 | Public CLEAN workbook without daily PortWatch rows | not built |
| 8 | Commit, create the private GitHub repo, push, deploy | not done |
