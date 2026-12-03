"""OCR scanned PDFs (no text layer) into the same jsonl format as dump_pdf_text.py, flagged "ocr": true.

Two passes keep it fast: (1) OCR the top strip of every page at low DPI to find table titles matching
--find; (2) OCR only those pages (plus --extra following pages) at full DPI. --all OCRs every page.
OCR can misread digits: everything downstream carries ocr=True so it is checked before use.

Usage: python -I src/ocr_pages.py <pdf> <out.jsonl> [--find REGEX] [--extra N] [--all] [--dpi 300]
"""
import argparse
import json
import os
import re
from pathlib import Path

import sys

import pypdfium2 as pdfium
import pytesseract

# conda env isn't activated when run as a plain python.exe, so point at the env's tesseract binary
_ENV = Path(sys.executable).parent
pytesseract.pytesseract.tesseract_cmd = str(_ENV / "Library" / "bin" / "tesseract.exe")
os.environ.setdefault("TESSDATA_PREFIX", str(_ENV / "share" / "tessdata"))


def ocr(page, dpi, crop_top=None):
    img = page.render(scale=dpi / 72).to_pil()
    if crop_top:
        img = img.crop((0, 0, img.width, int(img.height * crop_top)))
    # psm 6 = uniform block of text; keeps table rows on one line
    return pytesseract.image_to_string(img.convert("L"), config="--psm 6")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("out")
    ap.add_argument("--find", default=None)
    ap.add_argument("--extra", type=int, default=0)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dpi", type=int, default=300)
    a = ap.parse_args()
    pdf = pdfium.PdfDocument(a.pdf)
    n = len(pdf)
    if a.all:
        targets = list(range(n))
    else:
        rx = re.compile(a.find, re.I)
        targets = []
        for i in range(n):
            head = ocr(pdf[i], 110, crop_top=0.22).replace("\n", " ")
            if rx.search(head):
                targets += list(range(i, min(n, i + 1 + a.extra)))
                print(f"  title hit p{i + 1}: {head[:110]}", flush=True)
    targets = sorted(set(targets))
    with Path(a.out).open("w", encoding="utf-8") as w:
        for i in targets:
            w.write(json.dumps({"page": i + 1, "text": ocr(pdf[i], a.dpi), "ocr": True}, ensure_ascii=False) + "\n")
    print(f"{Path(a.pdf).name}: OCR'd {len(targets)} of {n} pages -> {a.out}", flush=True)


if __name__ == "__main__":
    main()
