"""Simple CLEAN workbook: only values printed in the public BPS reports, re-checked against the original PDF page.

Usage:  python -I src/build_clean_simple.py
Input : excel/PortParadox_RAW_data_v4.xlsx (lineage), data/raw/ministry/bps/*.pdf (originals), data/raw/portwatch/
Output: excel/PortParadox_CLEAN_v4.xlsx  +  audit/clean_v4_audit.csv (one row per value: PASS / FAIL / EXCLUDED)

Rules (Almas 2026-11-29):
- no created data: calculated values (Kolkata sums/averages, ratios) and values typed from scanned PDFs are excluded
- allowed: unit conversion only (days x 24 -> hours, '000 t / 1000 -> MT)
- one window per sheet (15, 10 or 5 FYs ending FY2024-25); a metric is kept only if all 12 ports have it in every FY
- Kolkata: SMP row where BPS prints SMP; otherwise the two printed dock rows (KDS, HDC) inside the SMP block
- layout: Port | Metric (unit) | FY columns; one block per port, blank row between ports
"""
import sys
from pathlib import Path

import pandas as pd
import pypdfium2 as pdfium
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from parse_bps import port_of  # noqa: E402

SRC = ROOT / "excel" / "PortParadox_RAW_data_v4.xlsx"
OUT = ROOT / "excel" / "PortParadox_CLEAN_v4.xlsx"
AUD = ROOT / "audit" / "clean_v4_audit.csv"
PDF = ROOT / "data" / "raw" / "ministry" / "bps"


def window(n):
    return [f"FY{y}-{str(y + 1)[2:]}" for y in range(2025 - n, 2025)]


PORTS = [("DPA", "Deendayal (Kandla)"), ("MbPA", "Mumbai"), ("JNPA", "Jawaharlal Nehru"), ("MoPA", "Mormugao"),
         ("NMPA", "New Mangalore"), ("CoPA", "Cochin"), ("VOCPA", "V.O. Chidambaranar (Tuticorin)"), ("ChPA", "Chennai"),
         ("KPL", "Kamarajar (Ennore)"), ("VPA", "Visakhapatnam"), ("PPA", "Paradip"), ("SMP", "Syama Prasad Mookerjee (Kolkata)")]
NAME = dict(PORTS) | {"KDS": "Kolkata Dock System", "HDC": "Haldia Dock Complex", "ALL_MAJOR": "All major ports",
                      "INDIA_ALL": "All Indian ports (major + non-major)", "MBPA_JNPA": "Mumbai + JNPA (one PortWatch port)"}
LABEL = {p: f"{p}: {n}" for p, n in NAME.items()} | {"ALL_MAJOR": "ALL: All major ports", "INDIA_ALL": "INDIA: All Indian ports (major + non-major)"}

