#!/usr/bin/env python3
"""
CLI utility to merge multiple PDF files into a single PDF.

Usage:
    python merge_pdfs.py /path/to/source_dir /path/to/output/merged.pdf

Behavior:
    - Reads all files with .pdf (case-insensitive) extension from source_dir
    - Sorts them in alphabetical ascending order by filename
    - Merges them into a single PDF saved at the given output path
"""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from pypdf import PdfReader, PdfWriter


def discover_pdf_files(source_dir: Path) -> List[Path]:
    """Return a list of PDF file paths in alphabetical ascending order.

    Only includes files directly in the directory (non-recursive) with a .pdf
    extension (case-insensitive). Hidden files are included if they match.
    """
    if not source_dir.exists():
        raise FileNotFoundError(f"Source path does not exist: {source_dir}")
    if not source_dir.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_dir}")

    pdf_files = [p for p in source_dir.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
    pdf_files.sort(key=lambda p: p.name.lower())
    return pdf_files


def merge_pdfs(pdf_paths: List[Path], output_path: Path, pwd: Optional[str]) -> None:
    """Merge the list of PDFs into a single PDF at output_path.

    Creates parent directories for output_path if they do not exist.
    Skips encrypted PDFs that cannot be decrypted with an empty password.
    """
    if not pdf_paths:
        raise ValueError("No PDF files found to merge.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    writer = PdfWriter()
    added_any_pages = False

    for pdf_file in pdf_paths:
        try:
            with pdf_file.open("rb") as fh:
                reader = PdfReader(fh)
                if reader.is_encrypted:
                    try:
                        reader.decrypt(pwd or "")
                    except Exception:
                        print(f"Warning: Skipping encrypted PDF that could not be decrypted: {pdf_file}", file=sys.stderr)
                        continue

                for page in reader.pages:
                    writer.add_page(page)
                    added_any_pages = True
        except Exception as exc:
            print(f"Warning: Skipping unreadable PDF '{pdf_file}': {exc}", file=sys.stderr)

    if not added_any_pages:
        raise RuntimeError("No pages were added to the output PDF. All inputs may have failed or been empty.")

    with output_path.open("wb") as out_fh:
        writer.write(out_fh)


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge multiple PDF files from a folder into a single PDF.")
    parser.add_argument(
        "source",
        type=Path,
        help="Path to the source directory containing PDFs to merge (non-recursive).",
    )
    parser.add_argument(
        "output",
        type=Path,
        help="Full output path including filename for the merged PDF (e.g., /path/to/merged.pdf).",
    )
    parser.add_argument(
        "pwd",
        nargs="?",
        default="",
        type=str,
        help="Optional password used to attempt decrypting input PDFs."
    )
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)

    try:
        pdf_files = discover_pdf_files(args.source)
        if not pdf_files:
            print(f"No PDF files found in '{args.source}'. Nothing to merge.", file=sys.stderr)
            return 2

        print("Merging in order:")
        for p in pdf_files:
            print(f"  - {p.name}")

        merge_pdfs(pdf_files, args.output, args.pwd)
        print(f"Merged {len(pdf_files)} file(s) into: {args.output}")
        return 0
    except (FileNotFoundError, NotADirectoryError, ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Operation cancelled by user.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


