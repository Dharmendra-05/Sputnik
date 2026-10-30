"""Scraper configuration constants."""
from pathlib import Path

# === Target ===
ROOT_URL = "https://www.iiitm.ac.in"
ALLOWED_DOMAINS = ["www.iiitm.ac.in", "iiitm.ac.in"]
BLOCKED_DOMAINS = ["old.iiitm.ac.in"]

# Non-HTML binary extensions and asset formats that must not be queued as web pages
IGNORED_EXTENSIONS = {
    ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico",
    ".zip", ".tar", ".gz", ".rar", ".7z",
    ".mp3", ".mp4", ".avi", ".mov",
    ".kvarya",
}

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
MAX_PAGES = 2500  # Cap expanded to cover all sub-pages and departmental notices
MAX_PDF_SIZE_MB = 50  # Skip PDFs larger than this
