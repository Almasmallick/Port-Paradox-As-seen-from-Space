"""Build the report PDF from the single master source report.html.

Run: E:\\tools\\conda-envs\\portparadox\\python.exe deliverables/report/source/build_report.py
Steps: copy reused charts (read-only) -> fill {{T:*}} tables from outputs/tables -> number exhibits/tables ->
print with Edge (pass 1) -> read PDF outline for page numbers -> fill contents and list of exhibits -> print (pass 2)
-> render page PNGs for visual QA.
"""
import html, re, shutil, subprocess, sys
from pathlib import Path
import pandas as pd
import pypdfium2 as pdfium

SRC = Path(__file__).resolve().parent
REPORT = SRC.parent
ROOT = REPORT.parents[1]
T = ROOT / "outputs" / "tables"
SUPP = ROOT.parent / "Research" / "SUPPLEMENTARY_RESEARCH" / "datasets"
FIG = ROOT / "outputs" / "figures"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PDF = REPORT / "The_Port_Paradox_Research_Report.pdf"
QA = Path(sys.argv[1]) if len(sys.argv) > 1 else SRC / "_qa"

REUSED = ["A1_3_growth_contribution", "A1_4_commodity_mix_all_major", "A2_1_trt_trends_definition_break",
          "A2_4_pbdt_port_vs_nonport", "A2_7_osbd_index", "B2_revenue_per_tonne", "B3_revenue_vs_expenditure_growth",
          "B4_operating_ratio_trends", "C2_utilisation_heatmap", "C3_utilisation_vs_operations",
          "D1_official_vs_portwatch_cargo", "E1_backtest_accuracy",
          "E2_aggregate_forecast", "E5_projected_utilisation"]
(REPORT / "assets" / "figures").mkdir(parents=True, exist_ok=True)
for f in REUSED:
    shutil.copy2(FIG / f"{f}.png", REPORT / "assets" / "figures" / f"{f}.png")  # copy only; originals untouched

NAMES = {"DPA": "Deendayal", "MbPA": "Mumbai", "JNPA": "JNPA", "MoPA": "Mormugao", "NMPA": "New Mangalore",
         "CoPA": "Cochin", "VOCPA": "V.O. Chidambaranar", "ChPA": "Chennai", "KPL": "Kamarajar",
         "VPA": "Visakhapatnam", "PPA": "Paradip", "SMP": "Kolkata (SMP)", "SUM12": "All 12", "ALL": "All 12"}
ORDER = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "SMP"]
e = lambda x: html.escape(str(x))
nk = lambda t: re.sub(r"[^a-z0-9]", "", html.unescape(t).lower())


