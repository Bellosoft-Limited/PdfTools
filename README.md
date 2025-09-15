# PDF Merger

A small CLI utility to merge multiple PDF files from a folder into one PDF.

## Requirements

- Python 3.8+

Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python3 merge_pdfs.py /path/to/source_dir /path/to/output/merged.pdf <optional_password>
```

- **source_dir**: Folder containing PDFs to merge (non-recursive). Only files with the `.pdf` extension are included. The files are merged in alphabetical ascending order by filename.
- **merged.pdf**: Full output path including filename for the merged PDF. Parent directories will be created if needed.

### Notes

- Encrypted PDFs: The tool attempts to decrypt with an empty password. If it fails, the file is skipped with a warning.
- Invalid or corrupted PDFs are skipped with a warning.
- Exit codes:
  - `0` success
  - `1` error (e.g., bad input path, no pages merged)
  - `2` no PDFs found in the source directory
  - `130` cancelled by user

## Example

```bash
python3 merge_pdfs.py ./input ./out/combined.pdf password123!
```

This will merge all `*.pdf` files in `./input` into `./out/combined.pdf` in alphabetical order, decrypting them with the password `password123!`.


## Page Remover

Remove specific pages from a single PDF. The result is written next to the input file with the suffix `-modified` added to the filename.

```bash
python3 remove_pages.py /path/to/file.pdf 2 5-7 10
```

- **/path/to/file.pdf**: PDF to modify.
- **2 5-7 10**: Pages to remove (1-based). Supports individual numbers and ranges.

Example:

```bash
python3 remove_pages.py ./docs/manual.pdf 1 3-4
```

This will remove pages 1, 3, and 4 from `./docs/manual.pdf` and save `./docs/manual-modified.pdf`.

## Links Remover

Disable external link actions whose URL matches a pattern (substring or startswith), keeping the visible text.

```bash
python3 remove_links.py /path/to/file.pdf pattern [--mode contains|startswith] [--ignore-case]
```

- **pattern**: String to match against link URLs. By default, matches if the URL contains the pattern. Use `--mode startswith` to only remove links whose URLs start with the pattern.
- **--ignore-case**: Case-insensitive matching.

Example:

```bash
python3 remove_links.py ./docs/report.pdf example.com --ignore-case
```

This disables all links whose URLs contain `example.com`, while preserving the text content, and writes `./docs/report-modified.pdf`.

## Footer Adder

Add a centered footer text near the bottom of every page without altering existing content flow. The output is written next to the input file with the suffix `-modified`.

```bash
python3 add_footer.py /path/to/file.pdf "© 2025 <your company>. All rights reserved. Do Not Distribute."
```

- `--font` optional font name (default: Helvetica)
- `--size` optional font size in points (default: 9)
- `--padding` optional bottom padding in points from the page bottom (default: 10)

Example:

```bash
python3 add_footer.py ./docs/manual.pdf "Confidential — Do Not Distribute" --size 8 --padding 16
```

This overlays the footer at the bottom center of each page and writes `./docs/manual-modified.pdf`.