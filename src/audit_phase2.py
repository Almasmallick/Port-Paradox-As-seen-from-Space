"""Phase 2 audit of a RAW workbook (default v2; usage: audit_phase2.py <workbook in excel/> <out dir>) (READ-ONLY: the RAW workbook is never written).

Outputs (audit/): DATA_DICTIONARY.xlsx, DATA_QUALITY_AUDIT.xlsx, PORT_YEAR_COVERAGE.xlsx, _audit_summary.json
Nothing is repaired or imputed: every finding is a flag with location + evidence + suggested handling.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "excel" / (sys.argv[1] if len(sys.argv) > 1 else "PortParadox_RAW_data_v2.xlsx")
OUT = ROOT / (sys.argv[2] if len(sys.argv) > 2 else "audit")
OUT.mkdir(exist_ok=True)
FYS = [f"{y}-{str(y + 1)[-2:]}" for y in range(2005, 2025)]
PORTS = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "KDS", "HDC", "SMP"]

xl = pd.ExcelFile(RAW)
ML = xl.parse("Master_Long", dtype=str)
ML["value_num"] = pd.to_numeric(ML["value"], errors="coerce")
ML["aligned_b"] = ML["aligned"].str.lower() == "true"
ML["tid"] = ML["table"].str.split().str[0]
summary = {}

# ---------------------------------------------------------------- key metrics (selector -> long series)
def prev_fy(fy):
    y = int(fy[:4]) - 1
    return f"{y}-{str(y + 1)[-2:]}"


def series(tid, section=None, column=None):
    s = ML[(ML["tid"] == tid) & ML["aligned_b"]].copy()
    if section:
        s = s[s["section"].fillna("").str.contains(section, case=False, regex=True)]
    if column:
        s = s[s["column"].fillna("").str.fullmatch(column)]
    # per-edition two-year columns -> FY (same mapping as the workbook builder)
    m = s["column"].fillna("").str.match(r"(prev|cur)_")
    s.loc[m & s["column"].str.startswith("prev_"), "fy"] = s.loc[m & s["column"].str.startswith("prev_"), "edition"].map(prev_fy)
    s.loc[m & s["column"].str.startswith("cur_"), "fy"] = s.loc[m & s["column"].str.startswith("cur_"), "edition"]
    s.loc[s["column"] == "prev_year", "fy"] = s.loc[s["column"] == "prev_year", "edition"].map(prev_fy)
    s.loc[s["column"] == "cur_year", "fy"] = s.loc[s["column"] == "cur_year", "edition"]
    s.loc[s["fy"].isna() & s["tid"].isin(["CAPUTIL", "CAPACITY", "EMP"]), "fy"] = s["edition"]
    return s


KEY = {  # name: (layer, unit, tid, section regex, column regex)
    "Cargo traffic": ("1 Ops", "MT", "3.2.2", None, None),
    "Overseas cargo": ("1 Ops / 4", "'000 t", "3.2.4", None, "Overseas_total"),
    "Coastal cargo": ("1 Ops / 4", "'000 t", "3.2.4", None, "Coastal_total"),
    "Container tonnes": ("1 Ops", "'000 t", "3.2.6", "^TOTAL$", None),
    "Ships handled (no.)": ("1 Ops / 4", "number", "3.2.8", None, "Total_no"),
    "Turnaround time (TRT)": ("1 Ops", "days (old) / hours (new)", "PERF", "turn round", None),
    "Pre-berthing detention (PBDT)": ("1 Ops", "days (old) / hours (new)", "PERF", "pre-berthing", None),
    "Output per ship berth-day": ("1 Ops", "tonnes", "PERF", "output", None),
    "Idle time at berth %": ("1 Ops", "%", "PERF", "idle", None),
    "Vessels sailed": ("1 Ops / 4", "number", "PERF", "vessels sailed", None),
    # the workbook builder already renamed prev_/cur_ columns and set fy, so match the renamed column
    "PBDT port account": ("1 Ops", "hours", "PBDT", None, "port_ac"),
    "Berth occupancy": ("1 Ops", "%", "2.1.26", None, None),
    "Capacity (Table 9 style)": ("1 Ops / 3", "MT", "CAPUTIL", None, "capacity_MT"),
    "Capacity (series)": ("1 Ops / 3", "MT", "CAPSERIES", None, None),
    "Total revenue": ("2 Fin", "Rs crore nominal", "3.2.9", None, "Total_revenue"),
    "Total expenditure": ("2 Fin", "Rs crore nominal", "3.2.9", None, "Total_expenditure"),
    "Operating income": ("2 Fin", "Rs crore nominal", "3.2.10", "^Operating Income$", None),
    "Operating expenditure": ("2 Fin / 3", "Rs crore nominal", "3.2.10", "^Operating Expenditure$", None),
    "Operating surplus": ("2 Fin", "Rs crore nominal", "3.2.10", "^Operating Surplus$", None),
    "Net surplus before tax": ("2 Fin", "Rs crore nominal", "3.2.10", "Net Surplus", None),
    "Operating ratio": ("2 Fin", "%", "3.2.11", None, None),
    "Capital employed": ("2 Fin / 3", "Rs crore nominal", "CAPEMP", None, "value"),
    "Employment": ("3 DEA", "persons", "3.2.12", None, None),
}
KS = {}
for name, (layer, unit, tid, sec, col) in KEY.items():
    s = series(tid, sec, col)
    s = s[s["port_key"].isin(PORTS + ["ALL"]) & s["fy"].notna()]
    KS[name] = s

# ---------------------------------------------------------------- 1. DATA DICTIONARY
SHEETS = {
    "README": ("one line of notes", "research note", "builder", "-"),
    "Sources": ("one source document", "reference", "download logs", "-"),
    "Coverage": ("metric x FY (count of ports with a value)", "derived summary", "Master_Long", "count of ports"),
    "Intriguing": ("one flagged number", "research note / hypothesis", "src/intriguing.py", "mixed: reported vs calculated in 'type'"),
    "Validation": ("one check", "research note", "manual + scripted checks", "-"),
    "Port_<code>": ("metric x FY for one port (wide)", "derived view", "Master_Long, latest edition wins", "value as printed"),
    "By_Year": ("FY x port, metrics as columns (wide)", "derived view", "Master_Long, latest edition wins", "value as printed"),
    "PortWatch_FY": ("port x India FY", "derived (sum of daily)", "PortWatch API daily", "calls / tonnes"),
    "PortWatch_Monthly": ("port x calendar month", "derived (sum of daily)", "PortWatch API daily", "calls / tonnes"),
    "PortWatch_Web_Daily": ("port x day", "raw (as exported)", "PortWatch website chart export", "calls / tonnes"),
    "PortWatch_Web_FY": ("port x India FY", "derived (sum of daily; MAs excluded)", "PortWatch_Web_Daily", "calls / tonnes"),
    "PortWatch_Nowcast": ("calendar month (India)", "raw (as exported)", "PortWatch website chart export", "% (see nowcast PDF)"),
    "AnnualReport_Lines": ("one text line from an annual report containing a keyword + numbers", "raw candidate text (NOT structured data)", "text layer / OCR / font-decode", "as printed, mixed units"),
    "OCR_Pages": ("one OCR'd page", "raw text, unreliable", "Tesseract OCR", "-"),
    "Literature_Figures": ("one figure quoted from a paper/report", "secondary source, transcribed", "manual transcription", "as printed"),
    "Master_Long": ("one extracted cell: edition x page x table x port x FY x column", "RAW extraction (evidence layer)", "pdfplumber text + line parser", "value_raw as printed"),
    "Unaligned_Rows": ("one cell from a row whose value count != table columns", "RAW, position unknown", "parser", "as printed"),
}
COLS = {
    "edition": "BPS edition (FY of the publication) the value was read from",
    "pdf_page": "page number in the PDF file (not the printed page number)",
    "table": "table id + short name, e.g. '3.2.2 Port-wise cargo traffic (MT)'. PERF/PBDT/CAPEMP/EMP/CAPUTIL/CAPACITY/CAPSERIES are per-edition tables",
    "section": "sub-heading the row sat under: a port name (port-section tables) or an item, e.g. 'Operating Income', 'LOADED'",
    "port_key": "standard port code (see README); ALL = all-ports row as printed; SMP = Kolkata+Haldia combined",
    "port_label_raw": "port name exactly as printed (for checking the code assignment)",
    "fy": "Indian financial year YYYY-YY (April-March)",
    "column": "column of the printed table (or tok<i> if the row was unaligned)",
    "value_raw": "the text as printed: '-' nil, '…'/'�' not available, '(c)' footnote",
    "value": "value_raw converted to a number where possible (blank if not numeric)",
    "aligned": "True if the row printed exactly as many values as the table has columns",
    "port_order_source": "PERF only: how the port column order was established",
    "line_raw": "the full original text line, for verification",
    "metric": "table | item | column, units inside the table name",
    "source_editions": "BPS editions that supplied this row (wide sheets show the latest edition)",
    "pdf_pages": "pages the values came from",
    "portcalls": "PortWatch: number of port calls (vessel arrivals) that day (all types)",
    "portcalls_cargo": "PortWatch: port calls by cargo vessel types (excludes e.g. passenger/other)",
    "import": "PortWatch: estimated import volume, metric tonnes (modelled from AIS draught changes)",
    "export": "PortWatch: estimated export volume, metric tonnes (modelled)",
    "calls_total": "website export: sum of the 5 vessel-type call columns",
    "import_t_total": "website export: sum of 5 vessel-type import tonnage columns",
    "export_t_total": "website export: sum of 5 vessel-type export tonnage columns",
    "calls_7d_ma": "PortWatch-computed 7-day moving average (30-day for India): do not sum",
    "full_fy": "True if all days of the FY are present (>=365 days)",
    "days_covered": "number of daily records summed into the FY",
    "port_class": "major / non-major / national total",
    "ocr": "True if the text came from OCR (digits may be misread)",
    "font_decoded": "True if the PDF font was shifted +29 and decoded (Mormugao)",
    "keyword_group": "income / expenditure / surplus / cost_heads / capex / balance_sheet / operations / people",
    "numbers": "numbers found on the line (first 8), as printed",
}
rows = []
for s in xl.sheet_names:
    key = "Port_<code>" if s.startswith("Port_") else s
    g = SHEETS.get(key, ("?", "?", "?", "?"))
    d = xl.parse(s, nrows=0)
    rows.append({"sheet": s, "grain (one row = )": g[0], "data_type": g[1], "source / method": g[2], "value_units": g[3],
                 "n_rows": len(xl.parse(s, usecols=[0])), "n_cols": d.shape[1]})
sheets_df = pd.DataFrame(rows)
crow = []
for s in xl.sheet_names:
    d = xl.parse(s, nrows=2000)
    for c in d.columns:
        cs = str(c)
        if re.fullmatch(r"\d{4}-\d{2}", cs):
            meaning = f"value for financial year {cs} (April {cs[:4]} - March 20{cs[-2:]})"
        elif s == "By_Year" and "|" in cs:
            meaning = f"metric: {cs}"
        else:
            meaning = COLS.get(cs, COLS.get(re.sub(r"_(container|dry_bulk|general_cargo|roro|tanker|cargo)$", "", cs), ""))
            if not meaning and re.match(r"(portcalls|import|export|calls|import_t|export_t)_", cs):
                meaning = "PortWatch value for one vessel type (see prefix)"
        crow.append({"sheet": s, "column": cs, "meaning": meaning or "(self-explanatory / see README)",
                     "dtype_sample": str(d[c].dtype), "null_pct_first2000": round(d[c].isna().mean() * 100, 1),
                     "example": str(d[c].dropna().iloc[0])[:80] if d[c].notna().any() else ""})
cols_df = pd.DataFrame(crow)
cols_df = cols_df[~((cols_df["sheet"].str.startswith("Port_")) & (cols_df["sheet"] != "Port_VPA"))]  # identical layouts: document once
with pd.ExcelWriter(OUT / "DATA_DICTIONARY.xlsx") as w:
    pd.DataFrame({"note": [
        "Data dictionary for {RAW.name} (read-only audit, Phase 2).",
        "Sheets: what one row means, whether it is raw / derived / note, and where it comes from.",
        "Columns: meaning of each column. Port_<code> sheets share one layout, documented once under Port_VPA.",
        "Key_Metrics: the 23 metrics the research layers depend on, with units and the source table.",
        "data_type legend: RAW = as extracted from a document; derived = computed by the builder (sums, pivots); note = commentary or hypothesis.",
    ]}).to_excel(w, sheet_name="About", index=False)
    sheets_df.to_excel(w, sheet_name="Sheets", index=False)
    cols_df.to_excel(w, sheet_name="Columns", index=False)
    pd.DataFrame([{"metric": k, "layer": v[0], "unit": v[1], "source_table": v[2], "section_filter": v[3], "column_filter": v[4]}
                  for k, v in KEY.items()]).to_excel(w, sheet_name="Key_Metrics", index=False)

# ---------------------------------------------------------------- 2. QUALITY AUDIT
issues = []


def issue(cat, sev, sheet, metric, port, fy, desc, evidence, handling):
    issues.append({"id": f"Q{len(issues) + 1:03d}", "category": cat, "severity": sev, "sheet": sheet, "metric": metric,
                   "port": port, "fy": fy, "description": desc, "evidence": evidence, "suggested_handling (NOT applied)": handling})


# 2a duplicates in Master_Long (exact same edition/table/section/port/fy/column)
k = ["edition", "table", "section", "port_key", "fy", "column"]
NOTE = ML["source_note"].notna() if "source_note" in ML else pd.Series(False, index=ML.index)
base = ML[ML["aligned_b"] & ML["fy"].notna() & ~NOTE]
dups = base[base.duplicated(k, keep=False)].sort_values(k)
CAUSES = {  # root causes established by reading line_raw + pdf page for each duplicate group
    "3.2.6": ("'TOTAL' heading not recognised (parser skips headings shorter than 6 chars), so TOTAL rows were filed under UNLOADED. "
              "Port_* sheets show 'UNLOADED' = the TOTAL values (latest row wins); a true 'TOTAL' row is missing.", "Port_* rows '3.2.6 ... UNLOADED' and '... TOTAL'"),
    "3.2.10": ("Not a parser bug (checked 2026-11-27): the PDF itself prints two 2009-10 Operating Surplus rows on p209, neither = income - expenditure. Flagged via source_note in v3.",
               "Port_* row '3.2.10 ... Operating Surplus' for 2009-10"),
    "3.2.3": ("Not a parser bug (checked 2026-11-27): the PDF prints 2004-05 twice for Chennai on p185 (2005-06 missing). Flagged via source_note in v3.", "Port_ChPA commodity rows 2004-05"),
    "EMP": ("Table 2.1.32 (Dock Labour Board employment) sits on the same page as 2.1.31 and was parsed as 2.1.31 rows for the same ports.",
            "EMP rows in Master_Long (not used in wide sheets as a time series)"),
    "CAPUTIL": ("Wrapped port labels: a number line printed BEFORE its port name (e.g. 'Paradip') was credited to the previous port (KDS/SMP).",
                "Port_* rows 'CAPUTIL ...' for FY2022-23/2023-24 (KDS, SMP)"),
}
dup_rows = []
for tid, g in dups.groupby(dups["table"].str.split().str[0]):
    differ = g.groupby(k)["value_raw"].nunique().gt(1).sum()
    cause, affected = CAUSES.get(tid, ("unknown: inspect line_raw", "-"))
    dup_rows.append({"table": tid, "cells": len(g), "groups_with_different_values": int(differ)})
    issue("EXTRACTION ERROR (duplicate / mis-attributed rows)", "High" if differ else "Low", "Master_Long + wide sheets", g["table"].iloc[0],
          ", ".join(sorted(g["port_key"].dropna().unique())[:8]), f"{g['fy'].min()}..{g['fy'].max()}",
          f"{len(g)} cells in {differ} groups share edition/table/section/port/FY/column with DIFFERENT values. Root cause: {cause}",
          f"affected: {affected}; example line: {g['line_raw'].iloc[0][:90]}",
          "do NOT clean these by hand: fix the parser rule and regenerate RAW as v3 (v2 kept unchanged), then re-run this audit")

for (t, note), g in ML[NOTE].groupby(["table", "source_note"]):
    issue("SOURCE ERROR (printed in the PDF)", "High", "Master_Long (source_note)", t, ", ".join(sorted(g["port_key"].dropna().unique())[:8]) or "all",
          ", ".join(sorted(g["fy"].dropna().unique())), f"{len(g)} cells. {note}", g["line_raw"].iloc[0][:90],
          "kept as printed in Master_Long, left out of Port_*/By_Year/Coverage; decide in cleaning (exclude, or confirm from another edition) and log it")

# 2b cross-edition revisions: same port/FY/metric, different value in two editions
rev = []
for name, s in KS.items():
    g = s.groupby(["port_key", "fy"])
    for (p, fy), x in g:
        if x["edition"].nunique() > 1 and x["value_num"].nunique() > 1:
            v = x.sort_values("edition")
            rev.append({"metric": name, "port": p, "fy": fy, "editions": ", ".join(v["edition"]),
                        "values": ", ".join(v["value_raw"]), "max_rel_diff": float((v["value_num"].max() - v["value_num"].min()) / max(1e-9, abs(v["value_num"]).max()))})
rev = pd.DataFrame(rev)
if not rev.empty:
    big = rev[rev["max_rel_diff"] > 0.05]
    for (m,), g in big.groupby(["metric"]):
        issue("Inconsistent across editions", "Medium", "Master_Long", m, ", ".join(sorted(g["port"].unique())[:8]),
              f"{len(g)} port-years", "Same port & FY printed with values >5% apart in different BPS editions (provisional vs revised, or definition change)",
              "; ".join(f"{r.port} {r.fy}: {r.values}" for r in g.head(4).itertuples()),
              "use the latest edition (revised) consistently and document it; check unit labels for these rows")

# 2c unaligned rows
un = ML[~ML["aligned_b"]]
for (t,), g in un.groupby(["table"]):
    issue("Unaligned records", "Medium", "Unaligned_Rows", t, ", ".join(sorted(g["port_key"].dropna().unique())[:6]),
          f"{g['fy'].dropna().min() if g['fy'].notna().any() else '-'}..{g['fy'].dropna().max() if g['fy'].notna().any() else '-'}",
          f"{len(g)} cells from rows that printed a different number of values than the table has columns",
          g["line_raw"].iloc[0][:120], "map tokens to columns by hand from the PDF page, or exclude; NOT in wide sheets")

# 2d port identifiers: labels per port_key, missing keys
lab = ML.groupby("port_key")["port_label_raw"].apply(lambda s: sorted(set(s.dropna()))[:6]).to_dict()
issue("Port identifiers", "Medium", "Master_Long / all", "port naming", "DPA, VOCPA, KPL, SMP", "all",
      "Ports renamed during the window: Kandla->Deendayal (2017), Tuticorin->V.O.Chidambaranar (2011), Ennore->Kamarajar (2014), Kolkata Port Trust->SMP (2020); Trust->Authority (2021). Codes are unified in port_key; port_label_raw keeps the printed name.",
      "; ".join(f"{k}: {v[:3]}" for k, v in lab.items() if k in ("DPA", "VOCPA", "KPL", "SMP")), "always join on port_key, never on names")
issue("Port identifiers / double counting", "High", "Port_SMP, Port_KDS, Port_HDC", "Kolkata", "SMP / KDS / HDC", "all",
      "Kolkata is reported three ways: combined SMP (3.2.2, 3.2.3, 3.2.4), separate KDS & HDC (3.2.6, 3.2.8, 3.2.9-3.2.12, PERF), and both in some tables. Summing KDS+HDC+SMP double counts.",
      "Port_SMP has only combined tables; Port_KDS/HDC have the split tables", "choose ONE unit of analysis per question: SMP (combined) or KDS+HDC (split)")
issue("Port identifiers / aggregation", "High", "PortWatch_*", "port776", "MbPA + JNPA", "all",
      "PortWatch merges Mumbai and JNPA into one port; official data reports them separately.", "port776 = 'Mumbai-Jawaharlal Nehru (Nhava Sheva)'",
      "compare PortWatch with official MbPA+JNPA summed; never with JNPA alone")
allrow = KS["Cargo traffic"]
a = allrow[allrow["port_key"] == "ALL"].set_index("fy")["value_num"]
sm = allrow[allrow["port_key"].isin(["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "SMP"])].groupby("fy")["value_num"].sum()
diff = (sm - a).dropna()
bad = diff[diff.abs() > 0.5]
issue("Totals check", "Low" if bad.empty else "Medium", "Port_ALL", "Cargo traffic (3.2.2)", "ALL", "1991-92..2024-25",
      "Does the printed All-ports total equal the sum of the 12 ports?", f"max abs gap {diff.abs().max():.2f} MT; years with gap>0.5 MT: {list(bad.index)[:6]}",
      "rounding gaps are normal; large gaps = a port missing or double counted")
summary["total_check_max_gap_MT"] = float(diff.abs().max())

# 2e FY format
badfy = ML["fy"].dropna()[~ML["fy"].dropna().str.fullmatch(r"\d{4}-\d{2}")]
issue("FY format", "Low" if badfy.empty else "Medium", "Master_Long", "fy", "-", "-", "All FY values use YYYY-YY",
      f"{len(badfy)} non-conforming values" + (f": {badfy.unique()[:5]}" if len(badfy) else ""), "none needed" if badfy.empty else "normalise in staging")
seq = [int(f[:4]) + 1 == int("20" + f[-2:]) if int(f[:4]) >= 2000 else True for f in ML["fy"].dropna().unique()]
issue("FY format", "Low", "Master_Long", "fy", "-", "-", "Second half of every FY = first year + 1", f"{sum(1 for x in seq if not x)} bad FY strings", "-")
issue("FY vs calendar", "High", "PortWatch_Monthly, PortWatch_Web_Daily", "dates", "all", "2018-19, 2025-26",
      "PortWatch is calendar-daily; official stats are April-March. FY2018-19 has only Jan-Mar 2019 (90 days); FY2025-26 has Apr-Nov 20 2026.",
      "full_fy=False for both", "compare only FY2019-20 .. FY2024-25 (6 full years)")

# 2f units and definitions
perf = ML[(ML["tid"] == "PERF") & ML["aligned_b"]]
unit_by_ed = perf.groupby("edition")["section"].apply(lambda s: "days" if s.str.contains(r"\(days\)", case=False).any() else ("hours" if s.str.contains("hour", case=False).any() else "?")).to_dict()
days_eds = [e for e, u in unit_by_ed.items() if u == "days"]
issue("Mixed units / definition change", "High", "Port_* / Master_Long (PERF)", "TRT, PBDT", "all",
      f"editions {days_eds[0] if days_eds else '?'}..{days_eds[-1] if days_eds else '?'} in days; later in hours",
      "Turnaround time and pre-berthing detention switch from DAYS to HOURS between editions; TRT definition also revised ('pilot boarding to pilot de-boarding').",
      json.dumps(unit_by_ed), "convert days x24 in staging AND keep a definition-break flag; never plot the raw series")
summary["perf_unit_by_edition"] = unit_by_ed
issue("Mixed units", "Medium", "Port_* / By_Year", "traffic", "all", "all",
      "Cargo is in million tonnes in 3.2.2 but '000 tonnes in 3.2.3/3.2.4/3.2.6.", "3.2.2 VPA 2024-25 = 82.62 MT; 3.2.3 Total = 82623 ('000 t)", "standardise to one unit in staging")
issue("Mixed units / labels", "Medium", "Master_Long (2.1.36 not parsed) / Intriguing", "per-tonne parameters", "all", "2022-23..2024-25",
      "BPS Table 2.1.36 is labelled 'Rs. in crores' but values are rupees per tonne.", "BPS FY2024-25 p156", "treat as Rs/tonne; cite the label error")
issue("Nominal money", "High", "3.2.9, 3.2.10, CAPEMP", "all Rs figures", "all", "2005-06..2024-25",
      "All rupee values are nominal (current prices). 20 years of inflation (WPI roughly doubled) inflate growth.", "-",
      "deflate with a stated index (WPI or GDP deflator) before any growth or per-tonne comparison")
issue("Definition differences", "High", "Employment (3.2.12 vs 2.1.31)", "Employment", "VPA, KDS", "2024-25",
      "Two headcounts in the same edition: VPA 2272 (3.2.12) vs 1841 (2.1.31); KDS 1320 vs 1268. Definitions (casual, DLB, cargo-handling workers) differ.",
      "BPS FY2024-25 p211 vs p152", "pick one table for the whole panel (3.2.12 is the time series) and document why")
issue("Definition differences", "High", "PERF / PBDT", "PBDT", "DPA, PPA, MoPA", "2024-25",
      "Total PBDT includes waiting not on port account (cargo/shipper side): DPA 68.8 h total vs 8.3 h port a/c; PPA 39.9 vs 1.4.",
      "BPS FY2024-25 Table 2.1.24", "use port-account PBDT for 'port efficiency', total PBDT for 'user experience'; state which")
issue("Definition differences", "Medium", "Coverage / Port_*", "Capacity", "all", "all",
      "Capacity appears in three forms: Table 9 (CAPUTIL, chapter text, per edition), the 2018-19..2024-25 series (CAPSERIES), and 'Cap./Util.' blocks (CAPACITY). Values can differ (revisions, rated vs effective capacity).",
      "see Coverage rows CAPUTIL / CAPSERIES / CAPACITY", "pick one capacity source per period; compare overlaps before choosing")

# 2g zeros, negatives
z = []
for name, s in KS.items():
    for p, g in s[s["port_key"].isin(PORTS)].sort_values("fy").drop_duplicates(["port_key", "fy"], keep="last").groupby("port_key"):
        v = g.set_index("fy")["value_num"]
        for fy, val in v.items():
            if val == 0 and (v.drop(fy) > 0).sum() >= 3:
                z.append({"metric": name, "port": p, "fy": fy, "value": val, "kind": "zero among non-zero years"})
            if val < 0 and name not in ("Operating surplus", "Net surplus before tax"):
                z.append({"metric": name, "port": p, "fy": fy, "value": val, "kind": "negative"})
z = pd.DataFrame(z)
if not z.empty:
    for (m, kind), g in z.groupby(["metric", "kind"]):
        issue("Unexpected zeros / negatives", "Medium", "Port_* / Master_Long", m, ", ".join(sorted(g["port"].unique())),
              ", ".join(sorted(g["fy"].unique())[:6]), kind, "; ".join(f"{r.port} {r.fy}={r.value}" for r in g.head(5).itertuples()),
              "check the PDF page: real zero (e.g. KPL employment ~96, DPA containers 2014-15) or blank printed as 0")

# 2h outliers: year-on-year jumps
out = []
for name, s in KS.items():
    if name in ("Operating surplus", "Net surplus before tax", "Capital employed"):
        continue
    for p, g in s[s["port_key"].isin(PORTS)].sort_values("edition").drop_duplicates(["port_key", "fy"], keep="last").groupby("port_key"):
        v = g.set_index("fy")["value_num"].sort_index()
        v = v[v.index.isin(FYS)]
        r = (v / v.shift(1)).replace([np.inf, -np.inf], np.nan)
        for fy, ratio in r.items():
            if ratio == ratio and (ratio > 2.0 or ratio < 0.5) and v.shift(1)[fy] > 0:
                out.append({"metric": name, "port": p, "fy": fy, "prev": v.shift(1)[fy], "value": v[fy], "ratio": round(ratio, 2)})
out = pd.DataFrame(out)
summary["n_yoy_outliers"] = len(out)
if not out.empty:
    for m, g in out.groupby("metric"):
        issue("Implausible outliers (YoY x2 or /2)", "Medium", "Port_*", m, ", ".join(sorted(g["port"].unique())[:8]),
              ", ".join(sorted(g["fy"].unique())[:6]), f"{len(g)} year-on-year jumps beyond x2 or /2",
              "; ".join(f"{r.port} {r.fy}: {r.prev}->{r.value}" for r in g.head(4).itertuples()),
              "verify on the PDF page; real events (COVID 2020-21, iron-ore ban 2012-13 Mormugao, unit change days->hours) vs extraction error")

# 2i OCR / extraction-method risks
issue("OCR-related", "High", "OCR_Pages", "PERF, employment 2004-05..2008-09", "all", "2004-05..2008-09",
      "Scanned BPS editions FY2005-06..2008-09 and FY2018-19 have no text layer; OCR digits are garbled.", "e.g. '4288304. 4172,—«««3929 7B S574'",
      "excluded from data; if needed, transcribe by hand from the PDF page and mark source=manual")
issue("OCR-related", "Medium", "AnnualReport_Lines", "all", "ChPA, KPL, NMPA, PPA", "2022-23..2024-25",
      "These annual reports are scanned; lines come from OCR (ocr=True). Chennai cross-checked 8/8 vs BPS, others not yet.",
      f"{int((xl.parse('AnnualReport_Lines')['ocr'] == True).sum())} OCR lines", "verify any figure against the PDF before use")
issue("Extraction method", "Medium", "AnnualReport_Lines", "all", "all", "latest year only",
      "Keyword lines are NOT structured data: a line may hold current and previous year, lakhs or crores, sub-totals.", "2,823 lines", "use only to locate figures; build a small hand-checked finance table if Layer 2 needs annual-report detail")
if not ML[ML["tid"].eq("CAPSERIES") & ML["port_key"].notna() & ~ML["port_key"].eq("ALL")].shape[0]:
  issue("EXTRACTION GAP", "Medium", "Master_Long (CAPSERIES)", "Capacity series 2018-19..2024-25", "all ports", "2018-19..2024-25",
      "Only the 'Authority Total' row of BPS FY2024-25 Table 1.6 was parsed; the port rows (serial-numbered, wrapped labels) were missed.",
      "7 cells, port_key blank", "fix the label-row parser for Table 1.6 and regenerate RAW v3")
issue("Mixed units / definition change", "High", "Port_* (PERF rows)", "TRT, PBDT (and all-ports averages)", "all", "FY<=2019-20 vs FY>=2020-21",
      "In the wide sheets (latest edition wins) the PERF series switches unit INSIDE one row: FY2009-10..2019-20 come from editions printing DAYS, FY2020-21 onward from editions printing HOURS. Proof: FY2020-21 TRT = 2.75 (2020-21 edition, days) vs 66.00 (2021-22 edition, hours) for VPA.",
      "Edition_Revisions sheet: 2.75 x 24 = 66.00", "convert the day-based years x24 and flag the TRT definition change; a raw plot would show a fake 24x jump")
issue("Coverage gap", "High", "-", "Berths (number / length)", "all", "all",
      "Berth counts are not in the workbook (BPS Table 1.4/1.7 not parsed). Needed as a DEA input.", "BPS FY2024-25 Table 1.7 p69 (2021-2025 only)", "extract Table 1.7/1.4 from each edition or drop berths as an input")
issue("Coverage gap", "High", "-", "Employment", "all", "2005-06..2015-16",
      "Employment parsed only FY2016-17..2024-25 (Table 3.2.12). Older years: scanned time series / dataful 20764 (login).", "Coverage sheet", "restrict any labour-based DEA to FY2016-17+, or obtain dataful 20764")
issue("Literature as data", "Low", "Literature_Figures", "all", "-", "-", "Figures transcribed from secondary sources (papers, CRISIL, IBEF).", "RIS VPA 69.30 vs BPS 69.03", "context only; never mix with primary BPS series")

aud = pd.DataFrame(issues)
with pd.ExcelWriter(OUT / "DATA_QUALITY_AUDIT.xlsx") as w:
    pd.DataFrame({"note": [
        f"Phase 2 data quality audit of {RAW.name}. The RAW workbook was NOT modified.",
        "Issues: one row per finding, with severity (High = could change a conclusion; Medium = must be handled in cleaning; Low = document only).",
        "'suggested_handling' is advice for the cleaning phase. Nothing was repaired, deleted or imputed.",
        "Detail sheets hold the evidence rows behind the summary issues.",
    ]}).to_excel(w, sheet_name="About", index=False)
    aud.to_excel(w, sheet_name="Issues", index=False)
    if not rev.empty:
        rev.sort_values("max_rel_diff", ascending=False).to_excel(w, sheet_name="Edition_Revisions", index=False)
    if not out.empty:
        out.to_excel(w, sheet_name="YoY_Outliers", index=False)
    if not z.empty:
        z.to_excel(w, sheet_name="Zeros_Negatives", index=False)
    dups.to_excel(w, sheet_name="Duplicates", index=False)
    un.groupby(["table", "edition"]).size().reset_index(name="cells").to_excel(w, sheet_name="Unaligned_Summary", index=False)
    pd.DataFrame([{"port_key": k, "printed_labels": " | ".join(v)} for k, v in lab.items()]).to_excel(w, sheet_name="Port_Labels", index=False)
summary["n_issues"] = len(aud)
summary["issues_by_severity"] = aud["severity"].value_counts().to_dict()
summary["n_revisions_gt5pct"] = int((rev["max_rel_diff"] > 0.05).sum()) if not rev.empty else 0

# ---------------------------------------------------------------- 3. COVERAGE
mat_rows, summ = [], []
for name, s in KS.items():
    s = s[s["port_key"].isin(PORTS)].drop_duplicates(["port_key", "fy"])
    have = s.assign(v=1).pivot_table(index="port_key", columns="fy", values="v", aggfunc="max")
    for p in PORTS:
        row = {"metric": name, "layer": KEY[name][0], "port": p}
        for fy in FYS:
            row[fy] = int(have.loc[p, fy]) if p in have.index and fy in have.columns and have.loc[p, fy] == have.loc[p, fy] else 0
        yrs = [fy for fy in FYS if row[fy]]
        run, best = 0, 0
        for fy in FYS:
            run = run + 1 if row[fy] else 0
            best = max(best, run)
        row["years_present"], row["longest_consecutive"] = len(yrs), best
        row["first"], row["last"] = (yrs[0], yrs[-1]) if yrs else ("", "")
        mat_rows.append(row)
mat = pd.DataFrame(mat_rows)
for name, g in mat.groupby("metric", sort=False):
    g12 = g[g["port"].isin(["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA"])]
    kol = g[g["port"].isin(["KDS", "HDC", "SMP"])]
    summ.append({"metric": name, "layer": KEY[name][0], "unit": KEY[name][1], "source_table": KEY[name][2],
                 "kolkata_reported_as": ", ".join(kol[kol["years_present"] > 0]["port"]),
                 "ports_with_>=10_consecutive_FY (of 11 non-Kolkata)": int((g12["longest_consecutive"] >= 10).sum()),
                 "ports_with_all_20_FY": int((g12["years_present"] == 20).sum()),
                 "FY_range_common_to_all_11": next((f"{FYS[i]}..{FYS[j]}" for i in range(20) for j in range(19, i - 1, -1)
                                                   if all(g12[FYS[i:j + 1]].min() == 1)), "none"),
                 "verdict_10yr_panel": "YES" if (g12["longest_consecutive"] >= 10).sum() >= 11 else ("PARTIAL" if (g12["longest_consecutive"] >= 10).sum() > 0 else "NO")})
summ = pd.DataFrame(summ)
excl = pd.DataFrame([
    {"comparison": "Any TRT / PBDT trend", "exclude_or_adjust": "editions reporting days (convert) + flag TRT definition change", "why": "unit + definition break"},
    {"comparison": "PortWatch vs official", "exclude_or_adjust": "FY2018-19 and FY2025-26", "why": "partial years (90 days / 234 days)"},
    {"comparison": "Growth trends 2019-22", "exclude_or_adjust": "mark FY2020-21 (COVID) as shock year, do not drop", "why": "structural shock, not error"},
    {"comparison": "Mormugao trends", "exclude_or_adjust": "flag FY2012-13..2015-16", "why": "Goa iron-ore mining ban (cargo collapse 39 -> 12 MT)"},
    {"comparison": "Employment-based productivity", "exclude_or_adjust": "before FY2016-17", "why": "no parsed employment"},
    {"comparison": "Financial growth", "exclude_or_adjust": "none, but deflate", "why": "nominal rupees"},
    {"comparison": "Kolkata", "exclude_or_adjust": "never mix SMP with KDS/HDC in one series", "why": "double counting"},
    {"comparison": "Performance indicators 2005-06..2008-09", "exclude_or_adjust": "exclude (not available)", "why": "scanned editions"},
])
with pd.ExcelWriter(OUT / "PORT_YEAR_COVERAGE.xlsx") as w:
    pd.DataFrame({"note": [
        "Port x FY availability (1 = a value exists, 0 = missing) for the 23 key metrics, FY2005-06..FY2024-25.",
        "Summary: per metric, how many of the 11 non-Kolkata ports have >=10 consecutive years, and the FY range common to all of them.",
        "Kolkata appears as SMP (combined) or KDS + HDC (split) depending on the table: see 'kolkata_reported_as'.",
        "Exclusions: which years to exclude or adjust for specific comparisons.",
        "Availability != reliability: see DATA_QUALITY_AUDIT.xlsx for unit breaks and revisions.",
    ]}).to_excel(w, sheet_name="About", index=False)
    summ.to_excel(w, sheet_name="Summary", index=False)
    mat.to_excel(w, sheet_name="Matrix", index=False)
    excl.to_excel(w, sheet_name="Exclusions", index=False)
summary["coverage"] = summ[["metric", "ports_with_>=10_consecutive_FY (of 11 non-Kolkata)", "FY_range_common_to_all_11", "verdict_10yr_panel"]].to_dict("records")

# ---------------------------------------------------------------- 4. PortWatch checks (for the methodology review)
pw = {}
api = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "data/raw/portwatch").glob("daily_port*.csv"))])
api["date"] = pd.to_datetime(api["date"]).dt.date
pw["api_rows"] = len(api)
pw["api_dup_dates"] = int(api.duplicated(["portid", "date"]).sum())
types = ["container", "dry_bulk", "general_cargo", "roro", "tanker"]
api["sum_types"] = api[[f"portcalls_{t}" for t in types]].sum(axis=1)
pw["portcalls_eq_sum_types_pct"] = round(float((api["sum_types"] == api["portcalls"]).mean() * 100), 2)
pw["portcalls_cargo_eq_sum_types_pct"] = round(float((api["sum_types"] == api["portcalls_cargo"]).mean() * 100), 2)
pw["import_eq_sum_types_pct"] = round(float((api[[f"import_{t}" for t in types]].sum(axis=1).round() == api["import"].round()).mean() * 100), 2)
zero = api.assign(z=api["portcalls"] == 0).groupby("portname")["z"].mean().round(3).to_dict()
pw["share_zero_call_days"] = zero
# longest run of zero-call days per port (possible AIS gaps)
runs = {}
for p, g in api.sort_values("date").groupby("portname"):
    r = best = 0
    for v in g["portcalls"]:
        r = r + 1 if v == 0 else 0
        best = max(best, r)
    runs[p] = best
pw["longest_zero_call_run_days"] = runs
web = pd.read_csv(ROOT / "data/interim/portwatch_web_daily.csv", parse_dates=["date"])
web["date"] = web["date"].dt.date
xw = pd.read_csv(ROOT / "data/clean/port_crosswalk.csv")
name2pid = {"ChPA": "port235", "CoPA": "port583", "HDC": "port442", "DPA": "port540", "KDS": "port207", "MoPA": "port709",
            "MbPA+JNPA": "port776", "NMPA": "port811", "PPA": "port883", "VOCPA": "port1331", "VPA": "port1367"}
eq = {}
for k, pid in name2pid.items():
    a = api[api["portid"] == pid].set_index("date")
    w = web[web["port_key"] == k].set_index("date")
    j = a.join(w, how="inner")
    # web export rounds each vessel-type column, so totals differ by a few tonnes: compare within 5 t
    di, de = (j["import"] - j["import_t_total"]).abs(), (j["export"] - j["export_t_total"]).abs()
    eq[k] = {"days": len(j), "calls_equal_pct": round(float((j["sum_types"] == j["calls_total"]).mean() * 100), 2),
             "import_within_5t_pct": round(float((di <= 5).mean() * 100), 2), "import_max_abs_diff_t": float(di.max()),
             "export_within_5t_pct": round(float((de <= 5).mean() * 100), 2), "export_max_abs_diff_t": float(de.max())}
pw["api_vs_web"] = eq
# FY comparison vs official
api["dt"] = pd.to_datetime(api["date"])
api["fy"] = api["dt"].map(lambda t: f"{t.year if t.month >= 4 else t.year - 1}-{str((t.year if t.month >= 4 else t.year - 1) + 1)[-2:]}")
pid2keys = xw.groupby("portwatch_id")["port_key"].apply(list).to_dict()
agg = api.groupby(["portid", "fy"]).agg(calls=("portcalls", "sum"), cargo_calls=("portcalls_cargo", "sum"),
                                        imp=("import", "sum"), exp=("export", "sum"), days=("date", "count")).reset_index()
off_ships = KS["Ships handled (no.)"].sort_values("edition").drop_duplicates(["port_key", "fy"], keep="last").set_index(["port_key", "fy"])["value_num"]
off_sail = KS["Vessels sailed"].sort_values("edition").drop_duplicates(["port_key", "fy"], keep="last").set_index(["port_key", "fy"])["value_num"]
off_ovs = KS["Overseas cargo"].sort_values("edition").drop_duplicates(["port_key", "fy"], keep="last").set_index(["port_key", "fy"])["value_num"]
off_tot = KS["Cargo traffic"].sort_values("edition").drop_duplicates(["port_key", "fy"], keep="last").set_index(["port_key", "fy"])["value_num"]
cmp_rows = []
for r in agg[agg["days"] >= 365].itertuples():
    keys = pid2keys.get(r.portid, [])
    def osum(ser, ks):
        vals = [ser.get((k, r.fy), np.nan) for k in ks]
        return np.nan if any(v != v for v in vals) else float(sum(vals))
    ks_ovs = ["SMP"] if set(keys) & {"KDS", "HDC"} else keys  # 3.2.4 reports Kolkata combined only
    cmp_rows.append({"portwatch_id": r.portid, "port_keys": "+".join(keys), "fy": r.fy, "pw_calls": r.calls, "pw_cargo_calls": r.cargo_calls,
                     "official_ships_handled": osum(off_ships, keys), "official_vessels_sailed": osum(off_sail, keys),
                     "pw_trade_t_000": round((r.imp + r.exp) / 1000), "official_overseas_t_000": osum(off_ovs, ks_ovs),
                     "official_total_cargo_t_000": osum(off_tot, ["SMP"] if set(keys) & {"KDS", "HDC"} else keys) * 1000,
                     "note": "Kolkata: PortWatch KDS/HDC separately, official overseas only as SMP combined" if set(keys) & {"KDS", "HDC"} else ""})
cmpdf = pd.DataFrame(cmp_rows)
cmpdf["calls_vs_ships_ratio"] = (cmpdf["pw_calls"] / cmpdf["official_ships_handled"]).round(2)
cmpdf["calls_vs_sailed_ratio"] = (cmpdf["pw_calls"] / cmpdf["official_vessels_sailed"]).round(2)
cmpdf["trade_vs_overseas_ratio"] = (cmpdf["pw_trade_t_000"] / cmpdf["official_overseas_t_000"]).round(2)
cmpdf.to_csv(OUT / "_portwatch_vs_official_FY.csv", index=False)
pw["ratio_median_by_port"] = cmpdf.groupby("port_keys")[["calls_vs_ships_ratio", "calls_vs_sailed_ratio", "trade_vs_overseas_ratio"]].median().round(2).to_dict("index")
summary["portwatch"] = pw

# ---------------------------------------------------------------- 5. DEA candidate variables
dea = []
cands = {"Employment": "input (labour)", "Capacity (Table 9 style)": "input (infrastructure)", "Capacity (series)": "input (infrastructure)",
         "Operating expenditure": "input (cost)", "Capital employed": "input (capital)", "Cargo traffic": "output",
         "Container tonnes": "output", "Ships handled (no.)": "output", "Operating income": "output (financial)",
         "Turnaround time (TRT)": "undesirable output / input-like", "Output per ship berth-day": "ratio (not for DEA)"}
for name, role in cands.items():
    g = mat[(mat["metric"] == name) & mat["port"].isin(["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA"])]
    full = [fy for fy in FYS if g[fy].min() == 1]
    dea.append({"variable": name, "role": role, "FY_with_all_11_ports": f"{full[0]}..{full[-1]} ({len(full)} yrs)" if full else "none",
                "kolkata_as": ", ".join(mat[(mat["metric"] == name) & mat["port"].isin(["KDS", "HDC", "SMP"]) & (mat["years_present"] > 0)]["port"])})
summary["dea_candidates"] = dea
emp = KS["Employment"].drop_duplicates(["port_key", "fy"]).pivot(index="port_key", columns="fy", values="value_num")
summary["employment_2024_25"] = emp["2024-25"].dropna().to_dict() if "2024-25" in emp.columns else {}
(OUT / "_audit_summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: summary[k] for k in ("n_issues", "issues_by_severity", "n_revisions_gt5pct", "n_yoy_outliers", "total_check_max_gap_MT")}, default=str))
