"""Load PortWatch website chart exports (data/raw/portwatch_web/) into tidy raw tables.

Each port folder has 3 daily exports: arrivals-of-ships (port calls by vessel type), incoming-shipment
(import tonnes) and outgoing-shipment (export tonnes), plus PortWatch's own moving averages.
India-level exports and the trade nowcast are HTML tables saved as .xls.
Values are kept as exported. For the 11 major-port folders these equal the API pull
(data/raw/portwatch/) exactly (checked 2026-11-26); the new content is 4 non-major ports, India totals and the nowcast.

Output: data/interim/portwatch_web_daily.csv, data/interim/portwatch_web_nowcast.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "portwatch_web"
OUT_D = ROOT / "data" / "interim" / "portwatch_web_daily.csv"
OUT_N = ROOT / "data" / "interim" / "portwatch_web_nowcast.csv"

FOLDERS = {  # folder -> (port_key, class)
    "Chennai (Madras)": ("ChPA", "major"), "Cochin (Kochi)": ("CoPA", "major"), "Haldia": ("HDC", "major"),
    "Kandla": ("DPA", "major"), "Kolkata (Syama Prasad Mookerje Port)": ("KDS", "major"), "Mormugao": ("MoPA", "major"),
    "Mumbai- Jawaharlal Nehru Nhava Sheva": ("MbPA+JNPA", "major"), "New Mangalore": ("NMPA", "major"),
    "paradip": ("PPA", "major"), "Tuticorin": ("VOCPA", "major"), "vizag": ("VPA", "major"),
    "Kakinada": ("NM_Kakinada", "non-major"), "mudra port": ("NM_Mundra", "non-major"),
    "Vizhinjam": ("NM_Vizhinjam", "non-major"), "Port Blair": ("NM_PortBlair", "non-major (A&N, ALHW)"),
}
KINDS = {"arrivals": "calls", "incoming": "import_t", "outgoing": "export_t"}
TYPES = {"Container": "container", "Dry Bulk": "dry_bulk", "General Cargo": "general_cargo",
         "Roll-on/roll-off": "roro", "Tanker": "tanker"}


def tidy(df, prefix):
    df = df.rename(columns={"DateTime": "date"})
    df["date"] = pd.to_datetime(df["date"]).dt.date
    ren = {k: f"{prefix}_{v}" for k, v in TYPES.items()}
    for c in df.columns:  # 7-day (ports) or 30-day (India) moving averages, as exported
        if "Moving Average" in c:
            ren[c] = f"{prefix}_{'prior_yr_' if c.startswith('Prior') else ''}{c.split('-day')[0].split()[-1]}d_ma"
    df = df.rename(columns=ren)
    df[f"{prefix}_total"] = df[[f"{prefix}_{v}" for v in TYPES.values()]].sum(axis=1)
    return df.set_index("date")


def load_folder(folder):
    parts = []
    for kind, prefix in KINDS.items():
        files = sorted((SRC / folder).glob(f"*{kind}*.csv"))
        if not files:
            raise FileNotFoundError(f"{folder}: no {kind} csv")
        parts.append(tidy(pd.read_csv(files[0]), prefix).add_prefix(""))
    return pd.concat(parts, axis=1)


def main():
    frames = []
    for folder, (key, cls) in FOLDERS.items():
        d = load_folder(folder)
        d.insert(0, "port_class", cls)
        d.insert(0, "port_key", key)
        d.insert(0, "portwatch_name", folder)
        frames.append(d.reset_index())
    india = [tidy(pd.read_html(SRC / f)[0], p) for f, p in
             (("india arrivals-of-ships (1).xls", "calls"), ("India incoming-shipment.xls", "import_t"),
              ("INDIA outgoing-shipment.xls", "export_t"))]
    ind = pd.concat(india, axis=1).reset_index()
    ind.insert(1, "portwatch_name", "India (all ports)")
    ind.insert(2, "port_key", "IND_ALL")
    ind.insert(3, "port_class", "national total")
    frames.append(ind)
    daily = pd.concat(frames, ignore_index=True)
    assert daily.groupby("port_key")["date"].apply(lambda s: s.duplicated().sum()).sum() == 0, "duplicate dates"
    daily.to_csv(OUT_D, index=False)
    nc = pd.read_html(SRC / "trade now cast chart.xls")[0].rename(columns={"DateTime": "month"})
    nc.to_csv(OUT_N, index=False)
    print(daily.groupby(["port_key", "port_class"]).agg(days=("date", "count"), first=("date", "min"), last=("date", "max")).to_string())
    print(f"daily rows {len(daily)}, nowcast rows {len(nc)}")


if __name__ == "__main__":
    main()
