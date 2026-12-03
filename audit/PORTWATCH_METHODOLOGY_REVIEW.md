# PortWatch Methodology Review: Phase 2

*Sheets audited: PortWatch_FY, PortWatch_Monthly, PortWatch_Web_Daily, PortWatch_Web_FY, PortWatch_Nowcast (+ raw `data/raw/portwatch/`, `data/raw/portwatch_web/`). Numbers: `_audit_summary.json`, `_portwatch_vs_official_FY.csv`.*

## 1. What PortWatch measures (and what it doesn't)
| PortWatch field | What it is | Official counterpart | Same thing? |
|---|---|---|---|
| `portcalls` | ships **arriving** inside a mapped port area, counted from satellite AIS signals | BPS "vessels sailed" (PERF) / "ships handled" (3.2.8) | **Closest match**, but the counting rules differ |
| `import` / `export` (tonnes) | **modelled estimate**: cargo guessed from how much deeper or shallower a ship sits (draught change) × ship size | BPS **overseas** cargo unloaded / loaded (3.2.4) | **No.** It's an estimate, international only, and modelled |
| official cargo throughput (3.2.2) | tonnes actually handled, **overseas + coastal**, reported by the port | none in PortWatch | **Never compare directly** |

**Rule for the project:** calls ↔ vessels; estimated trade tonnes ↔ official **overseas** tonnes; never PortWatch ↔ total throughput.

## 2. Coverage and integrity checks
| Check | Result |
|---|---|
| Ports and dates | 12 API ports + 15 web-export ports + India total; every series runs **2019-01-01 → 2026-11-20 (2,881 days)** |
| Duplicate dates | **0** in API and web data |
| Port calls = sum of the 5 vessel types | **100%** of days |
| `portcalls_cargo` = sum of 5 types | only 42.5% of days, so it's a different subset: **don't use until defined** (check the PortWatch FAQ) |
| API vs website export, calls | **identical on 100% of days** for all 11 overlapping ports |
| API vs website export, tonnes | equal **within 3 tonnes** every day (the web export rounds each vessel type). Totals identical. |
| Longest run of zero-call days | ≤3 days at most ports; Kolkata 7, **Mormugao 9** (monsoon? AIS gap?). Check before monthly analysis. |
| Partial financial years | **FY2018-19 = 90 days** (Jan–Mar 2019) and **FY2025-26 = 234 days**. Exclude both from annual comparisons. |
| Usable full FYs | **FY2019-20 → FY2024-25 (6 years)** |

## 3. Port matching and aggregation
| Issue | Handling |
|---|---|
| **port776 = Mumbai + JNPA** combined | Compare against official MbPA + JNPA **summed**. Never JNPA alone. |
| Kolkata: PortWatch has KDS (port207) and HDC (port442); official overseas cargo (3.2.4) gives **SMP combined** only | Sum port207 + port442 and compare with SMP. Calls can be compared dock by dock (PERF has KDS, HDC). |
| Kamarajar has no website export | Use the API data (port534) |
| Neighbouring private ports may share the mapped area | Vizag (Gangavaram), Kamarajar (Kattupalli), Chennai, Deendayal (Vadinar SBMs). This is a **hypothesis** for ratios above or below 1. |
| Non-major ports in the web export (Mundra, Kakinada, Vizhinjam, Port Blair) | Context for Q2 only. They are **not** in the BPS major-port tables. |

## 4. First comparison (calculated, FY2019-20..2024-25 medians; full table in `_portwatch_vs_official_FY.csv`)
| Port | PortWatch calls ÷ official vessels sailed | PortWatch trade t ÷ official overseas t | Reading (hypothesis, not finding) |
|---|---|---|---|
| Chennai | 1.00 | 0.52 | calls agree; half the tonnage "missing" (containers have small draught changes?) |
| Cochin | 0.94 | 0.47 | as Chennai; transshipment at ICTT? |
| Kamarajar | 0.92 | 1.09 | Kattupalli ships inside the polygon? |
| Visakhapatnam | 0.92 | 1.23 | **Gangavaram inside the polygon?** |
| New Mangalore | 0.86 | 0.84 | close agreement |
| Mormugao | 0.85 | 0.76 | close |
| V.O. Chidambaranar | 1.06 | 0.76 | close |
| Paradip | 0.56 | 0.68 | many vessels missed: anchorage/lighterage outside the polygon? |
| **Deendayal** | **0.56** | **0.30** | **Vadinar offshore crude terminals outside the polygon?** |
| Mumbai + JNPA | 1.44 | 1.15 | port776 may include nearby terminals/anchorages |
| Kolkata (KDS) / Haldia | 0.62 / 0.70 | combined ≈ 0.4 | river port, 200 km upstream; small vessels and barges |

**What this means:** the calls comparison is strong for 7 of 12 ports (ratio 0.85–1.06). Tonnage agrees well for only 4–5 ports. That makes the **tonnage gap a finding to explain, not an error to fix**, which is exactly the Layer 4 story. Each explanation above is a hypothesis to test against the PortWatch methodology PDF and port maps.

## 5. Mistakes to avoid
1. Treating calls, estimated tonnes and official throughput as interchangeable. They are three different measures.
2. Summing the 7-day or 30-day moving-average columns. They are averages, not flows (excluded from the FY sheet).
3. Using FY2018-19 or FY2025-26 in annual comparisons.
4. Calling an official number "wrong" because PortWatch differs. PortWatch's own FAQ lists the reasons the two can diverge legitimately.
5. Using the **trade nowcast** as port data. It's an India-level monthly modelled indicator (see `Trade Nowcast _ PortWatch.pdf` for its definition).

## 6. Verdict
**Layer 4 is feasible for FY2019-20..2024-25 at annual and monthly resolution**, provided:
- like is matched with like (calls vs vessels sailed; trade tonnes vs overseas tonnes),
- Mumbai+JNPA and Kolkata are aggregated as described, and
- the tonnage gaps are presented as explained differences with stated hypotheses.
