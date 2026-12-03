# Data sources guide: what to get, from where, and what to ask

> **Rule for this project:** you download, open, and assess. Save every file **unchanged** in `data/raw/...`.
> Never edit a raw file: copy it to `excel/` or `data/interim/` first. Raw = evidence.

---

## Already downloaded (by Claude, it's plumbing)

| File | What | Rows |
|---|---|---|
| `excel/portwatch_daily_12ports_RAW.csv` | IMF PortWatch daily port calls + import/export tonnage estimates, 12 PortWatch IDs, 2019-01-01 → 2026-11-20 | 34,572 × 30 |
| `data/raw/portwatch/ports_database.csv` | PortWatch's list of all 2,065 ports (IDs, vessel mix, top industries) | 2,065 |
| `data/clean/port_crosswalk.csv` | Official port name ↔ PortWatch ID (**read the `mapping_note` column**) | 13 |

**Read before touching PortWatch numbers:** `../Research/Data & Methodology _ PortWatch.pdf` and `FAQs _ PortWatch.pdf`.

---

## Your downloads: priority order

### ★ 1. Ministry "Basic Port Statistics" as CSV (dataful.in, collection 924)
Primary source = **Ministry of Ports, Shipping & Waterways (MoPSW), *Basic Port Statistics of India*.**
dataful.in (by Factly) re-publishes those tables as CSV. It's convenient, but it's a **secondary** copy.
Link: https://dataful.in/collections/924/ (free account may be needed to download, so sign up yourself)

| Dataset (dataful ID) | Layer | Years | Save as `data/raw/mopsw/...` |
|---|---|---|---|
| Revenue and Expenditure of Major Ports (**20784**) | 2 Finance | 1990-91 → 2024-25 | `bps_revenue_expenditure.csv` |
| Cargo Traffic, **type-wise** (overseas / coastal) (**20779**) | 1 Ops + 4 | 1990-91 → 2024-25 | `bps_traffic_typewise.csv` |
| Cargo Traffic, **commodity-wise** (**20778**) | 1 Ops | 1980-81 → 2024-25 | `bps_traffic_commodity.csv` |
| Number, Type & Size of Cargo Ships handled (**20783**) | 4 vs PortWatch port calls | 1995-96 → 2024-25 | `bps_ships_handled.csv` |
| Employment, port-wise (**20764**) | 3 DEA input | 2001 → 2025 (gaps!) | `bps_employment.csv` |
| Avg Turnaround Time by vessel type (**20771**) | 1 Ops | 2000-01 → 2024-25 | `bps_trt.csv` |
| Avg Pre-Berthing Detention by vessel type (**20767**) | 1 Ops | 2004-05 → 2024-25 | `bps_pbdt.csv` |
| Output per Ship Berth-day by commodity (**20769**) | 1 Ops | 2004-05 → 2024-25 | `bps_osbd.csv` |

🔎 **Your task:** the collection has **44** datasets; only 10 are listed above. Browse the rest and find **capacity**, **berths** and **cargo-handling equipment**. Those are the other DEA inputs. Note which exist and which years they cover.

### ★ 2. The primary PDFs (to verify dataful)
- *Basic Port Statistics of India* editions (2024-25 is the latest): https://shipmin.gov.in/en/transport-reseach/basic-port-statistics (4 pages of editions)
- *Update on the Indian Ports Sector* (half-yearly, latest Apr–Sep 2025-26): https://shipmin.gov.in/en/content/update-indian-ports-sector-april-september-2025
→ Save to `data/raw/ministry/`. You won't extract everything from these. Use them to **spot-check** dataful (pick 10 random numbers, compare with the PDF, record the result).

### 3. Port annual reports (Layer 2, the deep finance layer)
Dataset 20784 gives headline revenue/expenditure. Annual reports give **capex, depreciation, staff cost and pension liabilities**, which explain *why* costs rose (your internship finding).
Start with **Visakhapatnam** (you know its accounts), then 2–3 contrasting ports (e.g. Paradip = high growth, Kolkata = declining, JNPA = landlord model). Find each port authority's website → *Annual Report* / *Annual Accounts*.
→ `data/raw/annual_reports/<PORT>_<FY>.pdf`

### 4. Independent benchmark #2: World Bank Container Port Performance Index (CPPI)
Port-level hours-in-port for container ports (JNPA, Chennai, Tuticorin, Cochin, Kamarajar, Vizag…), 2020 → 2024. A **third** measurement system next to official stats and PortWatch.
Search "Container Port Performance Index" on the World Bank's data catalog / Open Knowledge Repository; the Excel annex has the port scores.
→ `data/raw/benchmarks/cppi_<year>.xlsx`

### 5. Country-level sanity check: UNCTADstat port calls
https://unctadstat.unctad.org/datacentre/dataviewer/US.PortCalls. India-level port calls, **median time in port**, vessel age and size. Use it to check whether PortWatch's India totals are in the right ballpark.
→ `data/raw/benchmarks/unctad_portcalls_india.csv`

### Optional / later
- data.gov.in (OGD): same MoPSW indicators. Useful if a dataful table is missing.
- PIB press releases: official mid-year figures, quoted in the news.
- CAG audit reports on major ports: qualitative "why" evidence for Layer 2.

---

## Assessment checklist: do this in Excel for each file **before** cleaning
Write the answers in `docs/data_assessment_log.md` (one section per file). This log is what a grader or admissions reader will look for.

1. **Grain:** what is one row? (port × year? port × year × vessel type?) Is that grain the same in every year?
2. **Coverage:** which ports, which years? Any missing port-years? Count them.
3. **Units:** tonnes or '000 tonnes? hours or days? ₹ lakh or ₹ crore? Do units change between years?
4. **Names:** how is each port spelled across years? (Kandla → Deendayal, Ennore → Kamarajar, Tuticorin → V.O. Chidambaranar, Kolkata → SMP.) Map them to the `port_key` codes in `port_crosswalk.csv`.
5. **Totals:** does the "All Ports" row equal the sum of the ports? If not, why?
6. **Outliers:** sort each numeric column. What's the max/min? Does it make physical sense? (Hint: Mumbai OSBD 2025-26.)
7. **Definitions:** is PBDT "total" or "port account"? Is TRT "total" or "port account"? Is revenue "operating income" or "total income"?
8. **Provenance:** for dataful files, did your 10-number spot-check against the PDF pass?

### Questions to think about for PortWatch (no answers yet, reason them out)
- The CSV has a `date` column *and* `year`/`month`/`day`. Why might both exist? Which would you trust?
- India's financial year runs April–March. PortWatch is daily calendar data. How will you aggregate so it lines up with the Ministry tables?
- `portcalls` vs the sum of `portcalls_container + dry_bulk + general_cargo + roro + tanker`: do they match? And what is `portcalls_cargo`?
- `import` and `export` are in **metric tonnes, estimated**. Estimated how? (Methodology PDF: draught changes.) What would make that estimate unreliable for a river port like Kolkata?
- Port776 is Mumbai + JNPA combined. What happens to your comparison if you forget that?
- The last date is 2026-11-20. What does that do to FY 2025-26 (and 2026-27)?

When you've answered these, bring them back here and I'll challenge your reasoning before you clean anything.
