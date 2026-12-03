"""Build CLEAN v1 (pilot) from RAW v3.  RAW v3 is only READ, never written.

Usage:  python src/build_clean_v1.py [PORT ...]      (default: VPA pilot)
Output: excel/PortParadox_CLEAN_v1_pilot.xlsx  +  audit/clean_v1_pilot/pilot_validation.csv

Rules (approved by Almas 2026-11-27):
- annual data wide: one row per port x metric, one column per FY (FY2005-06..FY2024-25)
- values and units exactly as printed; no days->hours, no MT<->'000 t conversion here
- one row = one meaning + one unit: a unit or definition change starts a new metric_code
- when an FY is printed in several editions, the LATEST edition is used; the others are cross-checks
- rows flagged as PDF printing errors (source_note) are not used; they are logged in 08_DATA_QUALITY
"""
import json, sys
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "excel" / "PortParadox_RAW_data_v3.xlsx"
OUT = ROOT / "excel" / "PortParadox_CLEAN_v1_pilot.xlsx"
VAL = ROOT / "audit" / "clean_v1_pilot" / "pilot_validation.csv"
TEXT = ROOT / "data" / "interim" / "bps_text"
FYS = [f"{y}-{str(y + 1)[2:]}" for y in range(2005, 2025)]          # 2005-06 .. 2024-25
FYCOL = {fy: f"FY{fy}" for fy in FYS}

# ---- metric spec: how each metric_code is found in RAW v3 Master_Long -------------------------
# kolkata = how the source table reports Kolkata: "SMP" (combined) or "DOCKS" (KDS + HDC)
# sum_rule: SUM = ports add up to ALL; NON-ADDITIVE = averages/ratios, never summed
METRICS = [
    dict(code="OPS_CARGO_TOTAL", sheet="01_TRAFFIC", name="Total cargo traffic handled", unit="MT (million tonnes)",
         fmt="0.00", table="3.2.2", section=None, fy_from="2005-06", fy_to="2024-25", kolkata="SMP", sum_rule="SUM",
         src="BPS Table 3.2.2 Port-wise Cargo Traffic Handled at Major Ports",
         definition="Total cargo (loaded + unloaded, overseas + coastal) handled by the port in the FY, as printed.",
         breaks="none known"),
    dict(code="OPS_CONT_LOADED", sheet="01_TRAFFIC", name="Container traffic, loaded", unit="'000 tonnes",
         fmt="#,##0", table="3.2.6", section="LOADED", fy_from="2005-06", fy_to="2024-25", kolkata="DOCKS", sum_rule="SUM",
         src="BPS Table 3.2.6 Container Traffic Handled at Major Ports", definition="Container cargo loaded (tonnes, not TEU).",
         breaks="none known"),
    dict(code="OPS_CONT_UNLOADED", sheet="01_TRAFFIC", name="Container traffic, unloaded", unit="'000 tonnes",
         fmt="#,##0", table="3.2.6", section="UNLOADED", fy_from="2005-06", fy_to="2024-25", kolkata="DOCKS", sum_rule="SUM",
         src="BPS Table 3.2.6 Container Traffic Handled at Major Ports", definition="Container cargo unloaded (tonnes, not TEU).",
         breaks="none known"),
    dict(code="OPS_CONT_TOTAL", sheet="01_TRAFFIC", name="Container traffic, total", unit="'000 tonnes",
         fmt="#,##0", table="3.2.6", section="TOTAL", fy_from="2005-06", fy_to="2024-25", kolkata="DOCKS", sum_rule="SUM",
         src="BPS Table 3.2.6 Container Traffic Handled at Major Ports", definition="Container cargo loaded + unloaded, as printed.",
         breaks="none known"),
    dict(code="PERF_TRT_DAYS_OLDDEF", sheet="02_PERFORMANCE", name="Average turnaround time (old definition)", unit="days",
         fmt="0.00", table="PERF", section="days", fy_from="2009-10", fy_to="2018-19", kolkata="DOCKS", sum_rule="NON-ADDITIVE",
         src="BPS Table 2.1.14 Selected Physical Performance Indicators (each edition: previous + current FY)",
         definition="Average ship turnaround time, pre-2019-20 definition.",
         breaks="Definition revised from FY2019-20 (see PERF_TRT_DAYS_REVDEF); FY<=2008-09 only in scanned editions"),
    dict(code="PERF_TRT_DAYS_REVDEF", sheet="02_PERFORMANCE", name="Average turnaround time (revised definition)", unit="days",
         fmt="0.00", table="PERF", section="days", fy_from="2019-20", fy_to="2020-21", kolkata="DOCKS", sum_rule="NON-ADDITIVE",
         src="BPS Table 2.1.14 (FY2020-21 edition p122, footnote #)",
         definition="Revised TRT definition: from pilot boarding to pilot de-boarding (footnote '#').",
         breaks="Unit switches to hours from the FY2021-22 edition (see PERF_TRT_HRS_REVDEF)"),
    dict(code="PERF_TRT_HRS_REVDEF", sheet="02_PERFORMANCE", name="Average turnaround time (revised definition)", unit="hours",
         fmt="0.00", table="PERF", section="hours", fy_from="2020-21", fy_to="2024-25", kolkata="DOCKS", sum_rule="NON-ADDITIVE",
         src="BPS Table 2.1.14 (FY2021-22 edition onward)",
         definition="Revised TRT definition (pilot boarding to pilot de-boarding), printed in hours.",
         breaks="FY2020-21 is printed in both days and hours (overlap year)"),
]

