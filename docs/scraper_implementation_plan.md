# 🛰️ Sputnik Web Scraper — Implementation Plan

## Goal

Build a Python web scraper that crawls all public pages on `www.iiitm.ac.in`, saves raw HTML and extracted plain text to `data/raw/`, downloads linked PDFs, and produces a JSON manifest log. This is Phase 1 (Week 1) of the Sputnik ML pipeline — the data collection step.

---

## Design Decisions (Agreed)

| Decision | Choice |
|---|---|
| **Target domain** | `www.iiitm.ac.in` only (not `old.iiitm.ac.in`) |
| **External links** | Ignore — stay strictly within `iiitm.ac.in` |
| **Library** | `requests` + `BeautifulSoup4` |
| **Save format** | Both raw HTML files AND extracted plain text |
| **PDF handling** | Download to separate folder; text extraction deferred to preprocessing |
| **Rate limiting** | 2–3 second random delay between requests |
| **Logging** | JSON manifest file (`scrape_log.json`) |
| **Resumability** | Yes — skip already-scraped URLs on re-run |

---

## Proposed Changes

### 1. New Files to Create

```text
src/sputnik/scraper/
├── __init__.py              # [NEW] Package marker
├── crawler.py               # [NEW] Core scraping logic — URL discovery, fetch, save
├── config.py                # [NEW] All scraper constants (delays, paths, user-agent)
└── utils.py                 # [NEW] Helper functions — URL normalization, filename generation

data/raw/
├── scraped_web_pages/       # [NEW] Directory for HTML + text output
│   ├── html/                # Raw .html files (immutable archive)
│   └── text/                # Extracted .txt files (for quick inspection)
├── scraped_pdfs/            # [NEW] Directory for downloaded PDF files
└── scrape_log.json          # [NEW] Manifest of all scrape results
```

---

### 2. Library Comparison (for Overleaf Report)

This is a summary you can include directly in your report.

| Criteria | `requests` + BS4 | Scrapy | Playwright |
|---|---|---|---|
| **Learning curve** | ⭐ Low — standard Python | ⭐⭐⭐ High — framework concepts | ⭐⭐ Medium — async browser API |
| **Setup** | `pip install requests beautifulsoup4` | `pip install scrapy` + project scaffold | `pip install playwright` + browser binary download |
| **JS rendering** | ❌ No | ❌ No (needs Splash addon) | ✅ Yes — full browser engine |
| **Built-in crawl queue** | ❌ Manual | ✅ Automatic | ❌ Manual |
| **Rate limiting** | ❌ Manual `time.sleep()` | ✅ `DOWNLOAD_DELAY` setting | ❌ Manual |
| **Best for** | Small sites, learning | Large-scale production crawls | JS-heavy SPAs |
| **Our choice** | ✅ **Selected** | — | — |

**Why `requests` + BS4**: The IIITM website is server-rendered HTML (Bootstrap 5, no SPA framework). All content is in the initial HTML response. We have ~100 pages. The simplicity of `requests` means every team member can read and modify the scraper, and explaining it in the Overleaf report is straightforward.

---

### 3. How URL Discovery Works

The scraper uses **Breadth-First Search (BFS)** starting from the root URL:

```mermaid
flowchart TD
    A["Start: https://www.iiitm.ac.in"] --> B["Fetch HTML"]
    B --> C["Parse with BS4"]
    C --> D["Extract all <a href> links"]
    D --> E{"For each link:"}
    E --> F{"Is it within iiitm.ac.in?"}
    F -- No --> G["Discard"]
    F -- Yes --> H{"Already visited?"}
    H -- Yes --> G
    H -- No --> I["Add to queue"]
    I --> J["Wait 2-3 seconds"]
    J --> B
```

**URL normalization rules** (handled in `utils.py`):
- Strip query parameters (`?lang=hi`) and fragments (`#section`)
- Normalize to `https://www.iiitm.ac.in/...` (add `www.` if missing)
- Convert relative URLs to absolute
- Lowercase the path
- Remove trailing slashes

---

### 4. Rate Limiting Strategy

