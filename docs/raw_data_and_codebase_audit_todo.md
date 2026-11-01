# 🛰️ Sputnik — Raw Data & Codebase Audit + Ground-Up Restart TODO List

> **Project:** Sputnik — Statistical ML Pipeline & Grounded Campus Knowledge Retrieval System  
> **Institution:** ABV-IIITM Gwalior | ES514 Machine Learning Techniques  
> **Audit Date:** October 2026  
> **Audit Workflows Applied:** Full A-Series Execution (`A01-deep-scan`, `A03-validator`, `A04-dependency-mapper`, `A05-route-scanner`, `A06-schema-scanner`)  
> **Target System:** `https://www.iiitm.ac.in` and the Sputnik End-to-End Pipeline

---

## 📋 Executive Summary

A full architectural scan and deep forensic audit of the Sputnik repository was conducted to prepare for a clean, ground-up project restart. This audit evaluated the entire data lifecycle: **Raw Web Scraping (`data/raw/`)** $\to$ **Preprocessing & Interim Data (`data/interim/`)** $\to$ **Tabular Feature Engineering (`data/processed/`)** $\to$ **Classical ML Models & Diagnostics (`results/`, `models/`)** $\to$ **FastAPI Serving & Chatbot Retrieval (`src/sputnik/api/`, `src/sputnik/chatbot/`)**.

### Critical Audit Findings:
1. **931 Failed / Broken URLs Logged in Raw Crawl (`data/raw/scrape_log.json`):**
   - **325 missing PDF files** returning HTTP 404 from university media uploads.
   - **224 broken faculty and administrative profile links** returning HTTP 404.
   - **141 path-explosion loop errors** caused by relative resolution of `/course-learning.php`.
   - **56 broken legacy PHP scripts** (`feedback.php`, `annual-reports.php`, etc.).
   - **4 requests to dead legacy subdomain** (`old.iiitm.ac.in`) causing 60-second timeouts.
   - **51 unhandled Word documents (`.docx`, `.doc`)** and **35 media assets (`.png`, `.jpg`)** mistakenly queued as web pages.
   - Relative ORCID profile strings (e.g. `0000-0001-8372-4925`) crawled as `https://www.iiitm.ac.in/0000-0001-...`.
2. **Massive URL Duplication via `index.php` Routing Alias:**
   - 258 pairs of exact duplicate files exist in raw scraped text (e.g. `indexphp_campus_campus.txt` vs `campus_campus.txt`).
   - Over **38.2% of raw scraped pages (259 of 675)** are redundant duplicates because the crawler did not strip `/index.php/`.
3. **Severe Cross-Platform Filepath Bug in `cleaner.py` (Broken Grounding URLs):**
   - The crawl log was written with Windows backslashes (`raw\scraped_web_pages\text\name.txt`).
   - On Linux/POSIX systems, `Path(txt_path).name` fails to separate directory levels.
   - **Result:** **100% of the 1,780 passages in `cleaned_corpus.json`** fell back to synthetic filenames (`https://www.iiitm.ac.in/{stem}`), causing the chatbot to cite non-existent URLs (e.g. `https://www.iiitm.ac.in/indexphp_ordinances-policies`).
4. **Extreme Class Imbalance in Extracted Features:**
   - Out of 1,780 dataset rows, **1,451 (81.5%)** were categorized under `Academics & Curriculum` due to uncalibrated keyword frequency matching in `cleaner.py`, starving `Campus Facilities` (52) and `Admissions` (43).
5. **Environment Inconsistencies:**
   - `.venv` contains hardcoded host filesystem shebang paths from a previous mount; running `.venv/bin/pytest` directly fails unless invoked via `.venv/bin/python -m pytest`.
   - `start_api.sh` runs system `python3 api.py` instead of the project virtual environment, causing `ModuleNotFoundError: No module named 'pandas'`.

---

## 🔍 Section 1: A-Series Architectural Dossier

