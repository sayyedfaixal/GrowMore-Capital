# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "docling>=2.15.0",
# ]
# ///
"""Convert downloaded NSE annual-report PDFs to Markdown using Docling.

Run from the repo root:

    uv run data/convert.py

By default this reads `data/downloads/manifest.json`, converts every PDF listed
there, and writes `.md` files into a mirrored tree under `data/markdown/`.
Converted output is gitignored; keep only the script and notes in git.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

DOWNLOADS_DIR = Path(__file__).resolve().parent / "downloads"
MARKDOWN_DIR = Path(__file__).resolve().parent / "markdown"
MANIFEST_PATH = DOWNLOADS_DIR / "manifest.json"


@dataclass
class ConvertResult:
    converted: int = 0
    skipped: int = 0
    failed: int = 0
    failures: list[dict] = field(default_factory=list)


def load_manifest(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def convert_pdf(pdf_path: Path, converter: DocumentConverter) -> str:
    """Convert a single PDF to Markdown via Docling."""
    result = converter.convert(str(pdf_path))
    return result.document.export_to_markdown()


def run_conversion(force: bool) -> ConvertResult:
    if not DOWNLOADS_DIR.exists():
        raise FileNotFoundError(f"Downloads directory not found: {DOWNLOADS_DIR}")

    MARKDOWN_DIR.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(MANIFEST_PATH)
    filings = manifest.get("filings", [])
    if not filings:
        print("No filings found in manifest. Run `uv run data/download.py` first.")
        return ConvertResult()

    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_ocr = False
    pipeline_options.do_table_structure = True

    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
        }
    )
    result = ConvertResult()

    for filing in filings:
        ticker = filing.get("ticker", "unknown")
        fiscal_year = filing.get("fiscal_year", "unknown")
        local_rel = filing.get("local_path")
        if not local_rel:
            result.failed += 1
            result.failures.append(
                {"ticker": ticker, "year": fiscal_year, "reason": "missing local_path"}
            )
            continue

        pdf_path = DOWNLOADS_DIR / local_rel
        if not pdf_path.exists():
            result.failed += 1
            result.failures.append(
                {
                    "ticker": ticker,
                    "year": fiscal_year,
                    "reason": f"PDF not found: {pdf_path}",
                }
            )
            continue

        md_rel = Path(local_rel).with_suffix(".md")
        md_path = MARKDOWN_DIR / md_rel
        md_path.parent.mkdir(parents=True, exist_ok=True)

        if md_path.exists() and not force:
            print(f"  - skip {ticker} {fiscal_year} (already converted)")
            result.skipped += 1
            continue

        print(f"  + convert {ticker} {fiscal_year}: {pdf_path.name}")
        try:
            markdown = convert_pdf(pdf_path, converter)
            md_path.write_text(markdown, encoding="utf-8")
            result.converted += 1
            time.sleep(0.1)
        except Exception as exc:  # noqa: BLE001 - log and continue per report
            print(f"  ! failed {ticker} {fiscal_year}: {exc}")
            result.failed += 1
            result.failures.append(
                {
                    "ticker": ticker,
                    "year": fiscal_year,
                    "reason": str(exc),
                    "pdf_path": str(pdf_path),
                }
            )

    return result


def write_manifest(result: ConvertResult) -> None:
    summary_path = MARKDOWN_DIR / "convert_summary.json"
    summary = {
        "converted": result.converted,
        "skipped": result.skipped,
        "failed": result.failed,
        "failures": result.failures,
    }
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Summary: {summary_path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert downloaded annual-report PDFs to Markdown with Docling."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-convert PDFs that already have a Markdown file.",
    )
    args = parser.parse_args()

    if shutil.which("uv") is None:
        print("Warning: `uv` not found in PATH. Make sure dependencies are installed.")

    result = run_conversion(force=args.force)
    write_manifest(result)

    print(
        f"Done: {result.converted} converted, {result.skipped} skipped, "
        f"{result.failed} failed."
    )
    return 0 if result.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