```python
import time
import random

delay = random.uniform(2.0, 3.0)  # Random 2-3 seconds
time.sleep(delay)
```

Additional politeness measures:
- Set a descriptive `User-Agent` header identifying the scraper as an academic project
- Respect `robots.txt` (check before crawling — use `urllib.robotparser`)
- If a request returns HTTP 429 (Too Many Requests), back off exponentially

---

### 5. Duplicate URL Handling

```python
visited_urls: set[str] = set()   # In-memory set of normalized URLs
queue: deque[str] = deque()      # BFS queue

def normalize_url(url: str) -> str:
    """Normalize URL for dedup: strip fragments, query, trailing slash, lowercase path."""
    ...

# Before adding to queue:
normalized = normalize_url(url)
if normalized not in visited_urls:
    visited_urls.add(normalized)
    queue.append(normalized)
```

For **resumability**, on startup the scraper loads `scrape_log.json` and pre-populates `visited_urls` with all previously successful URLs.

---

### 6. What Gets Saved (Per Page)

For each successfully fetched URL, two files are written:

#### Raw HTML → `data/raw/scraped_web_pages/html/{slug}.html`

The complete HTTP response body. **Never modified after saving** — this is the immutable archive.

#### Extracted Text → `data/raw/scraped_web_pages/text/{slug}.txt`

A basic text extraction (for quick inspection, not final preprocessing):
```python
from bs4 import BeautifulSoup

soup = BeautifulSoup(html, "html.parser")

# Remove non-content elements
for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
    tag.decompose()

text = soup.get_text(separator="\n", strip=True)
```

> [!IMPORTANT]
> This text extraction is intentionally rough. The **real** cleaning (deduplication, normalization, chunking) happens in Phase 2 inside `src/sputnik/preprocessing/`. The scraper's text output is just for quick human inspection.

#### PDF Files → `data/raw/scraped_pdfs/{filename}.pdf`

Downloaded as binary blobs. No text extraction during scraping.

---

### 7. Filename Generation

URLs are converted to filesystem-safe filenames:

```python
from urllib.parse import urlparse

def url_to_filename(url: str) -> str:
    """Convert URL to a safe filename slug."""
    parsed = urlparse(url)
    path = parsed.path.strip("/")
    if not path:
        return "index"
    # Replace / with _ and remove unsafe chars
    slug = path.replace("/", "_")
    slug = re.sub(r'[^a-zA-Z0-9_-]', '', slug)
    return slug[:200]  # Truncate to avoid OS path length limits
```

| URL | Filename |
|---|---|
| `https://www.iiitm.ac.in/` | `index.html` |
| `https://www.iiitm.ac.in/about-us` | `about-us.html` |
| `https://www.iiitm.ac.in/departments/computer-science-engineering` | `departments_computer-science-engineering.html` |

---

### 8. JSON Manifest Log

Every scrape run appends to `data/raw/scrape_log.json`:

```json
[
  {
    "url": "https://www.iiitm.ac.in/about-us",
    "status": "success",
    "http_status": 200,
    "html_file": "scraped_web_pages/html/about-us.html",
    "text_file": "scraped_web_pages/text/about-us.txt",
    "content_type": "text/html",
    "content_length_bytes": 45230,
    "links_found": 23,
    "scraped_at": "2026-10-03T18:30:00+05:30",
    "response_time_ms": 342
  },
  {
    "url": "https://www.iiitm.ac.in/some-broken-page",
    "status": "failed",
    "http_status": 404,
    "error": "HTTP 404 Not Found",
    "scraped_at": "2026-10-03T18:30:05+05:30",
    "response_time_ms": 120
  }
]
```

---

### 9. JavaScript-Rendered Pages

From my probe of `www.iiitm.ac.in`, the site is **server-rendered HTML** (Bootstrap 5 + jQuery). Content is in the initial response — no JavaScript rendering is required.

However, if you encounter pages where content loads via AJAX:
1. **Check first**: Open the page in a browser, right-click → View Page Source. If the content is there, BS4 can handle it.
2. **Fallback**: If truly JS-rendered, install Playwright for just those pages:

