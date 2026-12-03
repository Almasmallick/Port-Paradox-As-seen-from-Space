# Report production log (Stages 1–2)

## 2026-11-29

**Stage 1 — evidence audit and narrative lock**
- Read PROJECT_STATE, FINDINGS_REGISTER, Module F docs (decision memo, architecture, F2–F7, methods), F1–F7 tables and the A1–E tables used for headline claims. `MODULE_F_VALIDATION_CHECKLIST.md` does not exist; its content is the validation table inside `MODULE_F_METHODS_AND_LIMITATIONS.md`.
- Wrote `deliverables/report/source/audit_claims.py` (read-only) → `claim_checks.csv`: 79 headline numbers recomputed, 79 PASS.
- Re-read source pages from rendered images: Perspective Plan Appendix I (PDF p36); Mumbai Annual Accounts P&L (PDF p16), Schedule XII (PDF p37), audit comment B.1 (PDF p90). All match the F2 support tables.
- Outputs: `FINAL_EVIDENCE_LEDGER.md` (46 ledger rows), `FINAL_EVIDENCE_AUDIT.md` (10 wording/consistency corrections, 0 material contradictions), `FINAL_HEADLINE_FINDINGS.md` (13 findings), `FINAL_REPORT_NARRATIVE.md` (governing thought, SCQA, 8 pillars, chapter action titles). No pause needed: no contradiction changes the central conclusions.

**Stage 2 — report production**
- Workflow: single master HTML (`deliverables/report/source/report.html` + `report.css`) printed to PDF with headless Microsoft Edge 158 (CSS paged media: A4, margin-box page numbers, PDF outline). `build_report.py` fills 9 tables from CSVs, numbers exhibits and tables, prints twice (second pass inserts contents page numbers read from the PDF outline), and renders page PNGs for QA. No Word/LaTeX/Quarto variant was produced (one master source).
- Skill used: `consulting-white-paper` (action titles, exhibit anatomy, recommendations by actor, methodology and limitations).
- Structure: the 17-chapter order from the Stage 2 brief. Differs from `MODULE_F_DELIVERABLE_ARCHITECTURE.md` only in placing the executive summary in front matter and limitations in back matter (audit C7). All architecture content is included.
- Title kept: *The Port Paradox, Seen from Space*. Subtitle kept as suggested. Recommended alternative for later editions: *More Cargo, Leaner Ports, Smaller Share: India's Major Ports and the Road to 2030*, because it states the finding.
- New visuals (`build_figures.py`, from existing tables only, with asserts): cover data graphic (PortWatch ports database), port map (Exhibit 2), major vs non-major share (Exhibit 1), Mumbai bridge waterfall (Exhibit 11), 2008 plan decomposition (Exhibit 19). 15 validated charts reused as byte copies.
- Cover image: no Sentinel-2 or other download was made (downloads need the owner's approval). The brief's fallback was used: a restrained data graphic, with attribution in Appendix E.
- Pagination passes: fixed table page-jumps (tables may now break, headers repeat), tall multi-panel figures limited to 122–150 mm, three chapter-end stubs folded into takeaways, body type 9.3 pt. 79 → 68 pages.
- No PPT or website work done. No international sources downloaded. No analytical module re-run.
- Protected files: 242 files under `outputs/`, `data/raw/`, `excel/`, `notebooks/` MD5-hashed before Stage 2 and after the final build: identical.

**Rebuild**
```
E:\tools\conda-envs\portparadox\python.exe deliverables\report\source\build_figures.py
E:\tools\conda-envs\portparadox\python.exe deliverables\report\source\build_report.py <qa-folder>
```
(`MKL_THREADING_LAYER=SEQUENTIAL` set, as for the analysis env.) `_build.html` is a generated intermediate and can be deleted.

## 2026-11-30 revision (owner feedback)
- Mapped the report to the 14 scope questions: new Table 1 (Ch. 1) and answer table (Ch. 17); exec summary states coverage (5 answered, 7 partly, 2 not answerable).
- Added Q14 content from library sources: risks to the outlook (Ch. 9: UNCTAD RMT 2026 release, WTO Oct 2026, PortWatch disruption alerts, climate/accident literature) and a speculative space-resources epilogue (Ch. 17).
- New cover: aerial photographs from `Research/cover page refernce image/` with "Independent study conducted by Almas Uddin Mallick". Licences unknown; flagged in Appendix E.
- References rebuilt (32) with official URLs or DOIs, found from the PDFs themselves or by web search for the publisher's page.
- Word edition: `make_docx.py` (same master → pandoc 3.10 from Quarto) + `finish_docx.ps1` (Microsoft Word: styles, contents field, footer, tables, QA PDF export). Order: `build_report.py` → `make_docx.py` → `finish_docx.ps1 <_pandoc.docx> <out.docx> <qa.pdf>`. Intermediates (`_build.html`, `_docx_input.html`, `_pandoc.docx`) deleted after the build.
- 2026-11-30 rev 3: added Ch. 18-19, Q8/Q13 sections, 4 matrix views, redrawn Exhibits 2 and 17 (was 15); build order now build_figures.py → build_figures_ext.py → build_report.py → make_docx.py → finish_docx.ps1.
