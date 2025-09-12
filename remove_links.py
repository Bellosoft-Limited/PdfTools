#!/usr/bin/env python3
"""
CLI utility to disable (remove) external link actions in a PDF whose URLs
match a given pattern, while keeping the text intact.

Usage:
    python remove_links.py /path/to/file.pdf pattern [--mode contains|startswith] [--ignore-case]

Notes:
    - Only external URL links (URI actions) are considered for matching.
    - By default, pattern matching is substring (contains). You can switch to
      startswith via --mode.
    - The output file is saved next to the input file as `<name>-modified.pdf`.
"""

import argparse
import sys
from pathlib import Path
from typing import List, Tuple

from pypdf import PdfReader, PdfWriter


def build_output_path(input_pdf: Path) -> Path:
    return input_pdf.with_name(f"{input_pdf.stem}-modified{input_pdf.suffix}")


def should_disable_link(url: str, pattern: str, mode: str, ignore_case: bool) -> bool:
    if ignore_case:
        url = url.lower()
        pattern = pattern.lower()
    if mode == "startswith":
        return url.startswith(pattern)
    # default: contains
    return pattern in url


def remove_matching_links(input_pdf: Path, pattern: str, mode: str, ignore_case: bool) -> Tuple[Path, int]:
    if not input_pdf.exists() or not input_pdf.is_file():
        raise FileNotFoundError(f"Input PDF not found: {input_pdf}")

    with input_pdf.open("rb") as fh:
        reader = PdfReader(fh)
        writer = PdfWriter()

        removed_count = 0

        for page in reader.pages:
            annots = page.get("/Annots")
            if annots is not None:
                for annot_ref in list(annots):  # copy to avoid mutation issues
                    try:
                        annot = annot_ref.get_object()
                        subtype = annot.get("/Subtype")
                        if subtype and subtype == "/Link":
                            action = annot.get("/A")
                            if action is not None:
                                uri = action.get("/URI")
                                if uri and isinstance(uri, str):
                                    if should_disable_link(uri, pattern, mode, ignore_case):
                                        # Remove the action to disable the link
                                        del annot["/A"]
                                        removed_count += 1
                    except Exception:
                        # Skip problematic annotations but continue processing
                        continue

            writer.add_page(page)

        output_path = build_output_path(input_pdf)
        with output_path.open("wb") as out_fh:
            writer.write(out_fh)

    return output_path, removed_count


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Disable external links in a PDF that match a pattern.")
    parser.add_argument("pdf", type=Path, help="Path to the PDF file.")
    parser.add_argument("pattern", type=str, help="Pattern to match (contains or startswith).")
    parser.add_argument("--mode", choices=["contains", "startswith"], default="contains", help="Matching mode. Default: contains")
    parser.add_argument("--ignore-case", action="store_true", help="Case-insensitive matching.")
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    try:
        output_path, removed = remove_matching_links(args.pdf, args.pattern, args.mode, args.ignore_case)
        print(f"Saved modified PDF to: {output_path} (disabled {removed} link(s))")
        return 0
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Operation cancelled by user.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