def table(title, head, rows, src, widths=None, idcol=True):
    w = widths or [None] * len(head)
    th = "".join(f'<th{f" style=width:{x}" if x else ""}>{e(h)}</th>' for h, x in zip(head, w))
    body = "".join("<tr>" + "".join(f'<td{" class=id" if (i == 0 and idcol) else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return (f'<div class="tblwrap"><div class="exh-label">Table {{{{TB}}}}</div><h4 class="exh-title">{title}</h4>'
            f'<table class="tbl"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'
            f'<div class="src"><b>Source:</b> {src}</div></div>')


def lead(s):
    return e(str(s).split(";")[0].replace("(lead)", "").strip())


def tables():
    out = {}
    f1 = pd.read_csv(T / "F1_problem_register.csv")
    out["PROBLEMS"] = table("Sixteen problems, from Deendayal's turnaround to an expired shipbuilding scheme",
        ["ID", "Category", "Problem", "Ports", "Severity", "Confidence"],
        [[r.problem_id, e(re.sub(r"^[A-G] ", "", r.problem_category)), e(r.problem_description), e(r.affected_ports), e(r.severity), e(r.confidence)] for r in f1.itertuples()],
        "author's analysis (<code>F1_problem_register.csv</code>); evidence references for each problem are in the register.",
        ["5%", "13%", "38%", "14%", "13%", "17%"])
    f3 = pd.read_csv(T / "F3_international_benchmarks.csv")
    out["BENCHMARKS"] = table("Fourteen practices matched to Indian problems, classed by transferability",
        ["ID", "Country / port", "Practice", "Indian problem", "Transferability", "Evidence status"],
        [[r.benchmark_id, e(r.country_port), e(r.intervention), e(r.problem_addressed), f"<b>{e(r.transferability)}</b>", e(r.source_status)] for r in f3.itertuples()],
        "author's analysis of secondary sources (<code>F3_international_benchmarks.csv</code>): World Bank (2013, 2022), CSIS (2020), USTR (2025), GPIP (2026), FICCI and Kearney (2026). Outcome figures are as claimed by those sources.",
        ["5%", "14%", "24%", "12%", "20%", "25%"])
    f4 = pd.read_csv(T / "F4_solution_register.csv")
    out["SOLUTIONS"] = table("Fifteen interventions, most of them institutional and low-cost",
        ["ID", "Intervention", "Problems", "Lead", "Horizon", "Resources", "Success metric"],
        [[r.solution_id, e(r.intervention), e(r.problems_addressed), lead(r.responsible_stakeholders), e(r.time_horizon), e(r.resources_required), e(r.success_metrics)] for r in f4.itertuples()],
        "author's analysis (<code>F4_solution_register.csv</code>).", ["5%", "25%", "9%", "14%", "10%", "14%", "23%"])
    f5 = pd.read_csv(T / "F5_opportunity_register.csv")
    out["OPPORTUNITIES"] = table("Eight opportunities, assessed qualitatively because no reliable market sizes exist",
        ["ID", "Opportunity", "Evidence of demand", "Capital", "Horizon", "Main barriers"],
        [[r.opportunity_id, e(r.opportunity), e(r.evidence_of_demand), e(r.capital_intensity), e(r.time_horizon), e(r.implementation_barriers)] for r in f5.itertuples()],
        "author's analysis (<code>F5_opportunity_register.csv</code>); sources as listed in the register.", ["5%", "20%", "33%", "10%", "10%", "22%"])
    f6 = pd.read_csv(T / "F6_strategic_recommendations.csv")
    out["RECS"] = table("Eleven recommendations in three tiers, each with a lead and a success metric",
        ["ID", "Recommendation", "Ports", "Lead", "Horizon", "Evidence", "Success metric", "Tier"],
        [[r.rec_id, e(r.recommendation), e(r.ports), e(r.lead_stakeholder), e(r.time_horizon), e(r.evidence_strength), e(r.success_metric), f'<span class="tier">{e(r.priority_tier)}</span>'] for r in f6.itertuples()],
        "author's analysis (<code>F6_strategic_recommendations.csv</code>; links to problems and solutions in the register).",
        ["5%", "25%", "9%", "11%", "8%", "11%", "19%", "12%"])
    e6 = pd.read_csv(T / "E6_integrated_port_outlook.csv").set_index("port")
    rows = []
    for p in ORDER:
        r = e6.loc[p]
        rows.append([e(NAMES[p]), e(r["forecast FY2029-30 MT (80% interval)"]), f'{r["utilisation FY2024-25 %"]:.0f}%', f'{r["projected utilisation FY2029-30 %"]:.0f}%',
                     e(r["operations (A2 recent)"]), e(r["finance (B recent)"]), e(r["PortWatch confidence (D/E4)"]), f'<b>{e(r["outlook category"])}</b>'])
    out["OUTLOOK"] = table("Integrated port outlook to FY2029-30: growth, capacity, operations, finance and satellite confidence",
        ["Port", "FY2029-30 MT (80% range)", "Util. FY25", "Util. FY30", "Operations (recent)", "Finance (recent)", "PortWatch", "Outlook"],
        rows, "author's analysis (<code>E6_integrated_port_outlook.csv</code>). Utilisation FY30 = central forecast ÷ FY2024-25 capacity (static what-if).",
        ["12%", "13%", "6%", "6%", "17%", "15%", "11%", "20%"])
    cw = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv")
    out["PORTS"] = table("Analytical units, official names and PortWatch matching",
        ["Code", "Official name", "Authority", "Coast", "PortWatch ID", "Matching note"],
        [[e(r.port_key), e(r.official_name), e(r.authority), e(r.coast), e(r.portwatch_id), e(r.mapping_note)] for r in cw.itertuples()],
        "project crosswalk (<code>data/clean/port_crosswalk.csv</code>).", ["7%", "20%", "22%", "7%", "10%", "34%"])
    # Appendix C: port summary, recomputed only from existing tables
    a1 = pd.read_csv(T / "A1_cargo_cagr.csv").set_index("entity")
    tr = pd.read_csv(T / "A2_TRT_period_change.csv"); tr = tr[tr.period == "revised"].set_index("entity")
    b3 = pd.read_csv(T / "B3_operating_ratio.csv")
    rt = pd.read_csv(T / "B1_revenue_per_tonne.csv")
    c1 = pd.read_csv(T / "C1_capacity_vs_cargo_growth.csv").set_index("entity")
    avg = lambda df, ent, col, a, b: df[(df.entity == ent) & (df.fy.isin([a, b]))][col].mean()
    rows = []
    for p in ORDER + ["SUM12"]:
        k = "ALL" if p == "SUM12" else p
        rows.append([e(NAMES[p]), f'{a1.loc[k, "FY2010-11 (MT)"]:.1f}', f'{a1.loc[k, "FY2024-25 (MT)"]:.1f}', f'{a1.loc[k, "CAGR 14y %"]:.1f}', f'{a1.loc[k, "CAGR recent 5y %"]:.1f}',
                     f'{tr.loc[k, "start h"]:.1f} → {tr.loc[k, "end h"]:.1f}',
                     f'{avg(b3, p, "operating_ratio_calculated", "FY2010-11", "FY2011-12"):.0f} → {avg(b3, p, "operating_ratio_calculated", "FY2023-24", "FY2024-25"):.0f}',
                     f'{avg(rt, p, "rev_per_tonne_real_rs", "FY2010-11", "FY2011-12"):.0f} → {avg(rt, p, "rev_per_tonne_real_rs", "FY2023-24", "FY2024-25"):.0f}',
                     f'{c1.loc[p, "utilisation 2-yr avg end %"]:.1f}'])
    out["SUPP"] = table("Port summary: cargo, turnaround, operating ratio, revenue per tonne and utilisation",
        ["Port", "Cargo FY11 (MT)", "Cargo FY25 (MT)", "CAGR FY11–25 %", "CAGR FY20–25 %", "TRT revised def. FY20 → FY25 (h)", "Operating ratio % (2-yr avg) FY11–12 → FY24–25", "Real rev/t Rs (2-yr avg) FY11–12 → FY24–25", "Utilisation % FY24–25 avg"],
        rows, "MoPSW, Basic Port Statistics; World Bank WDI; author's analysis (<code>A1_cargo_cagr</code>, <code>A2_TRT_period_change</code>, <code>B3_operating_ratio</code>, <code>B1_revenue_per_tonne</code>, <code>C1_capacity_vs_cargo_growth</code>). Kolkata TRT is calculated (ship-call-weighted KDS + HDC). All-12 cargo row is the printed total; finance rows are SUM12.",
        ["15%", "9%", "9%", "9%", "9%", "13%", "13%", "13%", "10%"], idcol=False)
    f = pd.read_csv(T / "E3_port_cargo_forecasts.csv"); f = f[f.fy == "FY2029-30"].set_index("series")
    ag = pd.read_csv(T / "E3_aggregate_cargo_forecast.csv").set_index("fy").loc["FY2029-30"]
    rows = [[e(NAMES[p]), e(f.loc[p, "model"]), f'{f.loc[p, "forecast_mt"]:.1f}', f'{f.loc[p, "lower80_mt"]:.1f}–{f.loc[p, "upper80_mt"]:.1f}',
             f'{f.loc[p, "historical CAGR FY2010-11->FY2024-25 %"]:.1f}', f'{f.loc[p, "forecast CAGR FY2024-25->FY2029-30 %"]:.1f}'] for p in ORDER]
    rows.append(["<b>All 12 (sum)</b>", "bottom-up", f'<b>{ag.forecast_mt:.1f}</b>', f'{ag.lower80_mt:.0f}–{ag.upper80_mt:.0f}', "2.9", "2.1"])
    out["FORECASTS"] = table("Selected model and FY2029-30 forecast by port",
        ["Port", "Selected model", "FY2029-30 central (MT)", "80% interval (MT)", "Historical CAGR % FY11–25", "Forecast CAGR % FY25–30"],
        rows, "author's analysis (<code>E3_port_cargo_forecasts.csv</code>, <code>E3_aggregate_cargo_forecast.csv</code>).", idcol=False)
    out.update(matrices(f1, f3, f5, f6))
    out.update(extension_tables())
    return out


def matrix(title, sub, rows, cols, cells, legend, src):
    """Grid view of a register: cells[(row, col)] = list of chip HTML. Same data as the table it follows."""
    th = '<th class="corner"></th>' + "".join(f"<th>{c}</th>" for c in cols)
    body = "".join("<tr><th class=rh>" + r + "</th>" + "".join(f'<td>{"".join(cells.get((r, c), [])) or "<span class=empty>–</span>"}</td>' for c in cols) + "</tr>" for r in rows)
    return (f'<div class="tblwrap mxwrap"><div class="exh-label">Table {{{{TB}}}}</div><h4 class="exh-title">{title}</h4>'
            f'<div class="exh-sub">{sub}</div><table class="mx"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'
            f'<div class="mxlegend">{legend}</div><div class="src"><b>Source:</b> {src}</div></div>')


chip = lambda i, t, k: f'<span class="chip {k}"><b>{i}</b> {t}</span>'


def matrices(f1, f3, f5, f6):
    m = {}
    # Table 3 -> problems by category x severity, coloured by confidence
    short = {"P01": "Deendayal turnaround", "P02": "Improvement stalled", "P03": "Non-port waiting", "P04": "Mumbai-JNPA, Kolkata pressure",
             "P05": "Spare capacity in the wrong place", "P06": "Share lost to non-major ports", "P07": "Flat revenue per tonne",
             "P08": "Below-the-line costs (Mumbai)", "P09": "Kolkata finances", "P10": "Inconsistent reporting", "P11": "Port-level satellite gaps",
             "P12": "Thin coastal infrastructure", "P13": "Transhipment abroad", "P14": "Time beyond the berth", "P15": "Green readiness unknown",
             "P16": "Shipbuilding gap"}
    cat = {"A": "A Operational", "B": "B Infrastructure &amp; capacity", "C": "C Financial", "D": "D Governance &amp; data",
           "E": "E Digitalisation", "F": "F Sustainability", "G": "G Strategic &amp; ecosystem"}
    sev = lambda s: "High" if s.startswith("High") else ("Medium" if s.startswith("Medium") else "Low–Medium")
    conf = lambda s: "hi" if s.startswith("High") else ("lo" if s.startswith(("Low", "Medium-Low")) else "md")
    cells = {}
    for r in f1.itertuples():
        cells.setdefault((cat[r.problem_category[0]], sev(r.severity)), []).append(chip(r.problem_id, short[r.problem_id], conf(r.confidence)))
    assert sum(len(v) for v in cells.values()) == len(f1) == 16
    m["PROBLEMS_M"] = matrix("Matrix view: the high-severity problems sit in operations, capacity, finance and strategy",
        "The 16 problems of the previous table by category (rows) and severity (columns); colour shows confidence in the evidence",
        list(cat.values()), ["High", "Medium", "Low–Medium"], cells,
        '<span class="chip hi">High confidence</span><span class="chip md">Medium</span><span class="chip lo">Low</span> &nbsp;Severity and confidence use the first rating in each register entry (e.g. "High (JNPA); Medium (MbPA, SMP)" is placed as High).',
        "author's analysis (<code>F1_problem_register.csv</code>).")
    # Table 5 -> benchmarks by transferability x problem area
    bshort = {"B01": "Ningbo dry-port rail", "B02": "China single customs", "B03": "China shore power", "B04": "China state-financed expansion",
              "B05": "China decentralised management", "B06": "Rotterdam barge planning", "B07": "Rotterdam industry cluster", "B08": "Jebel Ali free zone",
              "B09": "Singapore services cluster", "B10": "Tuas mega-terminal", "B11": "Busan smart port", "B12": "US MARAD grants",
              "B13": "Australia corporatised landlord", "B14": "GPIP integrity &amp; data exchange"}
    area = {"P03": "Measurement &amp; governance", "P10": "Measurement &amp; governance", "P04": "Capacity &amp; operations", "P05": "Capacity &amp; operations",
            "P06": "Market share &amp; finance", "P07": "Market share &amp; finance", "P12": "Hinterland &amp; coastal", "P14": "Hinterland &amp; coastal",
            "P13": "Transhipment &amp; shipbuilding", "P16": "Transhipment &amp; shipbuilding", "P15": "Green ports"}
    cols = ["Measurement &amp; governance", "Capacity &amp; operations", "Market share &amp; finance", "Hinterland &amp; coastal", "Transhipment &amp; shipbuilding", "Green ports"]
    cells = {}
    for r in f3.itertuples():
        tr = r.transferability.split()[0].capitalize()
        for c in sorted({area[p] for p in re.findall(r"P\d\d", r.problem_addressed)}, key=cols.index):
            cells.setdefault((tr, c), []).append(chip(r.benchmark_id, bshort[r.benchmark_id], tr.lower()[:2]))
    m["BENCH_M"] = matrix("Matrix view: two practices can be replicated, most must be adapted, and three are not models to copy",
        "The 14 benchmarks of the previous table by transferability (rows) and the Indian problem area they address (columns); a practice addressing two areas appears twice",
        ["Replicate", "Adapt", "Avoid"], cols, cells,
        "Transferability is the first word of each register rating; B11 is placed under Adapt for its shipbuilding partnership (Avoid for port practices).",
        "author's analysis (<code>F3_international_benchmarks.csv</code>).")
    # Table 7 -> opportunities by capital intensity x horizon
    oshort = {"O1": "Port digitalisation", "O2": "Coastal shipping &amp; waterways", "O3": "Port-led industrial clusters", "O4": "Shipbuilding &amp; repair",
              "O5": "Transhipment &amp; container logistics", "O6": "Green maritime infrastructure", "O7": "Financing, PPP &amp; monetisation", "O8": "Maritime data &amp; intelligence"}
    rowsk = lambda s: "Low / Low–Medium" if s.startswith("Low") else ("Medium / Medium–High" if s.startswith("Medium") else "High")
    hcol = {"Short": "Short", "Short-Medium": "Short–Medium", "Medium-Long": "Medium–Long", "Long": "Long"}
    cells = {}
    for r in f5.itertuples():
        cells.setdefault((rowsk(r.capital_intensity), hcol[r.time_horizon]), []).append(chip(r.opportunity_id, oshort[r.opportunity_id], "md"))
    assert sum(len(v) for v in cells.values()) == 8
    m["OPP_M"] = matrix("Matrix view: the cheap, quick opportunities are data and digital; the large ones are capital-heavy and long-dated",
        "The 8 opportunities of the previous table by capital intensity (rows) and time horizon (columns)",
        ["Low / Low–Medium", "Medium / Medium–High", "High"], list(hcol.values()), cells,
        "O7 is capital-heavy but the capital is private; its horizon is short because the instruments already exist.",
        "author's analysis (<code>F5_opportunity_register.csv</code>).")
    # Table 8 -> recommendations by tier x horizon, coloured by evidence strength
    rshort = {"REC01": "Fix the measurement system", "REC02": "Deendayal port-call diagnostic", "REC03": "Cut non-port waiting", "REC04": "Mumbai-JNPA capacity triggers",
              "REC05": "Use before build", "REC06": "Fund Mumbai's legacy liabilities", "REC07": "Kolkata restructuring", "REC08": "Coastal-cargo capacity",
              "REC09": "Compete commercially", "REC10": "Cut port-to-gate time", "REC11": "Shore-power pilots"}
    tier = lambda s: {"1": "Tier 1 · Do now", "2": "Tier 2 · Plan now", "3": "Tier 3 · Pilot"}[s.strip()[0]]
    ev = lambda s: "hi" if s.startswith("Strong") else ("lo" if s.startswith("Weak") else "md")
    hc = {"Short": "Short", "Short-Medium": "Short–Medium", "Medium": "Medium"}
    cells = {}
    for r in f6.itertuples():
        cells.setdefault((tier(r.priority_tier), hc[r.time_horizon]), []).append(
            chip(r.rec_id, f"{rshort[r.rec_id]} <i>· {e(r.lead_stakeholder)}</i>", ev(r.evidence_strength)))
    assert sum(len(v) for v in cells.values()) == 11
    m["RECS_M"] = matrix("Matrix view: the 'do now' actions are short-horizon and mostly rest on strong evidence",
        "The 11 recommendations of the previous table by priority tier (rows) and time horizon (columns), with the lead stakeholder; colour shows evidence strength",
        ["Tier 1 · Do now", "Tier 2 · Plan now", "Tier 3 · Pilot"], list(hc.values()), cells,
        '<span class="chip hi">Strong evidence</span><span class="chip md">Medium</span><span class="chip lo">Weak</span>',
        "author's analysis (<code>F6_strategic_recommendations.csv</code>).")
    return m


def extension_tables():
    """Tables for the 2026-11-30 additions; data in outputs/extension and Research/SUPPLEMENTARY_RESEARCH/datasets (read only)."""
    t = {}
    X = ROOT / "outputs" / "extension"
    bt = pd.read_csv(X / "X1_longrange_backtest.csv")
    t["BACKTEST47"] = table("Long-horizon backtests: forecasts made in FY2009-10 missed by half; from FY2014-15 the damped trend missed by 7%",
        ["Forecast origin", "Model", "Horizon (years)", "Mean abs. % error", "Error in final year %", "Actuals inside 80% range"],
        [[e(r.origin), e(r.model), r.horizon_years, f"{r.MAPE_all_h:.1f}", f"{r.bias_final_pct:+.1f}", f"{r.coverage80_pct:.0f}%"] for r in bt.itertuples()],
        "MoPSW, Basic Port Statistics 2024-25, Table 3.2.1; author's analysis (<code>outputs/extension/X1_longrange_backtest.csv</code>; statsmodels 0.15).", idcol=False)
    sm_ = pd.read_csv(X / "X4_2047_summary.csv")
    t["SCEN47"] = table("Three paths to FY2046-47: 1,158 to 1,648 MT, against 1,728 MTPA of capacity already in place",
        ["Scenario", "FY2029-30 (MT)", "FY2046-47 (MT)", "80% range", "Utilisation of 1,728 MTPA", "Utilisation of MAKV-scale capacity*", "Basis"],
        [[e(r.scenario), f"{r.fy2029_30:,.0f}", f"<b>{r.fy2046_47:,.0f}</b>", e(r.range80) if isinstance(r.range80, str) else "–", f"{r.util_static_cap_pct:.0f}%", f"{r.util_makv_cap_pct:.0f}%", e(r.basis)] for r in sm_.itertuples()],
        "author's model (<code>outputs/extension/X3_2047_scenarios.csv</code>, <code>X4_2047_summary.csv</code>); capacity: PIB 2290493 (March 2026); MoPSW, MAKV 2047. *Assumes major ports keep their March-2026 share (61%) of the 10,000 MTPA all-port aspiration, about 6,130 MTPA.", idcol=False)
    tm = pd.read_csv(SUPP / "Q8_JNPA_terminal_benchmark_FY25_FY26.csv"); tm = tm[tm.fy == "2025-26"]
    t["JNPA_TERM"] = table("JNPA's container terminals in FY2025-26: size, ships and output differ more than ownership does",
        ["Terminal", "Operator / model", "Quay (m)", "Design cap. (M TEU)", "TEU handled", "TEU per ship-berth-day", "Avg parcel (TEU)", "Total TRT (days)", "Berth occ."],
        [[e(r.terminal), e(r.model), "–" if pd.isna(r.quay_length_m) else f"{r.quay_length_m:,.0f}", "–" if pd.isna(r.design_capacity_mteu) else f"{r.design_capacity_mteu:g}",
          f"{r.teu:,}", f"{r.osbd_teu:,}", f"{r.avg_parcel_teu:,}", f"{r.trt_total_days:.2f}", f"{r.berth_occupancy_pct:.0f}%"] for r in tm.itertuples()],
        "JNPA, Operating Performance Profile and Container Terminals pages (accessed 30 November 2026); FY2025-26 figures are the port's own and unaudited.")
    return t


def assemble(pages=None):
    s = (SRC / "report.html").read_text(encoding="utf-8")
    for k, v in tables().items():
        assert "{{T:%s}}" % k in s, k
        s = s.replace("{{T:%s}}" % k, v)
    n = {"EX": 0, "TB": 0}
    def num(m):
        n[m.group(1)] += 1
        return str(n[m.group(1)])
    s = re.sub(r"\{\{(EX|TB)\}\}", num, s)
    items = re.findall(r'<div class="exh-label">(Exhibit|Table) (\d+)</div>\s*<h4 class="exh-title">(.*?)</h4>', s, re.S)
    s = re.sub(r'(<div class="exh-label">(Exhibit|Table) (\d+)</div>\s*<h4 class="exh-title")',
               lambda m: f'{m.group(1)} id="{m.group(2)[0].lower()}{m.group(3)}"', s)
    pg = lambda key: str(pages.get(key, "")) if pages else "00"
    lox = '<table class="lox">' + "".join(
        f'<tr><td class="k">{k} {i}</td><td><a href="#{k[0].lower()}{i}">{t}</a></td><td class="pg">{pg(re.sub("<.*?>", "", t))}</td></tr>'
        for k, i, t in items) + "</table>"
    chaps = re.findall(r'<section class="chapter" id="(ch\d+)">\s*<div class="ch-num">(\d+)</div>\s*<div class="ch-kicker">(.*?)</div>\s*<h1 class="ch-title">(.*?)</h1>', s, re.S)
    rows = [("grp", "", "Front matter", ""),
            ("lvl0", "executive-summary", "Executive summary", "India's major ports are converting growth into scale, not yet into competitiveness"),
            ("lvl0", "at-a-glance", "Key findings at a glance", "Eight propositions and the strength of the evidence behind each"),
            ("grp", "", "Main report", "")]
    rows += [("lvl0", cid, f'<span class="n">{num_}</span>{kick}', title) for cid, num_, kick, title in chaps]
    rows += [("grp", "", "Back matter", ""),
             ("lvl0", "limitations", "Methodological and data limitations", "Methodological and data limitations"),
             ("lvl0", "references", "References", "References")]
    for aid, t in [("appendix-a", "Appendix A. Port definitions and scope"), ("appendix-b", "Appendix B. Detailed methodology"),
                   ("appendix-c", "Appendix C. Supplementary tables"), ("appendix-d", "Appendix D. Forecast assumptions"),
                   ("appendix-e", "Appendix E. Evidence and source notes")]:
        rows.append(("lvl0", aid, t, t))
    toc = '<table class="toc">' + "".join(
        f'<tr class="grp"><td colspan=2>{lab}</td></tr>' if cls == "grp" else
        f'<tr class="{cls}"><td><a href="#{aid}">{lab}</a></td><td class="pg">{pg(key)}</td></tr>'
        for cls, aid, lab, key in rows) + "</table>"
    s = s.replace("{{TOC}}", toc).replace("{{LOX}}", lox)
    assert "{{" not in s, re.findall(r"\{\{.*?\}\}", s)[:3]
    out = SRC / "_build.html"
    out.write_text(s, encoding="utf-8")
    return out, items, chaps


def render(htmlfile):
    PDF.unlink(missing_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--generate-pdf-document-outline",
                    f"--print-to-pdf={PDF}", htmlfile.as_uri()], check=True, capture_output=True, timeout=240)
    assert PDF.exists()