# sheet -> (years, candidate metrics: code, label, number format, decimals)
SHEETS = {
    "01_OPERATIONS": (15, [("OPS_CARGO_TOTAL", "Cargo handled (MT)", "0.00", 2),
                           ("OPS_CARGO_OVERSEAS_TOTAL", "Overseas cargo (MT)", "0.00", 2),
                           ("OPS_CARGO_COASTAL_TOTAL", "Coastal cargo (MT)", "0.00", 2),
                           ("OPS_CONTAINER_TOTAL", "Container cargo (MT)", "0.000", 3),
                           ("OPS_VESSELS_SAILED", "Ship calls: vessels sailed (no.)", "#,##0", 0),
                           ("OPS_TRT_HRS", "Turnaround time (hours)", "0.00", 2),
                           ("OPS_PBD_TOTAL_HRS", "Pre-berthing wait, total (hours)", "0.00", 2),
                           ("OPS_PBD_PORT_HRS", "Pre-berthing wait, port account (hours)", "0.00", 2),
                           ("OPS_OUTPUT_PER_SHIP_BERTH_DAY", "Output per ship-berth-day (tonnes)", "#,##0", 0),
                           ("OPS_IDLE_AT_BERTH_PCT", "Idle time at berth (%)", "0.0", 1),
                           ("OPS_BERTH_OCCUPANCY_PCT", "Berth occupancy (%)", "0.00", 2)]),
    "02_FINANCE": (15, [("FIN_OP_INCOME", "Operating income (Rs crore)", "#,##0.00", 2),
                        ("FIN_OP_EXPENDITURE", "Operating expenditure (Rs crore)", "#,##0.00", 2),
                        ("FIN_OP_SURPLUS", "Operating surplus (Rs crore)", "#,##0.00", 2),
                        ("FIN_NET_SURPLUS_BEFORE_TAX", "Net surplus before tax (Rs crore)", "#,##0.00", 2),
                        ("FIN_OPERATING_RATIO_PCT", "Operating ratio (%)", "0.00", 2),
                        ("FIN_REV_TOTAL", "Total revenue (Rs crore)", "#,##0.00", 2),
                        ("FIN_EXP_TOTAL", "Total expenditure (Rs crore)", "#,##0.00", 2),
                        ("FIN_CAPITAL_EMPLOYED", "Capital employed (Rs crore)", "#,##0.00", 2)]),
    "03_CAPACITY": (5, [("CAP_SERIES_CAPACITY_MT", "Capacity (MT)", "0.00", 2)]),
    "04_EMPLOYMENT": (5, [("EMP_TOTAL", "Employees (no.)", "#,##0", 0)]),
}
PURPOSE = [("00_README", "Sheet guide, period, units"),
           ("01_OPERATIONS", "Cargo, turnaround, waiting, ship calls"),
           ("02_FINANCE", "Income, expenditure, surplus, ratios"),
           ("03_CAPACITY", "Capacity and utilisation"),
           ("04_EMPLOYMENT", "Employment indicators"),
           ("05_PORTWATCH", "Daily satellite-derived observations"),
           ("06_PORT_DIMENSIONS", "Port names, codes and mapping"),
           ("07_DATA_QUALITY", "Exceptions and validation results")]