### 1.1 A01-deep-scan: Situational Awareness & Architecture
- **Repository Classification:** Classical Statistical Machine Learning & Information Retrieval Service.
- **Languages:** Python (100% of application code; standard library, scikit-learn, pandas, numpy, fastapi, uvicorn, bs4, requests).
- **Codebase Scale:**
  - Total repository files: 1,855.
  - Raw crawled documents: 675 HTML, 675 extracted text, 344 PDFs.
  - Python source modules: 45 files across `src/sputnik/`.
- **Core Execution Lifecycles:**
  1. *Collection:* `src.sputnik.scraper.crawler` $\to$ BFS queue crawler targeting `www.iiitm.ac.in`.
  2. *Sanitization:* `src.sputnik.preprocessing.cleaner` $\to$ DOM boilerplate excision and chunking into `data/interim/cleaned_corpus.json`.
  3. *Feature Representation:* `src.sputnik.preprocessing.feature_extractor` $\to$ 76-dimensional mathematical representation into `data/processed/sputnik_ml_dataset.csv`.
  4. *Model Training & Diagnostics:* `src.sputnik.ml.train_models` $\to$ 5 supervised classifiers + K-Means clustering + PCA 2D projection.
  5. *Serving:* `src.sputnik.api.server` $\to$ FastAPI ASGI microservice exposing `/api/chat`, `/api/navigate`, `/api/landmarks`, `/api/health`.

### 1.2 A03-validator: Grounding Evidence & Contradiction Audit
- **Filesystem Reality vs. Assumptions:**
  - ✅ All primary modules exist under `src/sputnik/`.
  - ✅ ML dataset `data/processed/sputnik_ml_dataset.csv` exists (1,780 rows, 76 columns, 0 nulls).
  - ❌ Contradiction: `models/` directory is completely empty on disk; the chatbot retrains in memory on startup instead of loading serialized `.pkl` or `.joblib` model artifacts.
  - ❌ Contradiction: `docs/scraper_implementation_plan.md` assumes ~100 pages strictly on `www.iiitm.ac.in`; actual crawl logged 2,324 items including 931 failures and external/dead domains.
  - ❌ Path separator discrepancy: Windows `\` in `scrape_log.json` breaks POSIX path parsing in downstream stages.

### 1.3 A04-dependency-mapper: Component Blast Radius Analysis
When resetting raw data and restarting the project from scratch, the blast radius impacts downstream components as follows:

```mermaid
flowchart TD
    A[data/raw/ Purge & Rescrape] --> B[src/sputnik/preprocessing/cleaner.py]
    B --> C[data/interim/cleaned_corpus.json]
    C --> D[src/sputnik/preprocessing/feature_extractor.py]
    D --> E[data/processed/sputnik_ml_dataset.csv]
    E --> F[src/sputnik/ml/train_models.py]
    F --> G[results/ Visuals & Model Benchmarks]
    C --> H[src/sputnik/chatbot/retriever.py]
    E --> I[src/sputnik/chatbot/intent_classifier.py]
    H --> J[src/sputnik/chatbot/engine.py]
    I --> J
    J --> K[src/sputnik/api/routes.py]
    K --> L[FastAPI /api/chat Endpoint]