```python
# Only if needed — not in the initial implementation
from playwright.sync_api import sync_playwright

def fetch_js_rendered(url: str) -> str:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="networkidle")
        html = page.content()
        browser.close()
        return html
```

> [!NOTE]
> Based on my probe, you should **not** need Playwright for Phase 1. The entire site content is in the initial HTML. Keep this as a documented fallback only.

---

### 10. Detailed File Implementations

---

#### [NEW] `src/sputnik/scraper/config.py`

All constants in one place. Easy to tweak without touching scraping logic.

```python
"""Scraper configuration constants."""
from pathlib import Path

# === Target ===
ROOT_URL = "https://www.iiitm.ac.in"
ALLOWED_DOMAINS = ["www.iiitm.ac.in", "iiitm.ac.in"]

# === Rate Limiting ===
MIN_DELAY_SECONDS = 2.0
MAX_DELAY_SECONDS = 3.0
REQUEST_TIMEOUT_SECONDS = 30
MAX_RETRIES = 3

# === HTTP Headers ===
USER_AGENT = (
    "SputnikBot/1.0 "
    "(Academic ML Project; ABV-IIITM Gwalior; "
    "+https://github.com/Dharmendra-05/Sputnik)"
)
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

# === Output Paths (relative to project root) ===
PROJECT_ROOT = Path(__file__).resolve().parents[3]  # src/sputnik/scraper -> project root
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
HTML_OUTPUT_DIR = DATA_RAW_DIR / "scraped_web_pages" / "html"
TEXT_OUTPUT_DIR = DATA_RAW_DIR / "scraped_web_pages" / "text"
PDF_OUTPUT_DIR = DATA_RAW_DIR / "scraped_pdfs"
SCRAPE_LOG_PATH = DATA_RAW_DIR / "scrape_log.json"

# === Scraping Limits ===
MAX_PAGES = 500  # Safety cap to avoid infinite crawling
MAX_PDF_SIZE_MB = 50  # Skip PDFs larger than this
```

---

#### [NEW] `src/sputnik/scraper/utils.py`

Helper functions for URL normalization and filename generation.

```python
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
    
    # Normalize www
    if host == "iiitm.ac.in":
        host = "www.iiitm.ac.in"
    
    # Clean path
    path = parsed.path.rstrip("/") or "/"
    path = path.lower()
    
    # Rebuild without query and fragment
    normalized = urlunparse((scheme, host, path, "", "", ""))
    return normalized


def is_allowed_domain(url: str, allowed_domains: list[str]) -> bool:
    """Check if a URL belongs to one of the allowed domains."""
    parsed = urlparse(url)
    host = parsed.hostname or ""
    return any(host == domain or host.endswith(f".{domain}") for domain in allowed_domains)


def is_pdf_url(url: str) -> bool:
    """Check if a URL points to a PDF file."""
    parsed = urlparse(url)
    return parsed.path.lower().endswith(".pdf")


def url_to_filename(url: str) -> str:
    """Convert a URL path to a filesystem-safe filename (without extension)."""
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
```

---

#### [NEW] `src/sputnik/scraper/crawler.py`

The main scraper script. This is the file you run.

