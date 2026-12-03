"""Build docs/intriguing_numbers.csv: numbers worth a second look, each with its source.

Computed entries are derived from data/interim/bps_long.csv and PortWatch, and are labelled type=calculated.
Hand-noted entries come from pages read during extraction (type=reported / data_quality).
These are hypotheses to investigate, not findings.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "intriguing_numbers.csv"
NAMES = {"DPA": "Deendayal", "MbPA": "Mumbai", "JNPA": "JNPA", "MoPA": "Mormugao", "NMPA": "New Mangalore",
         "CoPA": "Cochin", "VOCPA": "VOC Tuticorin", "ChPA": "Chennai", "KPL": "Kamarajar", "VPA": "Visakhapatnam",
         "PPA": "Paradip", "SMP": "SMP Kolkata", "KDS": "Kolkata Dock", "HDC": "Haldia", "ALL": "All ports"}


def latest(df, table, col=None, section=None):
    s = df[df["table"].str.startswith(table) & (df["aligned"] == "True")].copy()
    if col:
        s = s[s["column"] == col]
    if section:
        s = s[s["section"].fillna("").str.lower() == section.lower()]
    s["value"] = pd.to_numeric(s["value"], errors="coerce")
    return s.sort_values("edition").drop_duplicates(["port_key", "fy"], keep="last")


def add(rows, theme, port, fy, finding, value, typ, source, why):
    rows.append({"theme": theme, "port": NAMES.get(port, port), "fy": fy, "finding": finding, "value": value,
                 "type": typ, "source": source, "why_it_matters": why})


def main():
    df = pd.read_csv(ROOT / "data" / "interim" / "bps_long.csv", dtype=str)
    rows = []

    # 1. cargo growth FY2005-06 -> FY2024-25
    t = latest(df, "3.2.2")
    w = t.pivot(index="port_key", columns="fy", values="value")
    if {"2005-06", "2024-25"} <= set(w.columns):
        g = ((w["2024-25"] / w["2005-06"]) ** (1 / 19) - 1).dropna().sort_values()
        for k in list(g.index[:2]) + list(g.index[-2:]):
            add(rows, "Growth", k, "2005-06 to 2024-25", f"Cargo CAGR {w.loc[k, '2005-06']:.1f} -> {w.loc[k, '2024-25']:.1f} MT",
                f"{g[k]:.1%} a year", "calculated", "BPS FY2024-25 Table 3.2.2", "Q1: who drove growth, who stalled")

    # 2. operating ratio
    t = latest(df, "3.2.11")
    cur = t[t["fy"] == "2024-25"].dropna(subset=["value"]).sort_values("value")
    for _, r in pd.concat([cur.head(2), cur.tail(2)]).iterrows():
        add(rows, "Finance", r["port_key"], "2024-25", "Operating ratio (opex / operating income)", f"{r['value']:.2f}%",
            "reported", f"BPS FY2024-25 Table 3.2.11 p{r['pdf_page']}", "Q6: >100% means operating costs exceed operating income")
    worst = t.loc[t["value"].idxmax()]
    add(rows, "Finance", worst["port_key"], worst["fy"], "Highest operating ratio anywhere in 2001-02..2024-25",
        f"{worst['value']:.2f}%", "reported", "BPS FY2024-25 Table 3.2.11", "a port spending far more than it earns from operations")

    # 3. employment collapse vs cargo
    e = latest(df, "3.2.12").pivot(index="port_key", columns="fy", values="value")
    if {"2016-17", "2024-25"} <= set(e.columns):
        ch = (e["2024-25"] / e["2016-17"] - 1).dropna().sort_values()
        for k in ch.index[:3]:
            add(rows, "People", k, "2016-17 to 2024-25", f"Employees {e.loc[k, '2016-17']:.0f} -> {e.loc[k, '2024-25']:.0f}",
                f"{ch[k]:.0%}", "calculated", "BPS FY2024-25 Table 3.2.12", "Q7 DEA input: falling labour with rising cargo = productivity story, or outsourcing?")
        tr = latest(df, "3.2.2").pivot(index="port_key", columns="fy", values="value")
        if "2024-25" in tr.columns:
            cpe = (tr["2024-25"] * 1e6 / e["2024-25"]).dropna().sort_values()
            for k in [cpe.index[0], cpe.index[-1]]:
                add(rows, "People", k, "2024-25", "Cargo per employee", f"{cpe[k]:,.0f} tonnes", "calculated",
                    "BPS FY2024-25 Tables 3.2.2 / 3.2.12", "landlord ports (few staff, private terminals) vs service ports")

    # 4. capital employed negative
    c = df[df["table"].str.startswith("CAPEMP") & (df["aligned"] == "True")].copy()
    c["value"] = pd.to_numeric(c["value"], errors="coerce")
    for _, r in c[c["value"] < 0].drop_duplicates(["port_key", "column"]).iterrows():
        add(rows, "Finance", r["port_key"], f"edition {r['edition']} ({r['column']})", "Negative capital employed",
            f"Rs {r['value']:.2f} cr", "reported", f"BPS FY{r['edition']} p{r['pdf_page']}",
            "liabilities (pension funds?) exceed assets employed: check the annual accounts")

    # 5. PBDT total vs port account
    p = df[df["table"].str.startswith("PBDT") & (df["aligned"] == "True") & (df["edition"] == "2024-25")].copy()
    p["value"] = pd.to_numeric(p["value"], errors="coerce")
    pw = p.pivot_table(index="port_key", columns="column", values="value", aggfunc="first")
    if {"cur_total", "cur_port_ac"} <= set(pw.columns):
        gap = (pw["cur_total"] - pw["cur_port_ac"]).sort_values(ascending=False)
        for k in gap.index[:3]:
            add(rows, "Operations", k, "2024-25", "Ship waiting time NOT on port account (total minus port a/c)",
                f"{gap[k]:.1f} h of {pw.loc[k, 'cur_total']:.1f} h", "calculated", "BPS FY2024-25 Table 2.1.24",
                "decision for DEA: total PBDT blames the port for shipper/cargo delays")

    # 6. turnaround time worst
    tr = df[df["table"].str.startswith("PERF") & (df["aligned"] == "True") & (df["edition"] == "2024-25")
            & df["section"].fillna("").str.contains("turn round", case=False) & (df["fy"] == "2024-25")].copy()
    tr["value"] = pd.to_numeric(tr["value"], errors="coerce")
    if not tr.empty:
        r = tr.loc[tr["value"].idxmax()]
        add(rows, "Operations", r["port_key"], "2024-25", "Longest average turnaround time", f"{r['value']} h",
            "reported", f"BPS FY2024-25 Table 2.1.14 p{r['pdf_page']}", "Q3: the biggest port also waits the longest?")

    # 7. coastal share
    ty = latest(df, "3.2.4", col="Coastal_total").set_index(["port_key", "fy"])["value"]
    tt = latest(df, "3.2.4", col="All_total").set_index(["port_key", "fy"])["value"]
    sh = (ty / tt).xs("2024-25", level="fy").dropna().sort_values()
    for k in [sh.index[-1], sh.index[0]]:
        add(rows, "Space", k, "2024-25", "Coastal share of cargo", f"{sh[k]:.0%}", "calculated", "BPS FY2024-25 Table 3.2.4",
            "Q9: PortWatch volume excludes coastal, so high-coastal ports will look 'under-reported'")

    # 8. PortWatch vs official overseas tonnes
    xw = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv")
    d = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "data" / "raw" / "portwatch").glob("daily_port*.csv"))])
    d["date"] = pd.to_datetime(d["date"])
    d = d[(d["date"] >= "2023-04-01") & (d["date"] <= "2024-03-31")]
    pwv = d.groupby("portid")[["import", "export"]].sum().sum(axis=1) / 1000  # -> '000 t
    ov = latest(df, "3.2.4", col="Overseas_total")
    ov = ov[ov["fy"] == "2023-24"].set_index("port_key")["value"]
    groups = [(list(g["port_key"]), [pid]) for pid, g in xw.groupby("portwatch_id")]  # port776 -> MbPA + JNPA
    groups.append((["SMP"], list(xw[xw["port_key"].isin(["KDS", "HDC"])]["portwatch_id"])))  # 3.2.4 reports SMP combined
    for keys, pids in groups:
        off = sum(ov.get(k, float("nan")) for k in keys)
        est = sum(pwv.get(p, float("nan")) for p in pids)
        if est == est and off == off and off > 0:
            ratio = est / off
            pid = pids[0]
            pwv_pid = est
            if ratio < 0.6 or ratio > 1.1:
                add(rows, "Space", "+".join(keys), "2023-24", "PortWatch est. trade tonnes / official overseas tonnes",
                    f"{ratio:.2f} ({pwv_pid:,.0f} vs {off:,.0f} '000 t)", "calculated",
                    "IMF PortWatch daily (summed Apr-Mar) vs BPS Table 3.2.4", "Q9: where satellite and official disagree most")

    # 9. private competitor next door: Mundra vs Deendayal (PortWatch website export)
    web = ROOT / "data" / "interim" / "portwatch_web_daily.csv"
    if web.exists():
        wd = pd.read_csv(web, parse_dates=["date"])
        wd = wd[(wd["date"] >= "2024-04-01") & (wd["date"] <= "2025-03-31")]
        g = wd.groupby("port_key")[["calls_total", "import_t_total", "export_t_total"]].sum()
        if {"NM_Mundra", "DPA", "IND_ALL"} <= set(g.index):
            for k in ("NM_Mundra", "DPA"):
                vol = g.loc[k, "import_t_total"] + g.loc[k, "export_t_total"]
                tot = g.loc["IND_ALL", "import_t_total"] + g.loc["IND_ALL", "export_t_total"]
                add(rows, "Competition", k.replace("NM_", ""), "2024-25",
                    "PortWatch port calls / est. trade tonnes / share of India's PortWatch trade tonnes",
                    f"{g.loc[k, 'calls_total']:,.0f} calls / {vol / 1e6:,.1f} MT / {vol / tot:.1%}", "calculated",
                    "PortWatch website export (Research/port vessel data), summed Apr-Mar",
                    "Q2: private Mundra vs major-port Deendayal, 60 km apart in the same gulf")

    # hand-noted data-quality and reported items
    notes = [
        ("Data quality", "VPA", "2021-22", "Same figure printed differently in two sources", "69.03 MT (BPS) vs 69.30 MT (RIS DP-300 Table 1)", "data_quality", "BPS FY2024-25 Table 3.2.2 p180; Research/DP-300 p6", "likely digit swap in the secondary source: always cite the primary"),
        ("Data quality", "VPA", "2024-25", "Employment printed differently in the same edition", "2272 (Table 3.2.12) vs 1841 (Table 2.1.31)", "data_quality", "BPS FY2024-25 p211 vs p152", "which headcount does DEA use? document the choice"),
        ("Data quality", "KDS", "2024-25", "Employment printed differently in the same edition", "1320 (Table 3.2.12) vs 1268 (Table 2.1.31)", "data_quality", "BPS FY2024-25 p211 vs p152", "same issue: definitions (casual/DLB?) differ between tables"),
        ("Data quality", "ALL", "2022-23..2024-25", "Per-tonne table labelled '(Rs. In crores)' but values are rupees per tonne", "e.g. Deendayal 187.80", "data_quality", "BPS FY2024-25 Table 2.1.36 p156", "unit labels in official tables can be wrong: sanity-check magnitudes"),
        ("Data quality", "ALL", "older editions", "Turnaround and pre-berthing times reported in DAYS in older editions, HOURS in newer; TRT definition revised to 'pilot boarding to de-boarding'", "unit + definition break", "data_quality", "PERF tables, BPS FY2010-11 vs FY2024-25", "never join the series without converting units and flagging the definition change"),
        ("Data quality", "MbPA", "Apr-Sep 2025-26", "Output per ship berth-day 152,877 t vs ~20,000 in prior years", "152877", "data_quality", "MoPSW Update on Indian Ports Sector Apr-Sep 2025 Table 25", "almost certainly an entry/unit error"),
        ("Data quality", "DPA", "2024-25", "dataful.in preview lists 'Port and Dock Charges, Revenue' twice (1467.93 and 370.79)", "duplicate label", "data_quality", "dataful.in dataset 20784 preview", "secondary copies introduce their own errors"),
        ("Operations", "PPA", "2024-25", "Pre-berthing detention jumped 1.22 h -> 39.88 h, but port-account part only 1.42 h", "39.88 h total / 1.42 h port a/c", "reported", "BPS FY2024-25 Table 2.1.24 p140", "the delay is almost all non-port (cargo/shipper side)"),
        ("Finance", "ChPA", "2023-24", "Chennai: per-tonne surplus negative", "-36.81 Rs/t", "reported", "BPS FY2024-25 Table 2.1.36 p156", "operating cost per tonne above income per tonne"),
        ("Finance", "KDS", "2024-25", "Kolkata Dock System: per-tonne surplus negative", "-15.67 Rs/t", "reported", "BPS FY2024-25 Table 2.1.36 p156", "a riverine port with costly dredging?"),
        ("Capacity", "ALL", "2024-25", "Capacity 1,680.74 MT vs traffic 854.86 MT", "50.86% utilisation", "reported", "BPS FY2024-25 Table 2.1.30 p151 / Table 3.2.2", "Q4: half the built capacity sits idle"),
        ("Capacity", "MbPA", "2024-25", "Mumbai: highest capacity utilisation (79.34%) but berth occupancy only ~35%", "79.34% vs 35.1%", "reported", "BPS FY2024-25 Tables 2.1.30 / 2.1.26", "two 'utilisation' measures telling opposite stories: definitions matter"),
        ("Finance", "MbPA", "2024-25", "Auditor: estate rentals recovered but unreconciled since 2017 (two CA firms failed to reconcile)", "Rs 1,191.26 cr", "reported", "Mumbai Port annual accounts & audit report 2024-25 p89", "accuracy of 'Advances' could not be ascertained by audit: a governance red flag"),
        ("Literature", "HDC", "2005-14 vs 2015-19", "DEA efficiency jumped +133% after 2014", "0.168 -> 0.392", "reported", "Research/143141.pdf p6", "what changed at Haldia?"),
        ("Literature", "JNPA", "2005-14 vs 2015-19", "Only port whose DEA efficiency fell after 2014", "0.540 -> 0.520", "reported", "Research/143141.pdf p6", "the biggest container port didn't improve relative to peers?"),
    ]
    for n in notes:
        add(rows, *n)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(f"{len(rows)} intriguing entries -> {OUT}")


if __name__ == "__main__":
    main()
