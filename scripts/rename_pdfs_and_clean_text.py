#!/usr/bin/env python3
"""
rename_pdfs_and_clean_text.py

1. Renames all scraped PDFs in `data/raw/scraped_pdfs/` to human-readable names
   extracted from HTML anchor tags, table rows, title attributes, or cleaned slugs.
   Updates `data/raw/scrape_log.json` and records `data/raw/pdf_rename_manifest.json`.
2. Cleans all 540 text files in `data/raw/scraped_web_pages/text/` by re-extracting
   clean semantic text from `data/raw/scraped_web_pages/html/` without header, nav,
   modal, search, or breadcrumb noise.
"""

import json
import logging
import re
from pathlib import Path
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("cleaner_renamer")

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = WORKSPACE_DIR / "data/raw/scraped_pdfs"
HTML_DIR = WORKSPACE_DIR / "data/raw/scraped_web_pages/html"
TEXT_DIR = WORKSPACE_DIR / "data/raw/scraped_web_pages/text"
SCRAPE_LOG = WORKSPACE_DIR / "data/raw/scrape_log.json"
RENAME_MANIFEST = WORKSPACE_DIR / "data/raw/pdf_rename_manifest.json"

GENERIC_TERMS = {
    "download", "click here", "read more", "view", "pdf", "file", "attachment",
    "link", "form link", "check the brochure for more details", "brochure",
    "here", "download tender document", "download pdf", "tender document",
    "click here to read more about it", "click here to download", "view file",
    "view details", "details", "download file", "more details", "click", "document",
    "view / download", "view/download", "view download", "please click here for the details",
    "click here for details", "check details", "ilovepdf merged", "merged", "untitled",
    "events", "event", "news", "admission", "admissions", "tenders", "tender",
    "circulars", "circular", "announcements", "announcement", "notice", "notices",
    "forms", "home", "search", "iiitm gwalior", "click here to view the circular",
    "view / download (pdf)", "download (pdf)"
}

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
    ".pagination"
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
]


