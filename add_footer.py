#!/usr/bin/env python3
"""
CLI utility to overlay a footer text near the bottom of every page in a PDF,
without shifting or reflowing existing content.

Usage:
    python add_footer.py /path/to/file.pdf "Footer text to add"

Behavior:
    - Places the footer centered horizontally, close to the bottom edge.
    - Uses a small bottom padding to avoid overlapping page boxes.
    - Does not modify existing page content streams; it overlays a new one.
    - Writes output next to input as `<name>-modified.pdf`.
"""

import argparse
import io
import sys
from pathlib import Path
from typing import List, Tuple

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


DEFAULT_FONT_NAME = "Helvetica"
DEFAULT_FONT_SIZE = 9
BOTTOM_PADDING_PT = 10  # ~0.14 inch


def build_output_path(input_pdf: Path) -> Path:
    return input_pdf.with_name(f"{input_pdf.stem}-modified{input_pdf.suffix}")


def measure_text_width(text: str, font_name: str, font_size: int) -> float:
    """Approximate text width by using reportlab canvas stringWidth."""
    from reportlab.pdfbase import pdfmetrics

    try:
        return pdfmetrics.stringWidth(text, font_name, font_size)
    except Exception:
        # Fallback: rough estimate ~0.5 * font_size per character
        return max(0.0, len(text) * font_size * 0.5)


def create_footer_overlay(page_width: float, page_height: float, text: str,
                          font_name: str, font_size: int, bottom_padding: float) -> bytes:
    """Create a single-page PDF overlay with footer text at the bottom center."""
    buffer = io.BytesIO()
    # Pagesize is (width, height) in points
    c = canvas.Canvas(buffer, pagesize=(page_width, page_height))

    c.setFont(font_name, font_size)
    c.setFillColorRGB(0, 0, 0)

    text_width = measure_text_width(text, font_name, font_size)
    x = max(0.0, (page_width - text_width) / 2.0)
    y = max(0.0, bottom_padding)

    # Draw with slight transparency by using textrenderingmode or just solid black (PDF transparency
    # would need extended graphics state; keep simple/compatible here)
    c.drawString(x, y, text)
    c.showPage()
    c.save()

    return buffer.getvalue()


def add_footer_to_pdf(input_pdf: Path, footer_text: str,
                      font_name: str = DEFAULT_FONT_NAME,
                      font_size: int = DEFAULT_FONT_SIZE,
                      bottom_padding: float = BOTTOM_PADDING_PT) -> Path:
    if not input_pdf.exists() or not input_pdf.is_file():
        raise FileNotFoundError(f"Input PDF not found: {input_pdf}")

    with input_pdf.open("rb") as fh:
        reader = PdfReader(fh)
        writer = PdfWriter()

        for page in reader.pages:
            # Determine page size in points; fallback to MediaBox if CropBox not set
            mediabox = page.mediabox
            width = float(mediabox.width)
            height = float(mediabox.height)

            overlay_pdf_bytes = create_footer_overlay(width, height, footer_text, font_name, font_size, bottom_padding)
            overlay_reader = PdfReader(io.BytesIO(overlay_pdf_bytes))

            # Merge the overlay as a foreground so it sits above existing content
            page.merge_page(overlay_reader.pages[0])
            writer.add_page(page)

        output_path = build_output_path(input_pdf)
        with output_path.open("wb") as out_fh:
            writer.write(out_fh)

    return output_path


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Add a footer text to every page of a PDF (non-destructive overlay).")
    parser.add_argument("pdf", type=Path, help="Path to the PDF file to modify.")
    parser.add_argument("text", type=str, help="Footer text to include at the bottom of each page.")
    parser.add_argument("--font", dest="font", default=DEFAULT_FONT_NAME, help=f"Font name (default: {DEFAULT_FONT_NAME})")
    parser.add_argument("--size", dest="size", type=int, default=DEFAULT_FONT_SIZE, help=f"Font size in points (default: {DEFAULT_FONT_SIZE})")
    parser.add_argument("--padding", dest="padding", type=float, default=BOTTOM_PADDING_PT, help=f"Bottom padding in points (default: {BOTTOM_PADDING_PT})")
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    try:
        output = add_footer_to_pdf(args.pdf, args.text, args.font, args.size, args.padding)
        print(f"Saved modified PDF to: {output}")
        return 0
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Operation cancelled by user.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))