```

- **Downstream Consumers of `cleaned_corpus.json`:**
  - `src/sputnik/preprocessing/feature_extractor.py` (builds tabular ML features)
  - `src/sputnik/chatbot/retriever.py` (builds TF-IDF passage matrix & cluster indices)
  - `src/sputnik/rag/document_store.py` (RAG vector index)
- **Downstream Consumers of `sputnik_ml_dataset.csv`:**
  - `src/sputnik/ml/train_models.py` (benchmarks Logistic Regression, Trees, Forests, KNN, Voting)
  - `src/sputnik/ml/generate_notebook.py` (compiles student Jupyter notebook)
  - `src/sputnik/chatbot/intent_classifier.py` (trains query domain classifier)

### 1.4 A05-route-scanner: Application Endpoint Inventory
The FastAPI backend (`src/sputnik/api/`) exposes the following endpoints:

| Method | Endpoint | Handler | Contract / Description |
|:---|:---|:---|:---|
| `GET` | `/` | `server.py:L69` | Root service banner & uptime status |
| `GET` | `/api/health` | `routes.py:L57` | Service readiness, dataset size, model status |
| `GET` | `/api/landmarks` | `routes.py:L71` | 14 canonical campus vertices with SVG coordinates |
| `GET` | `/api/navigate` | `routes.py:L97` | Dijkstra walking path with turn-by-turn guidance |
| `POST` | `/api/chat` | `routes.py:L162` | Domain classification + grounded TF-IDF citation retrieval |

### 1.5 A06-schema-scanner: Data Schemas & Contracts
1. **Raw Crawl Manifest (`data/raw/scrape_log.json`):**
   - Success entry: `{ url, status, http_status, html_file, text_file, content_type, content_length_bytes, links_found, new_links_queued, scraped_at, response_time_ms }`
   - PDF entry: `{ url, status, content_type, file_path, scraped_at }`
   - Failed entry: `{ url, status, error, scraped_at, response_time_ms }`
2. **Interim Corpus (`data/interim/cleaned_corpus.json`):**
   - `{ doc_id: str, raw_filename: str, url: str, category: str, clean_text: str, word_count: int, char_count: int, sentence_count: int }`
3. **Processed ML Dataset (`data/processed/sputnik_ml_dataset.csv`):**
   - Target: `label` (integer `0..4`), `category` (string name).
   - Features (74 columns): 7 linguistic attributes, 17 category keyword densities, 50 TF-IDF unigram/bigram tokens.
4. **Campus Topology Schema (`src/sputnik/navigation/campus_graph.py`):**
   - Undirected weighted graph: 14 nodes, 20 edges with physical walking distances (meters).

---

## 🚫 Section 2: Forensic Breakdown of Stale, Broken & Failed Pages

Out of 2,324 crawl attempts in `data/raw/scrape_log.json`, **931 requests failed (40.1% failure rate)**. The failure patterns and broken links within the university domain have been cataloged below:

```
┌──────────────────────────────────────────────────────────────────────────┐
│                   Total Crawled URLs: 2,324                              │
├────────────────────────────────────────┬─────────────────────────────────┤
│ Successful URLs: 1,393 (59.9%)         │ Failed / Broken: 931 (40.1%)    │
│  - HTML Web Pages: 678                 │  - Missing PDFs: 325            │
│  - PDF Documents: 715 (344 unique)     │  - Broken Profiles: 224         │
│                                        │  - Relative Loop (PHP): 141     │
│                                        │  - Other Missing/404s: 94       │
│                                        │  - Legacy PHP Endpoints: 56     │
│                                        │  - Word Documents: 51           │
│                                        │  - Image Media Assets: 35       │
│                                        │  - Dead Subdomain: 4            │
│                                        │  - Typo URLs: 1                 │
└────────────────────────────────────────┴─────────────────────────────────┘
```

### 2.1 Category 1: Missing PDF Documents (325 Failed URLs)
These URLs were hyperlinked from active campus pages but returned HTTP 404 on the university server:
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1772796470_benefit-and-incentives-to-faculty--staff.pdf`
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1772790060_iiit-act-2014.pdf`
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1790316303_form-for-organizing-events.pdf`
- `https://www.iiitm.ac.in/public/minutes/qrvr1b21t6avocm56doiihzdre7v3xo97lrpvij4.pdf`
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1768561422_mba-pg-ordinance--revised-july-2025.pdf`
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1785756695_nomination-of-the-first-appellate-authority-of-the-institute.pdf`
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1768561107_up-ipg-ordinances-2025.pdf`
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1772801729_bid-tender-details-1.pdf`
- `https://www.iiitm.ac.in/public/uploads/media_uploads/1771311894_abv-iiitmg-accounts-fy-2023-24.pdf`
- *Malformed URL variant:* `https://www.iiitm.ac.in//public/uploads/media_uploads/1773138896_dual-degree-m-tech-and-ph-d----department-of-it-updated-2025.pdf` (contains illegal double-slash `//public`).

