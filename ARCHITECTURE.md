# 🏛️ Sputnik — System Architecture & Codebase Design

> **Sputnik** (Спутник) is an intelligent campus companion and statistical machine learning system developed for **ABV-IIITM Gwalior** (Course: ES514 Machine Learning Techniques).  
> It combines resilient web harvesting, multimodal NLP & tabular feature engineering, classical supervised/unsupervised machine learning, Dijkstra graph pathfinding, and grounded retrieval-augmented citations into a production FastAPI microservice.

---

## 1. High-Level System Architecture

```mermaid
flowchart TD
    subgraph S1["1. Data Acquisition & Harvesting"]
        A1["www.iiitm.ac.in"] --> A2["src/sputnik/scraper/crawler.py<br/>(BFS Queue + Polite Delays)"]
        A2 --> R1[("data/raw/scraped_web_pages/<br/>(540 Clean HTMLs & Texts)")]
        A2 --> R2[("data/raw/scraped_pdfs/<br/>(348 Cleaned & Renamed PDFs)")]
    end

    subgraph S2["2. Multimodal Ingestion & Granularity Control"]
        R1 --> B1["scripts/segregate_html_sections.py<br/>(Split Composite Pages along &lt;h2&gt;/&lt;h3&gt;)"]
        R2 --> B2["scripts/extract_pdf_texts_and_tables.py<br/>(OCR + Table Extraction: 3,458 CSVs)"]
        B1 & B2 --> B3["scripts/build_interim_datasets.py<br/>(Null-Byte Purge + SHA-256 Dedup)"]
        B3 --> I1[("data/interim/cleaned_corpus.json<br/>(20,463 Verified Passages)")]
    end

    subgraph S3["3. Mathematical Representation"]
        I1 --> C1["src/sputnik/preprocessing/feature_extractor.py<br/>(8 Structural + 5 Domain + 60 TF-IDF)"]
        C1 --> P1[("data/processed/sputnik_ml_dataset.csv<br/>(20,463 rows × 76 cols)")]
    end

    subgraph S4["4. Machine Learning & Diagnostics"]
        P1 --> D1["src/sputnik/ml/train_models.py<br/>(10 Classifiers + K-Means + PCA K-Map)"]
        D1 --> M1[("models/*.joblib<br/>(Serialized Estimators)")]
        D1 --> RES[("results/<br/>(Metrics, Confusion Matrices, Plots)")]
        D1 --> NB["notebooks/sputnik_machine_learning_pipeline.ipynb"]
    end

    subgraph S5["5. Live Campus Serving Microservice"]
        M1 & I1 --> E1["src/sputnik/chatbot/engine.py<br/>(Intent Classification + RAG)"]
        E2["src/sputnik/navigation/router.py<br/>(Dijkstra Shortest Path)"]
        E1 & E2 --> API["src/sputnik/api/server.py<br/>(FastAPI ASGI on :8000)"]
    end
```

---

## 2. Directory Hierarchy & Architectural Roles

