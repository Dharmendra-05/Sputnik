"""
Unit tests for text extraction cleaning and PDF naming logic.
"""

import json
import sys
from pathlib import Path
import pytest
from bs4 import BeautifulSoup

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from src.sputnik.scraper.crawler import extract_text
from src.sputnik.preprocessing.cleaner import is_boilerplate, clean_line
from scripts.rename_pdfs_and_clean_text import slugify, is_hash_filename, clean_orig_stem



def test_extract_text_strips_boilerplate_and_chrome():
    sample_html = """
    <!doctype html>
    <html>
        <head>
            <title>IIITM Gwalior</title>
        </head>
        <body>
            <div class="top-header">
                <span class="drop-btn">ARIIA</span>
            </div>
            <div class="bread_crumbs">
                <ol>
                    <li><a href="#">Home</a></li>
                    <li><a href="#">5G Lab</a></li>
                </ol>
            </div>
            <section id="main-content">
                <h1>5G Lab</h1>
                <p>The 5G Use Cases Lab has been established under the 100 5G Initiative.</p>
                <video>Your browser does not support the video tag.</video>
            </section>
            <div class="search-modal" id="searchModal">
                <h2>Search</h2>
                <button>×</button>
            </div>
            <footer class="iitm-footer">
                <p>Copyright © 2026 IIITM Gwalior. All Rights Reserved.</p>
            </footer>
        </body>
    </html>
    """
    cleaned = extract_text(sample_html)
    lines = cleaned.splitlines()

    assert "5G Lab" in lines
    assert "The 5G Use Cases Lab has been established under the 100 5G Initiative." in lines
    assert "IIITM Gwalior" not in lines
    assert "Home" not in lines
    assert "Search" not in lines
    assert "×" not in lines
    assert "Your browser does not support the video tag." not in lines
    assert not any("Copyright" in line for line in lines)


def test_is_boilerplate():
    assert is_boilerplate("IIITM Gwalior") is True
    assert is_boilerplate("Home") is True
    assert is_boilerplate("Search") is True
    assert is_boilerplate("×") is True
    assert is_boilerplate("❮") is True
    assert is_boilerplate("Your browser does not support the video tag.") is True
    assert is_boilerplate("Advanced Wireless Communication and IoT Laboratory") is False


def test_slugify():
    raw_title = "Minutes of the 53rd Building Works Committee"
    assert slugify(raw_title) == "minutes-of-the-53rd-building-works-committee"

    recruitment_title = "List of Eligible and Not Eligible applicants for the post of Assistant Professor Adv 08/2026 Department of Management Studies"
    slug = slugify(recruitment_title)
    assert "applicant-eligibility" in slug
    assert not slug.endswith("-")


def test_is_hash_filename():
    assert is_hash_filename("03cadLpdyT7FrRn01uDiNJ2MvPwXQavjpB0FLevx.pdf") is True
    assert is_hash_filename("BjoStQj5nWYPdLAZUoRSVPRDnaeOQzpPmiIY5pDz.pdf") is True
    assert is_hash_filename("1768561107_UP-IPG-ordinances-2025.pdf") is False
    assert is_hash_filename("annual-report-english.pdf") is False


def test_clean_orig_stem():
    assert clean_orig_stem("1770210460_CL-Form-New1.pdf") == "CL Form New1"
    assert clean_orig_stem("1784291851_07-11-September-Workshop-pdf--1-.pdf") == "07 11 September Workshop"


def test_scrape_log_pdf_paths_exist_on_disk():
    log_path = WORKSPACE_ROOT / "data/raw/scrape_log.json"
    if not log_path.exists():
        pytest.skip("scrape_log.json does not exist")

    logs = json.loads(log_path.read_text(encoding="utf-8"))
    pdf_entries = [entry for entry in logs if entry.get("content_type") == "application/pdf"]

    assert len(pdf_entries) > 0
    for entry in pdf_entries:
        fp = WORKSPACE_ROOT / entry["file_path"]
        assert fp.exists(), f"File {fp} referenced in scrape_log.json does not exist on disk"