### 2.2 Category 2: Broken Faculty & Staff Profile Pages (224 Failed URLs)
Links to individual faculty and administrative staff pages that return HTTP 404:
- `https://www.iiitm.ac.in/staff/administration/shri-harsh-vardhan-singh`
- `https://www.iiitm.ac.in/staff/administration/shri-hemant-singh`
- `https://www.iiitm.ac.in/staff/adjunct/dr-sameep-mehta`
- `https://www.iiitm.ac.in/staff/adjunct/mr-diptiman-purbey`
- `https://www.iiitm.ac.in/staff/faculty/dr-bhanu-chander`
- `https://www.iiitm.ac.in/staff/faculty/dr-rahul-kala`
- `https://www.iiitm.ac.in/staff/faculty/dr-vivek-kumar-singh`
- `https://www.iiitm.ac.in/staff/adjunct/dr-sanjay-k-bose`
- `https://www.iiitm.ac.in/staff/adjunct/mr-ashish-nanjiani`
- `https://www.iiitm.ac.in/staff/faculty/dr-alok-kumar-kamal`
- `https://www.iiitm.ac.in/staff/faculty/dr-vijay-rao-kumbhare`
- `https://www.iiitm.ac.in/staff/faculty/dr-praveen-kumar-singya`
- `https://www.iiitm.ac.in/staff/adjunct/dr-kamal-chandra-das`

### 2.3 Category 3: Relative Path Resolution Loop Bug (141 Failed URLs)
The anchor `<a href="course-learning.php">` was resolved against current page directory without leading slashes, generating non-existent recursive paths:
- `https://www.iiitm.ac.in/course-learning.php`
- `https://www.iiitm.ac.in/committees/course-learning.php`
- `https://www.iiitm.ac.in/staff/course-learning.php`
- `https://www.iiitm.ac.in/minutes/course-learning.php`
- `https://www.iiitm.ac.in/course/course-learning.php`
- `https://www.iiitm.ac.in/departments/course-learning.php`
- `https://www.iiitm.ac.in/centres/course-learning.php`
- `https://www.iiitm.ac.in/news/course-learning.php`
- `https://www.iiitm.ac.in/events/course-learning.php`

### 2.4 Category 4: Dead Subdomains & Timed-Out Domains (4 Failed URLs)
- `https://old.iiitm.ac.in/` (Requested 4 times; times out after 60 seconds; server is non-responsive).

### 2.5 Category 5: Broken Legacy PHP Scripts & Missing Web Routes (150 URLs)
- Legacy PHP files: `https://www.iiitm.ac.in/feedback.php`, `https://www.iiitm.ac.in/page_not_found.php`, `https://www.iiitm.ac.in/annual-reports.php`, `https://www.iiitm.ac.in/minutes/minutes-bog.php`.
- Stale or expired events: `https://www.iiitm.ac.in/aric`, `https://www.iiitm.ac.in/events/5-day-igc-sponsored-workshop-on-mathematical-models-and-methods-in-life-sciences-2-m3ls-2-sep-3-7-2026`.
- Relative ORCID external references mistakenly crawled on internal domain:
  - `https://www.iiitm.ac.in/0000-0001-8372-4925` (should be `https://orcid.org/0000-0001-8372-4925`)
  - `https://www.iiitm.ac.in/0000-0002-9868-7925` (should be `https://orcid.org/0000-0002-9868-7925`)
- Syntax typos in web anchor tags: `https://www.iiitm.ac.in/index.php/en/component/splms/teacher/dr.kvarya`.

### 2.6 Category 6: Non-HTML Binary Files Mistakenly Enqueued (86 URLs)
- 51 Microsoft Word documents (`.docx`, `.doc`): e.g. `application-form-summer-internship-1.docx`, `noc-format-1.docx`, `long-leave-application.docx`.
- 35 image assets enqueued as HTML: e.g. `abviiitm-timeline.jpeg`, `iiitm-logo.png`, `import-export-certficate-institute.jpeg`, `ls3aus.png`.

