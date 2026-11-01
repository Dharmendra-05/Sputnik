"""
Segregates multi-section HTML web pages into dedicated topic-specific text files.

Pages such as 'whos-who.html' (Director, Deans, HODs, Associate Deans, FIC,
Administration, Technical Staff) and 'vision-and-mission.html' (Vision vs. Mission)
contain distinct sections that can degrade ML classification precision or cause
overfitting/underfitting if lumped into a single document.

This script parses the cleaned HTML structure, identifies logical section boundaries
(tables with titles, tab panes, headings h2/h3), and exports granular text files to:
    data/raw/sectioned_web_pages/text/<page_stem>/<section_slug>.txt
Single-section atomic pages are preserved as:
    data/raw/sectioned_web_pages/text/<page_stem>.txt

A comprehensive manifest is saved to:
    data/raw/sectioned_web_pages/manifest.json
"""

import argparse
import json
import logging
import re
from pathlib import Path
from typing import Any
from bs4 import BeautifulSoup, Tag

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("segregate_sections")

ROOT_DIR = Path(__file__).resolve().parent.parent
HTML_DIR = ROOT_DIR / "data" / "raw" / "scraped_web_pages" / "html"
OUT_BASE_DIR = ROOT_DIR / "data" / "raw" / "sectioned_web_pages"
OUT_TEXT_DIR = OUT_BASE_DIR / "text"
MANIFEST_FILE = OUT_BASE_DIR / "manifest.json"

NOISE_SELECTORS = [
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
    ".pagination", ".matrix-right", ".sidebar"
]

NOISE_LINE_PATTERNS = [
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
    r"^Important\s*$",
    r"^Quick\s+Link\s*$",
    r"^Temperature\s*$",
    r"^--°C\s*$",
    r"^Last\s+Updated.*$",
    r"^Previous\s*$",
    r"^Next\s*$"
]


def slugify(text: str, max_len: int = 70) -> str:
    """Produces a clean filesystem slug from a title string."""
    s = text.lower().strip()
    s = re.sub(r"[\t\r\n]+", " ", s)
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    if len(s) > max_len:
        s = s[:max_len].rstrip("-")
    return s or "section"


def clean_element_text(soup_elem: Any) -> str:
    """Extracts normalized text from a DOM element, stripping noise."""
    if not soup_elem:
        return ""
    elem = BeautifulSoup(str(soup_elem), "html.parser")

    # Format table rows cleanly
    for tr in elem.find_all("tr"):
        cells = [td.get_text(separator=" ", strip=True) for td in tr.find_all(["th", "td"])]
        cells = [c for c in cells if c and not any(re.match(p, c, re.IGNORECASE) for p in NOISE_LINE_PATTERNS)]
        if cells:
            row_line = " | ".join(cells)
            tr.replace_with(elem.new_string(row_line + "\n"))

    # Block tags to newline
    for tag in elem.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote"]):
        txt = tag.get_text(separator=" ", strip=True)
        tag.replace_with(elem.new_string(txt + "\n"))

    raw_text = elem.get_text(separator="\n", strip=True)
    lines: list[str] = []
    last_line = ""
    for line in raw_text.splitlines():
        line_s = re.sub(r"\s+", " ", line).strip()
        if not line_s or any(re.match(p, line_s, re.IGNORECASE) for p in NOISE_LINE_PATTERNS):
            continue
        if line_s.lower() == last_line.lower():
            continue
        lines.append(line_s)
        last_line = line_s
    return "\n".join(lines)