DATA_COLS = ["port_id", "level", "include_in_sum", "metric_code", "metric_name", "unit", "value_type",
             "source_table", "source_editions", "source_pages", "dq_ref"] + [FYCOL[f] for f in FYS]

SKELETONS = {  # sheets not built in the pilot: headers only, to fix the layout
    "03_FINANCE": DATA_COLS, "04_CAPACITY": DATA_COLS, "05_EMPLOYMENT": DATA_COLS,
    "06_PORTWATCH": ["date", "fy", "port_id", "portwatch_id", "portcalls_container", "portcalls_dry_bulk",
                     "portcalls_general_cargo", "portcalls_roro", "portcalls_tanker", "portcalls_total",
                     "import_t", "export_t", "source_file"],
}

DICT_COLS = ["metric_code", "sheet", "metric_name", "unit", "value_type", "sum_rule", "kolkata_reported_as",
             "source_table", "fy_first", "fy_last", "definition", "definition_or_unit_breaks"]

DQ_COLS = ["dq_id", "issue_type", "port_id", "metric_code", "fy", "description", "evidence",
           "raw_value", "clean_value", "treatment", "status", "decided_by", "decided_on", "audit_ref"]

# Pre-filled log: the 12 known risks + the 3 PDF printing errors + what the pilot found.
DQ = [
    ("DQ-001", "MAPPING", "SMP/KDS/HDC", "", "all", "Kolkata reported 3 ways: SMP combined (3.2.2-3.2.4), KDS+HDC split (3.2.6, 3.2.8-3.2.12, PERF). Adding all three double counts.",
     "audit/v3 Q015", "", "", "Keep KDS, HDC, SMP as separate rows; include_in_sum per metric decides which ones add up to ALL.", "APPROVED", "Almas", "2026-11-27", "Q015"),
    ("DQ-002", "MAPPING", "MbPA+JNPA", "", "all", "PortWatch port776 merges Mumbai and JNPA; official data reports them separately.",
     "port_crosswalk.csv; audit/v3 Q016", "", "", "Proposed: sum official MbPA+JNPA only when comparing with PortWatch.", "OPEN", "", "", "Q016"),
    ("DQ-003", "FY_ALIGNMENT", "all", "PortWatch", "2018-19, 2025-26", "PortWatch is calendar-daily; official data is Apr-Mar. FY2018-19 has only Jan-Mar 2019; FY2025-26 is partial.",
     "audit/v3 Q020", "", "", "Proposed: aggregate daily to FY in Python/SQL; mark partial FYs.", "OPEN", "", "", "Q020"),
    ("DQ-004", "UNIT_BREAK", "all", "PERF_TRT_*, PBDT", "2020-21", "TRT and pre-berthing time printed in days up to the FY2020-21 edition, in hours from the FY2021-22 edition. FY2020-21 printed in both (VPA 2.75 d / 66.00 h).",
     "BPS FY2020-21 p122; FY2021-22 p123; audit/v3 Q021, Q048", "", "", "Separate metric rows per unit; no conversion in Excel. Any standardisation later in Python, documented.", "APPROVED", "Almas", "2026-11-27", "Q021, Q048"),
    ("DQ-005", "DEFINITION_BREAK", "all", "PERF_TRT_*", "2019-20", "TRT definition revised from FY2019-20: 'from Pilot boarding to Pilot de-boarding' (footnote #). FY2018-19 and earlier use the old definition.",
     "BPS FY2019-20 p125 and FY2020-21 p122 footnote '#'", "", "", "Proposed (pilot): separate metric rows OLDDEF / REVDEF so the break is never hidden inside one row.", "OPEN", "", "", "Q021"),
    ("DQ-006", "NOMINAL_MONEY", "all", "all Rs metrics", "2005-06..2024-25", "All rupee values are nominal (current prices).",
     "audit/v3 Q024", "", "", "Proposed: keep nominal in CLEAN; deflate later with a documented deflator (not yet downloaded).", "OPEN", "", "", "Q024"),
    ("DQ-007", "DEFINITION_BREAK", "VPA, KDS", "Employment", "2024-25", "Two headcounts in one edition: VPA 2272 (3.2.12) vs 1841 (2.1.31); KDS 1320 vs 1268.",
     "BPS FY2024-25 p211 vs p152; audit/v3 Q025", "", "", "Proposed: separate metric rows per table; never mixed.", "OPEN", "", "", "Q025"),
    ("DQ-008", "DEFINITION_BREAK", "all", "PBDT", "all", "Total pre-berthing detention includes waiting not on port account (DPA 2024-25: 68.8 h total vs 8.3 h port a/c).",
     "BPS FY2024-25 Table 2.1.24; audit/v3 Q026", "", "", "Keep total, port-account and non-port-account as separate rows.", "APPROVED", "Almas", "2026-11-27", "Q026"),
    ("DQ-009", "SOURCE_CONFLICT", "all", "Capacity", "2019-20, 2021-22", "Table 9 in the FY2020-21 and FY2022-23 editions prints the previous year's capacity: 10 of 64 overlap port-years differ from the Table 1.6 series.",
     "PROJECT_STATE open questions; RAW v3 CAPUTIL vs CAPSERIES", "", "", "No capacity source selected until investigated and documented; both kept as separate rows.", "APPROVED", "Almas", "2026-11-27", ""),
    ("DQ-010", "SOURCE_ERROR", "ALL, ChPA, CoPA, DPA, HDC, JNPA, KDS, KPL", "3.2.10 Operating Surplus", "2009-10", "PDF prints two FY2009-10 Operating Surplus rows (first line starts '2009-10 48.28'); neither equals income - expenditure (DPA 449.19-360.48=88.71).",
     "BPS FY2024-25 p209; audit/v3 Q001", "", "", "Kept as printed in RAW v3 (source_note). CLEAN cell treatment to decide when building 03_FINANCE.", "OPEN", "", "", "Q001"),
    ("DQ-011", "SOURCE_ERROR", "ALL, ChPA, CoPA, DPA, HDC, JNPA, KDS, KPL", "3.2.10 Operating Surplus", "2009-10", "Second printed FY2009-10 row (starts '2009-10 82.30') repeats 2008-09.",
     "BPS FY2024-25 p209; audit/v3 Q002", "", "", "As DQ-010.", "OPEN", "", "", "Q002"),
    ("DQ-012", "SOURCE_ERROR", "ChPA", "3.2.3 Commodity traffic", "2004-05 / 2005-06", "PDF prints Chennai 2004-05 twice and omits 2005-06; the second row is probably 2005-06 (assumed, not relabelled). ChPA 2005-06 commodity cells will be blank.",
     "BPS FY2024-25 p185; audit/v3 Q003", "", "", "Kept as printed in RAW v3. CLEAN treatment to decide when building commodity rows.", "OPEN", "", "", "Q003"),
    ("DQ-013", "SOURCE_CONFLICT", "all", "Capacity", "2009-10", "FY2009-10 edition: ports sum to 613.24 MT but printed All-Ports total is 628.03 MT.",
     "RAW v3 CAPUTIL, FY2009-10 edition", "", "", "Investigate with DQ-009.", "OPEN", "", "", ""),
    ("DQ-014", "SOURCE_CONFLICT", "VPA", "OPS_CARGO_TOTAL", "2021-22", "RIS DP-300 Table 1 prints 69.30 MT; BPS 3.2.2 prints 69.03 MT (likely digit swap in RIS).",
     "docs/validation_checks.csv #28", "69.03", "69.03", "BPS (primary) kept; RIS is secondary.", "OPEN", "", "", ""),
    ("DQ-015", "COVERAGE_GAP", "all", "PERF, employment", "2005-06..2008-09, 2017-18/2018-19", "Scanned BPS editions (FY2005-06..2008-09, FY2018-19) have no usable text. TRT therefore starts FY2009-10; FY2017-18 has only one printing (no cross-check).",
     "audit/v3 Q045", "", "", "Blank = not available from machine-readable editions (not zero).", "OPEN", "", "", "Q045"),
    ("DQ-016", "COVERAGE_GAP", "all", "Berths; employment", "all; 2005-06..2015-16", "Berth counts not parsed (needed for DEA); employment only FY2016-17+.",
     "audit/v3 Q049, Q050", "", "", "Open data task.", "OPEN", "", "", "Q049, Q050"),
    ("DQ-017", "PARSE_NOTE", "all", "PERF_TRT_DAYS_REVDEF", "2019-20", "FY2019-20 edition prints the 2019-20 TRT row as '2019-20 # # 3.17 ...'; the markers stopped the parser aligning it (Unaligned_Rows). The FY2020-21 edition prints the same figures, so the value is taken from there.",
     "BPS FY2019-20 p125 vs FY2020-21 p122", "", "", "Latest-edition rule; no value lost (VPA 2.43 in both).", "CLOSED", "Claude (pilot)", "2026-11-27", ""),
]


