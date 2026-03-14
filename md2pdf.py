#!/usr/bin/env python3
"""
Convert Markdown files to branded PDF reports via Pandoc + LaTeX.

Usage:
    python md2pdf.py report.md                      # output: output/report.pdf
    python md2pdf.py report.md -o my_report.pdf     # custom output path
    python md2pdf.py report.md --open               # generate and open in Preview
    python md2pdf.py data/sample_report.md           # try the sample report
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "templates" / "report.latex"
ASSETS_DIR = ROOT / "assets"
OUTPUT_DIR = ROOT / "output"


def check_dependencies():
    """Verify pandoc and pdflatex are available."""
    missing = []
    for cmd in ("pandoc", "pdflatex"):
        if not shutil.which(cmd):
            missing.append(cmd)
    if missing:
        print(f"Error: missing required commands: {', '.join(missing)}", file=sys.stderr)
        if "pdflatex" in missing:
            print("  Install MacTeX: brew install --cask mactex", file=sys.stderr)
        if "pandoc" in missing:
            print("  Install Pandoc: brew install pandoc", file=sys.stderr)
        sys.exit(1)


def convert(md_path: Path, output_path: Path, extra_args: list[str] | None = None):
    """Convert a Markdown file to PDF using Pandoc with the branded template."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "pandoc",
        str(md_path),
        "-o", str(output_path),
        "--template", str(TEMPLATE),
        "--pdf-engine=pdflatex",
        "--resource-path", f"{md_path.parent}:{ASSETS_DIR}",
        "--syntax-highlighting=tango",
        "-V", "colorlinks=true",
    ]

    if extra_args:
        cmd.extend(extra_args)

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("── Pandoc error ──", file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        sys.exit(1)

    print(f"✓ PDF generated: {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown to a branded PDF report."
    )
    parser.add_argument(
        "input",
        help="Path to the Markdown (.md) file",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output PDF path (default: output/<input_stem>.pdf)",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        dest="open_after",
        help="Open the PDF after generation (macOS only)",
    )
    parser.add_argument(
        "--toc",
        action="store_true",
        help="Include table of contents (can also set toc: true in YAML front matter)",
    )
    parser.add_argument(
        "--numbered",
        action="store_true",
        help="Number the sections (can also set numbersections: true in front matter)",
    )
    parser.add_argument(
        "-V", "--variable",
        action="append",
        default=[],
        help="Set a template variable (e.g., -V company='My Corp')",
    )
    args = parser.parse_args()

    check_dependencies()

    md_path = Path(args.input).resolve()
    if not md_path.exists():
        print(f"Error: {md_path} not found.", file=sys.stderr)
        sys.exit(1)

    if args.output:
        output_path = Path(args.output).resolve()
    else:
        output_path = OUTPUT_DIR / f"{md_path.stem}.pdf"

    extra_args = []
    if args.toc:
        extra_args.append("--toc")
    if args.numbered:
        extra_args.extend(["-V", "numbersections=true"])
    for var in args.variable:
        extra_args.extend(["-V", var])

    pdf_path = convert(md_path, output_path, extra_args)

    if args.open_after:
        subprocess.run(["open", str(pdf_path)])


if __name__ == "__main__":
    main()
