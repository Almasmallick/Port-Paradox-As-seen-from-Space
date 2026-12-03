"""Generate the website's data files from the existing analytical outputs (read-only).

Run from anywhere (needs pandas + openpyxl, i.e. the portparadox env):
    E:\\tools\\conda-envs\\portparadox\\python.exe website/scripts/build_data.py

Steps
1. Re-run the report's 79-claim audit (deliverables/report/source/audit_claims.py) in memory
   against the current outputs/tables and require every claim to still PASS with the same
   recomputed value as the committed claim_checks.csv. Nothing in deliverables/ is written.
2. Export whitelisted tables verbatim to website/src/data/generated/*.json.
3. Cross-check a few exported values against the claims (catches export mistakes).
4. Write manifest.json (inputs + sha256) so every site number traces to a file.

The site never types an analytical number: chart data come from the exported tables and
figures quoted in text come from claims.json by check_id.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from datetime import date
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]          # port-paradox/
T = ROOT / "outputs" / "tables"
OUT = ROOT / "website" / "src" / "data" / "generated"
AUDIT = ROOT / "deliverables" / "report" / "source" / "audit_claims.py"
CLAIMS = AUDIT.with_name("claim_checks.csv")
CLEAN = ROOT / "excel" / "PortParadox_CLEAN_v4.xlsx"
PW_PORTS = ROOT / "data" / "raw" / "portwatch" / "ports_database.csv"

PORTS = ["DPA", "MbPA", "JNPA", "MoPA", "NMPA", "CoPA", "VOCPA", "ChPA", "KPL", "VPA", "PPA", "SMP"]
COMPONENTS = {"SMP": ["KDS", "HDC"]}  # Kolkata: one authority, two docks (never two ports)
PANEL_ENTITIES = PORTS + ["KDS", "HDC", "ALL", "INDIA"]

inputs: dict[str, str] = {}


def sha(p: Path) -> str:
    rel = p.relative_to(ROOT).as_posix()
    inputs[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return rel


def clean(x):
    """JSON-safe scalar: NaN -> None (shown as 'not available' on the site, never 0)."""
    if isinstance(x, float) and math.isnan(x):
        return None
    return x.item() if hasattr(x, "item") else x


def records(df: pd.DataFrame) -> list[dict]:
    return [{k: clean(v) for k, v in r.items()} for r in df.to_dict("records")]


def write(name: str, obj) -> None:
    # allow_nan=False: a stray NaN fails the build here instead of shipping invalid JSON.
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")


# 1. Claim audit, re-run in memory --------------------------------------------------------
def rerun_claim_audit() -> pd.DataFrame:
    src = AUDIT.read_text(encoding="utf-8")
    target = 'out.to_csv(Path(__file__).with_name("claim_checks.csv"), index=False)'
    if target not in src:
        sys.exit(f"audit_claims.py changed: cannot find its write line; update {Path(__file__).name}")
    # shortcut: patches the audit script's single write line so it returns its table instead of
    # overwriting the report's claim_checks.csv; if that script is refactored, update `target`.
    ns: dict = {"__file__": str(AUDIT), "__name__": "audit_claims_site"}
    exec(compile(src.replace(target, "pass").replace("print(", "(lambda *a, **k: None)("), str(AUDIT), "exec"), ns)
    sha(AUDIT)
    return ns["out"]


fresh = rerun_claim_audit()
committed = pd.read_csv(CLAIMS)
sha(CLAIMS)
m = committed.merge(fresh, on="check_id", suffixes=("_report", "_now"), how="outer", indicator=True)
problems = m[(m["_merge"] != "both") | (m["status_now"] != "PASS")
             | ((m["recomputed_report"] - m["recomputed_now"]).abs() > 1e-6)]
if len(committed) != 79 or len(problems):
    print(problems[["check_id", "claim_report", "recomputed_report", "recomputed_now", "status_now"]].to_string())
    sys.exit(f"Claim audit failed: {len(committed)} claims, {len(problems)} problems. Site data not written.")

OUT.mkdir(parents=True, exist_ok=True)
write("claims.json", {r.check_id: {"claim": r.claim, "value": clean(r.claimed), "period": clean(r.period), "source": clean(r.source)}
                      for r in committed.itertuples()})

# 2. Exports -------------------------------------------------------------------------------
panel = pd.read_csv(T / "port_year_panel.csv")
sha(T / "port_year_panel.csv")
panel = panel[panel.entity.isin(PANEL_ENTITIES)].drop(columns=["port_code", "fy_end"])
write("panel.json", records(panel))

ws = openpyxl.load_workbook(CLEAN, read_only=True)["06_PORT_DIMENSIONS"]  # dimensions only, no PortWatch rows
sha(CLEAN)
rows = list(ws.iter_rows(values_only=True))
dims = {r[0].split(":")[0]: dict(zip(rows[0], r)) for r in rows[1:] if r[0]}

pw = pd.read_csv(PW_PORTS).set_index("portid")
sha(PW_PORTS)


def coords(pid: str | None):
    """PortWatch coordinate; None where PortWatch merges ports (Mumbai/JNPA) - resolved in Stage 4."""
    return None if pid is None or pid not in pw.index else {"lat": float(pw.at[pid, "lat"]), "lon": float(pw.at[pid, "lon"])}


# PortWatch merges Mumbai and JNPA into one port, so their markers use the NGA World Port Index
# (Pub. 150) positions, printed to the minute (checked 2026-12-01 via the WPI entries mirrored at rynda.io;
# msi.nga.mil blocks automated access). Minute precision = about 1.8 km, enough for a national map.
WPI = {
    "MbPA": {"lat": 18.9667, "lon": 72.8167, "src": "NGA World Port Index (Pub. 150), Mumbai (Bombay), 18°58'N 72°49'E"},
    "JNPA": {"lat": 18.95, "lon": 72.95, "src": "NGA World Port Index (Pub. 150), Jawaharlal Nehru (Nhava Sheva), 18°57'N 72°57'E"},
}

cargo25 = panel[panel.fy == "FY2024-25"].set_index("entity").cargo_handled
ports = []
for code in PORTS:
    d = dims[code]
    pid = d["PortWatch ID"]
    shared = code in ("MbPA", "JNPA")  # one PortWatch point for two authorities
    ports.append({
        "code": code,
        "name": d["Port"].split(": ", 1)[1],
        "former_name": d["Former / other name"],
        "state": d["State"],
        "coast": d["Coast"],
        "portwatch_id": pid,
        "portwatch_note": d["Note"],
        "cargo_fy2024_25_mt": clean(cargo25.get(code)),
        "location": {"lat": WPI[code]["lat"], "lon": WPI[code]["lon"]} if shared else coords(pid),
        "location_source": WPI[code]["src"] if shared else "IMF PortWatch ports database",
        "components": [{"code": c, "name": dims[c]["Port"].split(": ", 1)[1], "location": coords(dims[c]["PortWatch ID"])}
                       for c in COMPONENTS.get(code, [])],
    })
# SMP's PortWatch ID is "port207 + port442": its marker uses the Kolkata Dock System point.
ports[-1]["location"], ports[-1]["location_source"] = ports[-1]["components"][0]["location"], "IMF PortWatch (Kolkata Dock System)"
write("ports.json", ports)

# 3. Export cross-checks against the claims -------------------------------------------------
claims = committed.set_index("check_id").claimed
P = panel.set_index(["entity", "fy"])
checks = {
    "A1-1": P.at[("ALL", "FY2010-11"), "cargo_handled"],
    "A1-2": P.at[("ALL", "FY2024-25"), "cargo_handled"],
    "F-9": P.at[("INDIA", "FY2024-25"), "cargo_handled"],
    "A2-11": P.at[("ALL", "FY2024-25"), "pre_berthing_wait_total"],
    "A2-12": P.at[("DPA", "FY2024-25"), "pre_berthing_wait_total"],
}
bad = {k: (v, claims[k]) for k, v in checks.items() if abs(v - claims[k]) > 0.05 + 1e-9}
assert not bad, f"exported panel disagrees with claims: {bad}"
assert len(ports) == 12 and all(p["location"] for p in ports), "expected 12 ports, each with one location"
assert ports[1]["location"] != ports[2]["location"], "Mumbai and JNPA must have separate markers"

# 3b. Stage 5+6 exports: profiles, comparison and exhibits (verbatim columns from outputs/tables) ---
def table(name: str) -> pd.DataFrame:
    sha(T / f"{name}.csv")
    return pd.read_csv(T / f"{name}.csv")


def export(fname: str, df: pd.DataFrame, cols: dict[str, str]) -> None:
    """Write selected columns, renamed to short keys, as records."""
    write(fname, records(df[list(cols)].rename(columns=cols)))


com = table("commodity_long")
export("commodity.json", com[com.treatment == "use"],
       {"entity": "entity", "commodity": "commodity", "fy": "fy", "value": "mt", "value_type": "value_type"})

ops = table("A2_operational_summary")
export("ops_classes.json", ops, {"entity": "entity", "indicator": "indicator", "window": "window", "class": "class",
                                  "unit": "unit", "better": "better"})

rpt = table("B1_revenue_per_tonne")
rev = table("B1_revenue_trends")
opr = table("B3_operating_ratio")
fin = (opr[["fy", "entity", "operating_ratio_calculated", "operating_expenditure_nom"]]
       .merge(rpt[["fy", "entity", "rev_per_tonne_real_rs", "cargo_mt"]], on=["fy", "entity"], how="left")
       .merge(rev[["fy", "entity", "deflator_fy2022_23_100"]], on=["fy", "entity"], how="left"))
# Real opex per tonne = 10 x opex (Rs cr) / cargo (MT), rebased to constant FY2024-25 Rs with the same WDI deflator as B1.
d25 = rev[rev.fy == "FY2024-25"].set_index("entity").deflator_fy2022_23_100
fin["opex_per_tonne_real_rs"] = (10 * fin.operating_expenditure_nom / fin.cargo_mt
                                 * fin.entity.map(d25) / fin.deflator_fy2022_23_100)
S = fin[fin.entity == "SUM12"].set_index("fy")
for cid, fy in (("B-7", "FY2010-11"), ("B-8", "FY2024-25")):
    assert abs(S.at[fy, "opex_per_tonne_real_rs"] - claims[cid]) <= 0.5, f"real opex/t {fy} disagrees with {cid}"
for cid, fy in (("B-5", "FY2010-11"), ("B-6", "FY2024-25")):
    assert abs(S.at[fy, "rev_per_tonne_real_rs"] - claims[cid]) <= 0.05, f"real revenue/t {fy} disagrees with {cid}"
export("finance.json", fin, {"fy": "fy", "entity": "entity", "operating_ratio_calculated": "operating_ratio",
                             "rev_per_tonne_real_rs": "rev_per_t_real", "opex_per_tonne_real_rs": "opex_per_t_real"})

cap = table("C1_capacity_utilisation")
export("capacity.json", cap, {"entity": "entity", "fy": "fy", "cargo_mt": "cargo_mt", "capacity_mt": "capacity_mt",
                              "utilisation_pct": "utilisation_pct"})

pwc = table("D2_overseas_cargo_comparison")  # FY aggregates of PortWatch: derived statistics, publishable with attribution
export("portwatch.json", pwc, {"geography": "geography", "fy": "fy", "official_overseas_mt": "official_mt",
                               "portwatch_trade_mt": "portwatch_mt", "ratio_pw_to_official": "ratio"})
pwa = table("D2_cargo_growth_agreement")
export("portwatch_agreement.json", pwa, {"geography": "geography", "CAGR official %": "cagr_official",
                                         "CAGR PortWatch %": "cagr_portwatch", "YoY same direction (of 4)": "same_direction_of_4",
                                         "mean ratio PW/official": "mean_ratio"})

agg = table("E3_aggregate_cargo_forecast")
export("forecast_system.json", agg, {"fy": "fy", "forecast_mt": "central", "lower80_mt": "low80", "upper80_mt": "high80"})
pfc = table("E3_port_cargo_forecasts")
export("forecast_ports.json", pfc, {"series": "entity", "fy": "fy", "forecast_mt": "central", "lower80_mt": "low80",
                                    "upper80_mt": "high80", "model": "model"})
assert abs(agg.set_index("fy").at["FY2029-30", "forecast_mt"] - claims["E-1"]) <= 0.05, "system forecast disagrees with E-1"
ade = table("E5_capacity_adequacy")
export("capacity_outlook.json", ade, {"series": "entity", "capacity FY2024-25 MT": "capacity_mt",
                                      "projected utilisation FY2029-30 % (central)": "util_central",
                                      "projected utilisation FY2029-30 % (80% low)": "util_low80",
                                      "projected utilisation FY2029-30 % (80% high)": "util_high80",
                                      "band FY2029-30 (central)": "band"})

outlook = table("E6_integrated_port_outlook")
growth = table("A2_growth_efficiency_comparison")
finsum = table("B6_financial_summary")
capsum = table("C5_capacity_productivity_summary")
code_of = {p["name"]: p["code"] for p in ports}
findings = {}
for code in PORTS:
    o = outlook[outlook.port == code]
    findings[code] = {
        "operations": records(growth[growth.entity == code][["window", "growth class", "operational verdict", "classification"]]
                              .rename(columns={"growth class": "growth", "operational verdict": "verdict"})),
        "finance": records(finsum[finsum.entity == code][["window", "category", "evidence"]]),
        "capacity": clean(capsum.set_index("entity").category.get(code)),
        "outlook": clean(o["outlook category"].iloc[0]) if len(o) else None,
        "risk": clean(o["main risk / opportunity"].iloc[0]) if len(o) else None,
        "portwatch_confidence": clean(o["PortWatch confidence (D/E4)"].iloc[0]) if len(o) else None,
    }
write("findings.json", findings)

mum = table("F2_mumbai_fy2025_bridge")
export("mumbai_bridge.json", mum, {"line": "line", "fy2024_25_rs_cr": "fy2024_25", "fy2023_24_rs_cr": "fy2023_24",
                                   "source_page": "source", "value_type": "value_type", "note": "note"})

# 3c. Future Readiness (Stage 7): external research, verbatim from docs/future_readiness CSVs ------
FR = ROOT / "docs" / "future_readiness"
STATUSES = ["Operational", "Under implementation", "Contracted or procurement", "Announced or planned", "Policy ambition",
            "Emerging opportunity", "Research hypothesis", "Speculative scenario", "No verified evidence identified"]
sha(FR / "FR_PORT_EVIDENCE_MATRIX.csv")
sha(FR / "FR_SOURCE_REGISTER.csv")
frm = pd.read_csv(FR / "FR_PORT_EVIDENCE_MATRIX.csv", dtype=str)
frs = pd.read_csv(FR / "FR_SOURCE_REGISTER.csv", dtype=str)
assert set(frm.status) <= set(STATUSES), f"unknown status: {set(frm.status) - set(STATUSES)}"
assert set(PORTS) <= set(frm.port_code), "every major port needs matrix rows"
src_ids = set(frs.id)
missing = {i for s in frm.source_ids.dropna() for i in s.split(";")} - src_ids
assert not missing, f"matrix cites unknown sources {missing}"
write("future_readiness.json", {
    "researched": "2026-12-01",
    "statuses": STATUSES,
    "rows": records(frm),
    "sources": records(frs),
})

# 4. Manifest -------------------------------------------------------------------------------
write("manifest.json", {
    "generated": date.today().isoformat(),
    "generator": "website/scripts/build_data.py",
    "claims_verified": int(len(committed)),
    "export_cross_checks": sorted(checks),
    "inputs_sha256": inputs,
    "attribution": {
        "MoPSW": "Ministry of Ports, Shipping and Waterways, Basic Port Statistics of India, FY2010-11 to FY2024-25",
        "NGA": "Mumbai and JNPA positions: NGA World Port Index (Pub. 150), US National Geospatial-Intelligence Agency.",
        "IMF PortWatch": "Source: IMF PortWatch (portwatch.imf.org). Port coordinates as published; "
                         "activity figures are author calculations (aggregated, materially transformed).",
    },
})
print(f"OK: 79/79 claims re-verified; {len(panel)} panel rows; {len(ports)} ports -> {OUT.relative_to(ROOT)}")
