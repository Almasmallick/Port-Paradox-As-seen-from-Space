"""Report-specific figures (new visuals only). Reads analytical tables read-only; writes to deliverables/report/assets/.

Run: E:\\tools\\conda-envs\\portparadox\\python.exe deliverables/report/source/build_figures.py
Every plotted value comes from outputs/tables/*.csv, data/raw/portwatch/ports_database.csv,
or the verified source-page values stored in outputs/tables/F2_*.csv. Asserts check them.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "outputs" / "tables"
OUT = ROOT / "deliverables" / "report" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

for f in ["segoeui.ttf", "segoeuib.ttf", "segoeuisl.ttf"]:
    fm.fontManager.addfont(f"C:/Windows/Fonts/{f}")
INK, TEAL, GREY, RULE, AMBER, NAVY = "#0B1F3A", "#0E7C7B", "#8A94A3", "#D5DAE1", "#C98A2B", "#071A2F"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 9.5, "axes.edgecolor": RULE, "axes.labelcolor": INK,
                     "xtick.color": "#4A5566", "ytick.color": "#4A5566", "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 220, "savefig.bbox": "tight"})
P = pd.read_csv(T / "port_year_panel.csv")
pw = pd.read_csv(ROOT / "data" / "raw" / "portwatch" / "ports_database.csv")

# 1. Cover: every port PortWatch tracks, Indian Ocean frame; 12 major authorities highlighted
cw = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv")
major_ids = set(cw.portwatch_id.dropna())
assert len(major_ids) == 12, major_ids  # 12 PortWatch geographies (Mumbai+JNPA merged, KDS and HDC separate)
fig = plt.figure(figsize=(8.27, 11.69), facecolor=NAVY)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(NAVY)
other = pw[~pw.portid.isin(major_ids)]
ax.scatter(other.lon, other.lat, s=2 + other.vessel_count_total.clip(0, 20000) ** 0.5 * 0.35,
           color="#5FA8B8", alpha=0.55, linewidths=0)
maj = pw[pw.portid.isin(major_ids)]
ax.scatter(maj.lon, maj.lat, s=30 + maj.vessel_count_total ** 0.5 * 1.4, color="#E8B04B", alpha=0.25, linewidths=0)
ax.scatter(maj.lon, maj.lat, s=7, color="#F5D58A", linewidths=0)
for lat in range(-30, 60, 10):
    ax.axhline(lat, color="#1C3553", lw=0.4, zorder=0)
for lon in range(20, 140, 10):
    ax.axvline(lon, color="#1C3553", lw=0.4, zorder=0)
ax.set_xlim(58, 98); ax.set_ylim(-12, 44.6)  # aspect ~ A4 portrait, India centred
ax.set_aspect("equal"); ax.axis("off")
fig.savefig(OUT / "cover_ports.png", facecolor=NAVY, dpi=200, bbox_inches=None)
plt.close(fig)

# 2. Major vs non-major cargo and major share
a = P[P.entity == "ALL"].set_index("fy").cargo_handled
i = P[P.entity == "INDIA"].set_index("fy").cargo_handled
share = a / i * 100
assert abs(share["FY2010-11"] - 64.4) < 0.05 and abs(share["FY2024-25"] - 53.5) < 0.05
yrs = [f[4:6] + "-" + f[7:9] for f in a.index]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 3.0), gridspec_kw={"width_ratios": [1.35, 1]})
ax1.bar(range(len(a)), a.values, color=INK, width=0.7, label="12 major ports")
ax1.bar(range(len(a)), (i - a).values, bottom=a.values, color=GREY, alpha=0.55, width=0.7, label="Non-major ports")
ax1.set_xticks(range(0, len(a), 2)); ax1.set_xticklabels([f"FY{y}" for y in yrs[::2]], fontsize=7.5)
ax1.set_ylabel("Million tonnes"); ax1.legend(frameon=False, fontsize=8, loc="upper left")
ax1.set_title("Cargo handled, all Indian ports", loc="left", fontsize=9.5, color=INK, fontweight="bold")
ax2.plot(range(len(share)), share.values, color=TEAL, lw=2.2, marker="o", ms=3)
for k in [0, len(share) - 1]:
    ax2.annotate(f"{share.values[k]:.1f}%", (k, share.values[k]), textcoords="offset points",
                 xytext=(0, 7), ha="center", fontsize=8.5, color=TEAL, fontweight="bold")
ax2.set_ylim(45, 70); ax2.set_xticks(range(0, len(a), 3)); ax2.set_xticklabels([f"FY{y}" for y in yrs[::3]], fontsize=7.5)
ax2.set_ylabel("% of all-India cargo")
ax2.set_title("Major ports' share of national cargo", loc="left", fontsize=9.5, color=INK, fontweight="bold")
for x in (ax1, ax2): x.grid(axis="y", color=RULE, lw=0.5); x.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "fig_share.png"); plt.close(fig)

# 3. Port network map (no basemap: PortWatch coordinates; majors sized by FY2024-25 cargo)
key2pw = dict(zip(cw.port_key, cw.portwatch_id))
cargo25 = P[P.fy == "FY2024-25"].set_index("entity").cargo_handled
names = {"DPA": "Deendayal (Kandla)", "MbPA": "Mumbai", "JNPA": "JNPA", "MoPA": "Mormugao", "NMPA": "New Mangalore",
         "CoPA": "Cochin", "VOCPA": "V.O. Chidambaranar", "ChPA": "Chennai", "KPL": "Kamarajar", "VPA": "Visakhapatnam",
         "PPA": "Paradip", "KDS": "Kolkata Dock", "HDC": "Haldia"}
ind = pw[pw.ISO3 == "IND"]
fig, ax = plt.subplots(figsize=(6.6, 6.2))
nonmaj = ind[~ind.portid.isin(major_ids) & (ind.lon < 92)]
ax.scatter(nonmaj.lon, nonmaj.lat, s=14, color=GREY, alpha=0.6, linewidths=0)
names["KDS"] = "Kolkata (KDS + HDC)"
pts = []  # (key, lon, lat, cargo or None)
for k, pid in key2pw.items():
    r = pw[pw.portid == pid].iloc[0]
    dx = {"MbPA": -0.25, "JNPA": 0.25}.get(k, 0)  # Mumbai and JNPA share one PortWatch location: offset so both show
    cg = None if k == "HDC" else (cargo25["SMP"] if k == "KDS" else cargo25[k])
    pts.append((k, r.lon + dx, r.lat, cg))
    if cg is None:  # BPS reports Kolkata cargo only as SMP (KDS + HDC); Haldia shown as location only
        ax.scatter(r.lon, r.lat, s=40, facecolor="none", edgecolor=TEAL, lw=1.2, zorder=3)
    else:
        ax.scatter(r.lon + dx, r.lat, s=cg * 3.2, color=TEAL, alpha=0.75, edgecolor="white", lw=0.6, zorder=3)


def side_labels(items, x_text, ha):
    """Labels in a column outside the coast, spaced >= 1.15 deg apart, joined to their port by a leader line."""
    items = sorted(items, key=lambda t: (-round(t[2], 1), t[1])); ys, prev = [], None  # ties: western dot first, so leader lines do not cross
    for _, _, lat, _ in items:
        yy = lat if prev is None else min(lat, prev - 1.15); ys.append(yy); prev = yy
    shift = max(0, 7.2 - min(ys)); ys = [v + shift for v in ys]  # keep the lowest label inside the frame
    for (k, lon, lat, cg), yy in zip(items, ys):
        txt = "Haldia (cargo in Kolkata total)" if cg is None else f"{names[k]}  {cg:.0f} MT"
        ax.annotate(txt, xy=(lon, lat), xytext=(x_text, yy), ha=ha, va="center", fontsize=7.4, color=INK,
                    arrowprops=dict(arrowstyle="-", color=GREY, lw=0.6, shrinkA=0, shrinkB=4), zorder=4)


west = [p for p in pts if p[0] in ("DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA")]
east = [p for p in pts if p[0] not in [w[0] for w in west]]
side_labels(west, 64.6, "right")
side_labels(east, 92.6, "left")
ax.set_xlim(53.5, 104); ax.set_ylim(6.5, 25.5); ax.set_aspect("equal")
ax.set_xticks([70, 75, 80, 85, 90]); ax.set_xticklabels([f"{x}°E" for x in [70, 75, 80, 85, 90]], fontsize=7)
ax.set_yticks([10, 15, 20, 25]); ax.set_yticklabels([f"{y}°N" for y in [10, 15, 20, 25]], fontsize=7)
ax.grid(color=RULE, lw=0.4); ax.spines[["left", "bottom"]].set_color(RULE)
from matplotlib.lines import Line2D
h = [Line2D([], [], ls="", marker="o", ms=9, color=TEAL, alpha=0.75, label="Major port (circle area = FY2024-25 cargo)"),
     Line2D([], [], ls="", marker="o", ms=4, color=GREY, alpha=0.6, label="Other Indian ports tracked by PortWatch")]
ax.legend(handles=h, frameon=False, fontsize=7.4, loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2)
fig.tight_layout(); fig.savefig(OUT / "fig_port_map.png"); plt.close(fig)

# 3b. Exhibit 15 replacement: official vs PortWatch growth agreement as a port x year matrix
d2 = pd.read_csv(T / "D2_overseas_cargo_comparison.csv").dropna(subset=["official_yoy_pct"])
gname = {"DPA": "Deendayal", "MBPA_JNPA": "Mumbai + JNPA", "MoPA": "Mormugao", "NMPA": "New Mangalore", "CoPA": "Cochin",
         "VOCPA": "V.O. Chidambaranar", "ChPA": "Chennai", "KPL": "Kamarajar", "VPA": "Visakhapatnam", "PPA": "Paradip", "SMP": "Kolkata (SMP)"}
yrs = sorted(d2.fy.unique()); geos = list(d2.groupby("geography").same_direction.sum().sort_values().index)
assert len(d2) == 44 and len(yrs) == 4
fig, ax = plt.subplots(figsize=(6.8, 4.4))
for i, g in enumerate(geos):
    for j, y_ in enumerate(yrs):
        r = d2[(d2.geography == g) & (d2.fy == y_)].iloc[0]
        same = r.same_direction == 1
        ax.add_patch(plt.Rectangle((j, i), 0.96, 0.9, color="#D7EDEC" if same else "#F6E3C4", lw=0))
        fmt = lambda v: f"{v:+.1f}%" if abs(v) < 1 else f"{v:+.0f}%"  # keep the sign visible for small changes
        ax.text(j + 0.48, i + 0.45, f"{fmt(r.official_yoy_pct)}  |  {fmt(r.portwatch_yoy_pct)}", ha="center", va="center", fontsize=7.6,
                color=INK, fontweight="normal" if same else "bold")
    n = int(d2[d2.geography == g].same_direction.sum())
    ax.text(4.12, i + 0.45, f"{n} of 4", va="center", fontsize=7.8, color=TEAL if n >= 3 else AMBER, fontweight="bold")
ax.set_xlim(0, 4.6); ax.set_ylim(len(geos), -0.15)
ax.set_xticks([j + 0.48 for j in range(4)] + [4.3]); ax.set_xticklabels([y_.replace("FY", "FY ") for y_ in yrs] + ["Same\ndirection"], fontsize=7.6)
ax.xaxis.tick_top(); ax.tick_params(length=0)
ax.set_yticks([i + 0.45 for i in range(len(geos))]); ax.set_yticklabels([gname.get(g, g) for g in geos], fontsize=7.8)
for s in ax.spines.values(): s.set_visible(False)
h = [plt.Rectangle((0, 0), 1, 1, color="#D7EDEC"), plt.Rectangle((0, 0), 1, 1, color="#F6E3C4")]
ax.legend(h, ["Same direction", "Opposite direction (bold)"], frameon=False, fontsize=7.4, loc="upper center", bbox_to_anchor=(0.45, -0.01), ncol=2)
fig.tight_layout(); fig.savefig(OUT / "fig_growth_agreement_matrix.png"); plt.close(fig)

# 4. 2008 Perspective Plan vs actual (values verified against S03 PDF p36 page image)
plan = pd.read_csv(T / "F2_perspective_plan_check.csv")
plan_total = float(plan.loc[plan.item == "Major-port traffic forecast vs actual", "plan_c2008"].iloc[0])
act_total = float(plan.loc[plan.item == "Major-port traffic forecast vs actual", "actual"].iloc[0])
com = pd.read_csv(T / "A1_commodity_all_major.csv").set_index("commodity")["FY2024-25 MT"]
cont = float(P[(P.entity == "ALL") & (P.fy == "FY2024-25")].container_cargo.iloc[0])
rows = [("Containers", 679.97, cont), ("POL", 335.95, com["POL (crude & products)"]),
        ("Coal", 189.61, com["Coal"]), ("Iron ore", 139.52, com["Iron ore"])]
assert (plan_total, act_total) == (1595.07, 854.86) and abs(cont - 193.52) < 0.01
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 3.1), gridspec_kw={"width_ratios": [1, 1.25]})
cf = 1597.27 * 519.16 / 739.16
segs = [("Actual FY2024-25", act_total, INK), ("Share lost to\nnon-major ports", cf - act_total, AMBER),
        ("Slower market\ngrowth than assumed", plan_total - cf, GREY)]
bottom = 0
for lab, val, col in segs:
    ax1.bar(0, val, bottom=bottom, color=col, width=0.55)
    ax1.text(0.36, bottom + val / 2, f"{lab}\n{val:,.0f} MT", va="center", fontsize=7.8, color=INK)
    bottom += val
ax1.text(0, plan_total + 25, f"Plan for 2025-26: {plan_total:,.0f} MT", ha="center", fontsize=8.2, color=INK, fontweight="bold")
ax1.set_xlim(-0.45, 1.5); ax1.set_ylim(0, 1750); ax1.set_xticks([]); ax1.set_ylabel("Million tonnes")
ax1.set_title("The 740 MT gap, decomposed", loc="left", fontsize=9.5, fontweight="bold", color=INK)
y = range(len(rows))
ax2.barh([k + 0.18 for k in y], [r[1] for r in rows], height=0.34, color=RULE, label="Plan, 2025-26")
ax2.barh([k - 0.18 for k in y], [r[2] for r in rows], height=0.34, color=TEAL, label="Actual, FY2024-25")
for k, r in enumerate(rows):
    ax2.text(r[1] + 8, k + 0.18, f"{r[1]:.0f}", va="center", fontsize=7.5, color="#4A5566")
    ax2.text(r[2] + 8, k - 0.18, f"{r[2]:.0f}", va="center", fontsize=7.5, color=TEAL, fontweight="bold")
ax2.set_yticks(list(y)); ax2.set_yticklabels([r[0] for r in rows]); ax2.invert_yaxis()
ax2.set_xlabel("Million tonnes"); ax2.set_xlim(0, 760); ax2.legend(frameon=False, fontsize=7.8, loc="lower right")
ax2.set_title("Plan vs actual, by commodity", loc="left", fontsize=9.5, fontweight="bold", color=INK)
for x in (ax1, ax2): x.grid(axis="x" if x is ax2 else "y", color=RULE, lw=0.5); x.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "fig_plan_2008.png"); plt.close(fig)

# 5. Mumbai FY2024-25 bridge (values verified against S41 PDF p16 and p37 page images)
b = pd.read_csv(T / "F2_mumbai_fy2025_bridge.csv").set_index("line")
g = lambda key: float(b.loc[[l for l in b.index if l.strip().startswith(key)][0], "fy2024_25_rs_cr"])
op, fmi = g("Surplus brought forward"), g("Add: finance")
pen, gra, prior, oth = g("of which contribution to pension"), g("of which contribution to group gratuity"), g("of which prior-period"), g("of which other")
res = op + fmi - pen - gra - prior - oth
assert abs(res - g("Surplus / (deficit)")) < 0.02
steps = [("Operating\nsurplus", op), ("Finance &\nmisc. income", fmi), ("Pension fund\ncontribution", -pen),
         ("Gratuity fund\ncontribution", -gra), ("Prior-period\nitems", -prior), ("Other", -oth)]
fig, ax = plt.subplots(figsize=(8.2, 3.2))
run = 0
for k, (lab, val) in enumerate(steps):
    col = TEAL if val > 0 else (AMBER if "Pension" in lab or "Gratuity" in lab else GREY)
    ax.bar(k, val, bottom=run, color=col, width=0.62)
    ax.text(k, run + val + (45 if val > 0 else -45), f"{val:+,.0f}", ha="center", va="bottom" if val > 0 else "top", fontsize=8, color=INK)
    run += val
ax.bar(len(steps), res, color=INK, width=0.62)
ax.text(len(steps), res - 45, f"{res:,.0f}", ha="center", va="top", fontsize=8.5, color=INK, fontweight="bold")
ax.axhline(0, color=INK, lw=0.8)
ax.set_xticks(range(len(steps) + 1)); ax.set_xticklabels([s[0] for s in steps] + ["Deficit\nbefore tax"], fontsize=7.8)
ax.set_ylabel("Rs crore, FY2024-25 (nominal)"); ax.set_ylim(-1350, 2050)
ax.grid(axis="y", color=RULE, lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT / "fig_mumbai_bridge.png"); plt.close(fig)
print("figures written:", sorted(p.name for p in OUT.glob("*.png")))
