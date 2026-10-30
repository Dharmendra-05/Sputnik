"""
Sputnik Web Scraper — IIITM Gwalior Website Crawler

Usage:
    python -m src.sputnik.scraper.crawler

Crawls www.iiitm.ac.in using BFS, saves raw HTML + plain text,
downloads PDFs, and logs everything to scrape_log.json.
"""
import json
import re
import time
import random
import logging
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from urllib import robotparser

import requests
from bs4 import BeautifulSoup

from src.sputnik.scraper.config import (
    ROOT_URL,
    ALLOWED_DOMAINS,
    MIN_DELAY_SECONDS,
    MAX_DELAY_SECONDS,
    REQUEST_TIMEOUT_SECONDS,
    MAX_RETRIES,
    HEADERS,
    DATA_RAW_DIR,
    HTML_OUTPUT_DIR,
    TEXT_OUTPUT_DIR,
    PDF_OUTPUT_DIR,
    SCRAPE_LOG_PATH,
    MAX_PAGES,
    MAX_PDF_SIZE_MB,
    PROJECT_ROOT,
)
from src.sputnik.scraper.utils import (
    normalize_url,
    is_allowed_domain,
    is_pdf_url,
    is_crawlable_html_url,
    url_to_filename,
)

# --- Logging setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("sputnik.scraper")


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

def create_output_dirs() -> None:
    """Create all output directories if they don't exist."""
    for d in (HTML_OUTPUT_DIR, TEXT_OUTPUT_DIR, PDF_OUTPUT_DIR):
        d.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Scrape log (JSON manifest) — enables resumability
# ---------------------------------------------------------------------------

