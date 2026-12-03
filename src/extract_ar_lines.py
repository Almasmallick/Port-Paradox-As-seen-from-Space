"""Keyword scan of port annual reports -> raw candidate lines with page references.

Input : data/interim/ar_text/<PORT>_<FY>_<kind>.jsonl
Output: data/interim/ar_lines.csv  (port_key, document, report_fy, page, keyword_group, keyword, numbers, line_raw)
Raw on purpose: annual-report layouts differ per port, so lines are surfaced for a human to read, not auto-assigned.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "interim" / "ar_text"
OUT = ROOT / "data" / "interim" / "ar_lines.csv"

KEYWORDS = {
    "income": ["operating income", "total income", "income from operations", "revenue from operations", "operating revenue"],
    "expenditure": ["operating expenditure", "total expenditure", "operating expenses", "total expenses"],
    "surplus": ["operating surplus", "net surplus", "surplus before", "surplus after", "net profit", "profit before tax",
                "profit after tax", "deficit"],
    "cost_heads": ["salaries", "wages", "pension", "depreciation", "dredging", "repairs", "finance cost", "interest"],
    "capex": ["capital expenditure", "capex", "capital work in progress", "capital work-in-progress", "investment"],
    "balance_sheet": ["total assets", "net worth", "capital reserve", "reserves and surplus", "borrowings", "capital employed"],
    "operations": ["cargo handled", "traffic handled", "million tonnes", "teu", "turn round", "turnaround",
                   "pre-berthing", "output per ship", "berth occupancy", "vessels", "capacity"],
    "people": ["employees", "manpower", "staff strength", "pensioners"],
}
NUM = re.compile(r"-?\(?\d[\d,]*\.?\d*\)?")


def shifted(text: str) -> bool:
    """True when a PDF's font maps every glyph 29 code points low (seen in MoPA accounts)."""
    ctrl = sum(1 for c in text if ord(c) < 0x20 and c not in "\n\r\t")
    return ctrl > 0.05 * max(1, len(text))


def unshift(line: str) -> str:
    # +29 restores ASCII: ',QYHVWPHQW' -> 'Investment', '\x15\x0f\x16' -> '2,3'; real spaces stay
    return "".join(chr(ord(c) + 29) if (ord(c) < 0x20 or 0x21 <= ord(c) <= 0x5d) and c not in "\n\r\t" else c for c in line)


def main():
    rows = []
    for f in sorted(SRC.glob("*.jsonl")):
        port, fy, kind = (f.stem.split("_", 2) + ["", ""])[:3]
        recs = [json.loads(l) for l in f.open(encoding="utf-8")]
        decode = shifted("".join(r["text"] for r in recs[:30]))
        for rec in recs:
            lines = [unshift(l) if decode else l for l in rec["text"].splitlines()]
            for i, line in enumerate(lines):
                low = line.lower()
                nums = [n for n in NUM.findall(line) if len(n.strip("()-,.")) >= 2]
                if not nums:  # label and figures on separate lines (pdfium layout): look 2 lines ahead
                    nxt = " ".join(lines[i + 1:i + 3])
                    nums = [n for n in NUM.findall(nxt) if len(n.strip("()-,.")) >= 2]
                    if nums:
                        line = f"{line} || {nxt}"
                if len(nums) < 1:
                    continue
                for grp, kws in KEYWORDS.items():
                    hit = next((k for k in kws if k in low), None)
                    if hit:
                        rows.append({"port_key": port, "document": f.stem + ".pdf", "report_fy": fy.replace("FY", ""),
                                     "doc_kind": kind, "page": rec["page"], "ocr": bool(rec.get("ocr")),
                                     "font_decoded": decode,
                                     "keyword_group": grp, "keyword": hit,
                                     "numbers": " | ".join(nums[:8]), "line_raw": line.strip()[:300]})
                        break
    with OUT.open("w", newline="", encoding="utf-8") as w:
        wr = csv.DictWriter(w, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    by = {}
    for r in rows:
        by[r["document"]] = by.get(r["document"], 0) + 1
    for k, v in sorted(by.items()):
        print(f"{k}: {v} lines")
    print(f"wrote {len(rows)} -> {OUT}")


if __name__ == "__main__":
    main()
