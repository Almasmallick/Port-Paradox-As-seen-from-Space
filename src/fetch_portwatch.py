"""Download IMF PortWatch daily port activity for India's major ports.

Source: IMF PortWatch (portwatch.imf.org), ArcGIS FeatureServer "Daily_Ports_Data".
Output: data/raw/portwatch/daily_<portid>.csv (raw, untouched) + a row-count log.
"""
import csv
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
URL = ("https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
       "Daily_Ports_Data/FeatureServer/0/query")
PAGE = 1000  # shortcut: assumes the server's maxRecordCount >= 1000; the loop pages until a short page anyway


def fetch_port(portid: str) -> pd.DataFrame:
    rows, offset = [], 0
    while True:
        r = requests.get(URL, timeout=60, params={
            "where": f"portid='{portid}'", "outFields": "*", "orderByFields": "date ASC",
            "resultOffset": offset, "resultRecordCount": PAGE, "f": "json"})
        r.raise_for_status()
        js = r.json()
        if "error" in js:
            raise RuntimeError(js["error"])
        feats = [f["attributes"] for f in js.get("features", [])]
        rows += feats
        if len(feats) < PAGE and not js.get("exceededTransferLimit"):
            break
        offset += len(feats)
    return pd.DataFrame(rows)


def expected_count(portid: str) -> int:
    r = requests.get(URL, timeout=60, params={
        "where": f"portid='{portid}'", "returnCountOnly": "true", "f": "json"})
    r.raise_for_status()
    return r.json()["count"]


def main() -> None:
    out = ROOT / "data" / "raw" / "portwatch"
    xwalk = pd.read_csv(ROOT / "data" / "clean" / "port_crosswalk.csv")
    log = []
    for pid in sorted(xwalk["portwatch_id"].unique()):
        df = fetch_port(pid)
        n_exp = expected_count(pid)
        df.to_csv(out / f"daily_{pid}.csv", index=False)
        # DateOnly fields may arrive as "YYYY-MM-DD" strings or epoch ms depending on server version
        d = df["date"] if len(df) else pd.Series(dtype="object")
        dates = pd.to_datetime(d, unit="ms") if pd.api.types.is_numeric_dtype(d) else pd.to_datetime(d)
        log.append({"portwatch_id": pid, "rows": len(df), "expected_rows": n_exp,
                    "match": len(df) == n_exp, "min_date": dates.min(), "max_date": dates.max(),
                    "duplicate_dates": int(dates.duplicated().sum())})
        print(log[-1], flush=True)
    pd.DataFrame(log).to_csv(out / "_download_log.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    bad = [l for l in log if not l["match"]]
    if bad:
        sys.exit(f"Row-count mismatch for: {[b['portwatch_id'] for b in bad]}")


if __name__ == "__main__":
    main()
