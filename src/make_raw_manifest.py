"""Write data/raw/MANIFEST.csv: every local raw file, its checksum and where it came from.

The raw files themselves are not in Git (size and third-party terms). The manifest is,
so anyone can re-download and verify them. Read-only on data/raw/ except MANIFEST.csv.

Run: E:\\tools\\conda-envs\\portparadox\\python.exe src/make_raw_manifest.py
"""
import csv
import hashlib
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

# Source URLs recorded at download time ("name | url" per line).
links = {}
for f in RAW.rglob("_links*.txt"):
    for line in f.read_text(encoding="utf-8").splitlines():
        if "|" in line:
            name, url = (s.strip() for s in line.split("|", 1))
            links[(f.parent, name)] = url

HOW = {  # how each folder is re-obtained (download instructions)
    "ministry": ("MoPSW Basic Port Statistics of India (shipmin.gov.in)", "download the URL; government publication"),
    "annual_reports": ("Port authority annual reports / accounts", "download the URL; port authority publication"),
    "portwatch": ("IMF PortWatch Daily Ports Data (ArcGIS FeatureServer)", "run src/fetch_portwatch.py; IMF terms, see docs/PUBLIC_RELEASE_REGISTER.md"),
    "portwatch_web": ("IMF PortWatch website exports (portwatch.imf.org)", "export manually from the port pages; IMF terms"),
    "deflator": ("World Bank WDI API", "URLs in deflator/_download_log.md; CC BY 4.0"),
}

rows = []
for p in sorted(RAW.rglob("*")):
    if not p.is_file() or p.name == "MANIFEST.csv":
        continue
    rel = p.relative_to(RAW)
    top = rel.parts[0] if len(rel.parts) > 1 else ""
    source, how = HOW.get(top, ("", "see docs/source_register.md"))
    rows.append({
        "path": rel.as_posix(),
        "bytes": p.stat().st_size,
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        "source": source,
        "url": links.get((p.parent, p.stem), "") or links.get((p.parent, p.stem.replace("BPS_", "")), ""),
        "how_to_obtain": how,
        "in_git": "yes" if top == "deflator" or p.name == "literature_figures.csv" else "no",
    })

# BPS links are keyed by fiscal year ("FY2005-06"), files by "BPS_FY2005-06".
missing = [r["path"] for r in rows if r["path"].endswith(".pdf") and not r["url"]]
with (RAW / "MANIFEST.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} files, {sum(r['bytes'] for r in rows) / 1e6:.0f} MB; PDFs without a recorded URL: {missing or 'none'}")
