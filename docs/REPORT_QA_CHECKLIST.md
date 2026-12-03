# Report QA checklist

Report: `deliverables/report/The_Port_Paradox_Research_Report.pdf` (68 pages, A4). Checked 2026-11-29 after the final build. Every page was rendered to PNG and inspected (contact sheets plus full-resolution checks of the cover, contents, executive summary, chapter openers, tables and exhibit pages).

| # | Check | Result | Notes |
|---|---|---|---|
| 1 | Clipping and overflow on every page | PASS | No clipped text or images. Long tables break across pages with repeated headers. One chapter-end page (p. 13) is 25% filled; all other non-opener pages ≥ 40% |
| 2 | Tables readable | PASS | 12 tables, 7.8–8.3 pt; headers repeat across page breaks |
| 3 | Chart labels and captions | PASS | 19 exhibits, each with number, action title, subtitle (measure, unit, period), note and source. Reused charts keep their original analytical labels (port codes explained in Abbreviations) |
| 4 | Page numbering | PASS | Footer page numbers on all pages except cover and chapter openers |
| 5 | Contents and section references | PASS | Contents and list of exhibits/tables page numbers are read from the PDF outline of the previous build pass; 0 missing; page count identical across passes. Entries are clickable links |
| 6 | Citations and bibliography | PASS | 23 references; every external claim in the text cites author/year and page. No source register ID is cited as a source |
| 7 | Image attribution | PASS | Cover is an original data graphic from the IMF PortWatch ports database (Appendix E); no third-party imagery |
| 8 | Port names consistent | PASS | Full names in prose; BPS codes in reused charts, defined in Abbreviations and Appendix A |
| 9 | Financial-year labels | PASS | FYyyyy-yy throughout; FY2030 defined as FY2029-30 |
| 10 | Figures match source tables | PASS | Reused charts are byte copies of validated `outputs/figures/`; new charts assert their key values against the tables (`build_figures.py`); 79 text figures recomputed (`claim_checks.csv`, 79/79 PASS) |
| 11 | Executive summary matches body | PASS | Every ES number appears in the corresponding chapter with the same value and period |
| 12 | No hypothesis presented as fact | PASS | Hypotheses tagged; causes table (Table 3) separates established / inference / hypothesis / unresolved |
| 13 | 2008 plan correction reflected accurately | PASS | Ch. 11 + Exhibit 19: assumption stated in text and note; 1,597 vs 1,595 called a coincidence of levels; not "planning optimism"; containers explained separately; ES item 9 uses "assuming" |
| 14 | Mumbai pension discussion limited to FY2024-25 | PASS | Ch. 6 states "This evidence covers FY2024-25 only"; three funds and management figure named; no interest-expense claim |
| 15 | F3 marked secondary-source | PASS | Ch. 12 opens with an evidence-limitation box; key message says all evidence is secondary; Table 4 shows source status per practice |
| 16 | Definition break never presented as improvement | PASS | Ch. 5 box; TRT periods reported separately everywhere, including ES |
| 17 | 60% band not presented as a congestion threshold | PASS | Stated as a reference band in Ch. 7, Ch. 9 and the exhibit notes |
| 18 | Forecast described as conditional | PASS | Ch. 9 "How to read this chapter" box; ES "on historical trends" |
| 19 | PortWatch described as diagnostic, not ground truth | PASS | Ch. 8 box, takeaway and disclaimer |
| 20 | Banned filler phrases | PASS | Text scan: 0 hits for the ban list |
| 21 | Protected files unchanged | PASS | 242 files under outputs/, data/raw/, excel/, notebooks/ hashed before and after: identical |

## Known presentation limits (not failures)
- Reused analytical charts keep their original matplotlib styling (blue lines, port codes), which differs from the new report exhibits. They were kept unmodified because they are the validated outputs.
- (Superseded 2026-11-30) The cover now uses the owner's reference photographs; their licences are not recorded.

## Revision QA, 2026-11-30 (PDF 72 pp; Word 60 pp)

| # | Check | Result | Notes |
|---|---|---|---|
| 22 | All 14 scope questions addressed | PASS | Table 1 (Ch. 1) maps Q1–Q14 to status and chapter; Table 11 (Ch. 17) answers each. 5 answered, 7 partly, 2 not answerable (scope reduced, no invented numbers) |
| 23 | Q14 risk and space angle covered from sources only | PASS | UNCTAD, WTO, PortWatch disruptions (descriptive count), climate/accident papers, space-mining sources; commercial estimate labelled; promotional source excluded |
| 24 | Cover uses the reference images and names the author | PASS | Background + inset from `Research/cover page refernce image/`; "Independent study conducted by Almas Uddin Mallick"; licences not recorded, flagged in Appendix E |
| 25 | References hyperlinked to official pages | PASS | 32 references, each with a publisher URL or DOI; 32 external links in the .docx |
| 26 | Word edition renders cleanly | PASS | Rendered through Word to PDF and inspected: cover page, Word contents field (updated), footer with page numbers, header rows shaded and repeated, no stray title page |
| 27 | PDF re-inspected after revision | PASS | No page below 25% fill except the Ch. 2 end page; no split boxes |
| 28 | Protected files unchanged | PASS | 242 files identical to the pre-Stage 2 hashes |

Known Word limits: chapter openers are styled headings rather than full-page designs; reused charts keep their original styling; code-formatted file names use Consolas.
