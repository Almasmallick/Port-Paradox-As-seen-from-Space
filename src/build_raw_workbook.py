"""Assemble the RAW workbook: excel/PortParadox_RAW_data.xlsx

Inputs : data/interim/bps_long.csv (src/parse_bps.py), data/interim/ar_lines.csv (src/extract_ar_lines.py),
         data/raw/portwatch/daily_*.csv, data/clean/port_crosswalk.csv, docs/intriguing_numbers.csv
Nothing is cleaned or converted. Where the same port-FY-metric appears in several BPS editions, the wide
sheets show the LATEST edition (usually the revised figure); every edition's value stays in Master_Long.
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

# characters Excel's XML cannot store (control chars, lone surrogates from garbled Hindi fonts)
_XML_BAD = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f￾￿\ud800-\udfff]")


def xml_safe(df):
    out = df.copy()
    for c in out.columns:
        if out[c].dtype == object:
            out[c] = out[c].map(lambda v: _XML_BAD.sub("", v) if isinstance(v, str) else v)
    return out

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "excel" / "PortParadox_RAW_data.xlsx"
WINDOW = [f"{y}-{str(y + 1)[-2:]}" for y in range(2005, 2025)]  # FY2005-06 .. FY2024-25 (20 years)
PORTS = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "SMP", "KDS", "HDC", "ALL"]
PORT_NAMES = {"DPA": "Deendayal (Kandla)", "MbPA": "Mumbai", "JNPA": "Jawaharlal Nehru", "MoPA": "Mormugao",
              "NMPA": "New Mangalore", "CoPA": "Cochin", "VOCPA": "V.O. Chidambaranar (Tuticorin)", "ChPA": "Chennai",
              "KPL": "Kamarajar (Ennore)", "VPA": "Visakhapatnam", "PPA": "Paradip",
              "SMP": "Syama Prasad Mookerjee (Kolkata, KDS+HDC combined)", "KDS": "Kolkata Dock System",
              "HDC": "Haldia Dock Complex", "ALL": "All major ports (as printed)"}


def prev_fy(fy):
    y = int(fy[:4]) - 1
    return f"{y}-{str(y + 1)[-2:]}"


def bps():
    df = pd.read_csv(ROOT / "data" / "interim" / "bps_long.csv", dtype=str)
    df["aligned"] = df["aligned"] == "True"
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    # per-edition two-year columns -> fiscal year
    for prefix, fn in (("prev_", prev_fy), ("cur_", lambda e: e)):
        m = df["column"].fillna("").str.startswith(prefix)
        df.loc[m, "fy"] = df.loc[m, "edition"].map(fn)
        df.loc[m, "column"] = df.loc[m, "column"].str[len(prefix):]
    m = df["column"].isin(["prev_year", "cur_year"])
    df.loc[m & (df["column"] == "prev_year"), "fy"] = df.loc[m & (df["column"] == "prev_year"), "edition"].map(prev_fy)
    df.loc[m & (df["column"] == "cur_year"), "fy"] = df.loc[m & (df["column"] == "cur_year"), "edition"]
    df.loc[m, "column"] = "value"
    m = df["fy"].isna() & df["table"].str.startswith(("EMP", "CAPACITY"))
    df.loc[m, "fy"] = df.loc[m, "edition"]
    df["table_id"] = df["table"].str.split().str[0]
    # section is an item header (e.g. "Operating Income") only when it isn't the port name itself
    item = df["section"].where(df["section"] != df["port_label_raw"]).fillna("")
    col = df["column"].where(df["column"] != df["port_key"], "value")  # port-column tables: column IS the port
    df["metric"] = df["table"] + " | " + (item + " | ").where(item != "", "") + col.fillna("")
    return df


def portwatch():
    xw = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv")
    pid2key = xw.groupby("portwatch_id")["port_key"].apply(lambda s: "+".join(s)).to_dict()
    d = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "data" / "raw" / "portwatch").glob("daily_port*.csv"))])
    d["date"] = pd.to_datetime(d["date"])
    d["port_key"] = d["portid"].map(pid2key)
    d["fy"] = d["date"].apply(lambda t: f"{t.year if t.month >= 4 else t.year - 1}-{str((t.year if t.month >= 4 else t.year - 1) + 1)[-2:]}")
    d["month"] = d["date"].dt.to_period("M").astype(str)
    num = [c for c in d.columns if c.startswith(("portcalls", "import", "export"))]
    fy = d.groupby(["port_key", "portname", "fy"])[num].sum().reset_index()
    days = d.groupby(["port_key", "fy"])["date"].agg(["min", "max", "count"]).reset_index()
    fy = fy.merge(days, on=["port_key", "fy"])
    fy["full_fy"] = fy["count"] >= 365
    fy = fy.rename(columns={"min": "first_day", "max": "last_day", "count": "days_covered"})
    mo = d.groupby(["port_key", "portname", "month"])[num].sum().reset_index()
    return fy, mo


def wide_for_port(df, key):
    s = df[(df["port_key"] == key) & df["aligned"] & df["source_note"].isna() &df["fy"].notna()].copy()
    s = s.sort_values("edition").drop_duplicates(["metric", "fy"], keep="last")
    if s.empty:
        return pd.DataFrame()
    w = s.pivot(index="metric", columns="fy", values="value_raw")
    cols = sorted(w.columns, key=lambda f: int(f[:4]))
    w = w[cols]
    src = s.groupby("metric").agg(source_editions=("edition", lambda e: ", ".join(sorted(set(e)))),
                                  pdf_pages=("pdf_page", lambda p: ", ".join(sorted(set(p), key=int)[:6])))
    w = w.join(src)
    order = ["source_editions", "pdf_pages"] + [c for c in cols if c in WINDOW] + [c for c in cols if c not in WINDOW]
    return w[order].reset_index()


def coverage(df):
    s = df[df["aligned"] & df["source_note"].isna() &df["fy"].notna() & df["port_key"].isin(PORTS[:-1])]
    s = s.sort_values("edition").drop_duplicates(["metric", "port_key", "fy"], keep="last")
    c = s.pivot_table(index="metric", columns="fy", values="port_key", aggfunc="nunique", fill_value=0)
    return c[[f for f in WINDOW if f in c.columns]].reset_index()


def by_year(df):
    s = df[df["aligned"] & df["source_note"].isna() &df["fy"].isin(WINDOW) & df["port_key"].notna()]
    s = s.sort_values("edition").drop_duplicates(["metric", "port_key", "fy"], keep="last")
    w = s.pivot_table(index=["fy", "port_key"], columns="metric", values="value_raw", aggfunc="first")
    return w.reset_index().sort_values(["fy", "port_key"])


def readme(fy_pw):
    return pd.DataFrame({"README": [
        "THE PORT PARADOX: RAW DATA WORKBOOK (uncleaned on purpose: cleaning is Almas's job)",
        "",
        "Window: FY2005-06 to FY2024-25 (20 years) where the source allows; earlier years kept when printed.",
        "Main source: MoPSW 'Basic Port Statistics of India' (BPS). Time series from the FY2024-25 edition; two-year tables from every readable edition.",
        "BPS editions FY2005-06, 06-07, 07-08, 08-09 and 18-19 are scanned images (no text layer), so they were not parsed. FY2009-10 is only partly readable.",
        "Each later edition repeats the previous year, which back-fills most gaps (e.g. FY2018-19 comes from the FY2019-20 edition).",
        "COVERAGE: traffic, commodity, overseas/coastal, containers, ships, revenue/expenditure, operating income/expenditure/surplus and operating ratio cover the full 20 years (time series in the FY2024-25 edition).",
        "GAPS: port performance indicators (TRT, PBDT, OSBD, idle %) cover FY2009-10 to FY2024-25 (16 years); FY2005-06 to 2008-09 exist only in scanned editions (see OCR_Pages for page locations; OCR digits are unreliable).",
        "GAPS: employment by port is parsed for FY2016-17 to 2024-25 only. Older years: scanned time-series pages (OCR_Pages) or dataful.in dataset 20764 (needs a free login).",
        "GAPS: capacity: Table 9 'capacity utilisation' FY2009-10 onward + capacity series FY2018-19 to 2024-25. Capital employed and PBDT port/non-port split: newer editions only.",
        "Annual reports: one recent report per port. Chennai, Kamarajar, New Mangalore (FY22-23 accounts) and Paradip are scanned (OCR, flagged ocr=True). Mormugao's PDF font is shifted +29 code points and was decoded (font_decoded=True).",
        "Excel-illegal control characters were stripped from text cells so the file opens without repair; no values were changed.",
        "Same port-FY-metric in several editions: wide sheets show the LATEST edition (revised figure). Master_Long keeps every edition's value.",
        "aligned=False rows: a line printed a different number of values than the table has columns (blank cells). Those values sit in Unaligned_Rows with tok<i> labels, NOT in the wide sheets.",
        "source_note (Master_Long): the PDF itself prints an impossible value (e.g. a year printed twice). Those values are kept as printed in Master_Long, but left OUT of Port_*, By_Year and Coverage, so the cell is blank there. Deciding how to treat them is a cleaning decision.",
        "Values are as printed (value_raw); '-' = nil, '�' or 'N.A.' = not available. Units are in each metric name; mixed units (MT vs '000 t, Rs crore vs Rs) are NOT converted.",
        "PortWatch (IMF): daily satellite-AIS port calls + estimated import/export tonnes, summed to India FY (Apr-Mar). full_fy=False means a partial year (FY2018-19 and FY2025-26).",
        "PortWatch port776 = Mumbai + JNPA combined (shown as MbPA+JNPA).",
        "PortWatch_Web_*: website chart exports Almas downloaded (15 ports + India total). The 11 major-port folders match the API data 100% day by day (see Validation). New here: non-major ports Mundra, Kakinada, Vizhinjam, Port Blair (prefix NM_), India all-ports totals (IND_ALL), PortWatch's own moving averages (7-day for ports, 30-day for India; NOT summed in the FY sheet), and the monthly trade nowcast (definition: Research/port vessel data/Trade Nowcast _ PortWatch.pdf). Kamarajar has no web export; use the API sheets.",
        "AnnualReport_Lines: keyword lines from each port's own annual accounts/report, with page numbers. Read them, don't trust them blindly: layouts vary by port.",
        "Intriguing: numbers worth a second look, each with its source. Hypotheses, not findings.",
        "",
        "Sheets: README | Sources | Coverage | Intriguing | Validation | Port_<code> (one per port) | By_Year | PortWatch_FY | PortWatch_Monthly | PortWatch_Web_Daily | PortWatch_Web_FY | PortWatch_Nowcast | AnnualReport_Lines | OCR_Pages | Literature_Figures | Master_Long | Unaligned_Rows",
        "Validation: 35 checks run while building (page-vs-parse, cross-table, cross-document). Bugs caught are listed too.",
        "Port codes: " + "; ".join(f"{k} = {v}" for k, v in PORT_NAMES.items()),
        "Rebuild: python -I src/parse_bps.py ; python -I src/extract_ar_lines.py ; python -I src/build_raw_workbook.py",
    ]})


def sources():
    rows = []
    for f, kind in ((ROOT / "data/raw/ministry/bps/_links.txt", "MoPSW Basic Port Statistics"),
                    (ROOT / "data/raw/annual_reports/_links.txt", "Port annual accounts/report"),
                    (ROOT / "data/raw/annual_reports/_links2.txt", "Port administration report")):
        if f.exists():
            for line in f.read_text(encoding="utf-8").splitlines():
                if "|" in line:
                    a, b = [x.strip() for x in line.split("|", 1)]
                    rows.append({"source_type": kind, "document": a, "url": b})
    rows.append({"source_type": "IMF PortWatch (website export)", "document": "data/raw/portwatch_web/ (15 port folders + India + trade nowcast; downloaded by Almas)",
                 "url": "https://portwatch.imf.org (port and country pages, chart download)"})
    rows.append({"source_type": "IMF PortWatch", "document": "Daily_Ports_Data FeatureServer (12 port IDs)",
                 "url": "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0"})
    return pd.DataFrame(rows)


def main():
    global OUT
    if len(sys.argv) > 1:  # alternate output name, e.g. when the main file is open (locked) in Excel
        OUT = ROOT / "excel" / sys.argv[1]
    df = bps()
    fy_pw, mo_pw = portwatch()
    ar = pd.read_csv(ROOT / "data" / "interim" / "ar_lines.csv", dtype=str)
    intr = ROOT / "docs" / "intriguing_numbers.csv"
    OUT.parent.mkdir(exist_ok=True)
    with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
        readme(fy_pw).to_excel(xw, sheet_name="README", index=False)
        sources().to_excel(xw, sheet_name="Sources", index=False)
        coverage(df).to_excel(xw, sheet_name="Coverage", index=False)
        if intr.exists():
            pd.read_csv(intr).to_excel(xw, sheet_name="Intriguing", index=False)
        val = ROOT / "docs" / "validation_checks.csv"
        if val.exists():
            pd.read_csv(val).to_excel(xw, sheet_name="Validation", index=False)
        for k in PORTS:
            w = wide_for_port(df, k)
            if not w.empty:
                w.to_excel(xw, sheet_name=f"Port_{k}", index=False)
        by_year(df).to_excel(xw, sheet_name="By_Year", index=False)
        fy_pw.to_excel(xw, sheet_name="PortWatch_FY", index=False)
        mo_pw.to_excel(xw, sheet_name="PortWatch_Monthly", index=False)
        web = ROOT / "data" / "interim" / "portwatch_web_daily.csv"
        if web.exists():
            wd = pd.read_csv(web, parse_dates=["date"])
            wd.to_excel(xw, sheet_name="PortWatch_Web_Daily", index=False)
            wd["fy"] = wd["date"].map(lambda t: f"{t.year if t.month >= 4 else t.year - 1}-{str((t.year if t.month >= 4 else t.year - 1) + 1)[-2:]}")
            flows = [c for c in wd.columns if c.startswith(("calls_", "import_t_", "export_t_")) and "_ma" not in c]  # MAs don't sum
            wf = wd.groupby(["port_key", "portwatch_name", "port_class", "fy"])[flows].sum()
            wf["days_covered"] = wd.groupby(["port_key", "portwatch_name", "port_class", "fy"])["date"].count()
            wf["full_fy"] = wf["days_covered"] >= 365
            wf.reset_index().to_excel(xw, sheet_name="PortWatch_Web_FY", index=False)
            pd.read_csv(ROOT / "data" / "interim" / "portwatch_web_nowcast.csv").to_excel(xw, sheet_name="PortWatch_Nowcast", index=False)
        xml_safe(ar).to_excel(xw, sheet_name="AnnualReport_Lines", index=False)
        ocr = [dict(json.loads(l), file=f.stem) for f in sorted((ROOT / "data" / "interim" / "ocr").glob("*.jsonl"))
               for l in f.open(encoding="utf-8")]
        if ocr:
            o = pd.DataFrame(ocr)[["file", "page", "text"]]
            o.insert(0, "WARNING", "OCR of low-quality scan: digits are unreliable. Use only to locate the page, then read the PDF.")
            xml_safe(o).to_excel(xw, sheet_name="OCR_Pages", index=False)
        lit = ROOT / "data" / "raw" / "literature_figures.csv"
        if lit.exists():
            pd.read_csv(lit).to_excel(xw, sheet_name="Literature_Figures", index=False)
        xml_safe(df.drop(columns=["metric"])).to_excel(xw, sheet_name="Master_Long", index=False)
        xml_safe(df[~df["aligned"]]).to_excel(xw, sheet_name="Unaligned_Rows", index=False)
        for ws in xw.book.worksheets:
            ws.freeze_panes = "B2"
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(60, max(10, len(str(col[0].value or "")) + 2))
    print(f"wrote {OUT}  ({OUT.stat().st_size / 1e6:.1f} MB)")
    print("sheets:", [ws for ws in pd.ExcelFile(OUT).sheet_names])


if __name__ == "__main__":
    main()
