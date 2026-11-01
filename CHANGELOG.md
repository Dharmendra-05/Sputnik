# 📋 Sputnik Changelog

All notable changes, architectural milestones, and atomic commits to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and follows [Conventional Commits](https://www.conventionalcommits.org/).

---

## [Unreleased] - 2026-11-01

### Added
- **Core Entity Gating & Zero Citation Leakage on Abstention (`src/sputnik/chatbot/grounded_verifier.py`)**: Implemented semantic entity concept clusters (`mess_dining`, `hostel_accommodation`, `gym_sports`, `medical_health`, `placement_recruitment`) to reject pseudo-matching administrative forms (e.g., rejecting PhD clearance forms for dining mess queries). Suppressed all spurious PDF links and hallucinated citations on abstention, strictly outputting general portal guidance (`https://www.iiitm.ac.in`) for offline circulars or empty citations for out-of-distribution queries.
- **Dataset Versioning & Clean Repository Structure Tracking**: Tracked curated interim datasets (`cleaned_corpus`, `pdf_documents`, `extracted_tables`, `web_sections`), processed ML feature matrix (`sputnik_ml_dataset.csv`, `label_mapping.json`), and system resources (`iiitm_osm_raw.xml`, `tessdata/eng.traineddata`), while establishing `.gitkeep` anchors across `data/raw/` and `data/archive/` to expose the institutional data lifecycle folder structure on GitHub without committing bulky raw scraping dumps.
- **`src/sputnik/api/static/campus_map.html` & `/map` Endpoint**: Interactive standalone Leaflet web map featuring high-resolution Esri satellite photography, camera locked to campus bounds, and live Dijkstra route tracing across 166 real vector roads.
- **`data/resources/iiitm_campus_clean.geojson`**: Cleaned, noise-free GeoJSON dataset encoding 166 internal campus walkways and avenues, 3 demarcated campus zones (Main Academic & Student Campus, Faculty & Staff Residences, Disability Sports Training Centre), and 15 calibrated GPS landmarks.
- **`scripts/build_campus_map_data.py`**: Extraction pipeline processing raw OpenStreetMap vectors into curated campus road networks and boundary polygons.
- **Calibrated Geodetic Navigation (`src/sputnik/navigation/campus_graph.py` & `router.py`)**: Ground-measured distance matrix based on satellite geodesics, multi-zone crossing alerts, and turn-by-turn guidance.
- **`scripts/rebuild_pipeline.py`**: Master Pipeline CLI Orchestrator providing unified stage-by-stage and end-to-end execution (`segregate`, `pdf-extract`, `interim`, `features`, `train`, `flowcharts`, `notebook`, `test`) with `--quick`, `--skip`, and `--dry-run` modes.
- **10 Hierarchical Publication Flowcharts (`results/flowcharts/` & `report/assets/`)**:
  - `01_web_crawling_architecture.png`: Polite BFS crawling, frontier queue, domain fence, and HTTP triage.
  - `02_html_cleaning_and_section_segregation.png`: DOM noise purging, header/footer strip, and section splitting.
  - `03_pdf_ocr_and_table_extraction.png`: Multi-threaded extraction, Tesseract OCR fallback, and tabular verbalization.
  - `04_interim_dataset_synthesis.png`: 20,463 passage corpus fusion, SHA-256 deduplication, and class balancing.
  - `05_feature_engineering_and_preprocessing.png`: 73-dimensional feature vectorizer and StandardScaler scaling.
  - `06_unsupervised_kmap_clustering.png`: K-Means Elbow/Silhouette analysis and 2D PCA K-Map manifold projection.
  - `07_supervised_classification_suite.png`: 10-algorithm evaluation suite, 5-fold CV, and confusion heatmaps.
  - `08_grounded_rag_and_selective_abstention.png`: Aspect demand verification, OOD rejection, and notice guidance.
  - `09_campus_navigation_dijkstra_topology.png`: 14-vertex pedestrian topology and Dijkstra shortest path routing.
  - `10_end_to_end_system_architecture.png`: Master end-to-end component flow and file-by-file interaction matrix.
- **Categorized Results Directory Hierarchy**:
  - Reorganized `results/` into dedicated subdirectories: `results/clustering/`, `results/classification/`, `results/confusion_matrices/`, `results/flowcharts/`, and `results/metrics/`.
  - Purged loose files from `results/` root.
- **`src/sputnik/chatbot/grounded_verifier.py`**: Generalized `SputnikGroundedVerifier` engine implementing lexical coordination coverage (>=35%), aspect demand verification (temporal, contact, financial, curriculum), and intelligent abstention.
- **`tests/test_grounded_verifier.py`**: Unit test suite covering aspect detection, selective abstention on missing attributes, grounded acceptance, and out-of-distribution rejection.

### Fixed
- **`src/sputnik/ml/train_models.py`**: Updated output artifact routing to save directly into `clustering/`, `classification/`, `metrics/`, and `confusion_matrices/`.
- **`tests/test_ml_pipeline.py`**: Updated visual artifact and metric verification paths to check categorized directories (40 tests passing).
- **`src/sputnik/rag/pipeline.py` & `src/sputnik/chatbot/engine.py`**: Integrated intent classifier domain routing and grounded verification gate, eliminating cross-domain leakage and hallucinated answers on unindexed operational details.
- **`src/sputnik/chatbot/retriever.py`**: Enforced strict category-filtered candidate ranking to prevent unrelated administrative documents from overpowering domain-specific queries.
- **`src/sputnik/chatbot/intent_classifier.py`**: Added multi-directory path resolution (`../models/...`) for seamless imports across root and notebook runtime environments.
- **`notebooks/sputnik_machine_learning_pipeline.ipynb`**: Updated Section 8.2 RAG demonstration cells showcasing intent routing, selective abstention on mess timings, grounded location retrieval, and out-of-distribution rejection.

---

## [2.5.0] - 2026-11-01

### Added
- **`models/sputnik_classifier.joblib`**: Serialized production voting ensemble classifier, scaler parameters, and label mapping enabling sub-2ms cold-start query routing (`c5ee6a2`).
- **`notebooks/sputnik_machine_learning_pipeline.ipynb`**: Fully executed ML pipeline notebook embedding 20,463-sample training curves, 2D PCA K-Map, and normalized confusion matrices (`9e488a8`).
- **`ARCHITECTURE.md`**: Dedicated architectural specification documenting system data flows, module boundaries, and invariant contracts (`3ab378a`).
- **`CHANGELOG.md`**: Centralized change tracker mapping atomic git commits to milestone deliverables.
- **`docs/README.md`**: Curated catalog indexing active technical audits vs archived initial brainstorms (`3ab378a`).
- **`docs/archive/`**: Preserved early October planning documents and session transcripts (`3ab378a`).
- **`data/resources/tessdata/`**: Relocated OCR dictionary from `data/models/tessdata/` to eliminate folder misnomers (`3ab378a`).

### Fixed
- **`src/sputnik/preprocessing/cleaner.py` & `scripts/build_interim_datasets.py`**: Alphabetized `CATEGORIES` list to resolve label misalignment between Scikit-Learn `LabelEncoder` and category string mappings (`2b0ec89`).
- **`src/sputnik/chatbot/intent_classifier.py`**: Added fast model deserialization path (<2ms) from `models/sputnik_classifier.joblib` and fallback training path (`c5ee6a2`).
- **`src/sputnik/ml/train_models.py` & `src/sputnik/ml/generate_notebook.py`**: Fixed `train_and_evaluate` import alias, added parallel CV (`n_jobs=-1`), bounded RBF SVM iterations (`max_iter=2500`), and sampled silhouette score computation (`sample_size=3000`) (`c5ee6a2`, `9e488a8`).
- **`report/tables/model_benchmarks.tex`**: Synchronized LaTeX benchmark tables with 20,463-document experimental metrics across all 10 algorithms (Top: Ensemble Gradient Boosting at 93.26% accuracy, 0.8533 F1-Macro) (`5113808`).

### Changed
- **`scripts/extract_pdf_texts_and_tables.py`**: Updated OCR dictionary path to `data/resources/tessdata`.
- **`report/chapters/10_limitations_conclusion.tex`**: Renamed from `09_` to eliminate chapter numbering collision in `report/main.tex`.
- **`requirements.txt`**: Added `matplotlib`, `seaborn`, `joblib`, `nbformat`, `nbclient`, `pytesseract`, and `pytest`.
- **`start_api.sh`**: Hardened launcher with explicit `.venv` verification and informative error diagnostics.
- **`.gitignore`**: Updated `data/resources/` rule and pruned obsolete `results/evaluation/` lines.

### Removed
- **`results/evaluation/` & `results/experiments/`**: Purged empty legacy directories from initial repository scaffolding.

---

## [2.4.0] - 2026-11-01

### Added
- **`feat(pipeline)`**: Added `scripts/build_interim_datasets.py` synthesizing 4 interim datasets (20,463 master documents) with dual Markdown and row-tuple table verbalization (`81ded11`).
- **`feat(pipeline)`**: Added `scripts/segregate_html_sections.py` and `tests/test_section_segregation.py` to parse multi-topic HTML pages into dedicated topical files (`6b8abd6`).
- **`feat(preprocessing)`**: Expanded `cleaner.py` category rules with comprehensive campus landmarks and hostel names (`cc76f32`).
- **`feat(pipeline)`**: Added non-empty resume caching check to `extract_pdf_texts_and_tables.py` (`db0ed55`).

### Performance
- **`perf(preprocessing)`**: Precompiled category keyword regex patterns in `feature_extractor.py`, cutting feature matrix generation time by 30x over 20,463 records (`cfbd403`).

### Fixed
- **`chore(config,report)`**: Synchronized `requirements.txt`, hardened `start_api.sh`, and initialized `models/` directory (`ded2e16`).
- **Full Test Suite**: Achieved 100% pass rate (34/34 tests green across all 5 test files).

---

## [2.3.0] - 2026-10-31

### Added
- **`docs(ml)`**: Created `docs/ml_data_preprocessing_theory_and_bug_remediation.md` detailing the 5 core preprocessing bug remediations.
- **`docs(readme,flowcharts)`**: Updated crawler normalization diagrams, PDF slug renaming charts, and multimodal extraction documentation (`e10bf06`).

---

## [2.2.0] - 2026-10-30

### Changed
- **`chore(data)`**: Archived stale raw crawl and purged un-normalized data prior to recompilation (`474e8b9`).
- **`feat(scraper,pipeline)`**: Hardened BFS web crawler with domain fencing, PDF slug sanitization, and polite request throttling (`3e71b74`).
- **`docs(audit)`**: Authored `docs/raw_data_and_codebase_audit_todo.md` and `docs/iiitm_website_flaws_and_broken_links_report.md`.

---

## [2.1.0] - 2026-10-29

### Added
- **`feat(api)`**: Built FastAPI microservice backend (`src/sputnik/api/`) exposing `/api/chat`, `/api/navigate`, `/api/landmarks`, and `/api/health` (`1ed4834`).
- **`docs(audit)`**: Comprehensive 13-issue audit report with forensic link logs (`c93ee6c`).

---

## [2.0.0] - 2026-10-22

### Added
- **`feat(chatbot)`**: Built intent classifier, TF-IDF passage retriever, and interactive CLI (`88f7375`).
- **`feat(navigation)`**: Implemented campus topological graph with Dijkstra shortest-path pathfinding (`d6090bf`).
- **`feat(ml)`**: Trained 10 supervised classifiers, K-Means clustering (K=5), and 2D PCA K-Map visualization (`9a25f65`, `f8f4a8e`).
- **`report/`**: Authored publication-quality Overleaf LaTeX report with custom IIITM branding (`report/main.tex`).

