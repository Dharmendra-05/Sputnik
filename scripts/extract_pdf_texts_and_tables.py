#!/usr/bin/env python3
"""
extract_pdf_texts_and_tables.py

Extracts text and tables from all scraped PDFs in `data/raw/scraped_pdfs/`:
1. Texts are saved to `data/raw/pdf_texts/<pdf_stem>.txt`.
   - Uses pdfplumber for high-fidelity text extraction.
   - Falls back to Poppler pdftotext / Tesseract OCR for scanned documents.
2. Tables (if present) are saved as CSV files to `data/raw/pdf_tables/<pdf_stem>/table_01.csv`, etc.
   - If exactly one table is found, also saves `data/raw/pdf_tables/<pdf_stem>.csv`.
3. Produces `data/raw/pdf_extraction_manifest.json` indexing all extracted text and tables.
"""

import csv
import json
import logging
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd
import pdfplumber

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("pdf_extractor")

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = WORKSPACE_DIR / "data/raw/scraped_pdfs"
TEXT_OUT_DIR = WORKSPACE_DIR / "data/raw/pdf_texts"
TABLE_OUT_DIR = WORKSPACE_DIR / "data/raw/pdf_tables"
MANIFEST_PATH = WORKSPACE_DIR / "data/raw/pdf_extraction_manifest.json"
TESSDATA_DIR = WORKSPACE_DIR / "data/resources/tessdata"

# Ensure output directories exist
TEXT_OUT_DIR.mkdir(parents=True, exist_ok=True)
TABLE_OUT_DIR.mkdir(parents=True, exist_ok=True)