def level_of(p):
    return {"KDS": "DOCK", "HDC": "DOCK", "ALL": "AGGREGATE", "MBPA_JNPA": "PORTWATCH_COMBINED"}.get(p, "AUTHORITY")


def include_in_sum(p, m):
    if m["sum_rule"] != "SUM" or p == "ALL":
        return "N/A" if m["sum_rule"] != "SUM" else "N"
    if p in ("KDS", "HDC"):
        return "Y" if m["kolkata"] == "DOCKS" else "N"
    if p == "SMP":
        return "Y" if m["kolkata"] == "SMP" else "N"
    return "Y"


def select(ml, port, m):
    """Rows of Master_Long for one port x metric, one value per FY (latest edition) + all printings."""
    d = ml[(ml.port_key == port) & ml.table.str.startswith(m["table"]) & ml.aligned & ml.source_note.isna()
           & (ml.fy >= m["fy_from"]) & (ml.fy <= m["fy_to"])]
    if m["table"] == "PERF":
        d = d[d.section.str.contains("turn round", case=False, na=False)
              & d.section.str.contains(m["section"], case=False, na=False)]
    elif m["section"]:
        d = d[d.section == m["section"]]
    d = d.sort_values(["fy", "edition"])
    return d.groupby("fy").tail(1), d