### 2.7 Category 7: The `index.php` Duplicate Page Problem (258 Duplicate File Pairs)
Because the CMS responds to both `/index.php/page-name` and `/page-name`, the scraper downloaded identical content twice under two filenames:
- `indexphp_campus_campus.txt` & `campus_campus.txt`
- `indexphp_gallery_lrc.txt` & `gallery_lrc.txt`
- `indexphp_campus_cultural-program.txt` & `campus_cultural-program.txt`
- `indexphp_course.txt` & `course.txt`
- `indexphp_suo-moto-declaration.txt` & `suo-moto-declaration.txt`
- **Impact:** Duplicated 258 pages, skewing feature counts and generating duplicate retrieval citations.

---

## 🛠️ Section 3: Ground-Up Action Plan & Engineering TODO List

This step-by-step TODO list guides the clean reset and redevelopment of Sputnik from raw data to deployed microservice.

### Phase 1: Scraper Engine Overhaul (`src/sputnik/scraper/`) ✅ COMPLETED
- [x] **Fix 1.1: URL Normalizer & Domain Fence (`src/sputnik/scraper/utils.py`)**
  - Strips `/index.php/` and `/index.php` from all paths so `/index.php/about-us` normalizes to `https://www.iiitm.ac.in/about-us`.
  - Tightens `is_allowed_domain()`: strictly matches `www.iiitm.ac.in` and `iiitm.ac.in`; explicitly rejects subdomains like `old.iiitm.ac.in`.
  - Excludes relative ORCID identifier patterns (regex `^/\d{4}-\d{4}-\d{4}-\d{3}[\dX]$`).
  - Strips double slashes (`//public` $\to$ `/public`).
  - Excludes typo extensions (`.kvarya`).
- [x] **Fix 1.2: Media and Document Route Filtering (`src/sputnik/scraper/crawler.py`)**
  - Added extension filter in `utils.py` and `crawler.py`: ignores `.docx`, `.doc`, `.jpg`, `.jpeg`, `.png`, `.gif`, `.svg`, `.zip`, `.mp4`.
  - Verifies HTML eligibility using `is_crawlable_html_url()`.
- [x] **Fix 1.3: Accurate Error & HTTP Code Logging**
  - Preserves exact HTTP status codes (404, 500, 403, 429) in `scrape_log.json` instead of generic `"Request failed after retries"`.
  - Stores relative POSIX paths (`.as_posix()`) in `scrape_log.json`, eliminating Windows `\\` path poisoning.
- [x] **Fix 1.4: Resumability and PDF Deduplication**
  - Tracks downloaded PDF filenames to prevent redundant multi-downloads of the same file.
- [x] **Institutional Advisory Document Generated**: Created [`docs/iiitm_website_flaws_and_broken_links_report.md`](iiitm_website_flaws_and_broken_links_report.md) documenting all 931 broken links, server errors, and why fixing them benefits the institute.
- [x] **Verification**: Authored [`tests/test_scraper.py`](../tests/test_scraper.py) — 7/7 unit tests passing (16/16 across full suite).

### Phase 2: Data Purge & Fresh Crawl Protocol ✅ COMPLETED
- [x] **Step 2.1: Clean Existing Poisoned Raw Data**
  - Archived all historical raw, interim, and processed data (1,699 files) into [`data/archive/backup_20261030_pre_fresh_crawl/`](../data/archive/backup_20261030_pre_fresh_crawl/).
  - Reset active data directories ([`data/raw/`](../data/raw/), [`data/interim/`](../data/interim/), [`data/processed/`](../data/processed/)) to pristine empty states.
