#!/usr/bin/env python3
"""Convert PDF papers to Markdown using Microsoft MarkItDown.

Run with an environment that has `markitdown[pdf]` installed, e.g.:
    ../colab/local-chat/.venv/bin/python infra/pdf_to_md.py data/papers_pdf/*.pdf -o data/papers_md/
"""

import argparse
from pathlib import Path
from markitdown import MarkItDown


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert PDF files to Markdown via MarkItDown.")
    parser.add_argument("inputs", nargs="+", type=Path, help="Input PDF file(s)")
    parser.add_argument("-o", "--out-dir", type=Path, default=Path("data/papers_md"))
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    converter = MarkItDown()

    for pdf_path in args.inputs:
        result = converter.convert(str(pdf_path))
        md_text = result.text_content or ""
        out_path = args.out_dir / f"{pdf_path.stem}.md"
        out_path.write_text(md_text, encoding="utf-8")
        print(f"{pdf_path.name} -> {out_path} ({len(md_text):,} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