```
Sputnik/
├── api.py                    # Root FastAPI ASGI entrypoint
├── start_api.sh              # Production startup launcher (with venv detection)
├── requirements.txt          # Python dependency manifest
├── ARCHITECTURE.md           # This architectural specification
├── CHANGELOG.md              # Chronological record of commits & updates
├── README.md                 # Primary project overview, setup & benchmark guide
│
├── data/                     # Multimodal data lifecycle stages
│   ├── raw/                  # Crawled HTML, texts, PDFs & tables (structure tracked via .gitkeep)
│   ├── interim/              # Normalized, segregated & verbalized interim datasets (tracked)
│   │   ├── web_sections.json        # 1,453 segregated web sections
│   │   ├── pdf_documents.json       # 15,552 cleaned PDF document passages
│   │   ├── extracted_tables.json    # 3,458 dual Markdown + verbalized tables
│   │   └── cleaned_corpus.json      # 20,463 unified master corpus passages
│   ├── processed/            # Tabular ML feature matrix (tracked)
│   │   ├── sputnik_ml_dataset.csv   # 20,463 rows × 76 columns, 0 nulls
│   │   └── label_mapping.json       # Mapping of target classes {0..4}
│   ├── resources/            # Fixed runtime dependencies & vector maps (tracked)
│   └── archive/              # Historical raw crawl backups (structure tracked via .gitkeep)
│
├── models/                   # Serialized production ML models (*.joblib)
├── notebooks/                # Comprehensive student ML pipeline notebook (.ipynb)
├── report/                   # Academic semester report (Overleaf LaTeX)
│   ├── main.tex              # Master LaTeX document
│   ├── chapters/             # Chapters 01 to 10
│   ├── tables/               # Formatted LaTeX benchmark tables
│   └── assets/               # System architecture flowcharts & figures
├── results/                  # ML experiment outputs & model evaluation diagnostics
│   ├── classification/       # Decision tree viz, feature importances, KNN sweep, model comparison
│   ├── clustering/           # 2D PCA K-Map semantic manifold & Elbow/Silhouette optimization
│   ├── confusion_matrices/   # 10 normalized confusion matrix heatmaps
│   ├── flowcharts/           # 10 publication-quality architectural flowcharts (01 to 10)
│   └── metrics/              # Model benchmark comparison CSV & experiment summary JSON
├── docs/                     # Technical documentation & audits
│   ├── README.md             # Documentation catalog
│   ├── *.md                  # Active technical reports & institutional audits
│   └── archive/              # Preserved early-October brainstorming logs
├── scripts/                  # Batch ETL and compilation entrypoints
│   ├── rebuild_pipeline.py          # Master Pipeline CLI Orchestrator (end-to-end execution)
│   ├── segregate_html_sections.py   # Decomposes multi-topic pages into sections
│   ├── extract_pdf_texts_and_tables.py # OCR text & table extraction
│   └── build_interim_datasets.py    # Master interim dataset builder
├── src/sputnik/              # Reusable production Python library
│   ├── scraper/              # BFS web crawler, polite queue, domain fence
│   ├── preprocessing/        # Noise cleaning, feature extraction, keyword densities
│   ├── ml/                   # Model training, K-Map analysis, flowcharts, notebook gen
│   ├── chatbot/              # Intent routing, classical TF-IDF retrieval, engine
│   ├── navigation/           # 160-acre campus topological graph & Dijkstra router
│   ├── rag/                  # Grounded document store & citation formatter
│   └── api/                  # FastAPI router, schemas, endpoints
└── tests/                    # 42 automated unit and integration tests (100% passing)
```

---

## 3. Data Flow & Contract Boundaries

### 3.1 Data Authenticity Invariant
- **Rule**: All 20,463 records in `cleaned_corpus.json` and `sputnik_ml_dataset.csv` are derived strictly from genuine documents on `www.iiitm.ac.in`.
- **Constraint**: Synthetic data synthesis (e.g. SMOTE) is strictly prohibited. Class imbalance is handled purely via algorithmic weighting (`class_weight="balanced"`) and stratified sampling.

### 3.2 Five Canonical Campus Domains
All campus knowledge is routed deterministically into 5 mutually exclusive domains:
1. `Academics & Curriculum` (0)
2. `Administration & Governance` (1)
3. `Admissions & Careers` (2)
4. `Campus Facilities & Hostels` (3)
5. `Events & Notices` (4)

### 3.3 Feature Matrix Contract (`sputnik_ml_dataset.csv`)
- **Rows**: 20,463 document chunks
- **Columns (76 total)**:
  - 3 Metadata: `doc_id`, `category`, `label`
  - 8 Linguistic & Structural: `char_count`, `word_count`, `avg_word_length`, `sentence_count`, `uppercase_ratio`, `digit_density`, `punctuation_density`, `lexical_diversity`
  - 5 Domain Keyword Densities: `kw_academic_density`, `kw_facility_density`, `kw_admission_density`, `kw_event_density`, `kw_admin_density`
  - 60 TF-IDF Features: `tfidf_*` sublinear unigrams and bigrams
  - Nulls: Strictly 0 null or NaN values (`fillna(0.0)`)