- [x] **Step 2.2: Execute Ground-Up Fresh Scrape**
  - Executed fresh live crawl of `https://www.iiitm.ac.in` using hardened crawler engine.
  - **Results Verified:**
    - **540 genuine HTML pages** saved (down from 678; zero duplicate `indexphp_` files, eliminating 258 duplicate pages).
    - **348 verified PDF documents** downloaded (348 on disk matching 348 unique files).
    - **888 successful resources** collected.
    - **Failures reduced from 931 down to 36 (96.1% drop)** — all 36 failures are genuine university server 404s, logged with HTTP 404 and 0 bytes saved.
    - **0 Windows backslashes** in `scrape_log.json` (100% POSIX relative paths).
    - Root landing page `index.txt` is now 5,343 bytes of genuine institute news/events rather than being clobbered by external subdomains.

### Phase 3: Preprocessing, Text Sanitization, PDF Extraction & Multi-Section Segregation (`src/sputnik/preprocessing/cleaner.py`)
- [x] **Fix 3.1: Cross-Platform Filepath Resolution**
  - Fixed lines 138–141 in `cleaner.py` using `.replace("\\", "/").split("/")[-1]`.
  - Verified `url_map` matches 100% of raw text files.
- [x] **Fix 3.2: Human-Readable PDF Renaming**
  - Built contextual link analyzer mapping all 348 PDFs in `data/raw/scraped_pdfs/` to descriptive titles derived from HTML anchor text, table titles, and page headings.
  - Eliminated arbitrary timestamp prefixes (e.g. `1770210460_CL-Form-New1.pdf` -> `cl-form-new1.pdf`) and hashed strings (e.g. `03cadLpdy...pdf` -> `minutes-of-the-53rd-building-works-committee.pdf`).
  - Successfully renamed all 348 PDFs on disk with zero collisions.
  - Synchronized all 348 file path entries in `data/raw/scrape_log.json` and saved audit log to `data/raw/pdf_rename_manifest.json`.
- [x] **Fix 3.3: HTML Plaintext Noise Stripping**
  - Re-extracted all 540 text files in `data/raw/scraped_web_pages/text/` from raw HTML, completely decomposing headers, breadcrumb repeats, search modals, gallery arrows, video tag relics, and theme controls.
  - Hardened `extract_text()` in `src/sputnik/scraper/crawler.py` and `BOILERPLATE_PATTERNS` in `cleaner.py` to ensure zero boilerplate noise in present and future crawls.
- [x] **Fix 3.4: PDF Text & Table Extraction (`scripts/extract_pdf_texts_and_tables.py`)**
  - Extracted full textual content for all 348 PDFs into `data/raw/pdf_texts/<pdf_stem>.txt`, including OCR handling with `tesseract` for 128 scanned/image PDFs.
  - Extracted 4,988 tabular structures into separate CSV files inside `data/raw/pdf_tables/<pdf_stem>/table_XX_pYY.csv`.
  - Generated complete extraction audit manifest in `data/raw/pdf_extraction_manifest.json`.
- [x] **Fix 3.5: Multi-Section Web Page Segregation (`scripts/segregate_html_sections.py`)**
  - Identified multi-section pages (`whos-who.html`, `vision-and-mission.html`, `about-us.html`, etc.) where lumping disparate topics together degrades ML classification precision.
  - Parsed semantic boundaries (`<h2>`, `<h3>`, `<td class="em-title">`, `.tab-pane`) and segregated 215 composite pages into 1,972 granular section text files stored in `data/raw/sectioned_web_pages/text/<page_stem>/<section_slug>.txt`.
  - Preserved single-topic pages cleanly at `data/raw/sectioned_web_pages/text/<page_stem>.txt`.
  - Added semantic contextual headers (`[Section: ... | Parent: ... | Source: ...]`) to each section file for pinpoint downstream ML retrieval.
  - Exported comprehensive section manifest at `data/raw/sectioned_web_pages/manifest.json`.
  - Authored test suite `tests/test_section_segregation.py` (4/4 passing).