```python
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
    ROOT_URL, ALLOWED_DOMAINS, MIN_DELAY_SECONDS, MAX_DELAY_SECONDS,
    REQUEST_TIMEOUT_SECONDS, MAX_RETRIES, HEADERS,
    HTML_OUTPUT_DIR, TEXT_OUTPUT_DIR, PDF_OUTPUT_DIR,
    SCRAPE_LOG_PATH, MAX_PAGES, MAX_PDF_SIZE_MB,
)
from src.sputnik.scraper.utils import (
    normalize_url, is_allowed_domain, is_pdf_url, url_to_filename,
)

# --- Logging setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("sputnik.scraper")


def create_output_dirs() -> None:
    """Create all output directories if they don't exist."""
    for d in (HTML_OUTPUT_DIR, TEXT_OUTPUT_DIR, PDF_OUTPUT_DIR):
        d.mkdir(parents=True, exist_ok=True)


def load_scrape_log() -> list[dict]:
    """Load existing scrape log for resumability."""
    if SCRAPE_LOG_PATH.exists():
        with open(SCRAPE_LOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_scrape_log(log: list[dict]) -> None:
    """Write the scrape log to disk."""
    with open(SCRAPE_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)


def get_already_scraped_urls(log: list[dict]) -> set[str]:
    """Extract URLs that were already successfully scraped."""
    return {
        entry["url"] for entry in log
        if entry.get("status") == "success"
    }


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


def fetch_page(url: str, session: requests.Session) -> requests.Response | None:
    """Fetch a URL with retries and error handling."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError as e:
            if response.status_code == 429:
                wait = 2 ** attempt * 5
                logger.warning(f"Rate limited (429) on {url}. Waiting {wait}s...")
                time.sleep(wait)
            else:
                logger.error(f"HTTP {response.status_code} for {url}: {e}")
                return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url} (attempt {attempt}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES:
                time.sleep(2 ** attempt)
    return None


def extract_text(html: str) -> str:
    """Extract readable text from HTML, removing nav/script/style noise."""
    soup = BeautifulSoup(html, "html.parser")
    
    # Remove non-content elements
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe"]):
        tag.decompose()
    
    # Remove elements with common non-content classes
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
    links = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        normalized = normalize_url(href, base_url)
        if normalized:
            links.append(normalized)
    return links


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
        # Use stream to check size before downloading
        response = session.get(url, timeout=REQUEST_TIMEOUT_SECONDS, stream=True)
        response.raise_for_status()
        
        # Check file size
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > MAX_PDF_SIZE_MB * 1024 * 1024:
            logger.warning(f"Skipping large PDF ({content_length} bytes): {url}")
            return None
        
        # Extract filename from URL
        filename = url.split("/")[-1]
        if not filename.endswith(".pdf"):
            filename += ".pdf"
        
        filepath = PDF_OUTPUT_DIR / filename
        
        # Download in chunks
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return filepath
    except Exception as e:
        logger.error(f"Failed to download PDF {url}: {e}")
        return None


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
        
        # Handle PDF links separately
        if is_pdf_url(url):
            pdf_urls.add(url)
            continue
        
        logger.info(f"[{pages_scraped + 1}] Scraping: {url}")
        
        # Fetch the page
        start_time = time.time()
        response = fetch_page(url, session)
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        if response is None:
            scrape_log.append({
                "url": url,
                "status": "failed",
                "error": "Request failed after retries",
                "scraped_at": datetime.now(timezone.utc).isoformat(),
                "response_time_ms": elapsed_ms,
            })
            save_scrape_log(scrape_log)
            continue
        
        # Check content type
        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            logger.info(f"Skipping non-HTML content ({content_type}): {url}")
            continue
        
        html = response.text
        filename = url_to_filename(url)
        
        # Save raw HTML
        html_path = save_html(html, filename)
        
        # Extract and save text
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
        scrape_log.append({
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
        })
        save_scrape_log(scrape_log)
        
        pages_scraped += 1
        
        # Polite delay
        delay = random.uniform(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
        logger.info(f"  → Saved. {len(links)} links found, {new_links} new. Queue: {len(queue)}. Waiting {delay:.1f}s...")
        time.sleep(delay)
    
    # --- Phase 2: Download PDFs ---
    logger.info(f"\n{'='*50}")
    logger.info(f"Downloading {len(pdf_urls)} PDFs...")
    
    for i, pdf_url in enumerate(pdf_urls, 1):
        logger.info(f"[PDF {i}/{len(pdf_urls)}] {pdf_url}")
        pdf_path = download_pdf(pdf_url, session)
        
        scrape_log.append({
            "url": pdf_url,
            "status": "success" if pdf_path else "failed",
            "content_type": "application/pdf",
            "file_path": str(pdf_path) if pdf_path else None,
            "scraped_at": datetime.now(timezone.utc).isoformat(),
        })
        save_scrape_log(scrape_log)
        
        time.sleep(random.uniform(1.0, 2.0))
    
    # --- Summary ---
    successful = sum(1 for e in scrape_log if e["status"] == "success")
    failed = sum(1 for e in scrape_log if e["status"] == "failed")
    
    logger.info(f"\n{'='*50}")
    logger.info(f"CRAWL COMPLETE")
    logger.info(f"  Pages scraped: {pages_scraped}")
    logger.info(f"  PDFs downloaded: {len(pdf_urls)}")
    logger.info(f"  Total successful: {successful}")
    logger.info(f"  Total failed: {failed}")
    logger.info(f"  Log saved to: {SCRAPE_LOG_PATH}")


if __name__ == "__main__":
    crawl()
```