HEAD = (Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E78"))


# ------------------------------------------------------------------ audit against the original PDF page
_pdf = {}


def page_lines(edition, page):
    key = (edition, page)
    if key not in _pdf:
        doc = pdfium.PdfDocument(PDF / f"BPS_FY{edition}.pdf")
        txt = doc[int(page) - 1].get_textpage().get_text_range()
        # keep each token as printed AND its de-doubled form ('11331199..5566' -> '1319.56'); '3322' stays a candidate too
        _pdf[key] = [[x for t in ln.replace("(-) ", "-").replace("(-)", "-").replace(",", "").split() for x in {t, undouble(t)}]
                     for ln in txt.splitlines()]
    return _pdf[key]


def num(tok):
    try:
        return round(float(tok), 6)
    except ValueError:
        return None


def undouble(tok):
    return tok[::2] if len(tok) > 1 and len(tok) % 2 == 0 and tok[::2] == tok[1::2] else tok


def audit(r):
    """PASS if the printed string is a token on the cited page, on a line that also names the FY or the port."""
    if r.basis not in ("reported", "reported (unit converted)"):
        return "EXCLUDED: " + r.basis
    printed = str(r.value_as_printed).replace(",", "").replace("(-)", "-").strip()
    fy = r.fy[2:]
    lines = page_lines(r.edition, r.pdf_page)
    target = num(printed.split("(")[0])
    for i, toks in enumerate(lines):
        if printed in toks or (target is not None and target in {num(t) for t in toks}):
            line = " ".join(toks)
            # port names often wrap onto 1-3 lines above the numbers ('V.O.' / 'Chidambaranar Port' / 'Authority' / '74.0 ...')
            who = {port_of(" ".join(" ".join(t) for t in lines[j:i + 1])) for j in range(i, max(-1, i - 4), -1)}
            if fy in line or r.port_id in who or ("ALL" in who and r.port_id == "ALL_MAJOR"):
                return "PASS"
    return "FAIL: printed value not found on the cited page"


# ------------------------------------------------------------------ helpers
def header(ws, cols, widths):
    ws.append(cols)
    for i, c in enumerate(ws[1], 1):
        c.font, c.fill = HEAD
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = widths[min(i, len(widths)) - 1]


def complete(v, code, fys):
    """All 11 ports + Kolkata (SMP, or both docks) have a value in every FY."""
    ok = lambda p: all((p, code, fy) in v for fy in fys)
    return all(ok(p) for p, _ in PORTS[:-1]) and (ok("SMP") or (ok("KDS") and ok("HDC")))


def main():
    lin = pd.read_excel(SRC, sheet_name="11_LINEAGE_LONG", dtype={"value_as_printed": str, "edition": str})
    lin["edition"] = lin.edition.fillna("")
    lin["check"] = [audit(r) for r in lin.itertuples()]
    AUD.parent.mkdir(exist_ok=True)
    lin.to_csv(AUD, index=False)
    ok = lin[lin.check == "PASS"]
    v = {(r.port_id, r.metric_code, r.fy): r.value for r in ok.itertuples()}
    print(lin.check.str.split(":").str[0].value_counts().to_string())

    wb = Workbook()
    readme = wb.active
    readme.title = "00_README"
    kept, dropped = [], []

    for sname, (n, metrics) in SHEETS.items():
        fys = window(n)
        use = [m for m in metrics if complete(v, m[0], fys)]
        kept += [(sname, m[1], f"{fys[0]}..{fys[-1]} ({n} years)") for m in use]
        dropped += [(sname, m[1]) for m in metrics if m not in use]
        ws = wb.create_sheet(sname)
        header(ws, ["Port", "Metric"] + fys, [34, 52] + [10])
        ws.freeze_panes = "C2"
        blocks = [(p, [p]) for p, _ in PORTS[:-1]] + [("SMP", ["SMP", "KDS", "HDC"]), ("ALL_MAJOR", ["ALL_MAJOR"]), ("INDIA_ALL", ["INDIA_ALL"])]
        first = True
        for block, members in blocks:
            rows = []
            for code, label, fmt, dec in use:
                for p in members:
                    if p in ("KDS", "HDC") and all(("SMP", code, fy) in v for fy in fys):
                        continue  # SMP printed: docks not needed
                    vals = [v.get((p, code, fy)) for fy in fys]
                    if all(x is None for x in vals) or (p in ("ALL_MAJOR", "INDIA_ALL") and any(x is None for x in vals)):
                        continue
                    if p == "SMP" and any(x is None for x in vals):
                        continue
                    rows.append((label + (f" - {NAME[p]}" if p in ("KDS", "HDC") else ""), fmt, dec, vals))
            if not rows:
                continue
            if not first:
                ws.append([])
            first = False
            for label, fmt, dec, vals in rows:
                ws.append([LABEL[block], label] + [None if x is None else round(float(x), dec) for x in vals])
                ws.cell(ws.max_row, 1).font = Font(bold=True)
                for j in range(3, 3 + len(fys)):
                    ws.cell(ws.max_row, j).number_format = fmt

    # PortWatch: complete financial years inside the 5-year window
    pw = pd.read_excel(SRC, sheet_name="05_PORTWATCH")
    pw = pw[pw.fy.isin([f[2:] for f in window(5)])]
    pwd = pd.DataFrame({"Date": pd.to_datetime(pw.date).dt.date, "FY": "FY" + pw.fy, "Port": [LABEL[p] for p in pw.port_id],
                        "Port calls": pw.calls_all, "Container calls": pw.calls_container, "Dry bulk calls": pw.calls_dry_bulk,
                        "General cargo calls": pw.calls_general_cargo, "Ro-Ro calls": pw.calls_roro, "Tanker calls": pw.calls_tanker,
                        "Imports (tonnes)": pw.import_total_t, "Exports (tonnes)": pw.export_total_t})
    ws = wb.create_sheet("05_PORTWATCH")
    header(ws, list(pwd.columns), [12, 11, 40, 11, 11, 11, 11, 11, 11, 15, 15])
    ws.freeze_panes = "D2"
    for r in pwd.itertuples(index=False):
        ws.append(list(r))
    for (c,) in ws.iter_rows(min_row=2, min_col=1, max_col=1):
        c.number_format = "yyyy-mm-dd"
    for row in ws.iter_rows(min_row=2, min_col=10, max_col=11):
        for c in row:
            c.number_format = "#,##0"
    ws.auto_filter.ref = ws.dimensions

    dim = pd.read_excel(SRC, sheet_name="06_PORT_DIMENSIONS")
    ws = wb.create_sheet("06_PORT_DIMENSIONS")
    header(ws, ["Port", "Former / other name", "State", "Coast", "PortWatch ID", "PortWatch name", "Note"], [40, 34, 15, 8, 18, 36, 50])
    ws.freeze_panes = "B2"
    for r in dim[dim.port_id != "NON_MAJOR"].itertuples():
        ws.append([LABEL.get(r.port_id, r.port_id), r.former_or_other_names, r.state, r.coast, r.portwatch_id,
                   r.portwatch_name, r.portwatch_mapping if isinstance(r.portwatch_mapping, str) else r.note])

    used = ok[ok.metric_code.isin([m[0] for s in SHEETS.values() for m in s[1]])]
    n_used = sum(1 for s, (n, ms) in SHEETS.items() for m in ms if (s, m[1]) not in dropped
                 for p in list(NAME) for fy in window(n) if (p, m[0], fy) in v)
    ws = wb.create_sheet("07_DATA_QUALITY")
    header(ws, ["Topic", "What it means for the data"], [24, 120])
    dq = [
        ("Audit", f"Every value was looked up again in the original BPS PDF (shipmin.gov.in) on its cited page. "
                  f"Kept only values found there: {int((lin.check == 'PASS').sum()):,} passed, {int(lin.check.str.startswith('FAIL').sum())} not found (removed). "
                  "Line-by-line results: audit/clean_v4_audit.csv."),
        ("Not included", "No calculated values (no Kolkata totals made from the docks, no per-tonne ratios) and no values typed from scanned "
                         "(image-only) PDFs of FY2005-06..2008-09."),
        ("Period", "Operations and finance FY2010-11..FY2024-25 (15 years). Capacity, employment and PortWatch FY2020-21..FY2024-25 (5 years): "
                   "the longest period in which all 12 ports have published data."),
        ("Unit changes", "Turnaround and waiting time were printed in days up to the FY2020-21 edition and in hours after: days x 24 = hours. "
                         "Container cargo printed in '000 tonnes: / 1000 = MT."),
        ("Turnaround definition", "From FY2019-20 BPS measures turnaround from pilot boarding to pilot de-boarding (footnote '#'). Years before "
                                  "and after are not strictly comparable."),
        ("Kolkata (SMP)", "Where BPS prints only the two docks (Kolkata Dock System, Haldia Dock Complex), the SMP block shows both dock rows."),
        ("Printed '-'", "BPS legend: '-' = Nil. Shown as 0."),
        ("Operating ratio", "Printed by BPS. In some port-years it differs from expenditure / income (e.g. Chennai FY2015-16). Kept as printed."),
        ("All-major totals", "ALL rows are BPS printed totals. Some finance totals do not equal the sum of the 12 ports; kept as printed."),
        ("Capacity", "Table 1.6 year-wise capacity series (one series, latest edition). The other series (Table 9) prints the previous year's "
                     "capacity in the FY2020-21 and FY2022-23 editions, so it is not used. Utilisation = cargo / capacity, to be calculated in analysis."),
        ("Money", "Rs crore, nominal (not adjusted for inflation)."),
        ("PortWatch", "IMF PortWatch daily estimates (satellite/AIS). Calendar dates; FY = April-March. Mumbai and JNPA are one PortWatch port. "
                      "Volumes are international trade only (no coastal)."),
    ] + [("Dropped metric", f"{s}: {lab} - not published for all 12 ports in every year of the period.") for s, lab in dropped]
    for row in dq:
        ws.append(row)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    header(readme, ["Sheet", "Purpose"], [26, 90])
    for row in PURPOSE:
        readme.append(row)
    readme.append([])
    for row in [("Period", "Operations, finance: FY2010-11..FY2024-25 (15 years). Capacity, employment, PortWatch: FY2020-21..FY2024-25 (5 years)."),
                ("Ports", "12 major port authorities; ALL = printed total of major ports; INDIA = printed total of all Indian ports (cargo)."),
                ("Units", "MT = million tonnes. Time in hours. Money in Rs crore (nominal)."),
                ("Source", "MoPSW Basic Port Statistics of India (annual PDFs, shipmin.gov.in) and IMF PortWatch. Page references: RAW v4."),
                ("", ""), ("Metric", "Years")] + [(lab, yrs) for _, lab, yrs in kept]:
        readme.append(row)
    for row in readme.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    wb.save(OUT)
    print("kept:", [k[1] for k in kept])
    print("dropped:", dropped)
    print("values shown:", n_used, "| wrote", OUT)


if __name__ == "__main__":
    main()
