"""
Sputnik Data Cleaning & Deduplication Engine
Phase 1 - Data Preprocessing, Text Sanitization & Noise Reduction

Reads raw scraped web pages, strips navigation headers, footers, and redundant
boilerplate, deduplicates text chunks, assigns domain categories, and writes
structured interim data to data/interim/cleaned_corpus.json.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sputnik.cleaner")

# Canonical Campus Categories (alphabetically sorted to ensure deterministic 1:1 LabelEncoder alignment)
CATEGORIES = [
    "Academics & Curriculum",
    "Administration & Governance",
    "Admissions & Careers",
    "Campus Facilities & Hostels",
    "Events & Notices",
]

# Keyword rules for inferring document category from URL and text
CATEGORY_RULES: dict[str, list[str]] = {
    "Admissions & Careers": [
        "admission", "admissions", "eligibility", "seat matrix", "seat", "seats", "counselling",
        "entrance", "gate", "cat", "application form", "apply online", "spot round",
        "fee structure", "tuition fee", "fees", "placement", "placements", "recruitment",
        "interview", "vacancy", "vacancies", "tender", "tenders", "quotation", "fellowship",
        "internship", "career", "careers", "advertisement", "applicant", "applicants",
        "recruiter", "salary package", "package", "intern", "phd admission", "mba admission"
    ],
    "Campus Facilities & Hostels": [
        "hostel", "hostels", "aravali", "nilgiri", "shivalik", "gangotri", "bh-1", "bh-2", "gh-1",
        "mess", "dining", "cafeteria", "canteen", "library", "sports", "gym", "gymnasium",
        "hospital", "health centre", "dispensary", "medical", "residential", "quarters",
        "guest house", "shuttle", "transport", "bank", "atm", "post office", "security",
        "green cell", "visitor guide", "campus map", "amenities", "swimming pool", "badminton",
        "basketball", "squash", "lawn tennis", "sac", "student activity centre", "oat",
        "open air theatre", "mdp", "mdp centre", "warden", "caretaker", "hostel warden",
        "mess committee", "maintenance", "estate office", "campus life"
    ],
    "Administration & Governance": [
        "director", "dean", "deans", "associate dean", "head of department", "hod",
        "faculty incharge", "fic", "registrar", "board of governors", "bog", "senate",
        "finance committee", "building works committee", "bwc", "annual report",
        "annual accounts", "minutes of meeting", "audit report", "rti", "suo moto",
        "grievance", "nirf", "ariia", "ordinance", "ordinances", "statute", "statutes",
        "act", "policy", "policies", "administration", "officer", "staff", "administration & governance",
        "whos who", "official", "governance", "committee", "vigilance", "icc", "internal complaints"
    ],
    "Events & Notices": [
        "event", "events", "conference", "conferences", "workshop", "workshops",
        "seminar", "webinar", "symposium", "convocation", "aurora", "infotsav",
        "hackathon", "academic calendar", "holiday", "holidays", "schedule",
        "circular", "circulars", "notification", "announcement", "announcements",
        "press release", "newsletter", "notice", "notices", "celebration", "ceremony"
    ],
    "Academics & Curriculum": [
        "curriculum", "syllabus", "course outline", "b.tech", "btech", "m.tech", "mtech",
        "ph.d", "phd", "mba", "integrated post graduate", "ipg", "scientific computing",
        "information technology", "computer science", "electrical", "management studies",
        "engineering sciences", "credit", "credits", "grading system", "examination",
        "course code", "laboratory", "degree requirements", "academics", "academic",
        "semester", "program", "programme", "course structure", "department", "faculty"
    ]
}

# Common boilerplate phrases to strip out
BOILERPLATE_PATTERNS = [
    r"^IIITM\s+Gwalior\s*$",
    r"^Home\s*$",
    r"^Search\s*$",
    r"^[×✕❮❯‹›+−●•▲▼*#]$",
    r"^[.,;:!?\-–—_/\\]+$",
    r"^Your browser does not support the video tag\.$",
    r"^Skip\s+to\s+main\s+content\s*$",
    r"^Navigation\s*$",
    r"^Menu\s*$",
    r"^Contact\s+Us\s*$",
    r"^Quick\s+Links\s*$",
    r"^Copyright\s*©.*$",
    r"^©\s*\d{4}.*$",
    r"^All\s+Rights\s+Reserved.*$",
    r"^Phone:\s*\+?[\d\s-]+$",
    r"^Email:\s*[\w\.-]+@[\w\.-]+$",
    r"^Designed\s+and\s+Developed\s+by.*$",
    r"^Follow\s+Us\s+On.*$",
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


def clean_line(line: str) -> str:
    """Normalize a single line: strip whitespace and non-standard characters."""
    line = re.sub(r"\s+", " ", line).strip()
    return line


def is_boilerplate(line: str) -> bool:
    """Detect if a line matches known navigation or footer boilerplate."""
    if len(line) < 3:
        return True
    for pattern in BOILERPLATE_PATTERNS:
        if re.match(pattern, line, flags=re.IGNORECASE):
            return True
    return False


def infer_category(url: str, text: str) -> str:
    """Classify document into one of 5 canonical categories based on keyword scoring."""
    url_lower = url.lower()
    text_lower = text.lower()
    
    scores: dict[str, int] = {cat: 0 for cat in CATEGORIES}
    
    # URL tokens get higher weight
    for cat, kws in CATEGORY_RULES.items():
        for kw in kws:
            if kw in url_lower:
                scores[cat] += 5
            # Word boundary matching in text
            matches = len(re.findall(r"\b" + re.escape(kw) + r"\b", text_lower))
            scores[cat] += matches

    best_cat = max(scores, key=lambda c: scores[c])
    if scores[best_cat] == 0:
        # Default fallback to Administration if completely ambiguous
        best_cat = "Administration & Governance"
    return best_cat


def clean_scraped_corpus(
    raw_dir: Path,
    output_file: Path,
    scrape_log_path: Path | None = None,
    min_words: int = 15,
) -> dict[str, Any]:
    """
    Cleans raw text files, removes duplicates, chunks long articles,
    and saves the cleaned corpus.
    """
    raw_dir = Path(raw_dir)
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Load scrape log mapping for URL context if available
    url_map: dict[str, str] = {}
    if scrape_log_path and scrape_log_path.exists():
        try:
            with open(scrape_log_path, "r", encoding="utf-8") as f:
                log_data = json.load(f)
                for entry in log_data:
                    txt_path = entry.get("text_file", "")
                    if txt_path:
                        fname = txt_path.replace("\\", "/").split("/")[-1]
                        url_map[fname] = entry.get("url", "")
        except Exception as e:
            logger.warning(f"Could not parse scrape log: {e}")

    txt_files = sorted(list(raw_dir.glob("*.txt")))
    logger.info(f"Discovered {len(txt_files)} raw text files in {raw_dir}")

    cleaned_docs: list[dict[str, Any]] = []
    seen_hashes: set[int] = set()

    for txt_file in txt_files:
        try:
            with open(txt_file, "r", encoding="utf-8", errors="ignore") as f:
                raw_lines = f.readlines()

            # Clean and filter lines
            filtered_lines: list[str] = []
            for raw_line in raw_lines:
                cl = clean_line(raw_line)
                if cl and not is_boilerplate(cl):
                    filtered_lines.append(cl)

            if not filtered_lines:
                continue

            # Recombine into paragraphs
            full_text = " ".join(filtered_lines)
            words = full_text.split()
            if len(words) < min_words:
                continue

            # Deduplication check
            text_hash = hash(full_text[:500])
            if text_hash in seen_hashes:
                continue
            seen_hashes.add(text_hash)

            url = url_map.get(txt_file.name, f"https://www.iiitm.ac.in/{txt_file.stem}")
            category = infer_category(url, full_text)

            # If document is lengthy (>150 words), segment into chunks of ~120 words with 20-word overlap
            if len(words) > 180:
                chunk_size = 120
                overlap = 25
                step = chunk_size - overlap
                for i in range(0, len(words), step):
                    chunk_words = words[i : i + chunk_size]
                    if len(chunk_words) < 30:
                        continue
                    chunk_text = " ".join(chunk_words)
                    chunk_sentences = [s.strip() for s in re.split(r"[.!?]+", chunk_text) if s.strip()]
                    cleaned_docs.append({
                        "doc_id": f"{txt_file.stem}_chunk_{i // step}",
                        "raw_filename": txt_file.name,
                        "url": url,
                        "category": category,
                        "clean_text": chunk_text,
                        "word_count": len(chunk_words),
                        "char_count": len(chunk_text),
                        "sentence_count": max(len(chunk_sentences), 1),
                    })
            else:
                sentences = [s.strip() for s in re.split(r"[.!?]+", full_text) if s.strip()]
                cleaned_docs.append({
                    "doc_id": txt_file.stem,
                    "raw_filename": txt_file.name,
                    "url": url,
                    "category": category,
                    "clean_text": full_text,
                    "word_count": len(words),
                    "char_count": len(full_text),
                    "sentence_count": max(len(sentences), 1),
                })

        except Exception as err:
            logger.error(f"Error processing {txt_file.name}: {err}")

    # Write cleaned corpus
    with open(output_file, "w", encoding="utf-8") as out:
        json.dump(cleaned_docs, out, indent=2, ensure_ascii=False)

    stats = {
        "raw_files_scanned": len(txt_files),
        "cleaned_samples_produced": len(cleaned_docs),
        "unique_categories": len(set(d["category"] for d in cleaned_docs)),
        "output_path": str(output_file),
    }
    logger.info(f"Cleaning complete: {stats}")
    return stats


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Clean Sputnik scraped raw text corpus")
    parser.add_argument("--input", default="data/raw/scraped_web_pages/text", help="Raw text directory")
    parser.add_argument("--output", default="data/interim/cleaned_corpus.json", help="Output JSON path")
    parser.add_argument("--scrape-log", default="data/raw/scrape_log.json", help="Scrape log JSON")
    args = parser.parse_args()

    clean_scraped_corpus(Path(args.input), Path(args.output), Path(args.scrape_log))
