#!/usr/bin/env python3
"""
CLI utility to remove specific pages from a PDF.

Usage:
    python remove_pages.py /path/to/file.pdf 1 2 5-7

Notes:
    - Page numbers are 1-based in the CLI.
    - You can pass individual pages (e.g., 2) and/or ranges (e.g., 5-7).
    - The output file is saved next to the input file as `<name>-modified.pdf`.
"""

import argparse
import sys
from pathlib import Path
from typing import List, Set

from pypdf import PdfReader, PdfWriter


def parse_pages_args(page_tokens: List[str], total_pages: int) -> Set[int]:
    """Parse a list of page tokens into a set of 0-based page indices to remove.

    Accepts tokens like '3' or '5-7'. Validates against total_pages.
    """
    pages_to_remove: Set[int] = set()
    for token in page_tokens:
        token = token.strip()
        if not token:
            continue
        try:
            if "-" in token:
                start_str, end_str = token.split("-", 1)
                start = int(start_str)
                end = int(end_str)
                if start <= 0 or end <= 0:
                    raise ValueError
                if start > end:
                    start, end = end, start
                for page_1_based in range(start, end + 1):
                    index = page_1_based - 1
                    if 0 <= index < total_pages:
                        pages_to_remove.add(index)
            else:
                page_1_based = int(token)
                if page_1_based <= 0:
                    raise ValueError
                index = page_1_based - 1
                if 0 <= index < total_pages:
                    pages_to_remove.add(index)
        except ValueError:
            raise argparse.ArgumentError(None, f"Invalid page specifier: '{token}'")

    return pages_to_remove


def build_output_path(input_pdf: Path) -> Path:
    return input_pdf.with_name(f"{input_pdf.stem}-modified{input_pdf.suffix}")


def remove_pages(input_pdf: Path, pages_tokens: List[str]) -> Path:
    if not input_pdf.exists() or not input_pdf.is_file():
        raise FileNotFoundError(f"Input PDF not found: {input_pdf}")

    with input_pdf.open("rb") as fh:
        reader = PdfReader(fh)
        total_pages = len(reader.pages)

        pages_to_remove = parse_pages_args(pages_tokens, total_pages)
        if not pages_to_remove:
            raise ValueError("No valid pages to remove were specified.")

        writer = PdfWriter()
        for i in range(total_pages):
            if i in pages_to_remove:
                continue
            writer.add_page(reader.pages[i])

        output_path = build_output_path(input_pdf)
        with output_path.open("wb") as out_fh:
            writer.write(out_fh)

    return output_path


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Remove specific pages from a PDF.")
    parser.add_argument("pdf", type=Path, help="Path to the PDF file.")
    parser.add_argument("pages", nargs="+", help="Pages/ranges to remove (1-based). E.g., 2 5-7 10")
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    try:
        output = remove_pages(args.pdf, args.pages)
        print(f"Saved modified PDF to: {output}")
        return 0
    except (FileNotFoundError, ValueError, argparse.ArgumentError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Operation cancelled by user.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


