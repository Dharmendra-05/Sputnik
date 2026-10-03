"""
Sputnik Web Scraper — IIITM Gwalior Website Crawler

Usage:
    python -m src.sputnik.scraper.crawler

Crawls www.iiitm.ac.in using BFS, saves raw HTML + plain text,
downloads PDFs, and logs everything to scrape_log.json.
"""
import json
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
)
from src.sputnik.scraper.utils import (
    normalize_url,
    is_allowed_domain,
    is_pdf_url,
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

def fetch_page(url: str, session: requests.Session) -> requests.Response | None:
    """Fetch a URL with retries and error handling."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError:
            if response.status_code == 429:
                wait = 2 ** attempt * 5
                logger.warning(f"Rate limited (429) on {url}. Waiting {wait}s...")
                time.sleep(wait)
            else:
                logger.error(f"HTTP {response.status_code} for {url}")
                return None
        except requests.exceptions.RequestException as e:
            logger.error(
                f"Request failed for {url} (attempt {attempt}/{MAX_RETRIES}): {e}"
            )
            if attempt < MAX_RETRIES:
                time.sleep(2 ** attempt)
    return None


# ---------------------------------------------------------------------------
# Content extraction
# ---------------------------------------------------------------------------

def extract_text(html: str) -> str:
    """Extract readable text from HTML, removing nav/script/style noise.

    NOTE: This is intentionally rough. The real cleaning pipeline lives in
    src/sputnik/preprocessing/ and runs in Phase 2.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Remove non-content elements
    for tag in soup(
        ["script", "style", "nav", "footer", "header", "noscript", "iframe"]
    ):
        tag.decompose()

    # Remove elements with common non-content classes specific to iiitm.ac.in
    for selector in [".top-header", ".main-header", ".offcanvas"]:
        for el in soup.select(selector):
            el.decompose()

    text = soup.get_text(separator="\n", strip=True)

    # Collapse multiple blank lines
    text = "\n".join(line for line in text.splitlines() if line.strip())
    return text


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


def download_pdf(url: str, session: requests.Session) -> Path | None:
    """Download a PDF file. Returns the save path or None on failure."""
    try:
        response = session.get(url, timeout=REQUEST_TIMEOUT_SECONDS, stream=True)
        response.raise_for_status()

        # Check file size
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > MAX_PDF_SIZE_MB * 1024 * 1024:
            logger.warning(f"Skipping large PDF ({content_length} bytes): {url}")
            return None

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
        return filepath
    except Exception as e:
        logger.error(f"Failed to download PDF {url}: {e}")
        return None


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
                            elif link not in visited and is_allowed_domain(link, ALLOWED_DOMAINS):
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

        # Fetch the page
        start_time = time.time()
        response = fetch_page(url, session)
        elapsed_ms = int((time.time() - start_time) * 1000)

        if response is None:
            scrape_log.append(
                {
                    "url": url,
                    "status": "failed",
                    "error": "Request failed after retries",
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
            elif is_allowed_domain(link, ALLOWED_DOMAINS) and link not in visited:
                visited.add(link)
                queue.append(link)
                new_links += 1

        # Log the result
        scrape_log.append(
            {
                "url": url,
                "status": "success",
                "http_status": response.status_code,
                "html_file": str(html_path.relative_to(HTML_OUTPUT_DIR.parents[2])),
                "text_file": str(text_path.relative_to(TEXT_OUTPUT_DIR.parents[2])),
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
    # Phase 2: Download collected PDF links
    # ------------------------------------------------------------------
    if pdf_urls:
        logger.info(f"\n{'=' * 50}")
        logger.info(f"Downloading {len(pdf_urls)} PDFs...")

        for i, pdf_url in enumerate(pdf_urls, 1):
            logger.info(f"[PDF {i}/{len(pdf_urls)}] {pdf_url}")
            pdf_path = download_pdf(pdf_url, session)

            scrape_log.append(
                {
                    "url": pdf_url,
                    "status": "success" if pdf_path else "failed",
                    "content_type": "application/pdf",
                    "file_path": str(pdf_path) if pdf_path else None,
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