def load_scrape_log() -> list[dict]:
    """Load existing scrape log for resumability."""
    if SCRAPE_LOG_PATH.exists():
        try:
            with open(SCRAPE_LOG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logger.warning(f"Could not load scrape log: {e}. Starting fresh.")
    return []


def save_scrape_log(log: list[dict]) -> None:
    """Write the scrape log to disk."""
    with open(SCRAPE_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)


def get_already_scraped_urls(log: list[dict]) -> set[str]:
    """Extract URLs that were already successfully scraped."""
    return {
        entry["url"]
        for entry in log
        if entry.get("status") == "success"
    }


# ---------------------------------------------------------------------------
# robots.txt
# ---------------------------------------------------------------------------

def check_robots_txt(root_url: str, user_agent: str) -> robotparser.RobotFileParser:
    """Parse robots.txt for the target site."""
    rp = robotparser.RobotFileParser()
    robots_url = f"{root_url}/robots.txt"
    try:
        rp.set_url(robots_url)
        rp.read()
        logger.info(f"Loaded robots.txt from {robots_url}")
    except Exception as e:
        logger.warning(f"Could not load robots.txt: {e}. Proceeding without it.")
    return rp


# ---------------------------------------------------------------------------
# HTTP fetching
# ---------------------------------------------------------------------------

def fetch_page(
    url: str, session: requests.Session
) -> tuple[requests.Response | None, str | None, int | None]:
    """Fetch a URL with retries, accurate HTTP status tracking, and error classification.

    Returns:
        tuple of (Response | None, error_message | None, http_status_code | None)
    """
    last_error: str | None = None
    last_status: int | None = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
            if response.status_code == 200:
                return response, None, 200
            elif response.status_code == 429:
                wait = 2 ** attempt * 5
                logger.warning(f"Rate limited (429) on {url}. Waiting {wait}s...")
                time.sleep(wait)
                last_error = "HTTP 429 Rate Limited"
                last_status = 429
            else:
                logger.error(f"HTTP {response.status_code} for {url}")
                return None, f"HTTP {response.status_code}", response.status_code
        except requests.exceptions.Timeout as e:
            last_error = f"Timeout: {type(e).__name__}"
            logger.warning(f"Timeout on {url} (attempt {attempt}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES:
                time.sleep(2 ** attempt)
        except requests.exceptions.ConnectionError as e:
            last_error = f"ConnectionError: {type(e).__name__}"
            logger.warning(f"Connection failed for {url} (attempt {attempt}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES:
                time.sleep(2 ** attempt)
        except requests.exceptions.RequestException as e:
            last_error = f"RequestException: {type(e).__name__}"
            logger.warning(f"Request failed for {url} (attempt {attempt}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES:
                time.sleep(2 ** attempt)

    return None, last_error or "Request failed after retries", last_status



# ---------------------------------------------------------------------------
# Content extraction
# ---------------------------------------------------------------------------

def extract_text(html: str) -> str:
    """Extract readable text from HTML, removing nav/script/style/header/modal noise."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove head completely to avoid title and meta tag noise
    if soup.head:
        soup.head.decompose()

    # Remove non-content elements
    for tag in soup(
        ["script", "style", "nav", "footer", "header", "noscript", "iframe", "svg", "canvas", "video", "audio"]
    ):
        tag.decompose()

    # Remove elements with common non-content classes/selectors specific to iiitm.ac.in
    noise_selectors = [
        ".top-header", ".main-header", ".offcanvas",
        ".bread_crumbs", ".breadcrumbs", ".breadcrumb", "ol.breadcrumb",
        ".page__bannerInner", ".page__bannerContent", ".page-banner",
        ".search-modal", "#searchModal",
        ".gallery-modal", ".modal",
        "#scroll-top", ".scroll-top",
        ".accessibility-controls", ".font-resizer",
        ".iitm-footer", ".footer",
        ".swiper-button-next", ".swiper-button-prev",
        ".owl-nav", ".owl-dots",
        ".nav-tabs", ".nav-pills", "[role=\"tablist\"]",
        ".social-top", ".social-links",
        ".pagination"
    ]
    for selector in noise_selectors:
        for el in soup.select(selector):
            el.decompose()

    noise_line_patterns = [
        r"^IIITM\s+Gwalior\s*$",
        r"^Home\s*$",
        r"^Search\s*$",
        r"^[×✕❮❯‹›+−●•▲▼*#]$",
        r"^[.,;:!?\-–—_/\\]+$",
        r"^Your browser does not support the video tag\.$",
        r"^©\s*\d{4}.*$",
        r"^Copyright\s*©.*$",
        r"^All\s+Rights\s+Reserved.*$",
        r"^Follow\s+Us\s+On.*$",
        r"^Designed\s+and\s+Developed\s+by.*$",
        r"^Skip\s+to\s+main\s+content\s*$",
        r"^Navigation\s*$",
        r"^Menu\s*$",
        r"^Know\s+More\s*$",
        r"^Read\s+More\s*$",
        r"^Click\s+Here.*$",
        r"^View\s+More\s*$",
        r"^View\s+All\s*$",
        r"^View\s+Details\s*$",
        r"^View\s*/\s*Download.*$",
        r"^Download.*$",
        r"^Apply\s+Now\s*$",
        r"^Meet\s+the\s+Team\s*$",
        r"^Data\s+Not\s+Found\s*$",
        r"^Team\s+Data\s+Not\s+Found\s*$",
        r"^No\s+Data\s+Available\s*$",
        r"^Not\s+Available\s*$",
        r"^Map\s+Location\s*$",
        r"^Attachment\s*$",
        r"^Status\s*$",
        r"^Active\s*$",
    ]

    # Remove empty state blocks (sections containing only Data Not Found or empty tables)
    for el in list(soup.find_all(True)):
        txt = el.get_text(strip=True).lower()
        if txt in {"data not found", "team data not found", "no data available", "not available"}:
            parent = el.find_parent(["section", "div", "li"])
            if parent and len(parent.get_text(strip=True).split()) < 6:
                parent.decompose()
            else:
                el.decompose()

    # Consolidate table rows
    for tr in soup.find_all("tr"):
        cells = [td.get_text(separator=" ", strip=True) for td in tr.find_all(["th", "td"])]
        cells = [c for c in cells if c and not any(re.match(p, c, re.IGNORECASE) for p in noise_line_patterns)]
        if cells:
            row_line = " | ".join(cells)
            tr.replace_with(soup.new_string(row_line + "\n"))

    # Convert block tags with clean space separation for inline children
    for tag in soup.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote"]):
        txt = tag.get_text(separator=" ", strip=True)
        tag.replace_with(soup.new_string(txt + "\n"))

    text = soup.get_text(separator="\n", strip=True)

    cleaned_lines: list[str] = []
    last_line = ""
    for line in text.splitlines():
        line_s = re.sub(r"\s+", " ", line).strip()
        if not line_s:
            continue
        if any(re.match(pat, line_s, re.IGNORECASE) for pat in noise_line_patterns):
            continue
        if line_s.lower() == last_line.lower():
            continue
        cleaned_lines.append(line_s)
        last_line = line_s

    return "\n".join(cleaned_lines)



def extract_links(html: str, base_url: str) -> list[str]:
    """Extract and normalize all <a href> links from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    links: list[str] = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        normalized = normalize_url(href, base_url)
        if normalized:
            links.append(normalized)
    return links


# ---------------------------------------------------------------------------
# File saving
# ---------------------------------------------------------------------------

def save_html(html: str, filename: str) -> Path:
    """Save raw HTML to the html output directory."""
    filepath = HTML_OUTPUT_DIR / f"{filename}.html"
    filepath.write_text(html, encoding="utf-8")
    return filepath


def save_text(text: str, filename: str) -> Path:
    """Save extracted text to the text output directory."""
    filepath = TEXT_OUTPUT_DIR / f"{filename}.txt"
    filepath.write_text(text, encoding="utf-8")
    return filepath


def download_pdf(
    url: str, session: requests.Session
) -> tuple[Path | None, str | None, int | None]:
    """Download a PDF file.

    Returns:
        tuple of (save_path | None, error_message | None, http_status_code | None)
    """
    try:
        response = session.get(url, timeout=REQUEST_TIMEOUT_SECONDS, stream=True)
        if response.status_code != 200:
            logger.error(f"HTTP {response.status_code} for PDF: {url}")
            return None, f"HTTP {response.status_code}", response.status_code

        # Check file size
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > MAX_PDF_SIZE_MB * 1024 * 1024:
            logger.warning(f"Skipping large PDF ({content_length} bytes): {url}")
            return None, f"Exceeded MAX_PDF_SIZE_MB ({MAX_PDF_SIZE_MB}MB)", 200

        # Extract filename from URL (unquoting any %20 spaces)
        from urllib.parse import unquote
        filename = unquote(url.split("/")[-1])
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        filepath = PDF_OUTPUT_DIR / filename

        # Download in chunks
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        logger.info(f"  → PDF saved: {filepath.name}")
        return filepath, None, 200
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to download PDF {url}: {e}")
        return None, f"NetworkError: {type(e).__name__}", None
    except Exception as e:
        logger.error(f"Unexpected error downloading PDF {url}: {e}")
        return None, str(e), None


# ---------------------------------------------------------------------------
# Main crawler
# ---------------------------------------------------------------------------

def crawl() -> None:
    """Main crawl function — BFS over www.iiitm.ac.in."""
    create_output_dirs()

    # Load existing log for resumability
    scrape_log = load_scrape_log()
    already_scraped = get_already_scraped_urls(scrape_log)

    # Check robots.txt
    rp = check_robots_txt(ROOT_URL, HEADERS["User-Agent"])

    # Initialize BFS
    start_url = normalize_url(ROOT_URL)
    visited: set[str] = set(already_scraped)
    queue: deque[str] = deque()
    pdf_urls: set[str] = set()

    if start_url not in visited:
        queue.append(start_url)
        visited.add(start_url)
    else:
        # If resuming, populate queue by extracting unvisited links from saved HTML files
        logger.info("Resuming crawl — scanning existing HTML files to rebuild link queue...")
        for entry in scrape_log:
            rel_path = entry.get("html_file")
            if rel_path:
                # Path stored relative to data/ or data/raw/
                html_file = DATA_RAW_DIR.parent / rel_path if rel_path.startswith("raw") else DATA_RAW_DIR / rel_path
                if html_file.exists():
                    try:
                        html_content = html_file.read_text(encoding="utf-8")
                        discovered = extract_links(html_content, entry.get("url", ROOT_URL))
                        for link in discovered:
                            if is_pdf_url(link):
                                pdf_urls.add(link)
                            elif link not in visited and is_crawlable_html_url(link, ALLOWED_DOMAINS):
                                queue.append(link)
                                visited.add(link)
                    except Exception as e:
                        logger.warning(f"Could not re-parse {html_file}: {e}")
        logger.info(f"Rebuilt queue with {len(queue)} pending pages and {len(pdf_urls)} pending PDFs.")

    # Session for connection reuse
    session = requests.Session()
    session.headers.update(HEADERS)

    pages_scraped = len(already_scraped)

    logger.info(f"Starting crawl from {ROOT_URL}")
    logger.info(f"Already scraped: {pages_scraped} pages (resuming)")

    while queue and pages_scraped < MAX_PAGES:
        url = queue.popleft()

        # Check robots.txt
        if not rp.can_fetch(HEADERS["User-Agent"], url):
            logger.info(f"Blocked by robots.txt: {url}")
            continue

        # Handle PDF links separately — collect now, download later
        if is_pdf_url(url):
            pdf_urls.add(url)
            continue

        logger.info(f"[{pages_scraped + 1}] Scraping: {url}")

        # Fetch the page with error tracking
        start_time = time.time()
        response, fetch_err, status_code = fetch_page(url, session)
        elapsed_ms = int((time.time() - start_time) * 1000)

        if response is None:
            scrape_log.append(
                {
                    "url": url,
                    "status": "failed",
                    "http_status": status_code,
                    "error": fetch_err or "Request failed after retries",
                    "scraped_at": datetime.now(timezone.utc).isoformat(),
                    "response_time_ms": elapsed_ms,
                }
            )
            save_scrape_log(scrape_log)
            continue

        # Check content type — only process HTML pages
        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            logger.info(f"Skipping non-HTML content ({content_type}): {url}")
            continue

        html = response.text
        filename = url_to_filename(url)

        # Save raw HTML (immutable archive)
        html_path = save_html(html, filename)

        # Extract and save plain text (for quick inspection)
        text = extract_text(html)
        text_path = save_text(text, filename)

        # Extract links and add new ones to the queue
        links = extract_links(html, url)
        new_links = 0
        for link in links:
            if is_pdf_url(link) and is_allowed_domain(link, ALLOWED_DOMAINS):
                pdf_urls.add(link)
            elif is_crawlable_html_url(link, ALLOWED_DOMAINS) and link not in visited:
                visited.add(link)
                queue.append(link)
                new_links += 1

        # Log the result using cross-platform POSIX relative paths (.as_posix())
        scrape_log.append(
            {
                "url": url,
                "status": "success",
                "http_status": response.status_code,
                "html_file": html_path.relative_to(HTML_OUTPUT_DIR.parents[2]).as_posix(),
                "text_file": text_path.relative_to(TEXT_OUTPUT_DIR.parents[2]).as_posix(),
                "content_type": content_type.split(";")[0].strip(),
                "content_length_bytes": len(html.encode("utf-8")),
                "links_found": len(links),
                "new_links_queued": new_links,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
                "response_time_ms": elapsed_ms,
            }
        )
        save_scrape_log(scrape_log)

        pages_scraped += 1

        # Polite delay between requests
        delay = random.uniform(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
        logger.info(
            f"  → Saved. {len(links)} links found, {new_links} new. "
            f"Queue: {len(queue)}. Waiting {delay:.1f}s..."
        )
        time.sleep(delay)

    # ------------------------------------------------------------------
    # Phase 2: Download collected PDF links (with deduplication)
    # ------------------------------------------------------------------
    if pdf_urls:
        logger.info(f"\n{'=' * 50}")
        logger.info(f"Downloading {len(pdf_urls)} PDFs...")

        downloaded_names: set[str] = set()
        for i, pdf_url in enumerate(pdf_urls, 1):
            logger.info(f"[PDF {i}/{len(pdf_urls)}] {pdf_url}")

            # Extract filename to prevent re-downloading duplicate copies
            from urllib.parse import unquote
            expected_fn = unquote(pdf_url.split("/")[-1])
            if not expected_fn.lower().endswith(".pdf"):
                expected_fn += ".pdf"

            if expected_fn in downloaded_names or (PDF_OUTPUT_DIR / expected_fn).exists():
                logger.info(f"  → Skipping duplicate download for existing file: {expected_fn}")
                downloaded_names.add(expected_fn)
                scrape_log.append(
                    {
                        "url": pdf_url,
                        "status": "success",
                        "content_type": "application/pdf",
                        "file_path": (PDF_OUTPUT_DIR / expected_fn).relative_to(PROJECT_ROOT).as_posix(),
                        "scraped_at": datetime.now(timezone.utc).isoformat(),
                        "is_duplicate_alias": True,
                    }
                )
                save_scrape_log(scrape_log)
                continue

            pdf_path, pdf_err, pdf_status = download_pdf(pdf_url, session)
            if pdf_path:
                downloaded_names.add(pdf_path.name)

            scrape_log.append(
                {
                    "url": pdf_url,
                    "status": "success" if pdf_path else "failed",
                    "http_status": pdf_status,
                    "error": pdf_err,
                    "content_type": "application/pdf",
                    "file_path": pdf_path.relative_to(PROJECT_ROOT).as_posix() if pdf_path else None,
                    "scraped_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            save_scrape_log(scrape_log)

            time.sleep(random.uniform(1.0, 2.0))

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    successful = sum(1 for e in scrape_log if e["status"] == "success")
    failed = sum(1 for e in scrape_log if e["status"] == "failed")

    logger.info(f"\n{'=' * 50}")
    logger.info("CRAWL COMPLETE")
    logger.info(f"  Pages scraped: {pages_scraped}")
    logger.info(f"  PDFs found:    {len(pdf_urls)}")
    logger.info(f"  Total success: {successful}")
    logger.info(f"  Total failed:  {failed}")
    logger.info(f"  Log saved to:  {SCRAPE_LOG_PATH}")


if __name__ == "__main__":
    crawl()
