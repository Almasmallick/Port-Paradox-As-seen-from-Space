"""Dump page text of every PDF in a folder to <out>/<stem>.jsonl ({"page": n, "text": ...}).

Raw evidence layer for table parsing: each parsed value can cite edition + page.
Usage: python -I src/dump_pdf_text.py <pdf_dir> <out_dir> [--fast]
  --fast uses pypdfium2 (much faster on large/image-heavy PDFs; line order can differ from pdfplumber,
  fine for keyword scans). BPS tables were dumped with pdfplumber (default) and the parser expects that layout.
"""
import json
import sys
from pathlib import Path


def pages_text(f: Path, fast: bool):
    if fast:
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(f)
        for i in range(len(pdf)):
            yield pdf[i].get_textpage().get_text_range().replace("\r\n", "\n")
    else:
        import pdfplumber
        with pdfplumber.open(f) as pdf:
            for p in pdf.pages:
                yield p.extract_text() or ""


def main(src: str, out: str, fast: bool = False) -> None:
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(src).glob("*.pdf")):
        dest = out_dir / f"{f.stem}.jsonl"
        if dest.exists():
            continue
        tmp = dest.with_suffix(".part")  # a killed run must not leave a file that looks finished
        try:
            chars = n = 0
            with tmp.open("w", encoding="utf-8") as w:
                for n, t in enumerate(pages_text(f, fast), start=1):
                    chars += len(t)
                    w.write(json.dumps({"page": n, "text": t}, ensure_ascii=False) + "\n")
            tmp.replace(dest)
            print(f"{f.name}: {n} pages, {chars} chars", flush=True)
        except Exception as e:  # keep going; a broken PDF must not stop the batch
            tmp.unlink(missing_ok=True)
            print(f"{f.name}: ERROR {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--fast" in sys.argv[3:])