def is_generic_text(text: str) -> bool:
    if not text:
        return True
    t = text.lower().strip()
    t = re.sub(r"[^\w\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if t in GENERIC_TERMS or len(t) < 4:
        return True
    return False


def slugify(s: str, max_len: int = 90) -> str:
    s = s.lower().strip()
    s = re.sub(r"\bdept\b\.?", "department", s)
    s = re.sub(r"\badv\b\.?", "advertisement", s)
    s = re.sub(r"\basst\b\.?", "assistant", s)
    s = re.sub(r"\bprof\b\.?", "professor", s)
    s = re.sub(r"list of eligible and not eligible applicants for the post of", "applicant-eligibility", s)
    s = re.sub(r"[\t\r\n]+", " ", s)
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    if len(s) > max_len:
        s = s[:max_len].rstrip("-")
    return s


def is_hash_filename(name: str) -> bool:
    stem = Path(name).stem
    stem = re.sub(r"^\d{10}_", "", stem)
    if len(stem) >= 25 and re.match(r"^[A-Za-z0-9_-]+$", stem):
        common_words = [
            "ordinance", "report", "form", "application", "notice", "tender",
            "brochure", "manual", "curriculum", "syllabus", "bwc", "bog",
            "senate", "fc", "rules", "statute", "minutes", "replies", "list",
            "staff", "faculty", "student", "fee", "fees", "audit", "account",
            "accounts", "phd", "mtech", "btech", "mba", "recruitment", "advertisement",
            "workshop", "conference", "declaration", "gate", "leave", "guidelines",
            "undertaking", "indent", "quota", "seat", "matrix", "holiday", "calendar"
        ]
        if not any(w in stem.lower() for w in common_words):
            return True
    return False


def clean_orig_stem(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"^\d{10}_", "", stem)
    stem = re.sub(r"[-_]*\(\d+\)[-_]*", "", stem)
    stem = re.sub(r"[-_]+\d+[-_]+$", "", stem)
    stem = re.sub(r"[-_]pdf[-_]*", "", stem, flags=re.IGNORECASE)
    stem = re.sub(r"[-_]+", " ", stem).strip()
    return stem


def build_pdf_mapping() -> dict[str, str]:
    disk_pdfs = {p.name: p for p in PDF_DIR.glob("*.pdf")}
    logger.info(f"Scanning HTML files for {len(disk_pdfs)} PDFs on disk...")

    pdf_contexts = {name: [] for name in disk_pdfs}
    for html_file in HTML_DIR.glob("*.html"):
        try:
            content = html_file.read_text(encoding="utf-8", errors="ignore")
            soup = BeautifulSoup(content, "html.parser")
            
            page_h = ""
            main_sec = soup.select_one("#main-content, .latest-inner-detail-news, .matrix-main-div")
            if main_sec:
                for h in main_sec.find_all(["h1", "h2", "h3", "h4"]):
                    ht = h.get_text(separator=" ", strip=True)
                    if not is_generic_text(ht):
                        page_h = ht
                        break
            if not page_h:
                slug_name = html_file.stem
                for prefix in ["news_", "events_", "admissions_", "departments_", "staff_faculty_"]:
                    slug_name = slug_name.replace(prefix, "")
                slug_name = slug_name.replace("_", " ").replace("-", " ")
                if not is_generic_text(slug_name):
                    page_h = slug_name

            for a in soup.find_all("a", href=True):
                href = a["href"].strip()
                fname = href.split("/")[-1].split("?")[0]
                if fname in disk_pdfs:
                    anchor_text = a.get_text(separator=" ", strip=True)
                    title_attr = a.get("title", "").strip()
                    table_title = ""
                    tr = a.find_parent("tr")
                    if tr:
                        table = tr.find_parent("table")
                        if table:
                            for row in table.find_all("tr"):
                                row_text = row.get_text(separator=" ", strip=True)
                                if "title" in row_text.lower():
                                    tds = row.find_all(["td", "th"])
                                    if len(tds) >= 2:
                                        table_title = tds[1].get_text(separator=" ", strip=True)
                                        break
                    pdf_contexts[fname].append({
                        "html": html_file.name,
                        "anchor_text": anchor_text,
                        "title_attr": title_attr,
                        "table_title": table_title,
                        "page_heading": page_h,
                    })
        except Exception as e:
            logger.warning(f"Error parsing HTML {html_file.name}: {e}")

    resolved = {}
    for fname in disk_pdfs:
        is_hash = is_hash_filename(fname)
        orig_clean = clean_orig_stem(fname)
        contexts = pdf_contexts.get(fname, [])
        
        anchor_candidates = [c["anchor_text"] for c in contexts if not is_generic_text(c["anchor_text"])]
        table_candidates = [c["table_title"] for c in contexts if not is_generic_text(c["table_title"])]
        title_candidates = [c["title_attr"] for c in contexts if not is_generic_text(c["title_attr"])]
        page_candidates = [c["page_heading"] for c in contexts if not is_generic_text(c["page_heading"])]
        
        title = ""
        if is_hash:
            if anchor_candidates:
                title = anchor_candidates[0]
            elif table_candidates:
                title = table_candidates[0]
            elif title_candidates:
                title = title_candidates[0]
            elif page_candidates:
                title = page_candidates[0]
            else:
                title = "document"
        else:
            if not is_generic_text(orig_clean) and "ilovepdf" not in orig_clean.lower() and len(orig_clean) >= 4:
                if anchor_candidates and len(anchor_candidates[0]) > len(orig_clean) and any(w in anchor_candidates[0].lower() for w in ["application", "minutes", "ordinance", "form"]):
                    title = anchor_candidates[0]
                else:
                    title = orig_clean
            elif anchor_candidates:
                title = anchor_candidates[0]
            elif table_candidates:
                title = table_candidates[0]
            elif page_candidates:
                title = page_candidates[0]
            else:
                title = orig_clean
                
        slug = slugify(title)
        if not slug or len(slug) < 3:
            slug = "document"
        resolved[fname] = slug + ".pdf"

    used_slugs: dict[str, list[str]] = {}
    final_map: dict[str, str] = {}
    for fname, slug in resolved.items():
        if slug not in used_slugs:
            used_slugs[slug] = [fname]
        else:
            used_slugs[slug].append(fname)

    for slug, fnames in used_slugs.items():
        if len(fnames) == 1:
            final_map[fnames[0]] = slug
        else:
            for idx, fn in enumerate(fnames, 1):
                stem = Path(slug).stem
                final_map[fn] = f"{stem}-{idx}.pdf"

    return final_map


def rename_pdfs(mapping: dict[str, str]) -> None:
    logger.info("Executing physical PDF renames...")
    renamed_count = 0
    manifest = []
    
    # We do a two-stage rename or direct rename if names do not collide
    for old_name, new_name in mapping.items():
        old_path = PDF_DIR / old_name
        new_path = PDF_DIR / new_name
        if old_path.exists():
            if old_name != new_name:
                old_path.rename(new_path)
                renamed_count += 1
            manifest.append({
                "original_filename": old_name,
                "clean_filename": new_name,
                "relative_path": f"data/raw/scraped_pdfs/{new_name}"
            })
        else:
            logger.warning(f"File {old_name} not found on disk!")

    RENAME_MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    logger.info(f"Successfully renamed {renamed_count} PDFs on disk. Saved manifest to {RENAME_MANIFEST.name}.")

    # Update scrape_log.json
    if SCRAPE_LOG.exists():
        logs = json.loads(SCRAPE_LOG.read_text(encoding="utf-8"))
        updated_entries = 0
        for entry in logs:
            fp = entry.get("file_path")
            if fp and fp.startswith("data/raw/scraped_pdfs/"):
                old_fn = fp.split("/")[-1]
                if old_fn in mapping:
                    entry["file_path"] = f"data/raw/scraped_pdfs/{mapping[old_fn]}"
                    updated_entries += 1
        SCRAPE_LOG.write_text(json.dumps(logs, indent=2), encoding="utf-8")
        logger.info(f"Updated {updated_entries} PDF file paths in {SCRAPE_LOG.name}.")


def clean_html_page_to_text(html_str: str) -> str:
    soup = BeautifulSoup(html_str, "html.parser")
    if soup.head:
        soup.head.decompose()
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe", "svg", "canvas", "video", "audio"]):
        tag.decompose()
    for sel in NOISE_SELECTORS:
        for el in soup.select(sel):
            el.decompose()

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
        cells = [c for c in cells if c and not any(re.match(p, c, re.IGNORECASE) for p in NOISE_LINE_PATTERNS)]
        if cells:
            row_line = " | ".join(cells)
            tr.replace_with(soup.new_string(row_line + "\n"))

    # Convert block tags with clean space separation for inline children
    for tag in soup.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote"]):
        txt = tag.get_text(separator=" ", strip=True)
        tag.replace_with(soup.new_string(txt + "\n"))

    raw_text = soup.get_text(separator="\n", strip=True)
    lines = []
    last_line = ""
    for line in raw_text.splitlines():
        line_s = re.sub(r"\s+", " ", line).strip()
        if not line_s:
            continue
        if any(re.match(pat, line_s, re.IGNORECASE) for pat in NOISE_LINE_PATTERNS):
            continue
        if line_s.lower() == last_line.lower():
            continue
        lines.append(line_s)
        last_line = line_s
    return "\n".join(lines)


def clean_all_html_text_files() -> None:
    html_files = sorted(list(HTML_DIR.glob("*.html")))
    logger.info(f"Cleaning text for {len(html_files)} HTML pages...")
    cleaned_count = 0
    for hf in html_files:
        clean_text = clean_html_page_to_text(hf.read_text(encoding="utf-8", errors="ignore"))
        tf = TEXT_DIR / f"{hf.stem}.txt"
        tf.write_text(clean_text, encoding="utf-8")
        cleaned_count += 1
    logger.info(f"Successfully cleaned all {cleaned_count} text files in {TEXT_DIR}.")


def main() -> None:
    # 1. Rename PDFs
    pdf_map = build_pdf_mapping()
    rename_pdfs(pdf_map)
    
    # 2. Clean Text files from HTML pages
    clean_all_html_text_files()
    
    logger.info("Done!")


if __name__ == "__main__":
    main()
