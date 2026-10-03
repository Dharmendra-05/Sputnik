"""Utility functions for the scraper."""
import re
from urllib.parse import urlparse, urljoin, urlunparse


def normalize_url(url: str, base_url: str = "") -> str:
    """Normalize a URL for consistent deduplication.

    - Resolves relative URLs against base_url
    - Strips fragments (#) and query parameters (?)
    - Lowercases the scheme and host
    - Removes trailing slashes from the path
    - Normalizes www prefix
    """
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

    # Clean path
    path = parsed.path.rstrip("/") or "/"

    # Rebuild without query and fragment, applying quote for proper URL encoding (e.g. spaces -> %20)
    from urllib.parse import quote
    quoted_path = quote(path)
    normalized = urlunparse((scheme, host, quoted_path, "", "", ""))
    return normalized


def is_allowed_domain(url: str, allowed_domains: list[str]) -> bool:
    """Check if a URL belongs to one of the allowed domains."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    return any(host == domain or host.endswith(f".{domain}") for domain in allowed_domains)


def is_pdf_url(url: str) -> bool:
    """Check if a URL points to a PDF file."""
    parsed = urlparse(url)
    return parsed.path.lower().endswith(".pdf")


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
    if not path:
        return "index"

    # Replace path separators with underscores
    slug = path.replace("/", "_")
    # Remove unsafe characters
    slug = re.sub(r"[^a-zA-Z0-9_\-]", "", slug)
    # Truncate to avoid OS path limits
    return slug[:200] if slug else "page"
