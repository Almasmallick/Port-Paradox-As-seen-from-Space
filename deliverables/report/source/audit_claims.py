"""Stage 1 claim audit: recompute every headline number from the A1-F tables (read-only).

Run: E:\\tools\\conda-envs\\portparadox\\python.exe deliverables/report/source/audit_claims.py
Writes deliverables/report/source/claim_checks.csv. Never writes to outputs/.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "outputs" / "tables"
rd = lambda n: pd.read_csv(T / f"{n}.csv")

P = rd("port_year_panel")
v = lambda e, fy, c: float(P.loc[(P.entity == e) & (P.fy == fy), c].iloc[0])
cagr = lambda a, b, n: ((b / a) ** (1 / n) - 1) * 100
PORTS = ["ChPA", "CoPA", "DPA", "JNPA", "KPL", "MbPA", "MoPA", "NMPA", "PPA", "SMP", "VOCPA", "VPA"]

rows = []
def chk(cid, claim, claimed, got, tol, src, period):
    rows.append(dict(check_id=cid, claim=claim, claimed=claimed, recomputed=round(got, 3),
                     abs_diff=round(abs(got - claimed), 3), tolerance=tol,
                     status="PASS" if abs(got - claimed) <= tol else "FAIL", source=src, period=period))

# A1 cargo
a0, a9, a14 = v("ALL", "FY2010-11", "cargo_handled"), v("ALL", "FY2019-20", "cargo_handled"), v("ALL", "FY2024-25", "cargo_handled")
chk("A1-1", "Major-port cargo FY2010-11 (MT)", 570.1, a0, 0.05, "port_year_panel ALL", "FY2010-11")
chk("A1-2", "Major-port cargo FY2024-25 (MT)", 854.9, a14, 0.05, "port_year_panel ALL", "FY2024-25")
chk("A1-3", "CAGR 14y (%)", 2.94, cagr(a0, a14, 14), 0.01, "port_year_panel ALL", "FY2010-11..FY2024-25")
chk("A1-4", "CAGR pre-COVID 9y (%)", 2.39, cagr(a0, a9, 9), 0.01, "port_year_panel ALL", "FY2010-11..FY2019-20")
chk("A1-5", "CAGR recent 5y (%)", 3.93, cagr(a9, a14, 5), 0.01, "port_year_panel ALL", "FY2019-20..FY2024-25")
i0, i14 = v("INDIA", "FY2010-11", "cargo_handled"), v("INDIA", "FY2024-25", "cargo_handled")
chk("A1-6", "Major share of all-India cargo FY2010-11 (%)", 64.4, a0 / i0 * 100, 0.05, "port_year_panel ALL/INDIA", "FY2010-11")
chk("A1-7", "Major share of all-India cargo FY2024-25 (%)", 53.5, a14 / i14 * 100, 0.05, "port_year_panel ALL/INDIA", "FY2024-25")
chk("A1-8", "Non-major CAGR (%)", 6.31, cagr(i0 - a0, i14 - a14, 14), 0.01, "INDIA - ALL", "FY2010-11..FY2024-25")
chk("A1-9", "Major share of all-India increase (%)", 40.0, (a14 - a0) / (i14 - i0) * 100, 0.05, "INDIA, ALL", "FY2010-11..FY2024-25")
d12 = sum(v(p, "FY2024-25", "cargo_handled") - v(p, "FY2010-11", "cargo_handled") for p in PORTS)
dP = v("PPA", "FY2024-25", "cargo_handled") - v("PPA", "FY2010-11", "cargo_handled")
dD = v("DPA", "FY2024-25", "cargo_handled") - v("DPA", "FY2010-11", "cargo_handled")
chk("A1-10", "12-port cargo increase (MT)", 284.8, d12, 0.1, "port_year_panel ports", "FY2010-11..FY2024-25")
chk("A1-11", "Paradip + Deendayal share of increase (%)", 57.1, (dP + dD) / d12 * 100, 0.1, "port_year_panel", "FY2010-11..FY2024-25")
for p, c in [("KPL", 11.16), ("PPA", 7.31), ("MoPA", -7.00), ("ChPA", -0.80)]:
    chk(f"A1-{p}", f"{p} cargo CAGR 14y (%)", c, cagr(v(p, "FY2010-11", "cargo_handled"), v(p, "FY2024-25", "cargo_handled"), 14), 0.01, "port_year_panel", "FY2010-11..FY2024-25")
chk("A1-12", "Container cargo all major FY2024-25 (MT)", 193.52, v("ALL", "FY2024-25", "container_cargo"), 0.01, "port_year_panel ALL", "FY2024-25")

# A2 operations (TRT in hours; two definition periods)
tr = rd("A2_TRT_period_change")
g = lambda e, per, c: float(tr.loc[(tr.entity == e) & (tr.period == per), c].iloc[0])
chk("A2-1", "ALL TRT old def. start (h)", 127.0, g("ALL", "old", "start h"), 0.05, "A2_TRT_period_change", "FY2010-11")
chk("A2-2", "ALL TRT old def. end (h)", 65.5, g("ALL", "old", "end h"), 0.05, "A2_TRT_period_change", "FY2018-19")
chk("A2-3", "ALL TRT old-def trend (%/yr)", -7.2, g("ALL", "old", "trend %/yr"), 0.05, "A2_TRT_period_change", "old def.")
chk("A2-4", "ALL TRT revised start (h)", 50.9, g("ALL", "revised", "start h"), 0.05, "A2_TRT_period_change", "FY2019-20")
chk("A2-5", "ALL TRT revised end (h)", 58.6, g("ALL", "revised", "end h"), 0.05, "A2_TRT_period_change", "FY2024-25")
chk("A2-6", "DPA TRT revised start (h)", 61.0, g("DPA", "revised", "start h"), 0.05, "A2_TRT_period_change", "FY2019-20")
chk("A2-7", "DPA TRT revised end (h)", 125.8, g("DPA", "revised", "end h"), 0.05, "A2_TRT_period_change", "FY2024-25")
chk("A2-8", "JNPA TRT revised end (h)", 26.4, g("JNPA", "revised", "end h"), 0.05, "A2_TRT_period_change", "FY2024-25")
chk("A2-9", "PPA TRT revised end (h)", 44.9, g("PPA", "revised", "end h"), 0.05, "A2_TRT_period_change", "FY2024-25")
chk("A2-10", "ALL TRT step at definition break (%)",
    -22.3, (v("ALL", "FY2019-20", "turnaround_time") / v("ALL", "FY2018-19", "turnaround_time") - 1) * 100, 0.1, "port_year_panel ALL", "FY2018-19->FY2019-20")
chk("A2-11", "ALL PBDT FY2024-25 (h)", 23.55, v("ALL", "FY2024-25", "pre_berthing_wait_total"), 0.01, "port_year_panel ALL", "FY2024-25")
chk("A2-12", "DPA PBDT FY2024-25 (h)", 68.8, v("DPA", "FY2024-25", "pre_berthing_wait_total"), 0.05, "port_year_panel DPA", "FY2024-25")
os_ = lambda a, b: (v("ALL", a, "output_per_ship_berth_day") + v("ALL", b, "output_per_ship_berth_day")) / 2
chk("A2-13", "ALL OSBD 2-yr avg FY2010-12 (t)", 9858, os_("FY2010-11", "FY2011-12"), 1, "port_year_panel ALL", "FY2010-12")
chk("A2-14", "ALL OSBD 2-yr avg FY2017-19 (t)", 21210, os_("FY2017-18", "FY2018-19"), 1, "port_year_panel ALL", "FY2017-19")

# B finance (SUM12, real FY2024-25 Rs)
bt = rd("B1_revenue_trends"); s = bt[bt.entity == "SUM12"].set_index("fy")
chk("B-1", "SUM12 operating income FY2010-11 nominal (Rs cr)", 7577, s.loc["FY2010-11", "operating_income_nom"], 1, "B1_revenue_trends", "FY2010-11")
chk("B-2", "SUM12 operating income FY2024-25 (Rs cr)", 21243, s.loc["FY2024-25", "operating_income_nom"], 1, "B1_revenue_trends", "FY2024-25")
chk("B-3", "SUM12 nominal income CAGR (%)", 7.6, cagr(s.loc["FY2010-11", "operating_income_nom"], s.loc["FY2024-25", "operating_income_nom"], 14), 0.05, "B1_revenue_trends", "FY2010-11..FY2024-25")
chk("B-4", "SUM12 real income CAGR (%)", 3.0, cagr(s.loc["FY2010-11", "operating_income_real"], s.loc["FY2024-25", "operating_income_real"], 14), 0.05, "B1_revenue_trends", "FY2010-11..FY2024-25")
rt = rd("B1_revenue_per_tonne"); r = rt[rt.entity == "SUM12"].set_index("fy")
chk("B-5", "SUM12 real revenue per tonne FY2010-11 (Rs)", 247.7, r.loc["FY2010-11", "rev_per_tonne_real_rs"], 0.05, "B1_revenue_per_tonne", "FY2010-11")
chk("B-6", "SUM12 real revenue per tonne FY2024-25 (Rs)", 248.5, r.loc["FY2024-25", "rev_per_tonne_real_rs"], 0.05, "B1_revenue_per_tonne", "FY2024-25")
orr = rd("B3_operating_ratio"); o = orr[orr.entity == "SUM12"].set_index("fy")
defl = s["deflator_fy2022_23_100"]; base = defl["FY2024-25"]
opt = lambda fy: o.loc[fy, "operating_expenditure_nom"] * base / defl[fy] * 10 / s.loc[fy, "cargo_mt"]
chk("B-7", "SUM12 real opex per tonne FY2010-11 (Rs)", 160, opt("FY2010-11"), 0.5, "B3 + B1 deflator", "FY2010-11")
chk("B-8", "SUM12 real opex per tonne FY2024-25 (Rs)", 105, opt("FY2024-25"), 0.5, "B3 + B1 deflator", "FY2024-25")
avg2 = lambda a, b: (o.loc[a, "operating_ratio_calculated"] + o.loc[b, "operating_ratio_calculated"]) / 2
chk("B-9", "SUM12 operating ratio 2-yr avg FY2010-12 (%)", 65.9, avg2("FY2010-11", "FY2011-12"), 0.05, "B3_operating_ratio", "FY2010-12")
chk("B-10", "SUM12 operating ratio 2-yr avg FY2023-25 (%)", 42.6, avg2("FY2023-24", "FY2024-25"), 0.05, "B3_operating_ratio", "FY2023-25")
sp = rd("B4_surplus_and_profitability")
chk("B-11", "Mumbai loss years (of 15)", 11, int(sp[(sp.entity == "MbPA")].loss_year.sum()), 0, "B4_surplus_and_profitability", "FY2010-11..FY2024-25")

# C capacity
cc = rd("C1_capacity_vs_cargo_growth").set_index("entity")
chk("C-1", "System utilisation FY2024-25 (%)", 50.9, cc.loc["SUM12", "utilisation FY2024-25 %"], 0.05, "C1_capacity_vs_cargo_growth", "FY2024-25")
chk("C-2", "System headroom FY2024-25 (MT)", 826, cc.loc["SUM12", "headroom FY2024-25 MT"], 0.5, "C1_capacity_vs_cargo_growth", "FY2024-25")
for p, c in [("MbPA", 79.7), ("SMP", 70.1), ("JNPA", 61.0), ("MoPA", 30.6)]:
    chk(f"C-{p}", f"{p} utilisation 2-yr avg FY2023-25 (%)", c, cc.loc[p, "utilisation 2-yr avg end %"], 0.05, "C1_capacity_vs_cargo_growth", "FY2023-25")

# D PortWatch
d2 = rd("D2_cargo_growth_agreement").set_index("geography")
chk("D-1", "Official overseas cargo CAGR, 11 geographies (%)", 5.78, d2.loc["ALL 11 GEOGRAPHIES", "CAGR official %"], 0.01, "D2_cargo_growth_agreement", "FY2020-21..FY2024-25")
chk("D-2", "PortWatch trade CAGR, 11 geographies (%)", 5.84, d2.loc["ALL 11 GEOGRAPHIES", "CAGR PortWatch %"], 0.01, "D2_cargo_growth_agreement", "FY2020-21..FY2024-25")
chk("D-3", "DPA PortWatch/official ratio (mean)", 0.315, d2.loc["DPA", "mean ratio PW/official"], 0.001, "D2_cargo_growth_agreement", "FY2020-21..FY2024-25")
pc = lambda c: v("PPA", "FY2024-25", c) - v("PPA", "FY2020-21", c)
chk("D-4", "Paradip coastal share of FY2020-25 increase (%)", 92, pc("coastal_cargo") / pc("cargo_handled") * 100, 0.5, "port_year_panel PPA", "FY2020-21..FY2024-25")

# E forecast
ea = rd("E3_aggregate_cargo_forecast").set_index("fy")
chk("E-1", "FY2029-30 central (MT)", 946.2, ea.loc["FY2029-30", "forecast_mt"], 0.05, "E3_aggregate_cargo_forecast", "FY2029-30")
chk("E-2", "FY2029-30 80% low (MT)", 884, ea.loc["FY2029-30", "lower80_mt"], 0.5, "E3_aggregate_cargo_forecast", "FY2029-30")
chk("E-3", "FY2029-30 80% high (MT)", 1091, ea.loc["FY2029-30", "upper80_mt"], 0.5, "E3_aggregate_cargo_forecast", "FY2029-30")
chk("E-4", "Forecast CAGR FY2024-25..FY2029-30 (%)", 2.05, cagr(a14, ea.loc["FY2029-30", "forecast_mt"], 5), 0.01, "E3 + panel", "FY2024-25..FY2029-30")
e5 = rd("E5_capacity_adequacy").set_index("series")
for p, c, h in [("MbPA", 79, 104), ("JNPA", 70, 100), ("SMP", 69, 83), ("KPL", 64, 105), ("PPA", 63, 71)]:
    chk(f"E-{p}c", f"{p} projected utilisation FY2029-30 central (%)", c, e5.loc[p, "projected utilisation FY2029-30 % (central)"], 0.5, "E5_capacity_adequacy", "FY2029-30")
    chk(f"E-{p}h", f"{p} projected utilisation FY2029-30 80% high (%)", h, e5.loc[p, "projected utilisation FY2029-30 % (80% high)"], 0.5, "E5_capacity_adequacy", "FY2029-30")
chk("E-5", "System projected utilisation FY2029-30 (%)", 56, e5.loc["SUM12", "projected utilisation FY2029-30 % (central)"], 0.5, "E5_capacity_adequacy", "FY2029-30")

# F2 2008 Perspective Plan (S03 p36 values; actuals from panel)
plan, base_maj, base_all = 1595.07, 519.16, 739.16
share = base_maj / base_all
cf = i14 * share
chk("F-1", "Plan vs actual gap (MT)", 740.2, plan - a14, 0.05, "S03 p36; panel ALL", "plan FY2025-26 vs actual FY2024-25")
chk("F-2", "Major share FY2007-08 (%)", 70.24, share * 100, 0.01, "S03 p2", "FY2007-08")
chk("F-3", "Constant-share counterfactual (MT)", 1121.9, cf, 0.1, "calculated", "FY2024-25")
chk("F-4", "Share-shift component (%)", 36, (cf - a14) / (plan - a14) * 100, 0.5, "calculated", "")
chk("F-5", "Slower-growth component (%)", 64, (plan - cf) / (plan - a14) * 100, 0.5, "calculated", "")
chk("F-6", "Plan implied CAGR (%)", 6.43, cagr(base_maj, plan, 18), 0.01, "calculated", "FY2007-08..FY2025-26")
chk("F-7", "Actual major CAGR since FY2007-08 (%)", 2.98, cagr(base_maj, a14, 17), 0.01, "calculated", "FY2007-08..FY2024-25")
chk("F-8", "Actual all-India CAGR since FY2007-08 (%)", 4.64, cagr(base_all, i14, 17), 0.01, "calculated", "FY2007-08..FY2024-25")
chk("F-9", "All-India cargo FY2024-25 (MT)", 1597.27, i14, 0.01, "port_year_panel INDIA", "FY2024-25")
# Mumbai FY2024-25 bridge (S41)
chk("F-10", "Mumbai deficit before tax = op. surplus + F&M income - F&M expenditure (Rs cr)", -1031.73, 1359.49 + 370.07 - 2761.29, 0.01, "F2_mumbai_fy2025_bridge", "FY2024-25")
chk("F-11", "Retirement charges / operating surplus (x)", 1.83, (2176.50 + 317.21) / 1359.49, 0.005, "F2_mumbai_fy2025_bridge", "FY2024-25")
chk("F-12", "Pension + gratuity charges (Rs cr)", 2493.71, 2176.50 + 317.21, 0.01, "F2_mumbai_fy2025_bridge", "FY2024-25")
chk("F-13", "Schedule XII components sum to total (Rs cr)", 2761.29, 2176.50 + 317.21 + 203.64 + 63.94, 0.01, "F2_mumbai_fy2025_bridge", "FY2024-25")

out = pd.DataFrame(rows)
out.to_csv(Path(__file__).with_name("claim_checks.csv"), index=False)
print(out.status.value_counts().to_string())
print(out[out.status == "FAIL"].to_string())
