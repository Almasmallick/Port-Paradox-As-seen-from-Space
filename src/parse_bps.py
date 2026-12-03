"""Parse MoPSW Basic Port Statistics (BPS) page text into a long raw table.

Input : data/interim/bps_text/BPS_FY<yyyy-yy>.jsonl  (from src/dump_pdf_text.py)
Output: data/interim/bps_long.csv  one row per extracted cell, with provenance:
        edition, pdf_page, table, section, port_key, port_label_raw, fy, column, value_raw, value, aligned, line_raw

RAW by design: no unit conversion, no gap filling. Rows whose token count does not match the
table's column list are kept with aligned=False and column="tok<i>" so nothing is silently misplaced.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TXT = ROOT / "data" / "interim" / "bps_text"
OUT = ROOT / "data" / "interim" / "bps_long.csv"

FY = r"(?:19|20)\d{2}\s*-\s*\d{2}"
# value tokens: numbers (optionally with a footnote like "102(d)"), bare footnotes "(c)",
# any single symbol used as a blank marker ("-", "…", "�"), N.A., Neg.
NUM = r"-?\d[\d,]*\.?\d*(?:\([a-z*#]\))?|\([a-z*#]\)|[^\w\s]|N\.?A\.?|Neg\.?"
NUM_RE = re.compile(rf"^(?:{NUM})$")
FY_RE = re.compile(rf"({FY})")

# order matters: specific before generic
ALIASES = [
    # a label naming BOTH docks is the combined authority ("SMPA (Kolkata DS/Haldia DC)")
    ("SMP", r"(?:kolkata|kds).{0,20}(?:haldia|hdc)|(?:haldia|hdc).{0,20}(?:kolkata|kds)"),
    ("KDS", r"kolkata\s*dock|\bkds\b|kolkata\s*d\.?\s*s|\(i\)\s*(?:smp\s*)?kolkata"),
    ("HDC", r"haldia"),
    ("SMP", r"\bsmp\b|syama|shyama|kolkata"),
    ("PPA", r"paradip"),
    ("VPA", r"visakha|vishakha|vizag"),
    ("KPL", r"kamarajar|ennore"),
    ("ChPA", r"chennai|madras"),
    ("VOCPA", r"chidamb|tuticorin|v\.\s*o\.?"),
    ("CoPA", r"cochin|kochi"),
    ("NMPA", r"mangalore"),
    ("MoPA", r"mormugao|mormugoa|marmugao|murmugao"),
    ("JNPA", r"nehru|jnpt|jnpa|j\.\s*l\."),
    ("MbPA", r"mumbai|bombay"),
    ("DPA", r"deendayal|kandla"),
    ("ALL", r"all\s*(?:major\s*)?ports|^total|grand\s*total|all\s*dlbs"),
]


def port_of(text: str):
    t = text.lower()
    for key, pat in ALIASES:
        if re.search(pat, t):
            return key
    return None


def to_num(tok: str):
    t = tok.replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


def split_line(line: str):
    """-> (label_text, [numeric tokens]) where numeric tokens are the trailing run of number-like tokens."""
    toks = line.split()
    i = len(toks)
    while i > 0 and NUM_RE.match(toks[i - 1]):
        i -= 1
    return " ".join(toks[:i]), toks[i:]


def load(edition: str):
    f = TXT / f"BPS_FY{edition}.jsonl"
    return [json.loads(l) for l in f.open(encoding="utf-8")] if f.exists() else []


def find_pages(pages, title_pat, head_chars=400, contd=True, max_pages=12):
    """First page whose head matches title_pat, plus following pages whose head says Contd / repeats the title."""
    rx = re.compile(title_pat, re.I | re.S)
    for idx, p in enumerate(pages):
        if p["page"] < 20:  # skip contents pages, which repeat every table title
            continue
        if rx.search(p["text"][:head_chars].replace("\n", " ")):
            out = [p]
            for q in pages[idx + 1: idx + max_pages]:
                h = q["text"][:head_chars].replace("\n", " ")
                if contd and (rx.search(h) or re.search(r"cont'?d|continued", h[:120], re.I)):
                    out.append(q)
                else:
                    break
            return out
    return []


def emit(rows, **kw):
    v = kw["value_raw"]
    kw["value"] = to_num(v)
    rows.append(kw)


# ---------- family A: section header (port or item) + year rows --------------------------------
def parse_sections(pages, edition, table, columns, section_kind="port", alt=None):
    """alt: {token_count: [column indexes]} for rows that legitimately print fewer cells."""
    rows, alt = [], alt or {}
    for p in pages:
        section, section_raw = None, None
        for line in p["text"].splitlines():
            label, nums = split_line(line)
            m = re.search(rf"({FY})\s*$", label)  # year row: optional prefix text, then FY, then numbers
            if m and nums:
                pre = label[: m.start()].strip()
                if pre:  # e.g. "Deendayal Port Authority 2000-01 ..."
                    k = port_of(pre) if section_kind == "port" else pre
                    if k:
                        section, section_raw = k, pre
                fy = re.sub(r"\s", "", m.group(1))
                cols = columns
                if len(nums) != len(columns) and len(nums) in alt:  # known short layout, e.g. ships rows without Lash/RoRo
                    cols = [columns[i] for i in alt[len(nums)]]
                aligned = len(nums) == len(cols)
                for i, tok in enumerate(nums):
                    emit(rows, edition=edition, pdf_page=p["page"], table=table, section=section_raw,
                         port_key=section if section_kind == "port" else None, port_label_raw=section_raw,
                         fy=fy, column=cols[i] if aligned else f"tok{i}", value_raw=tok, aligned=aligned,
                         line_raw=line)
            elif not nums and line.strip():
                k = port_of(line) if section_kind == "port" else None
                if section_kind == "port" and k:
                    section, section_raw = k, line.strip()
                elif section_kind == "item" and not re.search(r"table|in\s*'?000|crores|tonnes\)|item|year", line, re.I):
                    section, section_raw = line.strip(), line.strip()
    return rows


# ---------- family B: year rows, ports as columns (optional item sections) ---------------------
def parse_port_columns(pages, edition, table, port_order):
    rows, item = [], None
    for p in pages:
        for line in p["text"].splitlines():
            label, nums = split_line(line)
            m = FY_RE.fullmatch(label.strip()) if label else None
            if m and nums:
                fy = re.sub(r"\s", "", m.group(1))
                aligned = len(nums) == len(port_order)
                for i, tok in enumerate(nums):
                    emit(rows, edition=edition, pdf_page=p["page"], table=table, section=item,
                         port_key=port_order[i] if aligned else None, port_label_raw=None, fy=fy,
                         column=port_order[i] if aligned else f"tok{i}", value_raw=tok, aligned=aligned,
                         line_raw=line)
            elif line.strip() and not nums:
                # item headings ("5. Av. Output per ship berth day (tonnes)") vs title/header/footer lines
                hdr_words = len(re.findall(r"\b(?:port|authorit\w*|dock|system|complex|ltd|trust|ds|dc)\b|/haldia", line, re.I))
                is_header = hdr_words >= 2 or sum(1 for _, pat in ALIASES if re.search(pat, line.lower())) >= 2 or re.search(
                    r"^\s*(?:t\s*a\s*b\s*l\s*e|table|source|item|\(\s*(?:in|rs)|port\b|authorit|dock|system|complex|note|\*|#)", line, re.I)
                # also skip wrapped header fragments like "y DC)": a heading has a real word in it;
                # short all-caps headings ("TOTAL") are real headings (3.2.6)
                s = line.strip()
                if not is_header and (len(s) >= 6 or re.fullmatch(r"[A-Z]{3,}", s)) and re.search(r"[A-Za-z]{3}", s):
                    item = re.sub(r"^\d+\.\s*", "", line.strip())
    return rows


# ---------- family C: port label rows (label may wrap above/below), fixed columns ---------------
def parse_label_rows(pages, edition, table, columns, min_nums=None, stop=None, join_wrapped=False):
    """stop: regex for a line where a different table starts on the same page (parsing ends there).
    join_wrapped: append a numbers-only line to the previous labelled row when together they fill all columns."""
    rows = []
    min_nums = min_nums or max(1, len(columns) // 2)
    for p in pages:
        lines = [l for l in p["text"].splitlines() if l.strip()]
        if stop:
            cut = next((i for i, l in enumerate(lines) if re.search(stop, l, re.I)), None)
            lines = lines[:cut]
        if join_wrapped:  # CAPSERIES: "1 SMPA Kolkata# 82.57 ... 92.77" + next line "93.02"
            merged = []
            for l in lines:
                pl, pn = split_line(merged[-1]) if merged else ("", [])
                ll, ln = split_line(l)
                if ln and not ll and pl and pn and len(pn) + len(ln) == len(columns):
                    merged[-1] += " " + l
                else:
                    merged.append(l)
            lines = merged
        pending, used = "", -1
        for i, line in enumerate(lines):
            if i == used:  # this line was already taken as the label tail of the row above
                continue
            label, nums = split_line(line)
            if len(nums) >= min_nums:
                nxt = lines[i + 1] if i + 1 < len(lines) else ""
                nl, nn = split_line(nxt)
                # label printed below the numbers: short fragment, or a full port name ("3 Vishakhapatnam Port Authority")
                take = not nn and nl and port_of(pending + " " + label) is None and (len(nl.split()) <= 3 or port_of(nl))
                tail = nl if take else ""
                used = i + 1 if take else -1
                lab = " ".join(x for x in (pending, label, tail) if x).strip()
                key = port_of(lab)
                aligned = len(nums) == len(columns)
                for j, tok in enumerate(nums):
                    emit(rows, edition=edition, pdf_page=p["page"], table=table, section=None, port_key=key,
                         port_label_raw=lab, fy=None, column=columns[j] if aligned else f"tok{j}",
                         value_raw=tok, aligned=aligned, line_raw=line)
                pending = ""
            elif not nums:
                pending = line.strip() if port_of(line) or len(line.split()) <= 4 else ""
    return rows


# ---------- table registry ---------------------------------------------------------------------
P13 = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "SMP", "ALL"]
P14_CONT = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "VPA", "PPA", "KDS", "HDC", "KPL", "ALL"]
P14_FIN = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "HDC", "KDS", "ALL"]
P14_PERF_2425 = ["KDS", "HDC", "PPA", "VPA", "KPL", "ChPA", "VOCPA", "CoPA", "NMPA", "MoPA", "JNPA", "MbPA", "DPA", "ALL"]

TS_EDITION = "2024-25"  # long time-series tables come from the latest edition


def time_series(pages):
    out = []
    spec = [
        ("3.2.2 Port-wise cargo traffic (MT)", r"Port-wise Cargo Traffic Handled at Major Ports in 1991", "cols", P13),
        ("3.2.3 Commodity-wise traffic ('000 t)", r"Commodity-wise Cargo Traffic Handled at Major Ports in 1991", "sect",
         ["POL", "Fertiliser", "Fertiliser_raw_material", "Iron_ore", "Coal", "Foodgrains", "Others", "Total"]),
        ("3.2.4 Type-wise overseas/coastal ('000 t)", r"Type-wise Cargo Traffic Handled at Major Ports in 1996", "sect",
         ["Overseas_unloaded", "Overseas_loaded", "Overseas_total", "Coastal_unloaded", "Coastal_loaded",
          "Coastal_total", "All_unloaded", "All_loaded", "All_total"]),
        ("3.2.6 Container traffic ('000 t)", r"Container Traffic Handled at Major Ports in 2005", "cols", P14_CONT),
        ("3.2.8 Ships handled (no., GRT '000)", r"Number, Type And Size Of Ships Handled", "sect",
         ["Container_no", "Container_GRT", "Breakbulk_no", "Breakbulk_GRT", "Drybulk_no", "Drybulk_GRT",
          "Liquidbulk_no", "Liquidbulk_GRT", "Lash_no", "Lash_GRT", "RoRo_no", "RoRo_GRT", "Total_no", "Total_GRT"]),
        ("3.2.9 Revenue & expenditure by head (Rs cr)", r"Distribution of Revenue And Expenditure at Major Ports in 2000", "sect",
         ["Total_revenue", "Total_expenditure", "PortDock_rev", "PortDock_exp", "CargoHandling_rev", "CargoHandling_exp",
          "Railways_rev", "Railways_exp", "LandBuilding_rev", "LandBuilding_exp", "FinanceMisc_rev", "FinanceMisc_exp",
          "MgmtGenAdmin_exp"]),
        ("3.2.10 Operating financial parameters (Rs cr)", r"Operating Financial Parameters for Major Ports in 2001", "cols", P14_FIN),
        ("3.2.11 Operating ratio (%)", r"Operating Ratio for Major Ports", "cols", P14_FIN),
    ]
    for table, title, kind, cols in spec:
        pg = find_pages(pages, title)
        if not pg:
            print(f"  [miss] {table}")
            continue
        alt = {10: [0, 1, 2, 3, 4, 5, 6, 7, 12, 13]} if table.startswith("3.2.8") else None  # rows with Lash/RoRo blank
        r = parse_port_columns(pg, TS_EDITION, table, cols) if kind == "cols" else parse_sections(pg, TS_EDITION, table, cols, alt=alt)
        print(f"  {table}: pages {[p['page'] for p in pg]} -> {len(r)} cells, aligned {sum(x['aligned'] for x in r)}")
        out += r

    # year-column tables: header row gives the FY list
    for table, title in [("3.2.12 Employment (nos.)", r"Employment of Manpower at Major Ports in 2016"),
                         ("2.1.26 Berth occupancy (%)", r"Average Berth Occupancy For Major-Ports")]:
        pg = find_pages(pages, title)
        if not pg:
            print(f"  [miss] {table}")
            continue
        fys = [re.sub(r"\s", "", f) for f in FY_RE.findall(" ".join(pg[0]["text"].splitlines()[:6]))]
        # the title also names the range ("2016-17 to 2024-25"); keep the column header run only
        hdr_fys = sorted(set(fys), key=lambda f: int(f[:4]))[-(9 if "Employment" in table else 12):]
        r = parse_label_rows(pg, TS_EDITION, table, hdr_fys)
        for x in r:
            x["fy"], x["column"] = (x["column"], "value") if x["aligned"] else (None, x["column"])
        print(f"  {table}: pages {[p['page'] for p in pg]} -> {len(r)} cells, aligned {sum(x['aligned'] for x in r)}")
        out += r
    return out


def per_edition(pages, edition):
    """Two-year tables printed in every edition: performance by port, PBDT accounts, capacity, capital employed, employment."""
    out = []
    # performance indicators by port: item sections + year rows + port columns (order read from header)
    pg = find_pages(pages, r"Physical Performance Indicators.{0,40}(?:Major\s*)?Port[- ]?wise", contd=False)
    if pg:
        # same 14-column order in every edition: checked by eye on headers FY2010-11..FY2024-25
        r = parse_port_columns(pg, edition, "PERF Physical performance by port", P14_PERF_2425)
        for x in r:
            x["port_order_source"] = "fixed order, verified from headers"
        out += r
    else:
        print(f"  [{edition}] miss PERF")
    for table, title, cols in [
        ("PBDT Port vs non-port account (hrs)", r"Pre-?\s*berthing Detention on Port", ["prev_total", "prev_port_ac", "prev_nonport_ac", "cur_total", "cur_port_ac", "cur_nonport_ac"]),
        ("CAPEMP Capital employed (Rs cr)", r"Capital Employed at Major Ports", ["prev_year", "cur_year"]),
        ("EMP Employment at major ports (nos.)", r"Employment at Major Ports in", ["Off_ClassI", "Off_ClassII", "NonCargo_ClassIII", "NonCargo_ClassIV", "Others", "Cargo_ClassIII", "Cargo_ClassIV", "Shore_workers", "Casual", "Total"]),
    ]:
        pg = find_pages(pages, title, contd=False)
        if not pg:
            print(f"  [{edition}] miss {table}")
            continue
        stop = r"Dock Labour Board" if table.startswith("EMP") else None  # 2.1.32 DLB table shares the page
        r = parse_label_rows(pg, edition, table, cols, min_nums=2, stop=stop)
        out += r
    # capacity: chapter "Table 9: Major Port-wise Capacity Utilization During <FY>" (capacity, traffic, util %)
    pg = find_pages(pages, r"Port-wise Capacity Utili[sz]ation During", head_chars=3000, contd=False)
    if pg:
        r = parse_label_rows(pg, edition, "CAPUTIL Capacity, traffic, utilisation", ["capacity_MT", "traffic_MT", "utilisation_pct"], min_nums=3)
        # FY2021-22/22-23 print one Kolkata row ("SMP (Kolkata Dock System) # Included SMP HDC") and no Haldia row:
        # that row is the combined authority (it also makes the ports add up to ALL PORTS)
        if not any(x["port_key"] == "HDC" for x in r):
            for x in r:
                if x["port_key"] == "KDS":
                    x["port_key"] = "SMP"
        for x in r:
            x["fy"] = edition
        out += [x for x in r if x["port_key"]]
    # newer format: "Cap. 93.02" / "% Util. 68.75" around a port name
    pg = find_pages(pages, r"Capacity\s*(?:and|&)\s*Utili[sz]ation", contd=True, max_pages=2)
    if pg:
        out += parse_capacity(pg, edition)
    # latest edition only: capacity series by year
    pg = find_pages(pages, r"Capacity available at Major Ports in 2018", contd=False)
    if pg:
        fys = sorted(set(re.sub(r"\s", "", f) for f in FY_RE.findall(" ".join(pg[0]["text"].splitlines()[:4]))), key=lambda f: int(f[:4]))
        r = parse_label_rows(pg, edition, "CAPSERIES Capacity by year (MT)", fys, min_nums=len(fys), join_wrapped=True)
        for x in r:
            x["fy"], x["column"] = (x["column"], "capacity_MT") if x["aligned"] else (None, x["column"])
        out += r
    return out


def perf_order(text):
    """Infer port column order from the header block of the performance-by-port table."""
    head = " ".join(text.splitlines()[:8]).lower()
    keys = [("KDS", r"kolkata"), ("HDC", r"haldia"), ("PPA", r"paradip"), ("VPA", r"visakha"),
            ("KPL", r"kamarajar|ennore"), ("ChPA", r"chennai"), ("VOCPA", r"chidamb|tuticorin|v\.\s?o\."),
            ("CoPA", r"cochin"), ("NMPA", r"mangalore"), ("MoPA", r"mormugao|marmugao"),
            ("JNPA", r"nehru|jnpt"), ("MbPA", r"mumbai"), ("DPA", r"deendaya|kandla"), ("ALL", r"all\s*ports")]
    pos = []
    for k, pat in keys:
        m = re.search(pat, head)
        if m:
            pos.append((m.start(), k))
    order = [k for _, k in sorted(pos)]
    return order if len(order) >= 13 else None


def parse_capacity(pages, edition):
    rows = []
    for p in pages:
        lines = [l.strip() for l in p["text"].splitlines() if l.strip()]
        for i, line in enumerate(lines):
            m = re.match(r"^(Cap\.?|%\s*Util\.?)\s+(-?[\d.,]+)$", line, re.I)
            if not m:
                continue
            # port label is the nearest non-numeric line below "Cap." or above "% Util."
            near = lines[i + 1] if m.group(1).lower().startswith("cap") and i + 1 < len(lines) else lines[i - 1]
            key = port_of(near)
            emit(rows, edition=edition, pdf_page=p["page"], table="CAPACITY Capacity & utilisation", section=None,
                 port_key=key, port_label_raw=near, fy=edition,
                 column="capacity_MT" if m.group(1).lower().startswith("cap") else "utilisation_pct",
                 value_raw=m.group(2), aligned=key is not None, line_raw=line)
    return rows


# Errors printed in the PDF itself (checked by hand against the page). Values are kept as printed and flagged.
# (edition, pdf_page, table prefix, port_key, section, fy, line_raw prefix) -> note
SOURCE_ERRORS = [
    (("2024-25", 209, "3.2.10", None, "Operating Surplus", "2009-10", "2009-10 82.30"),
     "PDF prints two 2009-10 Operating Surplus rows; this one repeats 2008-09 and neither equals Operating Income - Operating Expenditure (DPA: 449.19-360.48=88.71)"),
    (("2024-25", 209, "3.2.10", None, "Operating Surplus", "2009-10", "2009-10 48.28"),
     "PDF prints two 2009-10 Operating Surplus rows; neither equals Operating Income - Operating Expenditure (DPA: 449.19-360.48=88.71)"),
    (("2024-25", 185, "3.2.3", "ChPA", None, "2004-05", "2004-05 13113"),
     "PDF prints 2004-05 twice for Chennai and 2005-06 is missing; this second row is probably 2005-06 (assumed, not relabelled)"),
]


def flag_source_errors(rows):
    for (ed, pg, tab, port, sect, fy, pre), note in SOURCE_ERRORS:
        hit = [r for r in rows if r["edition"] == ed and r["pdf_page"] == pg and r["table"].startswith(tab)
               and (port is None or r["port_key"] == port) and (sect is None or r["section"] == sect)
               and r["fy"] == fy and r["line_raw"].startswith(pre)]
        assert hit, f"source-error rule matched nothing: {pre!r}"  # the PDF text changed: re-check by hand
        for r in hit:
            r["source_note"] = note


def main():
    rows = []
    ts_pages = load(TS_EDITION)
    print(f"time series from {TS_EDITION}:")
    rows += time_series(ts_pages)
    flag_source_errors(rows)
    for f in sorted(TXT.glob("BPS_FY*.jsonl")):
        ed = f.stem.replace("BPS_FY", "")
        pages = load(ed)
        if sum(len(p["text"]) for p in pages) < 50000:
            print(f"  [{ed}] skipped: no text layer (scanned)")
            continue
        r = per_edition(pages, ed)
        print(f"  [{ed}] per-edition cells: {len(r)}")
        rows += r
    cols = ["edition", "pdf_page", "table", "section", "port_key", "port_label_raw", "fy", "column",
            "value_raw", "value", "aligned", "port_order_source", "source_note", "line_raw"]
    with OUT.open("w", newline="", encoding="utf-8") as w:
        wr = csv.DictWriter(w, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)
    print(f"wrote {len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()