def extract_sections_from_html(html_str: str, page_stem: str) -> tuple[str, list[tuple[str, str]]]:
    """
    Parses HTML into (page_title, list of (section_title, section_text)).
    Returns 1 section for atomic pages, or multiple sections for composite pages.
    """
    soup = BeautifulSoup(html_str, "html.parser")
    if soup.head:
        soup.head.decompose()

    # Capture page title before removing banner headers
    page_h1 = soup.find("h1")
    if page_h1:
        raw_title = page_h1.get_text(strip=True)
        page_title = re.sub(r"\s+", " ", raw_title).strip()
    else:
        page_title = page_stem.replace("-", " ").title()

    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe"]):
        tag.decompose()
    for sel in NOISE_SELECTORS:
        for el in soup.select(sel):
            el.decompose()

    main = soup.find("section", id="main-content") or soup.find("main") or soup.body
    if not main:
        return (page_title, [])

    sections: list[tuple[str, str]] = []

    # Strategy 1: Table-based sections with em-title (e.g. whos-who.html)
    em_tables = main.find_all("table", class_="em-table")
    has_em_titles = any(t.find("td", class_="em-title") for t in em_tables)
    if has_em_titles:
        for t in em_tables:
            title_td = t.find("td", class_="em-title")
            stitle = title_td.get_text(strip=True) if title_td else "Section"
            if title_td:
                title_td.decompose()
            stext = clean_element_text(t)
            if stext and len(stext.split()) >= 3:
                sections.append((stitle, stext))
        if len(sections) > 1:
            return (page_title, sections)

    # Strategy 2: Tab panes (.tab-pane)
    tab_panes = main.find_all("div", class_=lambda c: c and "tab-pane" in c.split())
    if len(tab_panes) >= 2:
        for tp in tab_panes:
            h = tp.find(["h2", "h3", "h4", "h5"])
            stitle = h.get_text(strip=True) if h else tp.get("id", "tab").replace("-", " ").title()
            stext = clean_element_text(tp)
            if stext and len(stext.split()) >= 3:
                sections.append((stitle, stext))
        if len(sections) > 1:
            return (page_title, sections)

    # Strategy 3: Semantic Headings (h2, h3)
    headings = [
        h for h in main.find_all(["h2", "h3"])
        if not any(re.match(p, h.get_text(strip=True), re.IGNORECASE) for p in NOISE_LINE_PATTERNS)
    ]
    valid_headings = [h for h in headings if 3 <= len(h.get_text(strip=True)) <= 80]

    if len(valid_headings) >= 2:
        # Check if there is an introductory preamble before first heading
        curr_node = valid_headings[0].previous_sibling
        preamble_parts: list[str] = []
        while curr_node:
            if hasattr(curr_node, "get_text"):
                t = clean_element_text(curr_node)
                if t and t != page_title:
                    preamble_parts.insert(0, t)
            curr_node = curr_node.previous_sibling
        preamble = "\n".join(preamble_parts).strip()
        if preamble and len(preamble.split()) >= 8:
            sections.append(("Overview", preamble))

        for idx, h in enumerate(valid_headings):
            stitle = h.get_text(strip=True)
            content_parts: list[str] = []
            next_h = valid_headings[idx + 1] if idx + 1 < len(valid_headings) else None

            curr = h.next_sibling
            while curr:
                if curr == next_h or (next_h and next_h in getattr(curr, "descendants", [])):
                    break
                if hasattr(curr, "get_text"):
                    t = clean_element_text(curr)
                    if t:
                        content_parts.append(t)
                curr = curr.next_sibling

            stext = "\n".join(content_parts).strip()
            if stext and len(stext.split()) >= 3:
                sections.append((stitle, stext))

        if len(sections) > 1:
            return (page_title, sections)

    # Fallback: Single-section atomic page
    full_text = clean_element_text(main)
    if full_text and len(full_text.split()) >= 3:
        return (page_title, [(page_title, full_text)])

    return (page_title, [])


def run_segregation(dry_run: bool = False) -> dict[str, Any]:
    """Processes all HTML files, writing segregated sections and manifest."""
    html_files = sorted(list(HTML_DIR.glob("*.html")))
    logger.info(f"Scanning {len(html_files)} HTML pages for section segregation...")

    if not dry_run:
        OUT_TEXT_DIR.mkdir(parents=True, exist_ok=True)

    manifest_entries: list[dict[str, Any]] = []
    multi_count = 0
    single_count = 0
    empty_count = 0
    total_sections_written = 0

    for html_file in html_files:
        stem = html_file.stem
        content = html_file.read_text(encoding="utf-8", errors="ignore")
        page_title, sections = extract_sections_from_html(content, stem)

        if not sections:
            empty_count += 1
            continue

        is_multi = len(sections) > 1
        if is_multi:
            multi_count += 1
            target_dir = OUT_TEXT_DIR / stem
            if not dry_run:
                target_dir.mkdir(parents=True, exist_ok=True)
        else:
            single_count += 1
            target_dir = OUT_TEXT_DIR

        used_slugs: dict[str, int] = {}
        for idx, (sec_title, sec_text) in enumerate(sections, start=1):
            base_slug = slugify(sec_title)
            if base_slug in used_slugs:
                used_slugs[base_slug] += 1
                sec_slug = f"{base_slug}-{used_slugs[base_slug]:02d}"
            else:
                used_slugs[base_slug] = 1
                sec_slug = base_slug

            if is_multi:
                out_file = target_dir / f"{sec_slug}.txt"
                rel_path = f"data/raw/sectioned_web_pages/text/{stem}/{sec_slug}.txt"
            else:
                out_file = target_dir / f"{stem}.txt"
                rel_path = f"data/raw/sectioned_web_pages/text/{stem}.txt"

            # Prepend contextual header for ML embeddings & retrieval
            doc_header = f"[Section: {sec_title} | Parent: {page_title} | Source: {html_file.name}]\n\n"
            full_content = doc_header + sec_text + "\n"

            if not dry_run:
                out_file.write_text(full_content, encoding="utf-8")

            words = len(sec_text.split())
            lines = len(sec_text.splitlines())
            manifest_entries.append({
                "source_file": html_file.name,
                "source_page_stem": stem,
                "parent_title": page_title,
                "is_multi_section": is_multi,
                "section_index": idx,
                "section_title": sec_title,
                "section_slug": sec_slug,
                "relative_path": rel_path,
                "word_count": words,
                "line_count": lines
            })
            total_sections_written += 1

    if not dry_run:
        MANIFEST_FILE.write_text(json.dumps(manifest_entries, indent=2), encoding="utf-8")
        logger.info(f"Saved section manifest with {len(manifest_entries)} sections to {MANIFEST_FILE.name}.")

    summary = {
        "total_html_files": len(html_files),
        "multi_section_pages": multi_count,
        "single_section_pages": single_count,
        "empty_or_noise_pages": empty_count,
        "total_sections_generated": total_sections_written,
        "manifest_path": str(MANIFEST_FILE.relative_to(ROOT_DIR))
    }
    logger.info(f"Segregation complete: {summary}")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Segregate multi-section web pages into dedicated text files.")
    parser.add_argument("--dry-run", action="store_true", help="Perform extraction analysis without writing files.")
    args = parser.parse_args()

    run_segregation(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
