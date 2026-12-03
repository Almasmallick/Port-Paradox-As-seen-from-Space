"""Build CLEAN v2 from RAW v3 (+ BPS page text + PortWatch raw files).  Nothing in data/raw or RAW v2/v3 is written.

Usage:  python -I src/build_clean_v2.py [output.xlsx]
Output: excel/PortParadox_CLEAN_v2.xlsx

Rules (Almas 2026-11-27 / 2026-11-29):
- scope = 12 major port authorities + printed All-Major total + all-India total (major + non-major, as printed)
- study window FY2005-06..FY2024-25 (20 FYs); each metric states the longest 20/15/10-year window it fully covers
- ONE unit per metric: tonnage -> million tonnes (MT); time -> hours; money -> Rs crore; GRT -> million GRT
- wide sheets: one row per port x metric, one column per FY; every value traceable in 11_LINEAGE_LONG
- latest BPS edition wins when an FY is printed twice; the other printing is a cross-check (09_VALIDATION)
- KDS + HDC kept as dock rows; SMP (the 12th authority) = printed if printed, else calculated from the docks
- PDF printing errors (RAW v3 source_note) are not used; they stay in RAW v3 and in 07_DATA_QUALITY
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from parse_bps import port_of  # noqa: E402  (same port-name matcher as RAW v3)

RAW = ROOT / "excel" / "PortParadox_RAW_data_v3.xlsx"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "excel" / "PortParadox_CLEAN_v2.xlsx"
TXT = ROOT / "data" / "interim" / "bps_text"
OCR = ROOT / "data" / "interim" / "bps_ocr_narrative"
PW = ROOT / "data" / "raw" / "portwatch"

FYS = [f"{y}-{str(y + 1)[2:]}" for y in range(2005, 2025)]
FYC = [f"FY{f}" for f in FYS]
PORTS12 = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "SMP"]
ORDER = PORTS12 + ["KDS", "HDC", "ALL_MAJOR", "NON_MAJOR", "INDIA_ALL"]
LEVEL = {**{p: "AUTHORITY" for p in PORTS12}, "KDS": "DOCK (of SMP)", "HDC": "DOCK (of SMP)",
         "ALL_MAJOR": "AGGREGATE (printed)", "NON_MAJOR": "AGGREGATE (printed)", "INDIA_ALL": "AGGREGATE (printed)"}
NAME = {"DPA": "Deendayal (Kandla)", "MbPA": "Mumbai", "JNPA": "Jawaharlal Nehru", "MoPA": "Mormugao",
        "NMPA": "New Mangalore", "CoPA": "Cochin", "VOCPA": "V.O. Chidambaranar (Tuticorin)", "ChPA": "Chennai",
        "KPL": "Kamarajar (Ennore)", "VPA": "Visakhapatnam", "PPA": "Paradip", "SMP": "Syama Prasad Mookerjee (Kolkata)",
        "KDS": "Kolkata Dock System", "HDC": "Haldia Dock Complex", "ALL_MAJOR": "All major ports (printed total)",
        "NON_MAJOR": "All non-major ports (printed total)", "INDIA_ALL": "All Indian ports (printed total)"}

T, MT_, H, RS, PCT, N, MGRT, TPD = "'000 t", "MT (million tonnes)", "hours", "Rs crore", "%", "number", "million GRT", "tonnes per ship-berth-day"
# kol: how SMP is obtained when not printed. SUM = KDS+HDC; WAVG = average weighted by vessels sailed;
#      RATIO:a/b = 100*a/b from two other SMP metrics; NONE = no defensible SMP value
M = []


def add(code, sheet, name, unit, table, field, match, raw_unit, factor, kol, additive, definition, breaks=""):
    M.append(dict(code=code, sheet=sheet, name=name, unit=unit, table=table, field=field, match=match,
                  raw_unit=raw_unit, factor=factor, kol=kol, additive=additive, definition=definition, breaks=breaks))


S1, S2, S3, S4 = "01_OPERATIONS", "02_FINANCE", "03_CAPACITY", "04_EMPLOYMENT"
add("OPS_CARGO_TOTAL", S1, "Cargo handled, total", MT_, "3.2.2", None, None, "MT", 1, "SUM", True,
    "Total cargo loaded + unloaded, overseas + coastal (BPS 3.2.2; all-India rows from BPS 3.1.1).")
for c, nm in [("Overseas_loaded", "overseas, loaded"), ("Overseas_unloaded", "overseas, unloaded"), ("Overseas_total", "overseas, total"),
              ("Coastal_loaded", "coastal, loaded"), ("Coastal_unloaded", "coastal, unloaded"), ("Coastal_total", "coastal, total"),
              ("All_loaded", "all, loaded"), ("All_unloaded", "all, unloaded")]:
    add("OPS_CARGO_" + c.upper(), S1, "Cargo handled, " + nm, MT_, "3.2.4", "column", c, T, 0.001, "SUM", True,
        "BPS 3.2.4 type-wise traffic. PortWatch volumes compare with OVERSEAS only (PortWatch excludes coastal).")
for c, nm in [("POL", "POL (crude + products)"), ("Iron_ore", "iron ore"), ("Coal", "coal"), ("Fertiliser", "fertiliser"),
              ("Fertiliser_raw_material", "fertiliser raw material"), ("Foodgrains", "foodgrains"), ("Others", "others (incl. containers)")]:
    add("OPS_COMM_" + c.upper(), S1, "Commodity traffic, " + nm, MT_, "3.2.3", "column", c, T, 0.001, "SUM", True,
        "BPS 3.2.3 commodity-wise traffic.")
for s in ["LOADED", "UNLOADED", "TOTAL"]:
    add("OPS_CONTAINER_" + s, S1, f"Container cargo, {s.lower()} (tonnes, not TEU)", MT_, "3.2.6", "section", s, T, 0.001, "SUM", True,
        "BPS 3.2.6 container traffic in tonnes.")
for c in ["Total", "Container", "Drybulk", "Liquidbulk", "Breakbulk", "RoRo", "Lash"]:
    add(f"OPS_SHIPS_{c.upper()}_NO", S1, f"Ships handled, {c.lower()} (number)", N, "3.2.8", "column", c + "_no", N, 1, "SUM", True,
        "BPS 3.2.8 number of ships handled.", "RoRo/Lash columns are blank for many port-years (not printed)")
    add(f"OPS_SHIPS_{c.upper()}_GRT", S1, f"Ships handled, {c.lower()} (gross register tonnage)", MGRT, "3.2.8", "column", c + "_GRT", "'000 GRT", 0.001, "SUM", True,
        "BPS 3.2.8 GRT of ships handled (a vessel-size measure, not cargo).")
add("OPS_VESSELS_SAILED", S1, "Vessels sailed", N, "PERF", "section", r"vessels sailed", N, 1, "SUM", True,
    "BPS 2.1.14 'No. of vessels sailed'. Weights for SMP time averages.")
add("OPS_TRT_HRS", S1, "Average turnaround time", H, "PERF", "section", r"turn round", "days/hours", "time", "WAVG", False,
    "Average ship turnaround time. Printed in days up to the FY2020-21 edition (converted x24), in hours from FY2021-22.",
    "DEFINITION BREAK FY2019-20: revised to 'pilot boarding to pilot de-boarding' (footnote #). Do not compare levels across the break without saying so.")
add("OPS_PBD_TOTAL_HRS", S1, "Average pre-berthing detention, total", H, "PBDT", "column", "total", "days/hours", "time", "WAVG", False,
    "Average waiting before berthing, all reasons (BPS 2.1.26 port/non-port account table). Same figure as BPS 2.1.14 'pre-berthing waiting time'.")
add("OPS_PBD_PORT_HRS", S1, "Average pre-berthing detention, port account", H, "PBDT", "column", "port_ac", "days/hours", "time", "WAVG", False,
    "Waiting attributable to the port (berth not available etc.). Use this for port efficiency.")
add("OPS_PBD_NONPORT_HRS", S1, "Average pre-berthing detention, non-port account", H, "PBDT", "column", "nonport_ac", "days/hours", "time", "WAVG", False,
    "Waiting not attributable to the port (cargo/shipper/vessel side).")
add("OPS_IDLE_AT_BERTH_PCT", S1, "Idle time at berth, % of time at working berth", PCT, "PERF", "section", r"idle time", PCT, 1, "NONE", False,
    "BPS 2.1.14. Row label wording changes across editions ('(days)', '(In hours)'); the % itself is unit-free.")
add("OPS_OUTPUT_PER_SHIP_BERTH_DAY", S1, "Average output per ship-berth-day", TPD, "PERF", "section", r"output per ship berth", "tonnes", 1, "NONE", False,
    "Tonnes handled per ship per day at berth (berth productivity).")
add("OPS_BERTH_OCCUPANCY_PCT", S1, "Berth occupancy", PCT, "2.1.26", None, None, PCT, 1, "NONE", False,
    "BPS berth occupancy table (FY2013-14 onward only).")

for s, code in [("Operating Income", "FIN_OP_INCOME"), ("Operating Expenditure", "FIN_OP_EXPENDITURE"),
                ("Operating Surplus", "FIN_OP_SURPLUS"), ("Net Surplus (before tax)", "FIN_NET_SURPLUS_BEFORE_TAX")]:
    add(code, S2, s, RS, "3.2.10", "section", s, RS, 1, "SUM", True, "BPS 3.2.10 operating financial parameters, nominal Rs crore.",
        "FY2009-10 Operating Surplus is a PDF printing error (DQ-010/011): blank" if "Surplus" == s.split()[-1] else "")
add("FIN_OPERATING_RATIO_PCT", S2, "Operating ratio (operating expenditure / operating income x 100)", PCT, "3.2.11", None, None, PCT, 1,
    "RATIO:FIN_OP_EXPENDITURE/FIN_OP_INCOME", False, "BPS 3.2.11. Lower is better.")
for c, nm in [("Total_revenue", "REV_TOTAL"), ("PortDock_rev", "REV_PORT_DOCK"), ("CargoHandling_rev", "REV_CARGO_HANDLING"),
              ("Railways_rev", "REV_RAILWAYS"), ("LandBuilding_rev", "REV_ESTATE"), ("FinanceMisc_rev", "REV_FINANCE_MISC"),
              ("Total_expenditure", "EXP_TOTAL"), ("PortDock_exp", "EXP_PORT_DOCK"), ("CargoHandling_exp", "EXP_CARGO_HANDLING"),
              ("Railways_exp", "EXP_RAILWAYS"), ("LandBuilding_exp", "EXP_ESTATE"), ("MgmtGenAdmin_exp", "EXP_MGMT_ADMIN"),
              ("FinanceMisc_exp", "EXP_FINANCE_MISC")]:
    add("FIN_" + nm, S2, "Revenue/expenditure by head: " + c.replace("_", " "), RS, "3.2.9", "column", c, RS, 1, "SUM", True,
        "BPS 3.2.9 revenue and expenditure by activity head, nominal Rs crore.")
add("FIN_CAPITAL_EMPLOYED", S2, "Capital employed", RS, "CAPEMP*", None, None, RS, 1, "SUM", True,
    "BPS 2.1.34/2.1.36 capital employed. Parsed from page text (3 layouts across editions).",
    "Large jumps between editions (e.g. ChPA 1319.56 FY2016-17 vs 444.01 FY2021-22): definition/accounting changes, see DQ-020")

add("CAP_T9_CAPACITY_MT", S3, "Capacity (Table 9/10 'capacity utilisation' series)", MT_, "CAPUTIL", "column", "capacity_MT", "MT", 1, "SUM", True,
    "Port capacity as printed in each edition's capacity-utilisation table.",
    "SOURCE CONFLICT with CAP_SERIES (DQ-009, DQ-013): no capacity source selected yet")
add("CAP_T9_TRAFFIC_MT", S3, "Traffic (as printed in the capacity-utilisation table)", MT_, "CAPUTIL", "column", "traffic_MT", "MT", 1, "SUM", True,
    "Traffic printed next to capacity; should equal OPS_CARGO_TOTAL.")
add("CAP_T9_UTILISATION_PCT", S3, "Capacity utilisation (traffic / capacity x 100)", PCT, "CAPUTIL", "column", "utilisation_pct", PCT, 1,
    "RATIO:CAP_T9_TRAFFIC_MT/CAP_T9_CAPACITY_MT", False, "As printed in the capacity-utilisation table.")
add("CAP_SERIES_CAPACITY_MT", S3, "Capacity (Table 1.6 year-wise capacity series)", MT_, "CAPSERIES", None, None, "MT", 1, "SUM", True,
    "Year-wise capacity series printed in recent editions (FY2018-19 onward).", "SOURCE CONFLICT with CAP_T9 (DQ-009)")

add("EMP_TOTAL", S4, "Employees, total (Table 3.2.12)", N, "3.2.12", None, None, N, 1, "SUM", True,
    "BPS 3.2.12 employment. FY2016-17 onward only.", "Different headcount from the 2.1.31 breakdown (DQ-007)")
for c in ["Off_ClassI", "Off_ClassII", "NonCargo_ClassIII", "NonCargo_ClassIV", "Cargo_ClassIII", "Cargo_ClassIV", "Shore_workers", "Casual", "Others", "Total"]:
    add("EMP_DETAIL_" + c.upper(), S4, "Employees by category: " + c.replace("_", " "), N, "EMP", "column", c, N, 1, "SUM", True,
        "BPS 2.1.31 employment by category (FY2024-25 edition only).", "Different definition from EMP_TOTAL (DQ-007)")
MD = {m["code"]: m for m in M}


# ------------------------------------------------------------------------------------------------ inputs
def fy_norm(s):
    a, b = re.split(r"\s*-\s*", s.strip())
    return f"{a}-{b[-2:]}"


def edition_unit(edition):  # verified from page headers: '(In Days)' up to FY2020-21 edition, hours after
    return "days" if edition <= "2020-21" else "hours"


_pages = {}


def pages(edition, ocr=False):
    key = (edition, ocr)
    if key not in _pages:
        f = (OCR / f"BPS_FY{edition}_p1-60.jsonl") if ocr else (TXT / f"BPS_FY{edition}.jsonl")
        _pages[key] = {r["page"]: r["text"] for r in map(json.loads, f.open(encoding="utf8"))} if f.exists() else {}
    return _pages[key]


def undouble(tok):  # 'CCHHEENNNNAAII' -> 'CHENNAI' (some PDFs print every glyph twice)
    return tok[::2] if len(tok) > 1 and len(tok) % 2 == 0 and tok[::2] == tok[1::2] else tok


NUMTOK = re.compile(r"^-?\d[\d,]*\.?\d*$")


def master_rows(ml):
    """Main-table values from RAW v3 Master_Long -> long rows (all printings, before 'latest edition' selection)."""
    out = []
    ok = ml[ml.aligned & ml.source_note.isna() & ml.fy.isin(FYS) & ml.value.notna()]
    for m in M:
        if m["table"] == "CAPEMP*":
            continue
        d = ok[ok.table.str.startswith(m["table"] + " ")]
        if m["field"] == "section":
            d = d[d.section.str.contains(m["match"], case=False, na=False, regex=True)] if m["table"] == "PERF" else d[d.section == m["match"]]
        elif m["field"] == "column":
            d = d[d.column.astype(str) == m["match"]]
        for r in d.itertuples():
            port = "ALL_MAJOR" if r.port_key == "ALL" else r.port_key
            raw_unit, f = m["raw_unit"], m["factor"]
            if f == "time":
                raw_unit = ("days" if "day" in str(r.section).lower() else "hours") if m["table"] == "PERF" else edition_unit(r.edition)
                f = 24 if raw_unit == "days" else 1
            out.append(dict(port_id=port, metric_code=m["code"], fy=r.fy, value=round(r.value * f, 6), value_as_printed=r.value_raw,
                            unit_as_printed=raw_unit, factor=f, edition=r.edition, pdf_page=r.pdf_page, source=r.table.split(" ")[0],
                            basis="reported" if f == 1 else "reported (unit converted)",
                            note=("footnote marker in print: " + r.value_raw) if "(" in str(r.value_raw) else
                                 ("printed '-' = Nil (BPS abbreviations)" if str(r.value_raw).strip() == "-" else "")))
    return out


def fix_footnotes(ml):
    """'102(d)' was left blank by the RAW parser: keep the printed number, note the footnote."""
    m = ml.value.isna() & ml.value_raw.astype(str).str.fullmatch(r"-?[\d,]*\.?\d+\([a-z*#]\)")
    ml.loc[m, "value"] = ml.loc[m, "value_raw"].str.replace(r"\(.*\)|,", "", regex=True).astype(float)
    # BPS 'Abbreviations Used' (FY2019-20 ed. p8): '-' = Nil, '...' = Not Available. Volume tables only.
    nil = ml.value.isna() & (ml.value_raw.astype(str).str.strip() == "-") & ml.table.str.match(r"3\.2\.(2|3|6|8) ")
    ml.loc[nil, "value"] = 0.0
    return int(m.sum()), int(nil.sum())


NARR = {"OPS_PBD_TOTAL_HRS": r"average\s+pre[\s-]*berthing\s+detention\s+at\s+major\s+ports",
        "OPS_TRT_HRS": r"average\s+turn[\s-]*round\s+time\s+of\s+ships\s+at\s+major\s+ports",
        "OPS_OUTPUT_PER_SHIP_BERTH_DAY": r"average\s+output\s+per\s+ship[\s-]*berth[\s-]*day\s+of\s+major\s+ports"}


def narrative_rows(edition, ocr):
    """Summary tables 10/11/13 ('... during 2008-09 & 2009-10'): port, previous FY, current FY, % change."""
    out = []
    pg = pages(edition, ocr)
    for p, txt in sorted(pg.items()):
        for code, rx in NARR.items():
            for mt in re.finditer(rx + r".{0,40}?during\s+((?:19|20)\d\d\s*-\s*\d{2,4})\s*(?:&|and)\s*((?:19|20)\d\d\s*-\s*\d{2,4})", txt, re.I | re.S):
                fy0, fy1 = fy_norm(mt.group(1)), fy_norm(mt.group(2))
                body = (txt[mt.end():] + "\n" + pg.get(p + 1, "")).split("\n")
                seen = set()
                for k, line in enumerate(body[:45]):
                    toks = [undouble(t) for t in line.split()]
                    i = len(toks)
                    while i > 0 and NUMTOK.match(toks[i - 1].replace("O", "0")):
                        i -= 1
                    label, nums = " ".join(toks[:i]), [t.replace(",", "") for t in toks[i:]]
                    port = port_of(label) if label else None
                    if port == "ALL" and len(nums) < 2 and k + 1 < len(body):  # 'ALL PORTS' / next line '9669 9215'
                        nums = [t for t in body[k + 1].split() if NUMTOK.match(t)]
                    if not port or len(nums) < 2 or port in seen:
                        continue
                    seen.add(port)
                    try:
                        v0, v1 = float(nums[0]), float(nums[1])
                        pct = float(nums[2]) if len(nums) > 2 else None
                    except ValueError:
                        continue
                    out.append(dict(code=code, port=("ALL_MAJOR" if port == "ALL" else port), fy0=fy0, v0=v0, fy1=fy1, v1=v1, pct=pct,
                                    edition=edition, page=p, ocr=ocr, line=line.strip()))
                    if port == "ALL":
                        break
    return out


def narrative_long(log):
    """FY2005-06..2008-09 TRT / PBD / output per berth-day from the summary tables (text FY2009-10 edition; OCR older ones).
    OCR values are accepted only when the printed % change agrees AND, where another edition prints the same FY, both agree."""
    # scanned editions: machine OCR failed on the shaded tables, so the 12 tables were transcribed by eye from
    # rendered page images (data/interim/bps_scan_png) into bps_scan_transcribed.csv; checked below like any OCR value
    sc = pd.read_csv(ROOT / "data" / "interim" / "bps_scan_transcribed.csv", dtype={"edition": str})
    rows = [dict(code=r.code, port=r.port, fy0=r.fy0, v0=r.v0, fy1=r.fy1, v1=r.v1, pct=(None if pd.isna(r.pct_printed) else r.pct_printed),
                 edition=r.edition, page=r.pdf_page, ocr=True, line=f"{r.v0} {r.v1} {r.pct_printed}") for r in sc.itertuples()]
    rows += narrative_rows("2009-10", ocr=False)
    rows += narrative_rows("2010-11", ocr=False)  # cross-check only (main table covers FY2009-10+)
    nr = pd.DataFrame(rows)
    if nr.empty:
        return [], nr
    # an unreadable % column proves nothing for a scanned row; for text rows the value is read exactly anyway
    nr["pct_ok"] = [(not r.ocr) if (pd.isna(r.pct) or r.v0 == 0) else abs((r.v1 - r.v0) / r.v0 * 100 - r.pct) <= max(0.6, abs(r.pct) * 0.02)
                    for r in nr.itertuples()]
    # explode to one row per (code, port, fy, edition)
    a = nr.assign(fy=nr.fy0, value=nr.v0, col="previous FY")
    b = nr.assign(fy=nr.fy1, value=nr.v1, col="current FY")
    long = pd.concat([a, b])[["code", "port", "fy", "value", "col", "edition", "page", "ocr", "pct_ok", "line"]]
    out = []
    for (code, port, fy), g in long[long.fy.isin(FYS) & (long.fy <= "2008-09")].groupby(["code", "port", "fy"]):
        text = g[~g.ocr]
        if len(text):
            r = text.sort_values("edition").iloc[-1]
            basis = "reported"
        else:  # scanned: accept if 2 printings agree, else the latest printing whose own % change agrees
            g = g.sort_values("edition")
            agree = len(g) > 1 and g.value.round(4).nunique() == 1
            r = g.iloc[-1]
            why = "2 printings agree" if agree else "printings differ: latest used, its % change agrees"
            if not agree and not bool(r.pct_ok):
                log.append(("scanned value check", port, code, fy, " / ".join(f"{v:g}" for v in g.value), ", ".join("FY" + e for e in g.edition), "REJECTED"))
                continue
            basis = "reported (scanned PDF, verified)"
            log.append(("scanned value check", port, code, fy, " / ".join(f"{v:g}" for v in g.value), ", ".join("FY" + e for e in g.edition),
                        "PASS (" + why + ")"))
        f = 24 if code != "OPS_OUTPUT_PER_SHIP_BERTH_DAY" else 1
        out.append(dict(port_id=port, metric_code=code, fy=fy, value=round(r.value * f, 6), value_as_printed=f"{r.value:g}",
                        unit_as_printed="days" if f == 24 else "tonnes", factor=f, edition=r.edition, pdf_page=int(r.page),
                        source="BPS summary table (" + r.col + ")", basis=basis + (" (unit converted)" if f == 24 else ""), note=""))
    return out, long


def capemp_long():
    """Capital employed: 6-year block (FY2010-11/11-12 eds), single-year 'during' tables (FY2012-13..2021-22), 2-year (FY2022-23+)."""
    out = []
    for f in sorted(TXT.glob("BPS_FY*.jsonl")):
        ed = f.stem[6:]
        for p, txt in pages(ed).items():
            if not re.search(r"capital\s+employed\s+at\s+major\s+ports", txt, re.I):
                continue
            head = txt[:500]
            rng = re.search(r"((?:19|20)\d\d-\d\d)\s+to\s+((?:19|20)\d\d-\d\d)", head)
            if rng:
                y0, y1 = int(rng.group(1)[:4]), int(rng.group(2)[:4])
                years = [f"{y}-{str(y + 1)[2:]}" for y in range(y0, y1 + 1)]
            elif re.search(r"during\s+((?:19|20)\d\d-\d\d)", head):
                years = [re.search(r"during\s+((?:19|20)\d\d-\d\d)", head).group(1)]
            else:
                years = sorted(set(re.findall(r"(?:19|20)\d\d-\d\d", head)))
            for line in txt.split("\n"):
                toks = [undouble(t) for t in line.split()]
                if toks and toks[0].isdigit() and len(toks) > 2:
                    toks = toks[1:]  # serial number
                i = len(toks)
                while i > 0 and NUMTOK.match(toks[i - 1]):
                    i -= 1
                label, nums = " ".join(toks[:i]), toks[i:]
                port = port_of(label) if label else None
                if not port or len(nums) != len(years):
                    continue
                for fy, v in zip(years, nums):
                    if fy in FYS:
                        out.append(dict(port_id="ALL_MAJOR" if port == "ALL" else port, metric_code="FIN_CAPITAL_EMPLOYED", fy=fy,
                                        value=float(v.replace(",", "")), value_as_printed=v, unit_as_printed=RS, factor=1, edition=ed,
                                        pdf_page=p, source="BPS capital employed table", basis="reported", note=""))
    return out


def india_long():
    """BPS Table 3.1.1 'Trend in Cargo Traffic Handled at Indian Ports': MAJOR / NON-MAJOR / ALL PORTS blocks (MT)."""
    cols = ["OPS_CARGO_OVERSEAS_UNLOADED", "OPS_CARGO_OVERSEAS_LOADED", "OPS_CARGO_OVERSEAS_TOTAL", "OPS_CARGO_COASTAL_UNLOADED",
            "OPS_CARGO_COASTAL_LOADED", "OPS_CARGO_COASTAL_TOTAL", "OPS_CARGO_ALL_UNLOADED", "OPS_CARGO_ALL_LOADED", "OPS_CARGO_TOTAL"]
    out = []
    for f in sorted(TXT.glob("BPS_FY*.jsonl")):
        ed = f.stem[6:]
        pg = pages(ed)
        for p, txt in pg.items():
            if not re.search(r"Table\s*3\.1\.1", txt) or not re.search(r"Trend\s+in\s+Cargo\s+Traffic", txt, re.I):
                continue
            block, cur_page = None, p
            for pp in (p, p + 1):
                for line in pg.get(pp, "").split("\n"):
                    u = line.upper()
                    if re.search(r"TABLE\s*3\.1\.2", u):
                        break
                    if "NON-MAJOR" in u or "NON MAJOR" in u:
                        block = "NON_MAJOR"
                    elif "ALL PORTS" in u:
                        block = "INDIA_ALL"
                    elif "MAJOR PORTS" in u:
                        block = "MAJOR"
                    m = re.match(r"\s*((?:19|20)\d\d-\d\d)\s+(.*)", line)
                    if not (block and m) or m.group(1) not in FYS:
                        continue
                    nums = [t for t in m.group(2).split() if NUMTOK.match(t)]
                    if len(nums) < 9:
                        continue
                    for code, v in zip(cols, nums[:9]):
                        out.append(dict(port_id=block, metric_code=code, fy=m.group(1), value=float(v), value_as_printed=v,
                                        unit_as_printed="MT", factor=1, edition=ed, pdf_page=pp, source="BPS 3.1.1", basis="reported", note=""))
    return out


def scan_capacity_long(ml, checks):
    """FY2005-06..2008-09 capacity (Table 9) transcribed from the scanned editions (data/interim/bps_scan_capacity.csv).
    A row is used only if printed traffic / capacity = printed utilisation AND traffic = BPS 3.2.2 (docks: KDS + HDC = SMP)."""
    sc = pd.read_csv(ROOT / "data" / "interim" / "bps_scan_capacity.csv", dtype={"edition": str})
    t322 = {("ALL_MAJOR" if r.port_key == "ALL" else r.port_key, r.fy): r.value
            for r in ml[ml.table.str.startswith("3.2.2 ") & ml.aligned & ml.value.notna()].itertuples()}
    out = []
    for r in sc.itertuples():
        util_ok = abs(100 * r.traffic / r.capacity - r.utilisation_pct) <= 0.1
        if r.port in ("KDS", "HDC"):
            other = sc[(sc.edition == r.edition) & (sc.port == ("HDC" if r.port == "KDS" else "KDS"))].traffic.iloc[0]
            traf_ok = abs(r.traffic + other - t322.get(("SMP", r.edition), -1)) <= 0.02
        else:
            traf_ok = abs(r.traffic - t322.get((r.port, r.edition), -1)) <= 0.051  # some totals printed to 1 decimal
        res = "PASS" if util_ok and traf_ok else ("REJECTED: utilisation mismatch" if not util_ok else "REJECTED: traffic mismatch")
        checks.append(("scanned capacity row check", r.port, "CAP_T9_*", r.edition, f"cap {r.capacity} traffic {r.traffic} util {r.utilisation_pct}",
                       f"FY{r.edition} p{r.pdf_page}", res))
        if res != "PASS":
            continue
        for code, v in (("CAP_T9_CAPACITY_MT", r.capacity), ("CAP_T9_TRAFFIC_MT", r.traffic), ("CAP_T9_UTILISATION_PCT", r.utilisation_pct)):
            out.append(dict(port_id=r.port, metric_code=code, fy=r.edition, value=float(v), value_as_printed=f"{v:.2f}",
                            unit_as_printed=PCT if "PCT" in code else "MT", factor=1, edition=r.edition, pdf_page=int(r.pdf_page),
                            source="BPS Table 9 (scanned)", basis="reported (scanned PDF, verified)", note="" if pd.isna(r.note) else r.note))
    return out


def paren_negative_long(ml):
    """Lines like '2012-13 389.66 (-)42.83 ...' were dropped by the RAW parser ('(-)' not read as a minus sign).
    Re-read from the page text, mapping tokens with the port order of an aligned row of the same block."""
    out = []
    fin = ml[ml.table.str.match(r"3\.2\.(9|10|11) ") & ml.aligned]
    for (ed, page, table), g in fin.groupby(["edition", "pdf_page", "table"]):
        sections, section = [s for s in g.section.dropna().unique()], None
        for line in pages(ed).get(page, "").split("\n"):
            hit = [s for s in sections if line.strip().startswith(s)]
            section = hit[0] if hit else section
            m = re.match(r"\s*((?:19|20)\d\d-\d\d)\s+(.*)", line)
            if not (m and "(-)" in line and m.group(1) in FYS):
                continue
            ref = g[g.section == section] if section else g[g.section.isna()]
            if ref.empty:
                continue
            ref = ref[ref.line_raw == ref.line_raw.iloc[0]]
            toks = re.sub(r"\(-\)\s*", "-", m.group(2)).split()
            if len(toks) != len(ref):
                continue
            for pk, col, tok in zip(ref.port_key, ref.column, toks):
                out.append(dict(table=table, section=section, port_key=pk, column=col, fy=m.group(1), value=float(tok),
                                value_raw=tok, edition=ed, pdf_page=page, aligned=True, source_note=None, line_raw=line.strip()))
    return pd.DataFrame(out)


def latest(long, checks):
    """One value per (port, metric, FY): latest edition. Other printings -> cross-edition check."""
    df = pd.DataFrame(long)
    for (p, c, fy), g in df.groupby(["port_id", "metric_code", "fy"]):
        if g.edition.nunique() > 1:
            v = g.sort_values("edition").value
            same = (v.max() - v.min()) <= 0.011 * max(1, MD[c]["factor"] if isinstance(MD.get(c, {}).get("factor"), (int, float)) else 24)
            checks.append(("same FY in 2+ editions agrees", p, c, fy, " / ".join(g.sort_values("edition").value_as_printed.astype(str)),
                           ", ".join("FY" + e for e in sorted(g.edition)), "PASS" if same else "REVISED (latest used)"))
    df = df.sort_values("edition").groupby(["port_id", "metric_code", "fy"], as_index=False).tail(1)
    return df


def add_smp(df):
    """SMP (12th authority) where not printed: from KDS + HDC."""
    idx = {(r.port_id, r.metric_code, r.fy): r.value for r in df.itertuples()}
    new = []
    for m in M:
        for fy in FYS:
            if (("SMP", m["code"], fy) in idx) or m["kol"] == "NONE":
                continue
            k, h = idx.get(("KDS", m["code"], fy)), idx.get(("HDC", m["code"], fy))
            if m["kol"] == "SUM" and k is not None and h is not None:
                v, how = k + h, f"KDS {k:g} + HDC {h:g}"
            elif m["kol"] == "WAVG" and k is not None and h is not None:
                wk, wh = idx.get(("KDS", "OPS_VESSELS_SAILED", fy)), idx.get(("HDC", "OPS_VESSELS_SAILED", fy))
                if not wk or not wh:
                    continue
                v, how = (k * wk + h * wh) / (wk + wh), f"(KDS {k:g} x {wk:g} vessels + HDC {h:g} x {wh:g}) / {wk + wh:g}"
            else:
                continue
            new.append(dict(port_id="SMP", metric_code=m["code"], fy=fy, value=round(v, 4), value_as_printed="", unit_as_printed="",
                            factor=1, edition="", pdf_page=None, source="calculated", basis="calculated", note=how))
    df = pd.concat([df, pd.DataFrame(new)], ignore_index=True)
    idx = {(r.port_id, r.metric_code, r.fy): r.value for r in df.itertuples()}
    new = []
    for m in M:  # ratios need the summed SMP inputs, so a second pass
        if not m["kol"].startswith("RATIO:"):
            continue
        a, b = m["kol"][6:].split("/")
        for fy in FYS:
            if ("SMP", m["code"], fy) in idx or not idx.get(("SMP", b, fy)) or idx.get(("SMP", a, fy)) is None:
                continue
            v = 100 * idx[("SMP", a, fy)] / idx[("SMP", b, fy)]
            new.append(dict(port_id="SMP", metric_code=m["code"], fy=fy, value=round(v, 4), value_as_printed="", unit_as_printed="",
                            factor=1, edition="", pdf_page=None, source="calculated", basis="calculated",
                            note=f"100 x SMP {a} {idx[('SMP', a, fy)]:g} / SMP {b} {idx[('SMP', b, fy)]:g}"))
    return pd.concat([df, pd.DataFrame(new)], ignore_index=True)


# ------------------------------------------------------------------------------------------------ checks
def validate(df, checks):
    idx = {(r.port_id, r.metric_code, r.fy): r.value for r in df.itertuples()}
    g = lambda p, c, fy: idx.get((p, c, fy))
    for m in M:
        if not m["additive"] or m["code"].startswith("EMP_DETAIL"):
            continue
        for fy in FYS:
            tot, parts = g("ALL_MAJOR", m["code"], fy), [g(p, m["code"], fy) for p in PORTS12]
            if tot is None or any(v is None for v in parts):
                continue
            s = sum(parts)
            tol = max(0.06, abs(tot) * 0.001)
            checks.append(("12 ports add up to printed All-Major total", "ALL_MAJOR", m["code"], fy, f"sum {s:,.2f} vs printed {tot:,.2f}",
                           "", "PASS" if abs(s - tot) <= tol else f"DIFF {s - tot:+,.2f}"))
    for fy in FYS:
        a, b, c = g("MAJOR", "OPS_CARGO_TOTAL", fy), g("NON_MAJOR", "OPS_CARGO_TOTAL", fy), g("INDIA_ALL", "OPS_CARGO_TOTAL", fy)
        if None not in (b, c) and g("ALL_MAJOR", "OPS_CARGO_TOTAL", fy) is not None:
            mj = g("ALL_MAJOR", "OPS_CARGO_TOTAL", fy)
            checks.append(("India = major + non-major (3.1.1)", "INDIA_ALL", "OPS_CARGO_TOTAL", fy, f"{mj:.2f} + {b:.2f} vs {c:.2f}", "BPS 3.1.1",
                           "PASS" if abs(mj + b - c) <= 0.06 else f"DIFF {mj + b - c:+.2f}"))
        for p in ("NON_MAJOR", "INDIA_ALL"):
            ld, ul, tot = g(p, "OPS_CARGO_ALL_LOADED", fy), g(p, "OPS_CARGO_ALL_UNLOADED", fy), g(p, "OPS_CARGO_TOTAL", fy)
            ov, co = g(p, "OPS_CARGO_OVERSEAS_TOTAL", fy), g(p, "OPS_CARGO_COASTAL_TOTAL", fy)
            if None not in (ld, ul, tot, ov, co):
                checks.append(("India rows: loaded + unloaded = overseas + coastal = total", p, "OPS_CARGO_*", fy,
                               f"{ld:.2f}+{ul:.2f} | {ov:.2f}+{co:.2f} | {tot:.2f}", "BPS 3.1.1",
                               "PASS" if abs(ld + ul - tot) <= 0.03 and abs(ov + co - tot) <= 0.03 else "DIFF"))
        for p in PORTS12 + ["KDS", "HDC", "ALL_MAJOR"]:
            L, U, Tt = (g(p, f"OPS_CONTAINER_{s}", fy) for s in ("LOADED", "UNLOADED", "TOTAL"))
            if None not in (L, U, Tt):
                checks.append(("container loaded + unloaded = total", p, "OPS_CONTAINER_*", fy, f"{L:.3f}+{U:.3f}={Tt:.3f}", "3.2.6",
                               "PASS" if abs(L + U - Tt) <= 0.0015 else "DIFF"))
            tot = g(p, "OPS_CARGO_TOTAL", fy)
            comm = [g(p, k, fy) for k in MD if k.startswith("OPS_COMM_")]
            if tot is not None and all(v is not None for v in comm):
                s = sum(comm)
                checks.append(("commodities add up to total cargo", p, "OPS_COMM_*", fy, f"{s:.3f} vs {tot:.2f}", "3.2.3 vs 3.2.2",
                               "PASS" if abs(s - tot) <= 0.02 else f"DIFF {s - tot:+.3f}"))
            ov, co = g(p, "OPS_CARGO_OVERSEAS_TOTAL", fy), g(p, "OPS_CARGO_COASTAL_TOTAL", fy)
            if None not in (ov, co, tot):
                checks.append(("overseas + coastal = total cargo", p, "OPS_CARGO_*", fy, f"{ov:.3f}+{co:.3f} vs {tot:.2f}", "3.2.4 vs 3.2.2",
                               "PASS" if abs(ov + co - tot) <= 0.02 else f"DIFF {ov + co - tot:+.3f}"))
            inc, exp_, rat = g(p, "FIN_OP_INCOME", fy), g(p, "FIN_OP_EXPENDITURE", fy), g(p, "FIN_OPERATING_RATIO_PCT", fy)
            if None not in (inc, exp_, rat) and inc and p != "SMP":
                calc = 100 * exp_ / inc
                checks.append(("operating ratio = expenditure / income", p, "FIN_OPERATING_RATIO_PCT", fy, f"printed {rat:.2f} vs calc {calc:.2f}",
                               "3.2.11 vs 3.2.10", "PASS" if abs(calc - rat) <= 0.6 else f"DIFF {calc - rat:+.2f}"))
            t, pa, npa = g(p, "OPS_PBD_TOTAL_HRS", fy), g(p, "OPS_PBD_PORT_HRS", fy), g(p, "OPS_PBD_NONPORT_HRS", fy)
            if None not in (t, pa, npa) and p != "SMP":
                checks.append(("pre-berthing: port + non-port = total", p, "OPS_PBD_*", fy, f"{pa:.2f}+{npa:.2f} vs {t:.2f}", "PBDT",
                               "PASS" if abs(pa + npa - t) <= 0.5 else f"DIFF {pa + npa - t:+.2f}"))
        # method check for the SMP weighting: vessel-weighted mean of the 13 units vs printed All-Major average
        for c in ("OPS_TRT_HRS", "OPS_PBD_TOTAL_HRS"):
            units = [p for p in PORTS12 if p != "SMP"] + ["KDS", "HDC"]
            vals = [(g(p, c, fy), g(p, "OPS_VESSELS_SAILED", fy)) for p in units]
            allv = g("ALL_MAJOR", c, fy)
            if allv and all(v is not None and w for v, w in vals):
                wavg = sum(v * w for v, w in vals) / sum(w for _, w in vals)
                checks.append(("vessel-weighted mean of ports = printed all-port average", "ALL_MAJOR", c, fy, f"{wavg:.2f} vs {allv:.2f}",
                               "method check for SMP weighting", "PASS" if abs(wavg - allv) <= max(1.0, allv * 0.03) else f"DIFF {wavg - allv:+.2f}"))
    dup = df.duplicated(["port_id", "metric_code", "fy"]).sum()
    checks.append(("no duplicate port x metric x FY", "all", "all", "all", f"{dup} duplicates", "", "PASS" if dup == 0 else "FAIL"))


# ------------------------------------------------------------------------------------------------ PortWatch
def fy_of(d):
    y = d.year if d.month >= 4 else d.year - 1
    return f"{y}-{str(y + 1)[2:]}"


def portwatch():
    xw = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv")
    pid = {r.portwatch_id: ("MBPA_JNPA" if r.portwatch_id == "port776" else r.port_key) for r in xw.itertuples()}
    frames = []
    for f in sorted(PW.glob("daily_port*.csv")):
        d = pd.read_csv(f)
        frames.append(d)
    d = pd.concat(frames, ignore_index=True)
    d["date"] = pd.to_datetime(d["date"]).dt.date
    d["fy"] = [fy_of(x) for x in d.date]
    d["port_id"] = d.portid.map(pid)
    keep = {"portcalls_container": "calls_container", "portcalls_dry_bulk": "calls_dry_bulk", "portcalls_general_cargo": "calls_general_cargo",
            "portcalls_roro": "calls_roro", "portcalls_tanker": "calls_tanker", "portcalls_cargo": "calls_cargo_total", "portcalls": "calls_all",
            "import_container": "import_container_t", "import_dry_bulk": "import_dry_bulk_t", "import_general_cargo": "import_general_cargo_t",
            "import_roro": "import_roro_t", "import_tanker": "import_tanker_t", "import": "import_total_t",
            "export_container": "export_container_t", "export_dry_bulk": "export_dry_bulk_t", "export_general_cargo": "export_general_cargo_t",
            "export_roro": "export_roro_t", "export_tanker": "export_tanker_t", "export": "export_total_t"}
    daily = d[["date", "fy", "port_id", "portid", "portname"] + list(keep)].rename(columns={**keep, "portid": "portwatch_id", "portname": "portwatch_name"})
    daily = daily.sort_values(["port_id", "date"]).reset_index(drop=True)
    assert not daily.duplicated(["portwatch_id", "date"]).any() and daily.port_id.notna().all()
    fy = daily.groupby(["port_id", "portwatch_id", "fy"]).agg(
        first_date=("date", "min"), last_date=("date", "max"), days_covered=("date", "nunique"),
        calls_all=("calls_all", "sum"), calls_cargo_total=("calls_cargo_total", "sum"), calls_container=("calls_container", "sum"),
        calls_dry_bulk=("calls_dry_bulk", "sum"), calls_tanker=("calls_tanker", "sum"),
        import_MT=("import_total_t", "sum"), export_MT=("export_total_t", "sum"),
        import_container_MT=("import_container_t", "sum"), export_container_MT=("export_container_t", "sum")).reset_index()
    for c in [c for c in fy if c.endswith("_MT")]:
        fy[c] = (fy[c] / 1e6).round(6)
    fy["total_MT"] = (fy.import_MT + fy.export_MT).round(6)
    fy["full_fy"] = ["Y" if n >= 365 else "N (partial)" for n in fy.days_covered]
    return daily, fy


# ------------------------------------------------------------------------------------------------ workbook
HFILL, HFONT = PatternFill("solid", fgColor="1F4E78"), Font(bold=True, color="FFFFFF", name="Calibri", size=10)
BODY = Font(name="Calibri", size=10)
CALC = PatternFill("solid", fgColor="FFF2CC")   # calculated (SMP from docks, ratios)
OCRF = PatternFill("solid", fgColor="FCE4D6")   # OCR-read, verified
CONV = Font(name="Calibri", size=10, color="1F4E9C", italic=True)  # converted from days x 24
THIN = Border(bottom=Side(style="thin", color="D9D9D9"))
NUMFMT = {MT_: "#,##0.000", H: "#,##0.00", RS: "#,##0.00", PCT: "0.00", N: "#,##0", MGRT: "#,##0.000", TPD: "#,##0"}


def sheet(wb, name, cols, widths=None, freeze="B2"):
    ws = wb.create_sheet(name)
    ws.append(cols)
    for c in ws[1]:
        c.font, c.fill = HFONT, HFILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = freeze
    for i, col in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(col, max(9, min(45, len(str(col)) + 2)))
    return ws


def table(wb, name, df, widths=None, freeze="B2", fmts=None):
    ws = sheet(wb, name, list(df.columns), widths, freeze)
    for row in df.itertuples(index=False):
        ws.append([None if (isinstance(v, float) and pd.isna(v)) else v for v in row])
    for j, col in enumerate(df.columns, 1):
        f = (fmts or {}).get(col)
        if f:
            for (c,) in ws.iter_rows(min_row=2, min_col=j, max_col=j):
                c.number_format = f
    ws.auto_filter.ref = ws.dimensions
    return ws


def window_of(df, code):
    # all 12 authorities present; Kolkata counts as present via SMP or via both of its docks
    have = {fy for fy in FYS if all(((p, code, fy) in KEYS) for p in PORTS12[:-1])
            and (("SMP", code, fy) in KEYS or {("KDS", code, fy), ("HDC", code, fy)} <= KEYS)}
    for n in (20, 15, 10):
        if all(fy in have for fy in FYS[-n:]):
            return f"{n}Y (FY{FYS[-n]}..FY2024-25)"
    return f"partial: {len(have)} FYs" + (f" (FY{min(have)}..FY{max(have)})" if have else "")


KEYS = set()


def main():
    checks, log = [], []
    ml = pd.read_excel(RAW, sheet_name="Master_Long", dtype={"value_raw": str})
    n_fn, n_nil = fix_footnotes(ml)
    ml = pd.concat([ml, paren_negative_long(ml)], ignore_index=True)
    long = master_rows(ml)
    long += scan_capacity_long(ml, checks)
    narr, narr_all = narrative_long(log)
    long += narr + capemp_long() + india_long()
    df = latest(long, checks)
    major = df[df.port_id == "MAJOR"]  # 3.1.1 major block: cross-check only
    df = df[df.port_id != "MAJOR"]
    for r in major.itertuples():
        mine = df[(df.port_id == "ALL_MAJOR") & (df.metric_code == r.metric_code) & (df.fy == r.fy)]
        if len(mine):
            v = mine.value.iloc[0]
            checks.append(("All-Major total: port tables vs 3.1.1", "ALL_MAJOR", r.metric_code, r.fy, f"{v:.3f} vs {r.value:.2f}", "3.2.2/3.2.4 vs 3.1.1",
                           "PASS" if abs(v - r.value) <= 0.02 else f"DIFF {v - r.value:+.3f}"))
    df = add_smp(df)
    df = df[df.port_id.isin(ORDER)]
    KEYS.update(zip(df.port_id, df.metric_code, df.fy))
    validate(df, checks)
    # narrative vs main table on overlapping FY (method check for using summary tables for FY<=2008-09)
    if len(narr_all):
        for r in narr_all[(~narr_all.ocr) & (narr_all.fy >= "2009-10")].itertuples():
            mm = df[(df.port_id == r.port) & (df.metric_code == r.code) & (df.fy == r.fy)]
            if len(mm):
                f = 1 if r.code == "OPS_OUTPUT_PER_SHIP_BERTH_DAY" else 24
                ok = abs(mm.value.iloc[0] - r.value * f) <= 0.011 * f + 1e-9
                checks.append(("summary table = main table (same FY)", r.port, r.code, r.fy, f"{r.value:g} vs {mm.value.iloc[0] / f:g}",
                               f"FY{r.edition} p{r.page}", "PASS" if ok else "REVISED"))
    checks += log

    wb = Workbook()
    wb.remove(wb.active)
    readme(wb, n_fn, n_nil)
    meta = {}
    for m in M:
        sub = df[df.metric_code == m["code"]]
        bases = sorted(set(sub.basis))
        meta[m["code"]] = dict(window=window_of(df, m["code"]), basis="; ".join(bases))
    for sname in (S1, S2, S3, S4):
        wide(wb, sname, df, meta)
    daily, pfy = portwatch()
    table(wb, "05_PORTWATCH", daily, {"date": 11, "portwatch_name": 30}, "D2",
          {**{c: "#,##0" for c in daily.columns if c.startswith(("calls", "import", "export"))}, "date": "yyyy-mm-dd"})
    table(wb, "05B_PORTWATCH_FY", pfy, None, "D2",
          {**{c: "#,##0.000" for c in pfy.columns if c.endswith("_MT")}, "first_date": "yyyy-mm-dd", "last_date": "yyyy-mm-dd",
           **{c: "#,##0" for c in pfy.columns if c.startswith("calls")}})
    dims(wb)
    dq(wb)
    dictionary(wb, meta)
    vc = pd.DataFrame(checks, columns=["check", "port_id", "metric_code", "fy", "values", "source", "result"])
    vs = vc.assign(ok=vc.result.str.startswith("PASS")).groupby("check").agg(checks=("result", "size"), passed=("ok", "sum")).reset_index()
    vs["not_passed"] = vs.checks - vs.passed
    table(wb, "09_VALIDATION", pd.concat([vs.assign(port_id="", metric_code="", fy="", values="", source="", result="SUMMARY"),
                                          vc.assign(checks=None, passed=None, not_passed=None)])[
        ["check", "result", "checks", "passed", "not_passed", "port_id", "metric_code", "fy", "values", "source"]],
        {"check": 52, "values": 40, "source": 30, "metric_code": 30})
    cleaning_log(wb, n_fn)
    lin = df.assign(unit=[MD[c]["unit"] for c in df.metric_code], sheet=[MD[c]["sheet"] for c in df.metric_code])
    lin["o"] = lin.port_id.map({p: i for i, p in enumerate(ORDER)})
    lin["mo"] = lin.metric_code.map({m["code"]: i for i, m in enumerate(M)})
    lin = lin.sort_values(["mo", "o", "fy"])[["sheet", "port_id", "metric_code", "fy", "value", "unit", "basis", "value_as_printed",
                                              "unit_as_printed", "factor", "source", "edition", "pdf_page", "note"]]
    lin["fy"] = "FY" + lin.fy
    table(wb, "11_LINEAGE_LONG", lin, {"metric_code": 32, "note": 50, "source": 28, "basis": 26}, "E2", {"value": "#,##0.000###"})
    for ws in wb.worksheets:
        ws.sheet_view.zoomScale = 90
    wb.save(OUT)
    print(vs.to_string(index=False))
    print(f"\nnot passed: {int(vs.not_passed.sum())} of {int(vs.checks.sum())};  rows: {len(df)} values, {len(daily)} PortWatch days")
    print("wrote", OUT)


def wide(wb, sname, df, meta):
    cols = ["port_id", "port_name", "level", "include_in_sum", "metric_code", "metric_name", "unit", "unit_as_printed",
            "value_basis", "analysis_window", "series_break", "source"] + FYC
    ws = sheet(wb, sname, cols, {"port_name": 26, "metric_name": 40, "unit_as_printed": 14, "value_basis": 22, "analysis_window": 24,
                                 "series_break": 30, "source": 16, **{c: 10 for c in FYC}}, "M2")
    idx = {(r.port_id, r.metric_code, r.fy): r for r in df.itertuples()}
    for m in [m for m in M if m["sheet"] == sname]:
        for p in ORDER:
            cells = {fy: idx.get((p, m["code"], fy)) for fy in FYS}
            if not any(cells.values()):
                continue
            bases = sorted({c.basis for c in cells.values() if c})
            conv = "x24 when printed in days" if m["factor"] == "time" else (f"x{m['factor']:g}" if m["factor"] != 1 else "none")
            ws.append([p, NAME[p], LEVEL[p], ("N/A" if not m["additive"] else ("Y" if p in PORTS12 else "N")), m["code"], m["name"],
                       m["unit"], f"{m['raw_unit']} ({conv})", "; ".join(bases), meta[m["code"]]["window"], m["breaks"],
                       m["table"].rstrip("*")] + [(c.value if c else None) for c in cells.values()])
            r = ws.max_row
            for j, c in enumerate(cells.values(), 13):
                cell = ws.cell(r, j)
                cell.number_format = NUMFMT[m["unit"]]
                if not c:
                    continue
                if c.basis == "calculated":
                    cell.fill = CALC
                    cell.comment = Comment("calculated: " + c.note, "CLEAN v2")
                elif "scanned" in c.basis:
                    cell.fill = OCRF
                    cell.comment = Comment(f"read from scanned BPS FY{c.edition} ed. p{c.pdf_page}: {c.value_as_printed} {c.unit_as_printed}" + (" x 24" if c.factor == 24 else ""), "CLEAN v2")
                elif c.factor == 24:
                    cell.font = CONV
                    cell.comment = Comment(f"printed {c.value_as_printed} days (BPS FY{c.edition} ed. p{c.pdf_page}) x 24", "CLEAN v2")
                elif c.note:
                    cell.comment = Comment(c.note + f" (BPS FY{c.edition} ed. p{c.pdf_page})", "CLEAN v2")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if c.font != CONV:
                c.font = BODY
            c.border = THIN
    ws.auto_filter.ref = ws.dimensions


def readme(wb, n_fn, n_nil):
    ws = sheet(wb, "00_README", ["PortParadox CLEAN v2"], {"PortParadox CLEAN v2": 150}, None)
    lines = [
        "WHAT: analysis-ready data for 'The Port Paradox, Seen from Space' (Google DA capstone). Built by src/build_clean_v2.py from RAW v3 (unchanged).",
        "SCOPE: 12 major port authorities (DPA, MbPA, JNPA, MoPA, NMPA, CoPA, VOCPA, ChPA, KPL, VPA, PPA, SMP) + ALL_MAJOR (printed total of major ports) + INDIA_ALL / NON_MAJOR (printed, cargo only: non-major ports publish no finance or performance data).",
        "KOLKATA: SMP is the 12th authority. KDS and HDC are its two docks, shown as extra rows (include_in_sum = N). Where BPS prints only the docks, SMP = calculated (yellow).",
        "PERIOD: FY2005-06..FY2024-25 (20 financial years, April-March), includes the 2007-09 global financial crisis and COVID (FY2020-21). Column header = FY label.",
        "WINDOW: analysis_window = the longest 20 / 15 / 10-year window (ending FY2024-25) in which all 12 ports have a value. Use that window for that metric.",
        "UNITS (one per metric): cargo = MT (million tonnes); time = hours; money = Rs crore, NOMINAL; ships = number; GRT = million GRT; productivity = tonnes per ship-berth-day; ratios = %.",
        "  Conversions: '000 t / 1000 -> MT; days x 24 -> hours (blue italic cells); '000 GRT / 1000 -> million GRT. unit_as_printed says what the PDF printed.",
        "COLOURS: yellow fill = calculated (comment shows the formula); orange fill = read from a scanned (image-only) PDF and verified (two printings agree, or the printed % change agrees); blue italic = converted from days. No colour = reported value.",
        "BLANK = not available (not printed, '...' = Not Available, or outside the series). ZERO = printed '-' which BPS defines as Nil (volume tables only; DQ-023).",
        "TRACE ANY NUMBER: 11_LINEAGE_LONG has every value with the printed string, its unit, the factor, BPS edition and PDF page. It is also the long table for BigQuery.",
        "EDITIONS: when an FY is printed in two editions the latest is used; disagreements are listed in 09_VALIDATION as 'REVISED (latest used)'.",
        "BREAKS: turnaround time definition revised in FY2019-20; capacity has two conflicting series (no selection made); employment has two definitions. See series_break + 07_DATA_QUALITY.",
        "PORTWATCH: 05_PORTWATCH = daily IMF PortWatch (calendar dates, ISO yyyy-mm-dd, tonnes) for the 12 PortWatch port IDs; port776 = Mumbai + JNPA together (port_id MBPA_JNPA). 05B = FY totals in MT with a full_fy flag. PortWatch = international (overseas) trade estimate only; compare with OPS_CARGO_OVERSEAS_*.",
        "LICENCE NOTE: PortWatch data are for research use with attribution (IMF PortWatch). Check redistribution terms before publishing the raw daily sheet.",
        "SHEETS: 01 operations | 02 finance | 03 capacity | 04 employment | 05 PortWatch daily, 05B PortWatch by FY | 06 port dimensions | 07 data-quality issues | 08 metric dictionary | 09 validation results | 10 cleaning log | 11 lineage (long).",
        f"Built {pd.Timestamp.today():%Y-%m-%d}. Footnote-marked values recovered: {n_fn}. Printed '-' read as Nil (0) in volume tables: {n_nil}.",
    ]
    for l in lines:
        ws.append([l])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.font = BODY


def dims(wb):
    xw = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv").set_index("port_key")
    info = {  # state, coast, former / other names (public facts)
        "DPA": ("Gujarat", "West", "Kandla Port Trust"), "MbPA": ("Maharashtra", "West", "Mumbai Port Trust (Bombay)"),
        "JNPA": ("Maharashtra", "West", "JNPT, Nhava Sheva"), "MoPA": ("Goa", "West", "Mormugao Port Trust"),
        "NMPA": ("Karnataka", "West", "New Mangalore Port Trust"), "CoPA": ("Kerala", "West", "Cochin Port Trust (Kochi)"),
        "VOCPA": ("Tamil Nadu", "East", "Tuticorin Port Trust"), "ChPA": ("Tamil Nadu", "East", "Chennai Port Trust (Madras)"),
        "KPL": ("Tamil Nadu", "East", "Ennore Port Ltd (a company, not a port trust)"), "VPA": ("Andhra Pradesh", "East", "Visakhapatnam Port Trust (Vizag)"),
        "PPA": ("Odisha", "East", "Paradip Port Trust"), "SMP": ("West Bengal", "East", "Kolkata Port Trust (Calcutta)"),
        "KDS": ("West Bengal", "East", "Kolkata Dock System"), "HDC": ("West Bengal", "East", "Haldia Dock Complex")}
    rows = []
    for p in ORDER + ["MBPA_JNPA"]:
        st, coast, other = info.get(p, ("", "", ""))
        pw = xw.loc[p] if p in xw.index else None
        rows.append(dict(port_id=p, port_name=NAME.get(p, "Mumbai + JNPA (PortWatch only)"), level=LEVEL.get(p, "PORTWATCH COMBINED"),
                         in_12_major_ports="Y" if p in PORTS12 else "N", parent_id="SMP" if p in ("KDS", "HDC") else "",
                         state=st, coast=coast, former_or_other_names=other,
                         portwatch_id=("port776" if p == "MBPA_JNPA" else (pw.portwatch_id if pw is not None else
                                       ("port207 + port442" if p == "SMP" else ""))),
                         portwatch_name=(pw.portwatch_name if pw is not None else ("Mumbai-Jawaharlal Nehru (Nhava Sheva)" if p == "MBPA_JNPA" else "")),
                         portwatch_mapping=(pw.mapping_note if pw is not None else
                                            {"SMP": "sum KDS + HDC PortWatch ports", "MBPA_JNPA": "compare with official MbPA + JNPA"}.get(p, "")),
                         note={"ALL_MAJOR": "printed total; never summed with port rows", "INDIA_ALL": "major + non-major, printed (BPS 3.1.1); cargo only",
                               "NON_MAJOR": "printed (BPS 3.1.1); cargo only"}.get(p, "")))
    table(wb, "06_PORT_DIMENSIONS", pd.DataFrame(rows), {"port_name": 32, "former_or_other_names": 36, "portwatch_name": 36, "portwatch_mapping": 50, "note": 40})


DQ_NEW = [
    ("DQ-018", "RAW_LABEL_ERROR", "all", "OPS_PBD_*", "2009-10..2020-21", "RAW v3 names the PBDT table '(hrs)', but editions up to FY2020-21 print it '(In Days)'.",
     "BPS FY2010-11 p150 header '(In Days)'; FY2021-22 p133 hours", "", "", "Unit read per edition; days x 24 -> hours in CLEAN v2.", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-019", "SOURCE_SUBSTITUTE", "all", "OPS_TRT_HRS, OPS_PBD_TOTAL_HRS, OPS_OUTPUT_PER_SHIP_BERTH_DAY", "2005-06..2008-09",
     "Main performance table exists only from the FY2010-11 edition (FY2009-10). FY2008-09 taken from the FY2009-10 edition summary tables (text); FY2005-06..2007-08 from the scanned editions' summary tables: machine OCR failed, so the tables were transcribed from page images (data/interim/bps_scan_transcribed.csv, PNGs in data/interim/bps_scan_png) and accepted only when two printings agree or the printed % change agrees.",
     "BPS FY2009-10 pp29-32 (Tables 10, 11, 13); 09_VALIDATION 'summary table = main table'", "", "", "Orange cells = scanned, verified. Port and non-port split, vessels sailed and idle time stay blank before FY2009-10.", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-020", "DEFINITION_BREAK", "all", "FIN_CAPITAL_EMPLOYED", "all", "Capital employed printed in 3 layouts; Kolkata combined (SMP) up to FY2011-12, docks after; big level jumps (ChPA 1319.56 in FY2016-17, 444.01 in FY2021-22).",
     "BPS capital employed tables (2.1.34/2.1.36)", "", "", "Use only with caution (capital-intensity side of Q6). Not a DEA input without checking.", "OPEN", "", "", ""),
    ("DQ-021", "FOOTNOTE_VALUE", "JNPA", "OPS_SHIPS_RORO_NO", "2005-06..2007-08", "Values printed with a footnote marker ('1932(d)') were blank in RAW v3.",
     "BPS FY2024-25 p198", "", "", "Number kept, marker noted in 11_LINEAGE_LONG.", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-022", "CALCULATED", "SMP", "many", "all", "Where BPS prints only KDS and HDC, SMP = KDS + HDC (additive), vessel-weighted mean (TRT, pre-berthing) or ratio of summed inputs (operating ratio, utilisation). Output per berth-day, idle time and berth occupancy: no SMP value (would need berth-days).",
     "09_VALIDATION 'vessel-weighted mean' method check", "", "", "Yellow cells with formula comments.", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-023", "MISSING_MARKER", "all", "OPS_CARGO_TOTAL, OPS_COMM_*, OPS_CONTAINER_*, OPS_SHIPS_*", "all", "BPS legend: '-' = Nil, '...' = Not Available. In the volume tables (3.2.2, 3.2.3, 3.2.6, 3.2.8) a printed '-' is stored as 0 with a cell note; '...' stays blank.", "BPS FY2019-20 ed. p8 'Abbreviations Used'", "-", "0", "Nil = zero tonnes / ships (e.g. Kamarajar containers before FY2015-16).", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-024", "DUPLICATE_SERIES", "all", "OPS_PBD_TOTAL_HRS", "all", "'Pre-berthing waiting time' (2.1.14) is the same figure as total pre-berthing detention (2.1.26).", "DPA FY2024-25: 68.78 h in both", "", "", "Kept once (OPS_PBD_TOTAL_HRS).", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-025", "COVERAGE_GAP", "MbPA, CoPA, KPL, ChPA, PPA", "OPS_COMM_*, OPS_SHIPS_*", "various", "Commodity and ship-type rows are not printed for some port-years.", "08 dictionary analysis_window", "", "", "Use analysis_window per metric.", "OPEN", "", "", ""),
    ("DQ-026", "NOMINAL_MONEY", "all", "FIN_*", "all", "No deflator in CLEAN v2 yet: all money is nominal.", "", "", "", "Add an official deflator (choose WPI or GDP deflator, FY basis) before Q5.", "OPEN", "", "", "Q024"),
    ("DQ-028", "SOURCE_CONFLICT", "many", "FIN_OPERATING_RATIO_PCT", "various", "Printed operating ratio (3.2.11) differs from operating expenditure / income (3.2.10) by > 0.6 points in 34 port-years (e.g. ChPA FY2015-16 printed 74.10, calc 103.75). Different definition or revision in the source.",
     "09_VALIDATION 'operating ratio = expenditure / income'", "", "", "Printed ratio kept. For analysis consider recomputing from 3.2.10 (calculated) and say so.", "OPEN", "", "", ""),
    ("DQ-029", "SOURCE_CONFLICT", "ALL_MAJOR", "FIN_NET_SURPLUS_BEFORE_TAX, FIN_OP_SURPLUS, 3.2.9 heads (FY2005-08), OPS_VESSELS_SAILED FY2010-11", "various", "Printed All-Major total does not equal the sum of the 12 ports (net surplus differs by up to Rs 601 cr, FY2018-19).",
     "09_VALIDATION '12 ports add up to printed All-Major total'", "", "", "Use the sum of ports (calculated) for system totals of these metrics, or quote the printed total with this caveat.", "OPEN", "", "", ""),
    ("DQ-030", "SOURCE_CONFLICT", "ALL_MAJOR", "OPS_COMM_*", "2009-10", "Commodity rows for All-Major FY2009-10 sum to 545.36 MT vs 561.09 MT total cargo.", "09_VALIDATION", "", "", "Check the 3.2.3 FY2009-10 ALL row against the PDF before using commodity shares for that year.", "OPEN", "", "", ""),
    ("DQ-031", "SOURCE_ERROR", "JNPA, MbPA", "CAP_T9_CAPACITY_MT", "2006-07", "FY2006-07 edition Table 9 prints JNPA capacity 50.65 and Mumbai 52.40, but the printed utilisation only fits them swapped (44.82/52.40 = 85.52%; 52.36/50.65 = 103.38%).",
     "BPS FY2006-07 p29 (scanned)", "50.65 / 52.40", "", "Both rows rejected (blank). Decide: swap, or leave blank.", "OPEN", "", "", ""),
    ("DQ-032", "PARSE_FIX", "all", "FIN_NET_SURPLUS_BEFORE_TAX", "2012-13, 2013-14", "Lines printing negatives as '(-)42.83' were dropped by the RAW parser; re-read from the page using the port order of the neighbouring rows.",
     "BPS FY2024-25 p209", "(-)42.83", "-42.83", "Recovered.", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-033", "COVERAGE_GAP", "several", "OPS_COMM_*, OPS_SHIPS_*", "various", "Rows where the PDF leaves a cell empty (no '-') cannot be placed into columns from text alone (RAW v3 Unaligned_Rows: 3.2.3 98 cells, 3.2.8 375 cells). Left blank.",
     "RAW v3 Unaligned_Rows", "", "", "Recoverable later from PDF column positions if a question needs it.", "OPEN", "", "", ""),
    ("DQ-034", "SOURCE_SUBSTITUTE", "all", "CAP_T9_*", "2005-06..2008-09", "Capacity for FY2005-06..2008-09 transcribed from the scanned editions' Table 9; each row accepted only if traffic/capacity = printed utilisation and traffic = BPS 3.2.2. FY2008-09 scan is blurry: digits confirmed by those two checks and by the ports summing to the printed total.",
     "data/interim/bps_scan_capacity.csv; BPS FY2005-06..2008-09 Table 9", "", "", "Orange cells.", "IMPLEMENTED", "Claude", "2026-11-29", ""),
    ("DQ-027", "SCOPE", "DPA", "annual reports", "<2012", "No Deendayal annual reports before 2012. Does not limit CLEAN v2: all core series come from BPS, which covers DPA every year.", "", "", "", "Annual reports stay a case-study layer.", "CLOSED", "Claude", "2026-11-29", ""),
]


def dq(wb):
    sys.path.insert(0, str(ROOT / "src"))
    from build_clean_v1 import DQ, DQ_COLS
    old = [list(r) for r in DQ]
    for r in old:
        if r[0] == "DQ-004":
            r[9], r[10], r[11], r[12] = "One unit per metric: hours (days x 24, documented per cell). Supersedes the 2026-11-27 'no conversion' rule.", "APPROVED", "Almas", "2026-11-29"
        if r[0] == "DQ-005":
            r[9], r[10] = "One row in hours; break stated in series_break. Do not compare levels across FY2019-20 without saying so.", "IMPLEMENTED (confirm)"
        if r[0] == "DQ-001":
            r[9] = "KDS, HDC kept as dock rows; SMP is the 12th authority (printed or calculated); include_in_sum = Y only for the 12 authorities."
    table(wb, "07_DATA_QUALITY", pd.DataFrame(old + [list(r) for r in DQ_NEW], columns=DQ_COLS),
          {"description": 70, "evidence": 40, "treatment": 60, "port_id": 22, "metric_code": 28})


def dictionary(wb, meta):
    rows = [dict(metric_code=m["code"], sheet=m["sheet"], metric_name=m["name"], unit=m["unit"], unit_as_printed=m["raw_unit"],
                 conversion=("days x 24 (editions <= FY2020-21)" if m["factor"] == "time" else ("none" if m["factor"] == 1 else f"x {m['factor']:g}")),
                 source_table="BPS " + m["table"].rstrip("*"), additive=("Y (ports add up)" if m["additive"] else "N (average / ratio)"),
                 smp_method={"SUM": "KDS + HDC", "WAVG": "vessel-weighted mean of KDS, HDC", "NONE": "not calculable"}.get(m["kol"], m["kol"].replace("RATIO:", "100 x ")),
                 value_basis=meta[m["code"]]["basis"], analysis_window=meta[m["code"]]["window"], definition=m["definition"], series_break=m["breaks"])
            for m in M]
    table(wb, "08_METRIC_DICTIONARY", pd.DataFrame(rows), {"metric_name": 40, "definition": 70, "series_break": 50, "smp_method": 30, "value_basis": 34})


def cleaning_log(wb, n_fn):  # noqa
    steps = [
        ("Source", "RAW v3 Master_Long (23,256 parsed cells) + BPS page text for 3 tables the parser did not read + 12 PortWatch daily files.", "RAW v3 unchanged (read only)"),
        ("Scope", "Kept the 12 major authorities, KDS/HDC docks, printed All-Major total; added NON_MAJOR and INDIA_ALL from BPS 3.1.1.", "06_PORT_DIMENSIONS"),
        ("Period", "Kept FY2005-06..FY2024-25 (20 FYs). Older years in the time-series tables dropped.", "column headers"),
        ("Exclusions", "Rows flagged as PDF printing errors (source_note) and unaligned parser rows not used.", "DQ-010..012"),
        ("Footnotes and Nil", f"Recovered {n_fn} values printed with footnote markers (e.g. '1932(d)'); printed '-' = Nil read as 0 in volume tables (BPS legend).", "DQ-021, DQ-023"),
        ("Edition choice", "Where an FY is printed in 2+ editions, the latest edition is used; every disagreement listed.", "09_VALIDATION"),
        ("Units", "Tonnage '000 t -> MT (/1000); days -> hours (x24, unit read per edition); '000 GRT -> million GRT.", "08 conversion column"),
        ("Older performance years", "FY2005-06..2008-09 TRT / pre-berthing / output per berth-day from BPS summary tables (text edition, or scanned editions transcribed and verified).", "DQ-019"),
        ("Missing extra tables", "Capital employed and all-India traffic (3.1.1) read from page text.", "DQ-020"),
        ("Kolkata", "SMP calculated from KDS + HDC where only docks are printed (sum / vessel-weighted / ratio).", "DQ-022"),
        ("Duplicates removed", "Pre-berthing waiting time (2.1.14) dropped as a copy of total pre-berthing detention.", "DQ-024"),
        ("PortWatch", "Daily rows kept as published; FY label added (Apr-Mar); port776 labelled MBPA_JNPA; FY totals in MT with full_fy flag.", "05, 05B"),
        ("Formatting", "One header style, ISO dates, FY columns FY2005-06..FY2024-25, number format per unit, frozen panes, filters.", "all sheets"),
        ("Validation", "Sum, identity, cross-edition, cross-table and method checks.", "09_VALIDATION"),
    ]
    table(wb, "10_CLEANING_LOG", pd.DataFrame(steps, columns=["step", "what was done", "where to check"]), {"what was done": 110, "where to check": 26})


if __name__ == "__main__":
    main()
