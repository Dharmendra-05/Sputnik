# 📋 Sputnik Changelog

All notable changes, architectural milestones, and atomic commits to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and follows [Conventional Commits](https://www.conventionalcommits.org/).

---

## [Unreleased] - 2026-11-01

### Added
- **`models/sputnik_classifier.joblib`**: Serialized production voting ensemble classifier, scaler parameters, and label mapping enabling sub-2ms cold-start query routing.
- **`notebooks/sputnik_machine_learning_pipeline.ipynb`**: Fully executed ML pipeline notebook embedding 20,463-sample training curves, 2D PCA K-Map, and normalized confusion matrices.
- **`ARCHITECTURE.md`**: Dedicated architectural specification documenting system data flows, module boundaries, and invariant contracts.
- **`CHANGELOG.md`**: Centralized change tracker mapping atomic git commits to milestone deliverables.
- **`docs/README.md`**: Curated catalog indexing active technical audits vs archived initial brainstorms.
- **`docs/archive/`**: Preserved early October planning documents and session transcripts.
- **`data/resources/tessdata/`**: Relocated OCR dictionary from `data/models/tessdata/` to eliminate folder misnomers.

### Fixed
- **`src/sputnik/preprocessing/cleaner.py` & `scripts/build_interim_datasets.py`**: Alphabetized `CATEGORIES` list to resolve label misalignment between Scikit-Learn `LabelEncoder` and category string mappings.
- **`src/sputnik/chatbot/intent_classifier.py`**: Added fast model deserialization path (<2ms) from `models/sputnik_classifier.joblib` and fallback training path.
- **`src/sputnik/ml/train_models.py` & `src/sputnik/ml/generate_notebook.py`**: Fixed `train_and_evaluate` import alias, added parallel CV (`n_jobs=-1`), bounded RBF SVM iterations (`max_iter=2500`), and sampled silhouette score computation (`sample_size=3000`).
- **`report/tables/model_benchmarks.tex`**: Synchronized LaTeX benchmark tables with 20,463-document experimental metrics across all 10 algorithms (Top: Ensemble Gradient Boosting at 93.26% accuracy, 0.8533 F1-Macro).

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

