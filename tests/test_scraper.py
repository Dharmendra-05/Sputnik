"""
Sputnik Web Scraper Test Suite — Phase 1 Verification
Validates URL normalization, duplicate alias removal, domain fences,
and crawl filtering logic.
"""

from pathlib import Path
import pytest

from src.sputnik.scraper.config import ALLOWED_DOMAINS, BLOCKED_DOMAINS, IGNORED_EXTENSIONS
from src.sputnik.scraper.utils import (
    normalize_url,
    is_allowed_domain,
    is_pdf_url,
    is_crawlable_html_url,
    url_to_filename,
)


def test_index_php_alias_stripping():
    """Verify that /index.php/ routing aliases are canonicalized to clean URLs."""
    url1 = "https://www.iiitm.ac.in/index.php/about-us"
    url2 = "https://www.iiitm.ac.in/about-us"
    assert normalize_url(url1) == "https://www.iiitm.ac.in/about-us"
    assert normalize_url(url2) == "https://www.iiitm.ac.in/about-us"
    assert normalize_url(url1) == normalize_url(url2)

    # Root alias
    assert normalize_url("https://www.iiitm.ac.in/index.php") == "https://www.iiitm.ac.in/"
    assert normalize_url("https://www.iiitm.ac.in/") == "https://www.iiitm.ac.in/"


def test_duplicate_file_name_resolution():
    """Ensure that index.php and non-index.php URLs map to identical filenames."""
    fn1 = url_to_filename("https://www.iiitm.ac.in/index.php/campus/campus")
    fn2 = url_to_filename("https://www.iiitm.ac.in/campus/campus")
    assert fn1 == "campus_campus"
    assert fn2 == "campus_campus"
    assert fn1 == fn2

    assert url_to_filename("https://www.iiitm.ac.in/index.php") == "index"
    assert url_to_filename("https://www.iiitm.ac.in/") == "index"


def test_domain_fencing():
    """Verify that allowed domains pass and dead subdomains (old.iiitm.ac.in) are blocked."""
    assert is_allowed_domain("https://www.iiitm.ac.in/about-us", ALLOWED_DOMAINS)
    assert is_allowed_domain("https://iiitm.ac.in/curriculum", ALLOWED_DOMAINS)

    # Blocked domains
    assert not is_allowed_domain("https://old.iiitm.ac.in/", ALLOWED_DOMAINS)
    assert not is_allowed_domain("https://old.iiitm.ac.in/home", ALLOWED_DOMAINS)
    assert not is_allowed_domain("https://external.org/news", ALLOWED_DOMAINS)

    # normalize_url should immediately drop blocked subdomains
    assert normalize_url("https://old.iiitm.ac.in/") == ""
    assert normalize_url("https://old.iiitm.ac.in/admissions") == ""


def test_consecutive_slash_collapse():
    """Verify that invalid double slashes (e.g. //public/uploads) are collapsed."""
    url = "https://www.iiitm.ac.in//public/uploads/media_uploads/syllabus.pdf"
    normalized = normalize_url(url)
    assert normalized == "https://www.iiitm.ac.in/public/uploads/media_uploads/syllabus.pdf"
    assert "//public" not in normalized


def test_relative_orcid_token_rejection():
    """Verify that relative ORCID strings authored without scheme are rejected."""
    bad_orcid_1 = "/0000-0001-8372-4925"
    bad_orcid_2 = "/0000-0002-9868-7925"
    assert normalize_url(bad_orcid_1, base_url="https://www.iiitm.ac.in") == ""
    assert normalize_url(bad_orcid_2, base_url="https://www.iiitm.ac.in") == ""


def test_binary_asset_extension_filtering():
    """Verify that images, Word documents, archives, and typo extensions are rejected from HTML queue."""
    rejected_urls = [
        "https://www.iiitm.ac.in/images/recruitment.docx",
        "https://www.iiitm.ac.in/forms/application.doc",
        "https://www.iiitm.ac.in/assets/banner.jpg",
        "https://www.iiitm.ac.in/assets/logo.png",
        "https://www.iiitm.ac.in/assets/timeline.jpeg",
        "https://www.iiitm.ac.in/index.php/en/component/splms/teacher/dr.kvarya",
    ]
    for u in rejected_urls:
        assert normalize_url(u) == "", f"Expected {u} to be filtered out"


def test_crawlable_html_filter():
    """Verify that is_crawlable_html_url correctly identifies valid HTML pages vs PDFs vs assets."""
    assert is_crawlable_html_url("https://www.iiitm.ac.in/about-us", ALLOWED_DOMAINS)
    assert is_crawlable_html_url("https://www.iiitm.ac.in/departments/cse", ALLOWED_DOMAINS)

    # PDFs are not HTML pages (handled by PDF pipeline)
    assert not is_crawlable_html_url("https://www.iiitm.ac.in/public/syllabus.pdf", ALLOWED_DOMAINS)

    # Blocked domains / assets
    assert not is_crawlable_html_url("https://old.iiitm.ac.in/home", ALLOWED_DOMAINS)
    assert not is_crawlable_html_url("", ALLOWED_DOMAINS)


def test_legacy_php_endpoint_rejection():
    """Verify that non-index .php endpoints are rejected while index.php normalizes to root."""
    assert normalize_url("https://www.iiitm.ac.in/index.php") == "https://www.iiitm.ac.in/"
    assert normalize_url("https://www.iiitm.ac.in/index.php/about-us") == "https://www.iiitm.ac.in/about-us"

    dead_php_urls = [
        "https://www.iiitm.ac.in/course-learning.php",
        "https://www.iiitm.ac.in/feedback.php",
        "https://www.iiitm.ac.in/annual-reports.php",
        "https://www.iiitm.ac.in/page_not_found.php",
        "https://www.iiitm.ac.in/committees/course-learning.php",
    ]
    for u in dead_php_urls:
        assert normalize_url(u) == "", f"Expected dead PHP URL {u} to be rejected"


def test_external_domain_path_rejection():
    """Verify that external domain prefixes authored as relative links are rejected."""
    external_paths = [
        "https://www.iiitm.ac.in/orcid.org/0000-0002-7278-1104",
        "https://www.iiitm.ac.in/doi.org/10.1109/TSE.2023.123456",
        "https://www.iiitm.ac.in/scopus.com/authid/detail.uri",
    ]
    for u in external_paths:
        assert normalize_url(u) == "", f"Expected {u} to be rejected"


def test_numeric_author_id_rejection():
    """Verify that pure numeric IDs (e.g. Scopus author tokens) are rejected as routes."""
    numeric_urls = [
        "https://www.iiitm.ac.in/58202800900",
        "https://www.iiitm.ac.in/1234567890",
    ]
    for u in numeric_urls:
        assert normalize_url(u) == "", f"Expected {u} to be rejected"