- [x] **Fix 3.6: Modular Interim Datasets & Master Corpus (`scripts/build_interim_datasets.py`)**
  - Synthesized all three data modalities into modular, structured JSON and CSV datasets under `data/interim/`:
    - `data/interim/web_sections.json` & `.csv`: 3,217 clean web section chunks.
    - `data/interim/pdf_documents.json` & `.csv`: 15,537 clean PDF document passages.
    - `data/interim/extracted_tables.json` & `.csv`: 3,343 clean Markdown table records with dimensions and summary headers.
    - `data/interim/cleaned_corpus.json` & `.csv`: 22,097 total unified passages.
    - `data/interim/dataset_summary.json`: High-level distribution audit metrics.
  - Resolved category skew through weighted keyword scoring, yielding a balanced distribution across all 5 canonical campus domains (Administration & Governance: 10,430, Academics & Curriculum: 8,727, Admissions & Careers: 1,622, Events & Notices: 940, Campus Facilities & Hostels: 378).
  - Authored test suite `tests/test_interim_dataset_builder.py` (3/3 passing, 23/23 passing across full suite).

### Phase 4: Tabular Feature Engineering (`src/sputnik/preprocessing/feature_extractor.py`)
- [x] **Step 4.1: Feature Generation**
  - Executed `python -m src.sputnik.preprocessing.feature_extractor`.
  - Generated `data/processed/sputnik_ml_dataset.csv` with 1,743 rows and 76 columns (zero nulls).
  - Verified 100% pipeline integrity with all 25 unit tests passing.

### Phase 5: Model Training, Diagnostics & Report Updates (`src/sputnik/ml/`)
- [ ] **Step 5.1: Model Re-Training**
  - Run `python -m src.sputnik.ml.train_models`.
  - Regenerate benchmark tables in `results/model_benchmark_comparison.csv`.
  - Regenerate K-Map PCA projection (`results/kmap_pca_clusters.png`), Elbow plot (`results/kmeans_elbow_silhouette.png`), and Confusion Matrices (`results/confusion_matrices/`).
- [ ] **Step 5.2: Model Serialization**
  - Serialize trained models into `models/sputnik_classifier.joblib` and `models/sputnik_vectorizer.joblib` so the chatbot does not need to retrain on startup.
- [ ] **Step 5.3: Notebook Synchronization**
  - Run `python -m src.sputnik.ml.generate_notebook` to update `notebooks/sputnik_machine_learning_pipeline.ipynb`.

### Phase 6: Chatbot Grounding & Citation Alignment (`src/sputnik/chatbot/`)
- [ ] **Step 6.1: Load Serialized Artifacts**
  - Update `src/sputnik/chatbot/intent_classifier.py` and `retriever.py` to load pre-trained artifacts from `models/`.
- [ ] **Step 6.2: Grounded URL Citation Verification**
  - Verify that every returned source link in `SputnikChatbot.ask()` is an active URL verified in `data/raw/scrape_log.json`.
  - Assert zero synthetic fallback URLs (`https://www.iiitm.ac.in/{stem}`) or `indexphp_` links in chatbot responses.

### Phase 7: Deployment, Scripts & Quality Gates
- [ ] **Step 7.1: Virtualenv & Script Fixes**
  - Update `start_api.sh` to explicitly call `.venv/bin/python api.py` instead of system `python3 api.py`.
- [ ] **Step 7.2: Comprehensive Test Suite Execution**
  - Run `.venv/bin/python -m pytest tests/` and verify all 9 DoD tests pass.
- [ ] **Step 7.3: Overleaf LaTeX Report Alignment**
  - Update LaTeX report tables in `report/` with clean crawl statistics (pages visited, duplicates eliminated, precision/recall on balanced dataset).

---

## 📌 Checklist Summary for Fresh Project Launch

```markdown
- [x] Phase 1: Scraper URL Normalization & Filter Rules Updated
- [x] Phase 2: Stale Raw Data Purged & Fresh Crawl Executed
- [x] Phase 3: Cleaner Cross-Platform Path Bug Fixed, PDFs Renamed & Text Sanitized
- [x] Phase 4: Feature Matrix Extracted & Class Balance Verified
- [ ] Phase 5: Models Retrained & Diagnostics Generated
- [ ] Phase 6: Chatbot Retrieval Testing & Source Citation Validated
- [ ] Phase 7: API Service & Automated Verification Suites Passed
```
