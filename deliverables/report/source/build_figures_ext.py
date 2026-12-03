"""New exhibits for the 2026-11-30 revision (Q8, Q13, Ch. 18 long-range outlook, Ch. 19 space resources).
Reads only: Research/SUPPLEMENTARY_RESEARCH/datasets/*.csv and outputs/extension/X*.csv. Writes to deliverables/report/assets/.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = Path(__file__).resolve().parents[3]
SUP = ROOT.parent / "Research" / "SUPPLEMENTARY_RESEARCH" / "datasets"
EXT = ROOT / "outputs" / "extension"
OUT = ROOT / "deliverables" / "report" / "assets"
for f in ["segoeui.ttf", "segoeuib.ttf"]:
    fm.fontManager.addfont(f"C:/Windows/Fonts/{f}")
INK, TEAL, GREY, RULE, AMBER = "#0B1F3A", "#0E7C7B", "#8A94A3", "#D5DAE1", "#C98A2B"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 9, "axes.edgecolor": RULE, "axes.labelcolor": INK,
                     "xtick.color": "#4A5566", "ytick.color": "#4A5566", "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 220, "savefig.bbox": "tight"})

# Q8: CAG 2010-15 (left) and JNPA terminals FY2025-26 (right)
cag = pd.read_csv(SUP / "Q8_CAG2015_JNPT_terminal_comparison_2010_15.csv")
tm = pd.read_csv(SUP / "Q8_JNPA_terminal_benchmark_FY25_FY26.csv"); tm = tm[tm.fy == "2025-26"].sort_values("osbd_teu")
fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1.15, 1]})
lab = {"GTICT (PPP)": "GTI (PPP)", "NSICT (PPP)": "NSICT (PPP)", "JNPCT (port-operated)": "JNPCT (port-run)"}
for t, c, lw in (("GTICT (PPP)", INK, 1.6), ("NSICT (PPP)", GREY, 1.6), ("JNPCT (port-operated)", TEAL, 2.4)):
    s = cag[cag.terminal == t]
    a.plot(range(5), s.aosbd_tonnes / 1000, color=c, lw=lw, marker="o", ms=3)
    a.text(4.15, s.aosbd_tonnes.iloc[-1] / 1000 + {"NSICT (PPP)": 1.6, "JNPCT (port-operated)": -1.6}.get(t, 0), lab[t], va="center", fontsize=7.6, color=c)
a.set_xticks(range(5)); a.set_xticklabels([f[2:] for f in cag[cag.terminal == "GTICT (PPP)"].fy], fontsize=7.5)
a.set_xlim(-0.2, 5.6); a.set_ylim(0, 52); a.set_ylabel("'000 t per ship-berth-day"); a.set_title("2010-15: same port, same cargo (CAG)", fontsize=8.6, loc="left", color=INK)
cols = [TEAL if t == "NSFT" else (RULE if t == "NSDT" else GREY) for t in tm.terminal]
b.barh(tm.terminal.str.replace(" (APMT)", ""), tm.osbd_teu, color=cols)
for i, (v, p) in enumerate(zip(tm.osbd_teu, tm.avg_parcel_teu)):
    b.text(v + 60, i, f"{v:,}  (parcel {p:,} TEU)", va="center", fontsize=7.3, color=INK)
b.set_xlim(0, 6900); b.set_xlabel("TEU per ship-berth-day"); b.set_title("FY2025-26: all PPP; NSFT = ex-JNPCT", fontsize=8.6, loc="left", color=INK)
fig.tight_layout(); fig.savefig(OUT / "fig_q8_ppp.png"); plt.close(fig)

# Q13: capex by port FY21-FY25 with capacity added
c13 = pd.read_csv(SUP / "Q13_capex_vs_cargo_capacity_FY21_FY25.csv").sort_values("actual_capex_FY21_FY25_rs_cr")
nm = {"JNPA": "JNPA", "DPA": "Deendayal", "SMP": "Kolkata (SMP)", "KPL": "Kamarajar", "MbPA": "Mumbai", "PPA": "Paradip", "VOCPA": "V.O. Chidambaranar",
      "VPA": "Visakhapatnam", "MoPA": "Mormugao", "ChPA": "Chennai", "NMPA": "New Mangalore", "CoPA": "Cochin"}
fig, ax = plt.subplots(figsize=(7.0, 3.3))
ax.barh(c13.entity.map(nm), c13.actual_capex_FY21_FY25_rs_cr, color=[TEAL if e == "JNPA" else RULE for e in c13.entity])
for i, (v, k) in enumerate(zip(c13.actual_capex_FY21_FY25_rs_cr, c13.capacity_change_FY20_FY25_mt)):
    ax.text(v + 80, i, f"Rs {v:,.0f} cr   capacity +{k:g} MT", va="center", fontsize=7.4, color=INK)
ax.set_xlim(0, 10200); ax.set_xlabel("Central plan actual capex, FY2020-21 to FY2024-25 (Rs crore, nominal)")
fig.tight_layout(); fig.savefig(OUT / "fig_q13_capex.png"); plt.close(fig)

# Ch. 18: fan chart to FY2046-47
hist = [156.64, 166.50, 179.02, 195.89, 215.21, 227.26, 251.66, 251.74, 271.97, 281.13, 287.58, 313.55, 344.80, 383.76,
        423.57, 463.78, 519.31, 530.80, 561.09, 570.09, 560.19, 545.83, 555.49, 581.34, 605.89, 648.47, 679.47, 699.17,
        704.93, 672.68, 720.05, 784.30, 819.29, 854.86]
hx = list(range(1991, 2025)); sc = pd.read_csv(EXT / "X3_2047_scenarios.csv"); fx = list(range(2025, 2025 + len(sc)))
fig, ax = plt.subplots(figsize=(7.2, 3.6))
ax.plot(hx, hist, color=INK, lw=1.8)
ax.fill_between(fx, sc.S1_lo80, sc.S1_hi80, color=TEAL, alpha=0.15, lw=0)
ax.plot(fx, sc.S1_trend_central, color=TEAL, lw=2.2)
ax.plot(fx, sc.S2_energy_transition, color=AMBER, lw=1.8, ls="--")
ax.plot(fx, sc.S3_policy_target_path, color=GREY, lw=1.6, ls=":")
ax.axhline(1728, color=INK, lw=0.8, ls=(0, (2, 2))); ax.text(1992, 1758, "Major-port capacity, March 2026: 1,728 MTPA", fontsize=7.4, color=INK)
ax.scatter([2025], [914.73], color=INK, s=14, zorder=5); ax.text(2024.3, 960, "FY26 provisional", fontsize=7, color=INK, ha="right")
end = fx[-1]
for v, t, c in ((sc.S3_policy_target_path.iloc[-1], "S3 policy target path", GREY), (sc.S1_trend_central.iloc[-1], "S1 trend (central)", TEAL),
                (sc.S2_energy_transition.iloc[-1], "S2 energy transition", AMBER)):
    ax.text(end + 0.6, v, f"{t}  {v:,.0f}", va="center", fontsize=7.4, color=c)
ax.text(2032, 830, "shaded: 80% range of the central model", fontsize=7, color=TEAL)
ax.set_xlim(1990, 2058); ax.set_ylim(0, 1900); ax.set_ylabel("Cargo, million tonnes")
ax.set_xticks([1991, 2000, 2010, 2020, 2030, 2040, 2046]); ax.set_xticklabels(["FY92", "FY01", "FY11", "FY21", "FY31", "FY41", "FY47"])
fig.tight_layout(); fig.savefig(OUT / "fig_2047_fan.png"); plt.close(fig)

# Ch. 18: energy-transition decomposition
fig, ax = plt.subplots(figsize=(7.0, 2.9))
for col, c, ls, lab_ in (("coal_trend", GREY, ":", "Coal, trend share"), ("coal_transition", INK, "-", "Coal, transition"),
                         ("pol_trend", "#B7C2CF", ":", "POL, trend share"), ("pol_transition", TEAL, "-", "POL, transition"),
                         ("green_ammonia_exports", AMBER, "-", "Green ammonia exports")):
    ax.plot(fx, sc[col], color=c, ls=ls, lw=1.9 if ls == "-" else 1.4)
    ax.text(fx[-1] + 0.5, sc[col].iloc[-1], f"{lab_}  {sc[col].iloc[-1]:.0f}", va="center", fontsize=7.2, color=c)
ax.set_xlim(2024.5, 2055.5); ax.set_ylabel("Million tonnes"); ax.set_xticks([2025, 2030, 2035, 2040, 2046]); ax.set_xticklabels(["FY26", "FY31", "FY36", "FY41", "FY47"])
fig.tight_layout(); fig.savefig(OUT / "fig_2047_transition.png"); plt.close(fig)

# Ch. 19: space-resources horizon timeline (dated items from the cited sources only)
ev = [(2025, "Space-mining market valued at USD 1.44 bn (market-research estimate)", "Fortune Business Insights 2026"),
      (2025, "AstroForge launches Odin (USD 6.5m) towards an asteroid; contact problems follow", "BBC Future 2025"),
      (2025, "Deendayal, V.O. Chidambaranar and Paradip named green-hydrogen hubs", "PIB 2025"),
      (2034, "Market study projects USD 4.07 bn; water/ice the largest segment", "Fortune Business Insights 2026"),
      (2035, "Space economy forecast quoted at USD 1.8 trillion", "BBC Future 2025"),
      (2040, "End of a phased interplanetary-logistics governance roadmap (2025-2040)", "Santos and Carvalho 2026"),
      (2047, "India@100: MAKV 2047 port targets (10,000+ MTPA capacity)", "MoPSW, MAKV 2047"),
      (2055, "Sceptics: asteroid mining still about 30 years away", "BBC Future 2025")]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
n = len(ev)
ax.plot([0, 0], [-0.5, n - 0.5], color=RULE, lw=2)
for i, (yr_, t, s_) in enumerate(ev):
    yy = n - 1 - i; inside = yr_ <= 2047
    ax.scatter([0], [yy], s=40, color=TEAL if inside else GREY, zorder=3)
    ax.text(-0.15, yy, str(yr_), ha="right", va="center", fontsize=8.2, fontweight="bold", color=INK)
    ax.text(0.15, yy, t, ha="left", va="center", fontsize=7.8, color=INK)
    ax.text(9.7, yy, s_, ha="right", va="center", fontsize=6.8, color=GREY, style="italic")
ax.set_xlim(-1.2, 9.8); ax.set_ylim(-0.6, n - 0.4); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT / "fig_space_timeline.png"); plt.close(fig)
print("ext figures written")