---

#### [NEW] `src/sputnik/scraper/__init__.py`

```python
"""Sputnik web scraper package — crawls www.iiitm.ac.in for campus data."""
```

---

### 11. How to Run

```bash
# Install dependencies
pip install requests beautifulsoup4

# Run from project root
python -m src.sputnik.scraper.crawler
```

Expected output:
```
18:30:00 [INFO] Loaded robots.txt from https://www.iiitm.ac.in/robots.txt
18:30:00 [INFO] Starting crawl from https://www.iiitm.ac.in
18:30:00 [INFO] Already scraped: 0 pages (resuming)
18:30:01 [INFO] [1] Scraping: https://www.iiitm.ac.in
18:30:01 [INFO]   → Saved. 87 links found, 65 new. Queue: 65. Waiting 2.3s...
18:30:04 [INFO] [2] Scraping: https://www.iiitm.ac.in/about-us
18:30:04 [INFO]   → Saved. 92 links found, 12 new. Queue: 76. Waiting 2.7s...
...
```

If it crashes mid-run, just re-run the same command — it resumes from where it left off.

---

## User Review Required

> [!IMPORTANT]
> **Domain correction**: Your [project context doc](file:///d:/Academic%20Projects/Machine%20Learning/Sputnik/docs/sputnik-project-context.md) says `iiitmgwalior.ac.in` but the actual domain is `www.iiitm.ac.in`. I've used the correct domain in the scraper config. You should update the context doc too.

> [!IMPORTANT]
> **Scope of text extraction**: The scraper's text extraction is deliberately rough (just stripping HTML tags). The real cleaning pipeline (deduplication, normalization, chunking, embedding) belongs in `src/sputnik/preprocessing/` and will be built in Week 2. This is intentional — the scraper's job is to collect raw data, not clean it.

---

## Open Questions

> [!WARNING]
> **robots.txt**: I'll check the site's `robots.txt` during implementation. If it disallows crawling certain paths, the scraper will respect that. Are you okay with this, or do you want to scrape everything regardless (since it's your own college)?

---

## Verification Plan

### Automated Tests

```bash
# After running the scraper, verify output:
python -c "
import json
from pathlib import Path

log = json.loads(Path('data/raw/scrape_log.json').read_text())
success = [e for e in log if e['status'] == 'success']
failed = [e for e in log if e['status'] == 'failed']

print(f'Total entries: {len(log)}')
print(f'Successful: {len(success)}')
print(f'Failed: {len(failed)}')

html_count = len(list(Path('data/raw/scraped_web_pages/html').glob('*.html')))
text_count = len(list(Path('data/raw/scraped_web_pages/text').glob('*.txt')))
pdf_count = len(list(Path('data/raw/scraped_pdfs').glob('*.pdf')))

print(f'HTML files: {html_count}')
print(f'Text files: {text_count}')
print(f'PDF files: {pdf_count}')

# Verify HTML and text counts match
assert html_count == text_count, 'HTML and text file counts should match'
print('✅ All checks passed')
"
```

### Manual Verification

1. Open a random `.html` file in a browser — confirm it's the full page
2. Open the matching `.txt` file — confirm it has readable content without HTML tags
3. Open a downloaded PDF — confirm it's not corrupted
4. Check `scrape_log.json` — confirm timestamps, status codes, and file paths are correct
5. Run the scraper a second time — confirm it says "Already scraped: N pages" and skips them

