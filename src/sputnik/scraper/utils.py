"""Utility functions for the Sputnik Web Scraper."""
from __future__ import annotations

import re
from urllib.parse import quote, unquote, urljoin, urlparse, urlunparse

from src.sputnik.scraper.config import BLOCKED_DOMAINS, IGNORED_EXTENSIONS


def normalize_url(url: str, base_url: str = "") -> str:
    """Normalize a URL for consistent deduplication and crawling safety.

    Key Normalization Rules:
    - Resolves relative URLs against base_url
    - Strips fragments (#) and query parameters (?)
    - Lowercases scheme and host
    - Normalizes host alias (iiitm.ac.in -> www.iiitm.ac.in)
    - Strips '/index.php/' routing alias to avoid duplicate crawls
    - Collapses consecutive slashes (e.g. //public -> /public)
    - Rejects dead subdomains (old.iiitm.ac.in), relative ORCID tokens, and blacklisted media
    - Applies safe URL percent-encoding (spaces -> %20)
    """
    if not url or not isinstance(url, str):
        return ""

    url = url.strip().strip("'\"")

    if base_url:
        url = urljoin(base_url, url)

    parsed = urlparse(url)

    # Only process http/https
    if parsed.scheme not in ("http", "https"):
        return ""

    # Normalize scheme and host
    scheme = "https"
    host = parsed.hostname.lower() if parsed.hostname else ""

    if not host:
        return ""

    # Normalize www
    if host == "iiitm.ac.in":
        host = "www.iiitm.ac.in"

    # Reject blocked subdomains immediately (e.g. old.iiitm.ac.in)
    if host in BLOCKED_DOMAINS or host.startswith("old."):
        return ""

    path = parsed.path.strip()

    # Collapse consecutive slashes (e.g. //public/uploads -> /public/uploads)
    path = re.sub(r"/+", "/", path)

    # Strip /index.php/ or /index.php prefix to eliminate duplicate page versions
    if path.startswith("/index.php/"):
        path = path[len("/index.php"):]
    elif path == "/index.php":
        path = "/"

    # Strip trailing slashes (except root)
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")

    # Empty path defaults to root
    if not path:
        path = "/"

    # Reject non-index .php endpoints (100% of legacy .php scripts on the portal return 404)
    if path.endswith(".php"):
        return ""

    # Reject external domains mistakenly written as relative links (e.g. /orcid.org/...)
    if any(path.startswith(f"/{d}") for d in ("orcid.org", "doi.org", "scopus.com", "researchgate.net", "scholar.google")):
        return ""

    # Reject pure numeric author/Scopus IDs (e.g. /58202800900)
    if re.match(r"^/\d{8,15}$", path):
        return ""

    # Detect relative ORCID token pattern mistakenly authored as a local link (e.g. /0000-0001-8372-4925)
    if re.match(r"^/\d{4}-\d{4}-\d{4}-\d{3}[\dX]$", path, flags=re.IGNORECASE):
        return ""

    # Detect blacklisted binary/image/media extensions
    lower_path = path.lower()
    for ext in IGNORED_EXTENSIONS:
        if lower_path.endswith(ext):
            return ""

    # Rebuild without query and fragment, properly quoting unquoted path characters
    clean_path = quote(unquote(path))
    normalized = urlunparse((scheme, host, clean_path, "", "", ""))
    return normalized


def is_allowed_domain(url: str, allowed_domains: list[str]) -> bool:
    """Check if a URL belongs strictly to allowed domains and is not on the blocked list."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if not host:
        return False
    if host in BLOCKED_DOMAINS or host.startswith("old."):
        return False
    return host in allowed_domains or any(host == d for d in allowed_domains)


def is_pdf_url(url: str) -> bool:
    """Check if a URL points to a PDF file."""
    parsed = urlparse(url)
    return parsed.path.lower().endswith(".pdf")


def is_crawlable_html_url(url: str, allowed_domains: list[str]) -> bool:
    """Check if a normalized URL is an eligible HTML web page for BFS queueing."""
    if not url:
        return False
    if is_pdf_url(url):
        return False
    if not is_allowed_domain(url, allowed_domains):
        return False
    lower = urlparse(url).path.lower()
    if any(lower.endswith(ext) for ext in IGNORED_EXTENSIONS):
        return False
    return True


def url_to_filename(url: str) -> str:
    """Convert a URL path to a filesystem-safe filename (without extension).

    Examples:
        https://www.iiitm.ac.in/           -> "index"
        https://www.iiitm.ac.in/about-us   -> "about-us"
        https://www.iiitm.ac.in/departments/computer-science-engineering
            -> "departments_computer-science-engineering"
    """
    parsed = urlparse(url)
    path = parsed.path.strip("/")
    if not path or path == "index.php":
        return "index"

    # Strip index.php prefix if present
    if path.startswith("index.php/"):
        path = path[len("index.php/"):]

    # Replace path separators with underscores
    slug = path.replace("/", "_")
    # Remove unsafe characters
    slug = re.sub(r"[^a-zA-Z0-9_\-]", "", slug)
    return slug[:200] if slug else "page"