def page_text(edition, page, _cache={}):
    if edition not in _cache:
        f = TEXT / f"BPS_FY{edition}.jsonl"
        _cache[edition] = {r["page"]: r["text"] for r in map(json.loads, f.open(encoding="utf8"))}
    return _cache[edition].get(page, "")


def main(ports):
    ml = pd.read_excel(RAW, sheet_name="Master_Long", dtype={"value_raw": str})
    xw = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv")
    checks, rows = [], {s: [] for s in ("01_TRAFFIC", "02_PERFORMANCE")}

    for port in ports:
        for m in METRICS:
            pick, allp = select(ml, port, m)
            assert pick.fy.is_unique, (port, m["code"])
            cells = {r.fy: r for r in pick.itertuples()}
            rows[m["sheet"]].append(dict(
                port_id=port, level=level_of(port), include_in_sum=include_in_sum(port, m), metric_code=m["code"],
                metric_name=m["name"], unit=m["unit"], value_type="reported", source_table=m["src"],
                source_editions=", ".join(sorted(pick.edition.unique())),
                source_pages=", ".join(f"FY{e} p{p}" for e, p in sorted(set(zip(pick.edition, pick.pdf_page)))),
                dq_ref={"OPS_CARGO_TOTAL": "DQ-014", "PERF_TRT_DAYS_OLDDEF": "DQ-005, DQ-015",
                        "PERF_TRT_DAYS_REVDEF": "DQ-004, DQ-005, DQ-017", "PERF_TRT_HRS_REVDEF": "DQ-004, DQ-005"}.get(m["code"], ""),
                _cells=cells, _all=allp, _fmt=m["fmt"]))
            # check 1: the printed number is on the cited PDF page, on a line that starts with that FY
            for r in pick.itertuples():
                txt = page_text(r.edition, r.pdf_page)
                ok = r.line_raw.strip() in txt and r.line_raw.split()[0] == r.fy and r.value_raw in r.line_raw.split()
                checks.append(("value on cited PDF page", port, m["code"], r.fy, r.value_raw, f"FY{r.edition} p{r.pdf_page}", "PASS" if ok else "FAIL"))
            # check 2: FYs printed in more than one edition agree
            for fy, g in allp.groupby("fy"):
                if len(g) > 1:
                    same = g.value.nunique() == 1
                    checks.append(("same FY in 2 editions agrees", port, m["code"], fy, " / ".join(g.value_raw),
                                   ", ".join("FY" + e for e in g.edition), "PASS" if same else "DIFF"))

    # check 3: container loaded + unloaded = total ; check 4/5: total cargo vs two independent tables
    for port in ports:
        get = lambda code: next(r for s in rows.values() for r in s if r["port_id"] == port and r["metric_code"] == code)["_cells"]
        L, U, T = get("OPS_CONT_LOADED"), get("OPS_CONT_UNLOADED"), get("OPS_CONT_TOTAL")
        for fy in FYS:
            if fy in T:
                ok = L[fy].value + U[fy].value == T[fy].value
                checks.append(("container L + U = T", port, "OPS_CONT_*", fy, f"{L[fy].value_raw}+{U[fy].value_raw}={T[fy].value_raw}", "3.2.6", "PASS" if ok else "FAIL"))
        C = get("OPS_CARGO_TOTAL")
        for other, sec, scale, tol in [("CAPUTIL", None, 1, 0.006), ("3.2.4", "All_total", 1000, 0.006), ("3.2.3", "Total", 1000, 0.006)]:
            o = ml[(ml.port_key == port) & ml.table.str.startswith(other) & ml.aligned & ml.source_note.isna()]
            o = o[o.column == ("traffic_MT" if other == "CAPUTIL" else sec)]  # 3.2.3/3.2.4 keep the item in `column`
            for fy, g in o.sort_values("edition").groupby("fy"):
                if fy in C:
                    v = g.value.iloc[-1] / scale
                    ok = abs(v - C[fy].value) <= tol
                    checks.append((f"3.2.2 total vs {other} {sec or 'traffic_MT'}", port, "OPS_CARGO_TOTAL", fy,
                                   f"{C[fy].value_raw} vs {v:g}", f"FY{g.edition.iloc[-1]}", "PASS" if ok else "DIFF"))

    write(rows, xw, ports)
    VAL.parent.mkdir(parents=True, exist_ok=True)
    cv = pd.DataFrame(checks, columns=["check", "port", "metric", "fy", "values", "source", "result"])
    cv.to_csv(VAL, index=False)
    print(cv.groupby(["check", "result"]).size().to_string())
    print(f"\nwrote {OUT.name} and {VAL.relative_to(ROOT)}")