def clean_cell_text(val: Any) -> str:
    """Normalize text inside a table cell."""
    if val is None:
        return ""
    s = str(val).strip()
    s = re.sub(r"[\r\n]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def is_valid_table(table: list[list[Any]]) -> bool:
    """Check if extracted table has meaningful rows and columns."""
    if not table or len(table) < 2:
        return False
    valid_rows = 0
    for row in table:
        cleaned = [clean_cell_text(c) for c in row if c is not None and str(c).strip()]
        if len(cleaned) >= 2:
            valid_rows += 1
    return valid_rows >= 2


def ocr_page(pdf_path: Path, page_num: int) -> str:
    """Render a single PDF page and perform Tesseract OCR."""
    with tempfile.TemporaryDirectory() as tmpdir:
        prefix = Path(tmpdir) / f"page_{page_num}"
        # Render page at 150 DPI
        cmd_render = [
            "pdftoppm", "-png", "-r", "150",
            "-f", str(page_num), "-l", str(page_num),
            str(pdf_path), str(prefix)
        ]
        try:
            subprocess.run(cmd_render, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            png_files = list(Path(tmpdir).glob("*.png"))
            if not png_files:
                return ""
            
            env = os.environ.copy()
            if TESSDATA_DIR.exists():
                env["TESSDATA_PREFIX"] = str(TESSDATA_DIR)
            
            cmd_ocr = ["tesseract", str(png_files[0]), "stdout", "-l", "eng"]
            proc = subprocess.run(cmd_ocr, capture_output=True, text=True, env=env, check=False)
            return proc.stdout.strip()
        except Exception as e:
            logger.debug(f"OCR error on {pdf_path.name} page {page_num}: {e}")
            return ""


def extract_single_pdf(pdf_path: Path) -> dict[str, Any]:
    """Extract text and tables from a single PDF."""
    stem = pdf_path.stem
    txt_out_file = TEXT_OUT_DIR / f"{stem}.txt"
    tables_dir = TABLE_OUT_DIR / stem

    # Resume check: if text file already exists and is non-empty, reuse it
    if txt_out_file.exists() and txt_out_file.stat().st_size > 0:
        existing_tables = []
        if tables_dir.exists():
            for csv_f in sorted(list(tables_dir.glob("table_*_p*.csv"))):
                existing_tables.append(f"data/raw/pdf_tables/{stem}/{csv_f.name}")
        single_csv = TABLE_OUT_DIR / f"{stem}.csv"
        if single_csv.exists() and not existing_tables:
            existing_tables.append(f"data/raw/pdf_tables/{stem}.csv")
        text_content = txt_out_file.read_text(encoding="utf-8")
        return {
            "pdf_filename": pdf_path.name,
            "relative_pdf_path": f"data/raw/scraped_pdfs/{pdf_path.name}",
            "pages": max(1, text_content.count("=== Page ")),
            "is_scanned": "(OCR)" in text_content,
            "text_file": f"data/raw/pdf_texts/{stem}.txt",
            "text_char_count": len(text_content),
            "text_word_count": len(text_content.split()),
            "tables_count": len(existing_tables),
            "table_files": existing_tables
        }

    page_texts: list[str] = []
    extracted_tables: list[str] = []
    is_scanned = False
    total_pages = 0

    try:
        with pdfplumber.open(pdf_path) as doc:
            total_pages = len(doc.pages)
            total_raw_chars = 0

            # 1. Extract digital text and detect tables
            all_page_tables = []
            for i, page in enumerate(doc.pages, 1):
                raw_text = page.extract_text() or ""
                total_raw_chars += len(raw_text.strip())
                page_texts.append(f"=== Page {i} ===\n" + raw_text.strip())

                # Extract tables on this page
                try:
                    tables = page.extract_tables()
                    for t in tables:
                        if is_valid_table(t):
                            all_page_tables.append((i, t))
                except Exception as te:
                    logger.debug(f"Table extraction exception on {pdf_path.name} p{i}: {te}")

            # 2. If the document has very little or no digital text, attempt OCR
            if total_pages > 0 and (total_raw_chars / total_pages) < 25:
                is_scanned = True
                # Only OCR first 5 pages for very large scanned docs to avoid runaway runtime
                max_ocr_pages = min(total_pages, 8)
                ocr_texts = []
                for p_num in range(1, max_ocr_pages + 1):
                    ocr_t = ocr_page(pdf_path, p_num)
                    if ocr_t:
                        ocr_texts.append(f"=== Page {p_num} (OCR) ===\n" + ocr_t)
                if ocr_texts:
                    page_texts = ocr_texts

            # 3. Save extracted text
            full_text = "\n\n".join(page_texts).strip()
            txt_out_file.write_text(full_text, encoding="utf-8")

            # 4. Save extracted tables to CSV
            if all_page_tables:
                tables_dir.mkdir(parents=True, exist_ok=True)
                for t_idx, (p_num, raw_table) in enumerate(all_page_tables, 1):
                    cleaned_rows = []
                    for row in raw_table:
                        cleaned_rows.append([clean_cell_text(c) for c in row])

                    table_csv_path = tables_dir / f"table_{t_idx:02d}_p{p_num}.csv"
                    # Also write standard table_XX.csv for convenience
                    std_csv_path = tables_dir / f"table_{t_idx:02d}.csv"

                    with open(table_csv_path, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerows(cleaned_rows)

                    with open(std_csv_path, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerows(cleaned_rows)

                    extracted_tables.append(f"data/raw/pdf_tables/{stem}/{table_csv_path.name}")

                # If exactly one table found, also save top-level <stem>.csv
                if len(all_page_tables) == 1:
                    single_csv = TABLE_OUT_DIR / f"{stem}.csv"
                    with open(single_csv, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        first_table = all_page_tables[0][1]
                        writer.writerows([[clean_cell_text(c) for c in r] for r in first_table])

    except Exception as e:
        logger.warning(f"Error processing {pdf_path.name}: {e}")
        # Ensure at least empty txt file exists
        if not txt_out_file.exists():
            txt_out_file.write_text(f"Error extracting text: {e}\n", encoding="utf-8")

    text_content = txt_out_file.read_text(encoding="utf-8") if txt_out_file.exists() else ""
    return {
        "pdf_filename": pdf_path.name,
        "relative_pdf_path": f"data/raw/scraped_pdfs/{pdf_path.name}",
        "pages": total_pages,
        "is_scanned": is_scanned,
        "text_file": f"data/raw/pdf_texts/{stem}.txt",
        "text_char_count": len(text_content),
        "text_word_count": len(text_content.split()),
        "tables_count": len(extracted_tables),
        "table_files": extracted_tables
    }


def main() -> None:
    pdfs = sorted(list(PDF_DIR.glob("*.pdf")))
    total_count = len(pdfs)
    logger.info(f"Starting extraction on {total_count} PDFs in {PDF_DIR}...")

    manifest_entries = []
    total_tables_extracted = 0
    scanned_count = 0

    for idx, pdf_path in enumerate(pdfs, 1):
        if idx % 25 == 0 or idx == total_count:
            logger.info(f"Progress: [{idx}/{total_count}] ({idx/total_count*100:.1f}%) processed...")
        
        info = extract_single_pdf(pdf_path)
        manifest_entries.append(info)
        total_tables_extracted += info["tables_count"]
        if info["is_scanned"]:
            scanned_count += 1

    MANIFEST_PATH.write_text(json.dumps(manifest_entries, indent=2), encoding="utf-8")

    logger.info("=" * 60)
    logger.info("PDF EXTRACTION SUMMARY:")
    logger.info(f"  Total PDFs Processed:       {total_count}")
    logger.info(f"  Scanned/OCR Documents:      {scanned_count}")
    logger.info(f"  Total Tables Extracted:     {total_tables_extracted}")
    logger.info(f"  Texts Directory:            {TEXT_OUT_DIR}")
    logger.info(f"  Tables Directory:           {TABLE_OUT_DIR}")
    logger.info(f"  Manifest File:              {MANIFEST_PATH}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