def outline_pages():
    doc = pdfium.PdfDocument(str(PDF))
    found = {}
    for it in doc.get_toc(max_depth=10):
        title = nk(it.get_title())
        d = it.get_dest()
        if d is not None and title not in found:
            found[title] = d.get_index() + 1
    n = len(doc)
    doc.close()
    return found, n


def plain(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub("<.*?>", "", t))).strip()


f, items, chaps = assemble()
render(f)
found, npages = outline_pages()
pages = {}
for k, i, t in items:
    pages[plain(t)] = found.get(nk(plain(t)), "")
for cid, num_, kick, title in chaps:
    pages[title] = found.get(nk(plain(title)), "")
for key in ["India's major ports are converting growth into scale, not yet into competitiveness",
            "Eight propositions and the strength of the evidence behind each", "Methodological and data limitations", "References",
            "Appendix A. Port definitions and scope", "Appendix B. Detailed methodology", "Appendix C. Supplementary tables",
            "Appendix D. Forecast assumptions", "Appendix E. Evidence and source notes"]:
    pages[key] = found.get(nk(key), "")
# TOC keys for chapters are the raw title strings; LOX keys are tag-stripped titles
pages = {k: v for k, v in pages.items()}
missing = [k for k, v in pages.items() if v == ""]
f, items, chaps = assemble({**pages, **{plain(k): v for k, v in pages.items()}})
render(f)
found2, npages2 = outline_pages()
assert npages2 == npages, (npages, npages2)
print(f"pages: {npages2}; exhibits+tables: {len(items)}; chapters: {len(chaps)}; missing page refs: {missing}")

QA.mkdir(parents=True, exist_ok=True)
doc = pdfium.PdfDocument(str(PDF))
for i in range(len(doc)):
    doc[i].render(scale=0.9).to_pil().save(QA / f"p{i + 1:03d}.png")
doc.close()
print("QA pages in", QA)