def sheet(wb, name, cols, widths=None):
    ws = wb.create_sheet(name)
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E78")
    ws.freeze_panes = "B2"
    for i, col in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(col, max(10, min(40, len(col) + 2)))
    return ws


def write(rows, xw, ports):
    wb = Workbook()
    wb.remove(wb.active)
    d = sheet(wb, "00_METRIC_DICTIONARY", DICT_COLS, {"definition": 60, "definition_or_unit_breaks": 60, "source_table": 50})
    for m in METRICS:
        d.append([m["code"], m["sheet"], m["name"], m["unit"], "reported", m["sum_rule"], m["kolkata"], m["src"],
                  m["fy_from"], m["fy_to"], m["definition"], m["breaks"]])
    wide = {c: 9 for c in FYCOL.values()} | {"metric_name": 36, "source_table": 30, "source_pages": 30}
    for name in ("01_TRAFFIC", "02_PERFORMANCE"):
        ws = sheet(wb, name, DATA_COLS, wide)
        ws.freeze_panes = "L2"
        for r in rows[name]:
            ws.append([r[c] for c in DATA_COLS[:11]] + [r["_cells"][fy].value if fy in r["_cells"] else None for fy in FYS])
            for j, fy in enumerate(FYS, 12):
                if fy in r["_cells"]:
                    c, x = ws.cell(ws.max_row, j), r["_cells"][fy]
                    c.number_format = r["_fmt"]
                    others = r["_all"][(r["_all"].fy == fy) & (r["_all"].edition != x.edition)]
                    note = f"BPS FY{x.edition} ed., p{x.pdf_page}, printed '{x.value_raw}'"
                    note += "".join(f"\nalso FY{o.edition} p{o.pdf_page}: '{o.value_raw}'" for o in others.itertuples())
                    c.comment = Comment(note, "build_clean_v1")
    for name, cols in SKELETONS.items():
        sheet(wb, name, cols, wide)
    pdim = sheet(wb, "07_PORT_DIMENSIONS", ["port_id", "official_name", "authority", "level", "parent_id", "coast",
                                             "portwatch_id", "portwatch_name", "portwatch_mapping", "notes"],
                 {"official_name": 30, "authority": 38, "portwatch_name": 38, "portwatch_mapping": 60, "notes": 60})
    for r in xw.itertuples():
        pdim.append([r.port_key, r.official_name, r.authority, level_of(r.port_key), "SMP" if r.port_key in ("KDS", "HDC") else "",
                     r.coast, r.portwatch_id, r.portwatch_name, r.mapping_note, ""])
    pdim.append(["SMP", "Syama Prasad Mookerjee Port (Kolkata, combined)", "Syama Prasad Mookerjee Port Authority", "AUTHORITY", "", "East",
                 "", "", "no single PortWatch ID: use KDS (port207) + HDC (port442)", "= KDS + HDC. Some tables print only SMP, others only the docks."])
    pdim.append(["ALL", "All major ports", "", "AGGREGATE", "", "", "", "", "", "Printed total; never summed with port rows."])
    pdim.append(["MBPA_JNPA", "Mumbai + JNPA (PortWatch only)", "", "PORTWATCH_COMBINED", "", "West", "port776",
                 "Mumbai-Jawaharlal Nehru (Nhava Sheva)", "compare with official MbPA + JNPA", "Used only in 06_PORTWATCH and the reconciliation."])
    q = sheet(wb, "08_DATA_QUALITY", DQ_COLS, {"description": 70, "evidence": 40, "treatment": 60, "port_id": 22})
    for row in DQ:
        q.append(list(row))
    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)


if __name__ == "__main__":
    main(sys.argv[1:] or ["VPA"])
