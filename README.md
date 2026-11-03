# Sputnik 🛰️
> Statistical Machine Learning Pipeline & Grounded Campus Knowledge Retrieval System for ABV-IIITM Gwalior.

Sputnik is a classical machine learning and statistical information retrieval system designed to classify, cluster, and retrieve domain-specific campus intelligence for Atal Bihari Vajpayee Indian Institute of Information Technology and Management (ABV-IIITM) Gwalior. The system categorizes campus queries into five operational domains, discovers latent semantic thematic clusters, computes deterministic walking paths across the 160-acre campus topology, and serves grounded answers cited directly from official university records.

Developed as a semester project for **ES514 Machine Learning Techniques**.

---

## 👥 Authors & Academic Context
- **Investigators:** Dharmendra Pradhan · Ajay Choudhary · Srinjan Sanyal
- **Mentor:** Dr. Yashwant Singh Patel (*Assistant Professor, Department of Engineering Sciences*)
- **Institution:** ABV-IIITM Gwalior | ES514 Machine Learning Techniques
- **Academic Monograph:** Compiled 35-page LaTeX technical report with official ABV-IIITM emblem available at [`report/report.pdf`](report/report.pdf)

---

## 🎯 System Objectives & Problem Formulation

1. **Campus Domain Intent Classification:** Automatically route natural language queries and campus documents into 5 discrete functional classes:
   - `0: Academics & Curriculum` (curriculum, examinations, syllabus, course outlines, degrees, faculty)
   - `1: Administration & Governance` (Board of Governors, Director's office, senate, RTI, statutory committees, audit reports)
   - `2: Admissions & Careers` (JEE Main, GATE, seat matrix, eligibility, recruitment, tenders, placements, fees)
   - `3: Campus Facilities & Hostels` (hostels, dining mess, Aravali/Nilgiri/Shivalik/Gangotri, sports complex, medical center)
   - `4: Events & Notices` (conferences, workshops, seminars, symposiums, academic calendar, circulars, Aurora, Infotsav)
2. **Unsupervised Semantic Topology & K-Map:** Partition unstructured college documentation into coherent thematic clusters using K-Means ($K=5$) and project high-dimensional feature spaces onto an interpretable 2D Principal Component Analysis (PCA) K-Map.
3. **Deterministic Campus Navigation:** Model the 160-acre physical layout as an undirected weighted graph (14 vertices, 20 edges) and compute optimal turn-by-turn walking routes via Dijkstra's algorithm.
4. **Grounded Campus Knowledge Chatbot:** Answer student queries via classical Vector Space TF-IDF cosine similarity search constrained within predicted clusters, citing verified `iiitm.ac.in` URLs to eliminate unverified claims.

> 📚 **Detailed Architecture & Specifications:** See [`ARCHITECTURE.md`](ARCHITECTURE.md)  
> 📋 **Project History & Atomic Commits:** See [`CHANGELOG.md`](CHANGELOG.md)  
> 📑 **Technical Documentation & Audits:** See [`docs/`](docs/)


---

## 🗺️ Architectural Flowcharts & Pipeline Schematics

Sputnik decomposes its entire data, machine learning, retrieval, and topological navigation lifecycle into **10 publication-quality architectural flowcharts** located in [`results/flowcharts/`](results/flowcharts/):

| Stage | Subsystem Architecture | High-Resolution Diagram | Focus & Operational Scope |
|:---:|:---|:---:|:---|
| **01** | **Web Crawling Engine** | [`01_web_crawling_architecture.png`](results/flowcharts/01_web_crawling_architecture.png) | Polite BFS crawl, FIFO queue, domain fence & HTTP failure triage |
| **02** | **HTML Section Segregation** | [`02_html_cleaning_and_section_segregation.png`](results/flowcharts/02_html_cleaning_and_section_segregation.png) | Header/footer chrome stripping, heading split & noise filter |
| **03** | **PDF OCR & Table Verbalization** | [`03_pdf_ocr_and_table_extraction.png`](results/flowcharts/03_pdf_ocr_and_table_extraction.png) | Multi-threaded pdfplumber, Tesseract OCR fallback & dual table synthesis |
| **04** | **Interim Corpus Synthesis** | [`04_interim_dataset_synthesis.png`](results/flowcharts/04_interim_dataset_synthesis.png) | 20,463 passage fusion, SHA-256 deduplication & balanced distribution |
| **05** | **Feature Engineering** | [`05_feature_engineering_and_preprocessing.png`](results/flowcharts/05_feature_engineering_and_preprocessing.png) | 73-dimensional mathematical vectorizer & StandardScaler pipeline |
| **06** | **Unsupervised K-Means & K-Map** | [`06_unsupervised_kmap_clustering.png`](results/flowcharts/06_unsupervised_kmap_clustering.png) | Elbow/Silhouette optimization & 2D PCA semantic manifold projection |
| **07** | **Supervised Classification Suite** | [`07_supervised_classification_suite.png`](results/flowcharts/07_supervised_classification_suite.png) | 10 algorithms benchmarked across 5-fold CV & normalized confusion heatmaps |
| **08** | **Grounded RAG & Selective Abstention**| [`08_grounded_rag_and_selective_abstention.png`](results/flowcharts/08_grounded_rag_and_selective_abstention.png) | Aspect demand verification, OOD rejection & circular guidance |
| **09** | **Campus Navigation Topology** | [`09_campus_navigation_dijkstra_topology.png`](results/flowcharts/09_campus_navigation_dijkstra_topology.png) | 14-vertex campus topological graph & Dijkstra shortest path routing |
| **10** | **End-to-End System Master Flow** | [`10_end_to_end_system_architecture.png`](results/flowcharts/10_end_to_end_system_architecture.png) | Complete file-by-file interaction matrix from crawler to FastAPI |

---

### 1. Breadth-First Search (BFS) Web Crawler Lifecycle
The data collection engine operates an ethically bounded, resumable FIFO traversal with URL normalization, domain fencing, duplicate resolution, and automated failure taxonomy diagnostics:

![BFS Web Crawler Architecture](results/flowcharts/01_web_crawling_architecture.png)

```mermaid
flowchart TD
    subgraph S1["1. Initialization & Frontier Queue"]
        A[Seed URL: https://www.iiitm.ac.in] --> B[FIFO Frontier Queue: collections.deque]
        B --> C{Frontier Empty?}
        C -- Yes --> END([Crawl Finished])
        C -- No --> D[Pop Next URL]
    end

    subgraph S2["2. Ethics, Rate Limiting & Fetch"]
        D --> E{Already Crawled or Queued?}
        E -- Yes --> B
        E -- No --> F[robots.txt Permission Check]
        F --> G["Polite Delay: U(1.0, 3.0)s"]
        G --> H[requests.Session with Exponential Backoff]
    end

    subgraph S3["3. Response Triage & Extraction"]
        H --> I{HTTP Status == 200?}
        I -- No (4xx / 5xx / Timeout) --> FAIL[Log HTTP / Socket Failure in scrape_log.json]
        I -- Yes --> J{Inspect Content-Type & Payload}
        J -- Empty DOM / Unhydrated JS Shell --> FAIL2[Log Empty DOM Failure]
        J -- Non-HTML Binary (Images / Audio / Archives) --> DISCARD1[Filter Binary Asset]
        J -- Application / PDF --> PDFCHECK{Duplicate Filename / Alias?}
        PDFCHECK -- Yes --> SKIPPED[Skip Redundant Download]
        PDFCHECK -- No --> PDF[Stream PDF to Disk: data/raw/scraped_pdfs/]
        J -- Substantive HTML Web Page --> K[BeautifulSoup DOM Parser]
        K --> L[Strip Nav, Scripts, Styles & Footers]
        L --> M[Save Raw HTML & Extracted Substantive Text]
    end

    subgraph S4["4. Normalization & Expansion"]
        L --> N[Extract All &lt;a href=...&gt;]
        N --> O["normalize_url: Strip /index.php, Collapse //, Strip Fragments"]
        O --> P{Host Validation}
        P -- Blocked Subdomain (old.iiitm.ac.in) --> DISCARD2[Discard Dead Subdomain]
        P -- Relative Scopus / ORCID Token --> DISCARD3[Discard Non-Page Identifier]
        P -- Domain Whitelist (*.iiitm.ac.in) --> B
    end

    FAIL --> LOG[(data/raw/scrape_log.json)]
    FAIL2 --> LOG
    M --> LOG
    PDF --> LOG
    SKIPPED --> LOG
```

---

### 2. Data Preprocessing, PDF Renaming & Document Extraction Pipeline
The data ingestion engine converts raw HTML and heterogeneous institutional PDF circulars into standardized, machine-readable datasets through semantic slug renaming, tabular extraction, sliding-window chunking, and 76-dimensional mathematical representation:

![Data Preprocessing Pipeline](results/flowcharts/05_feature_engineering_and_preprocessing.png)

```mermaid
flowchart TD
    subgraph P1["1. Raw Document Acquisition"]
        A1[("data/raw/scraped_web_pages/<br/>(1,393 HTML Pages)")]
        A2[("data/raw/scraped_pdfs/<br/>(344 Administrative PDFs)")]
    end

    subgraph P2["2. PDF Slug Normalization & Tabular Extraction"]
        A2 --> B1["rename_pdfs_and_clean_text.py:<br/>Convert Cryptic Timestamps/Hashes to Clean Slugs"]
        B1 --> B2[("data/raw/pdf_rename_manifest.json<br/>(344 Standardized Filename Mappings)")]
        B1 --> B3["extract_pdf_texts_and_tables.py:<br/>Multi-Threaded pdfplumber &amp; pypdf Extractor"]
        B3 --> B4[("data/raw/pdf_texts/<br/>(Extracted Substantive Body Text)")]
        B3 --> B5[("data/raw/pdf_tables/<br/>(Extracted Structured CSV Tables)")]
    end

    subgraph P3["3. Text Sanitization & Boilerplate Purging"]
        A1 & B4 --> C1["cleaner.py: Enhanced Text Cleaner"]
        C1 --> C2["Strip DOM Chrome &amp; Navigation Elements"]
        C2 --> C3["Excise Empty-State Stubs ('Data Not Found', 'No Data Available')"]
        C3 --> C4["Purge Call-to-Action Noise ('Click Here', 'Know More', 'View All')"]
        C4 --> C5["Content-Hash Deduplication: hd = Hash(Text[0:500])"]
        C5 --> C6["Threshold Filter: Word Count &gt;= 15 Words"]
    end

    subgraph P4["4. Sliding-Window Semantic Chunking"]
        C6 --> D1["Sliding Window Splitter:<br/>Window W = 180 words | Stride S = 140 words | Overlap O = 40 words"]
        D1 --> D2[("data/interim/cleaned_corpus.json<br/>(1,780 Normalized Passages)")]
    end

    subgraph P5["5. Mathematical Feature Engineering"]
        D2 --> E1["feature_extractor.py: 76-Dimensional Vectorizer"]
        E1 --> E2["• 8 Surface Structural Metrics (length, TTR, casing, punctuation)"]
        E1 --> E3["• 5 Domain Keyword Densities (Academics, Admissions, Admin, Life, Research)"]
        E1 --> E4["• 60 Statistical TF-IDF Salience n-grams"]
        E2 & E3 & E4 --> F1[("data/processed/sputnik_ml_dataset.csv<br/>(1,780 Rows x 76 Columns)")]
    end
```

---

### 3. Machine Learning Training, Spatial Geometry & Model Evaluation Pipeline
The machine learning engine evaluates 10 supervised model architectures under stratified 5-fold cross-validation and performs unsupervised spatial clustering:

![Machine Learning Pipeline](results/flowcharts/07_supervised_classification_suite.png)

```mermaid
flowchart TD
    subgraph M1["1. Dataset Preparation & Standardization"]
        D1[("sputnik_ml_dataset.csv<br/>(1,780 samples x 73 features)")] --> D2["Stratified 80/20 Train-Test Split"]
        D2 --> D3["StandardScaler Normalization:<br/>z = (x - μ) / σ"]
        D3 --> D4["5-Fold Stratified Cross-Validation Splits"]
    end

    subgraph M2["2. Supervised Model Zoo Benchmark"]
        D4 --> S1["Linear &amp; Regularized:<br/>Multinomial Logistic Regression"]
        D4 --> S2["Maximum Margin:<br/>Linear &amp; RBF Kernel SVM"]
        D4 --> S3["Non-Parametric &amp; Trees:<br/>CART Decision Tree &amp; Random Forest"]
        D4 --> S4["Instance-Based:<br/>K-Nearest Neighbors (K=5)"]
        D4 --> S5["Homogeneous Ensembles:<br/>Bootstrap Bagging Classifier"]
        D4 --> S6["Sequential Boosting:<br/>Gradient Boosting Classifier"]
    end

    subgraph M3["3. Ensemble Consensus Architecture"]
        S1 & S2 & S4 --> E1["Soft Voting Ensemble Classifier<br/>(Combines Linear, Margin &amp; Distance Probs)"]
        E1 --> E2["Peak Stability: 93.26% Mean CV Accuracy"]
        S6 --> E3["Peak Generalization: 92.98% Test Accuracy"]
    end

    subgraph M4["4. Unsupervised Geometry & 2D PCA K-Map"]
        D3 --> K1["K-Means Clustering (K=5)<br/>Silhouette Score: 0.412"]
        K1 --> K2["Principal Component Analysis (PCA)<br/>Preserves 64% Latent Variance"]
        K2 --> K3[("results/clustering/kmap_pca_clusters.png<br/>(2D Semantic Manifold)")]
    end

    subgraph M5["5. Model Persistence & Diagnostic Exports"]
        E1 & S6 --> R1[("models/*.joblib<br/>(Serialized Trained Models)")]
        S3 --> R2[("results/classification/decision_tree_visualization.png")]
        E1 & E3 --> R3[("results/confusion_matrices/")]
        E1 & E3 --> R4[("results/metrics/model_benchmark_comparison.csv")]
    end
```

---

### 4. End-to-End System Architecture ("Which File Works How")
The diagram below maps every component across data acquisition, document extraction, preprocessing, training, inference, and the FastAPI microservice:

![End-to-End System Architecture](results/flowcharts/10_end_to_end_system_architecture.png)

```mermaid
flowchart TD
    subgraph DataCollection["1. Data Acquisition & Normalization"]
        A1["src/sputnik/scraper/crawler.py<br/>(Polite BFS Crawler &amp; Rate Limiter)"] --> B1[("data/raw/scraped_web_pages/<br/>(HTML &amp; Text Corpora)")]
        A1 --> B2[("data/raw/scrape_log.json<br/>(Crawl Records &amp; Status Codes)")]
        A1 --> B3[("data/raw/scraped_pdfs/<br/>(344 Administrative Circulars)")]
        B3 --> A2["scripts/rename_pdfs_and_clean_text.py<br/>(Converts Cryptic Hashes to Clean Slugs)"]
        A2 --> B4[("data/raw/pdf_rename_manifest.json")]
        A2 --> A3["scripts/extract_pdf_texts_and_tables.py<br/>(pdfplumber &amp; pypdf Extractor)"]
        A3 --> B5[("data/raw/pdf_texts/ &amp; pdf_tables/")]
    end

    subgraph Preprocessing["2. Preprocessing & Feature Extraction"]
        B1 & B5 --> C1["src/sputnik/preprocessing/cleaner.py<br/>(DOM Noise, Empty-State &amp; CTA Purging)"]
        C1 --> C2[("data/interim/cleaned_corpus.json<br/>(1,780 Normalized Passages)")]
        C2 --> D1["src/sputnik/preprocessing/feature_extractor.py<br/>(76-Dimensional Feature Extractor)"]
        D1 --> D2[("data/processed/sputnik_ml_dataset.csv<br/>(1,780 Rows x 76 Features)")]
    end

    subgraph ModelTraining["3. Machine Learning & Unsupervised Geometry"]
        D2 --> E1["src/sputnik/ml/train_models.py<br/>(10 Classifiers, 5-Fold Stratified CV)"]
        D2 --> E2["notebooks/sputnik_machine_learning_pipeline.ipynb<br/>(Reproducible Interactive Notebook)"]
        E1 --> F1[("models/*.joblib<br/>(Trained Weights &amp; Scalers)")]
        E1 --> F2[("results/clustering/kmap_pca_clusters.png<br/>(2D PCA K-Map Clustering)")]
        E1 --> F3[("results/classification/decision_tree_visualization.png<br/>(Gini Decision Hierarchy)")]
    end

    subgraph RuntimeInference["4. Grounded Chatbot, Navigation & REST API"]
        F1 --> G1["src/sputnik/chatbot/intent_classifier.py<br/>(Predicts 5 Domains + Confidence)"]
        C2 --> G2["src/sputnik/rag/document_store.py<br/>(TF-IDF Vector Space Index)"]
        G1 & G2 --> H1["src/sputnik/chatbot/engine.py<br/>(Cluster-Boosted RAG Engine)"]
        I1["src/sputnik/navigation/campus_graph.py<br/>(160-Acre Campus Topography)"] --> I2["src/sputnik/navigation/router.py<br/>(Dijkstra Shortest Path Engine)"]
        H1 & I2 --> J1["src/sputnik/chatbot/cli.py<br/>(Interactive Terminal Assistant)"]
        H1 & I2 --> J2["api.py / start_api.sh<br/>(FastAPI RESTful Service on Port 8000)"]
    end
```

| Source File | Primary Operational Responsibility | Input Artifacts | Output Artifacts |
|:---|:---|:---|:---|
| [`crawler.py`](src/sputnik/scraper/crawler.py) | Polite BFS crawl engine with queue frontier, rate limiting, and HTTP error triage | Seed URL (`https://www.iiitm.ac.in`) | `data/raw/`, `scrape_log.json` |
| [`utils.py`](src/sputnik/scraper/utils.py) | URL normalization, consecutive slash collapse, `/index.php` stripping, dead host filtering | Raw URL strings | Normalized clean URLs |
| [`config.py`](src/sputnik/scraper/config.py) | Scraper parameters, rate limits, `BLOCKED_DOMAINS`, and `IGNORED_EXTENSIONS` | Configuration settings | Crawl constraints |
| [`rename_pdfs_and_clean_text.py`](scripts/rename_pdfs_and_clean_text.py) | Normalizes cryptic timestamp/hash PDF names to semantic slugs and strips text noise | `data/raw/scraped_pdfs/` | `pdf_rename_manifest.json` |
| [`extract_pdf_texts_and_tables.py`](scripts/extract_pdf_texts_and_tables.py) | Multi-threaded extraction of clean plain text and tabular CSVs from PDFs | Renamed PDFs | `pdf_texts/*.txt`, `pdf_tables/*.csv` |
| [`segregate_html_sections.py`](scripts/segregate_html_sections.py) | Decomposes composite multi-topic HTML pages into focused section text files | `data/raw/scraped_web_pages/` | `data/raw/sectioned_web_pages/` |
| [`build_interim_datasets.py`](scripts/build_interim_datasets.py) | Synthesizes web sections, PDF text, and dual verbalized tables into master interim corpus | Raw sectioned text & CSVs | `data/interim/cleaned_corpus.json` (20,463 records) |
| [`cleaner.py`](src/sputnik/preprocessing/cleaner.py) | DOM boilerplate removal, empty-state stripping, hash deduplication, sliding-window chunking | Scraped HTML & extracted text | Clean text snippets |
| [`feature_extractor.py`](src/sputnik/preprocessing/feature_extractor.py) | Mathematical 76-feature vectorization (structural stats, precompiled keyword densities, TF-IDF n-grams) | `cleaned_corpus.json` | `data/processed/sputnik_ml_dataset.csv` |
| [`train_models.py`](src/sputnik/ml/train_models.py) | Trains 10 supervised models, runs 5-fold CV, generates 2D PCA K-Map and confusion heatmaps | `sputnik_ml_dataset.csv` | `models/*.joblib`, `results/` |
| [`intent_classifier.py`](src/sputnik/chatbot/intent_classifier.py) | Extracts query features and predicts domain class with calibrated confidence | User query string | Domain label & confidence score |
| [`document_store.py`](src/sputnik/rag/document_store.py) | Manages TF-IDF vector space matrix and cosine similarity search | `cleaned_corpus.json` | Ranked relevant passages with URLs |
| [`campus_graph.py`](src/sputnik/navigation/campus_graph.py) | Encodes 14 landmark vertices and 20 weighted pedestrian pathways | Physical campus map | Undirected weighted graph $G=(V, E, W)$ |
| [`router.py`](src/sputnik/navigation/router.py) | Dijkstra shortest path solver and turn-by-turn guidance formatter | Origin & Destination | Optimal path distance & walking minutes |
| [`engine.py`](src/sputnik/chatbot/engine.py) | Integrates intent routing, cluster-boosted retrieval, and answer synthesis | Query string | Grounded response with citations |
| [`cli.py`](src/sputnik/chatbot/cli.py) | Interactive terminal session with colorized prompts & fallback handlers | Keyboard inputs | Formatted terminal output |
| [`api.py`](api.py) | FastAPI REST API backend with CORS support and OpenAPI interactive docs | HTTP requests | JSON intent, RAG & route responses |
| [`start_api.sh`](start_api.sh) | Portable launcher script with virtualenv detection and host binding | Shell command | Running daemon at `http://0.0.0.0:8000` |
| [`rebuild_pipeline.py`](scripts/rebuild_pipeline.py) | Master Pipeline CLI Orchestrator (executes ETL, features, ML training, flowcharts & tests) | CLI stage flags (`--quick`, `--stages all`) | Complete pipeline execution & diagnostic reports |

---

### 5. Campus Topological Graph & Dijkstra Pathfinding
The campus navigation module models the 160-acre institutional geography and resolves shortest walkable routes across three demarcated zones:

![Campus Navigation Topology](results/flowcharts/09_campus_navigation_dijkstra_topology.png)

```mermaid
flowchart LR
    A["Main Gate<br/>(Origin)"] -->|290m| B["Girls Hostel (GH-1)"]
    B -->|350m| C["Sports Complex & Pool<br/>(Destination)"]
    
    style A fill:#e1f5fe,stroke:#0288d1,stroke-width:2px
    style B fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style C fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px
```
*Live Solution: Institute Main Gate to Sports Complex & Swimming Pool: 640 meters, 8.0 minutes walking duration at $80\text{ m/min}$. Interactive web map served live at `/map` with Esri high-res satellite photography and vector road overlays.*

---

## 📊 Data Pipeline & Crawl Failure Diagnostics

The raw data was collected by crawling official ABV-IIITM Gwalior web portals. Out of **2,324 targeted URLs**, **1,393 were successfully retrieved**, while **931 requests failed or were filtered**:

| Root Cause Category | URLs Affected | Percentage | Underlying Technical Explanation |
|:---|:---:|:---:|:---|
| **Empty Dynamic HTML DOM** | 606 | 65.1% | Client-side JavaScript rendering frameworks where the server response returns HTTP 200 with an empty root shell (`<div id="root"></div>`) or 0 text characters prior to dynamic client-side hydration. |
| **Legacy Subdomain Socket Timeouts** | 218 | 23.4% | TCP connection failures and timeouts originating from decommissioned legacy campus hosts (`old.iiitm.ac.in`, `intranet.iiitm.ac.in`). |
| **Non-Text Binary Payloads** | 107 | 11.5% | Static binary assets (images, ZIP archives, CAD drawings) bypassed to prevent memory corruption in the text queue. |

The cleaned textual corpus consists of **1,780 normalized document passages** (`data/interim/cleaned_corpus.json`).

---

## 🧪 Feature Engineering

From the text corpus, a 76-dimensional mathematical representation was engineered (`data/processed/sputnik_ml_dataset.csv`):
- **Surface Structural Metrics (8):** Character length, word count, line count, uppercase ratio, digit ratio, punctuation density, average word length, and Type-Token Ratio (TTR lexical diversity).
- **Domain Keyword Densities (5):** Normalized frequencies of campus-specific vocabulary:
  - Academics: *course, syllabus, exam, semester, grade, credit*
  - Admissions: *admission, jee, gate, ccmt, cut-off, eligibility*
  - Administration: *director, registrar, tender, circular, order*
  - Campus Life: *hostel, mess, sports, medical, club, fest*
  - Research: *research, publication, project, journal, patent*
- **Statistical TF-IDF Salience (60):** Top unigram and bigram TF-IDF representations weighted by statistical document frequency.
- **Target Label (1):** Ground truth categorical classification ($y \in \{0, 1, 2, 3, 4\}$).

---

## 🏆 Model Benchmarks & Experimental Results

All models were evaluated on a stratified 80/20 train/test split with 5-fold cross-validation:

| Model Architecture | Test Accuracy | 5-Fold CV Accuracy | Macro F1-Score | Execution Latency |
|:---|:---:|:---:|:---:|:---:|
| **Ensemble: Gradient Boosting** | **92.98%** | 91.08% | **0.929** | 240 ms |
| **Ensemble: Soft Voting Classifier** | **91.85%** | **93.26%** | **0.918** | 120 ms |
| **Ensemble: Bagging Classifier** | **91.57%** | 90.94% | 0.915 | 185 ms |
| **K-Nearest Neighbors ($K=5$)** | **91.29%** | 90.87% | 0.912 | 15 ms |
| **Logistic Regression (Multinomial L2)** | **91.01%** | 92.06% | 0.910 | 8 ms |
| **Support Vector Machine (RBF Kernel)** | **90.73%** | 90.80% | 0.907 | 28 ms |
| **Support Vector Machine (Linear Kernel)** | **90.45%** | 90.31% | 0.904 | 14 ms |
| **Random Forest (100 Trees)** | **89.89%** | 90.87% | 0.898 | 65 ms |
| **Decision Tree (CART, Gini)** | **89.33%** | 86.24% | 0.893 | 6 ms |

### Visual Diagnostic Artifacts
- **Decision Tree Architecture Visualization:** [`results/classification/decision_tree_visualization.png`](results/classification/decision_tree_visualization.png)
- **2D PCA K-Map:** [`results/clustering/kmap_pca_clusters.png`](results/clustering/kmap_pca_clusters.png)
- **Elbow & Silhouette Analysis:** [`results/clustering/kmeans_elbow_silhouette.png`](results/clustering/kmeans_elbow_silhouette.png)
- **Model Comparison Bar Chart:** [`results/classification/model_comparison_barchart.png`](results/classification/model_comparison_barchart.png)
- **Feature Importance:** [`results/classification/feature_importance.png`](results/classification/feature_importance.png)
- **KNN K-Parameter Sweep:** [`results/classification/knn_k_sweep.png`](results/classification/knn_k_sweep.png)
- **Confusion Matrices (10 Heatmaps):** [`results/confusion_matrices/`](results/confusion_matrices/)
- **10-Stage Pipeline Flowcharts:** [`results/flowcharts/`](results/flowcharts/)
- **Benchmarking Metrics & Experiments:** [`results/metrics/`](results/metrics/)

---

## ⚠️ Corpus Scarcity & Underfitting Analysis

A key empirical finding of this project is the impact of training data boundaries:
1. **Source Boundary Restriction:** The model was trained strictly on 1,780 extracted passages crawled from public web pages at `iiitm.ac.in`.
2. **Missing Grassroots Student Knowledge:** Official college websites thoroughly document administrative statutes, course titles, and faculty directories, but contain virtually zero information on:
   - Daily hostel mess menus, meal timing variations, and mess committee grievance procedures;
   - Unofficial student club recruitment schedules, auditions, and hackathons;
   - Sports equipment checkout timings, gym protocols, and music room access;
   - Practical student survival tips, book recommendations, and local transportation.
3. **Localized Underfitting:** Because niche operational categories have sparse representation in the public web text, statistical models exhibit mild **underfitting** in these specific sub-domains. When a student enters a colloquial query (e.g. *"What are BH-1 mess dinner timings tonight?"*), the lack of corresponding training data causes lower prediction confidence and triggers fallback retrieval.

---

## 🔮 Future Perspectives & Scalability Roadmap

### 1. Crowdsourced Knowledge Acquisition via Google Forms & Collaborative Docs
To eliminate underfitting and continuously capture real-world student vernacular:
- **Digital Intake Forms:** Standardized Google Forms and shared Google Docs will be distributed across student hostel committees, clubs, and student welfare councils.
- **Grassroots Q&A Ingestion:** Capturing colloquial student phrasing, campus slang (e.g., *"SAC"* for Sports Complex, *"LT"* for Lecture Theater), and informal FAQs that never appear in official gazettes.
- **Automated Ingestion Script:** A scheduled cron ingestion pipeline reads submitted responses via the Google Sheets/Docs API, sanitizes entries using `cleaner.py`, extracts features, and automatically retrains the classification boundaries.

### 2. Universal Multi-Campus Portability
Sputnik's underlying machine learning pipeline is domain-agnostic:
- **Any College or University:** Deployable to IITs, NITs, central universities, and autonomous engineering colleges by changing the root crawling seed URL and domain whitelist.
- **Schools & Corporate Campuses:** Applicable to secondary schools and corporate research centers by re-parameterizing the physical landmark adjacency graph (`campus_graph.py`).

### 3. Commercialization & SaaS Web Integration
Because Sputnik relies on classical statistical machine learning and graph algorithms, it has **zero GPU dependency** and **zero recurring API fees**:
- **Sub-millisecond Latency:** Inference completes in $<1.2$ ms on standard commodity CPUs with an active RAM footprint under 60 MB.
- **RESTful Microservice:** Containerized FastAPI microservice delivering JSON endpoints for intent routing, passage retrieval, and shortest-path walking directions.
- **Embeddable Web Widget:** Can be packaged as a lightweight JavaScript widget embeddable into any college portal or student ERP via a single script tag:
  ```html
  <script src="https://cdn.sputnik.edu/widget.js" data-campus="iiitm" data-theme="academic-dark"></script>
  ```

---

## 🤖 Campus Companion Chatbot Engine

### Launch Interactive Terminal Chatbot:
```bash
# Using calibrated Logistic Regression routing:
python -m src.sputnik.chatbot.cli

# Using Support Vector Machine (SVM) routing:
python -m src.sputnik.chatbot.cli --use-svm
```

### Example Interaction:
```text
Sputnik > What are the hostel rules and dining mess facilities?
======================================================================
[Classified Domain: Campus Life | Model Confidence: 99.4%]

Hostel facilities at ABV-IIITM include dedicated residential blocks for 
boys and girls with 24x7 security, LAN/Wi-Fi, and mess facilities.

Verified Sources:
- https://www.iiitm.ac.in/campus
======================================================================
```

---

## 📁 Repository Structure

```text
sputnik/
├── api.py                          # FastAPI RESTful microservice backend
├── start_api.sh                    # Automated backend launcher script with environment detection
├── data/                           # Data directory (curated interim, processed & resources versioned)
│   ├── raw/                        # Scraped HTML raw payloads, PDFs, and extraction manifests (structure tracked via .gitkeep)
│   ├── interim/                    # Normalized interim document passages, extracted tables, and corpus
│   ├── processed/                  # Formatted tabular feature matrices (20,463 rows × 76 cols)
│   ├── resources/                  # Geodetic OpenStreetMap vector data and Tesseract OCR model
│   └── archive/                    # Historical crawl backup directory (structure tracked via .gitkeep)
├── notebooks/
│   └── sputnik_machine_learning_pipeline.ipynb # Executed interactive 24-cell pipeline
├── report/
│   ├── main.tex                    # Master academic LaTeX monograph (35 pages)
│   ├── report.pdf                  # Compiled high-resolution PDF monograph (35 pages)
│   ├── assets/                     # 300 DPI publication flowcharts and topologies
│   ├── frontmatter/                # Title page with IIITM emblem, abstract, TOC
│   ├── chapters/                   # 10 modular chapters (Intro, Crawling, Models, Navigation, Future...)
│   ├── appendices/                 # Python code listings appendix
│   └── tables/                     # Fixed-width LaTeX benchmark & failure analysis tables
├── results/
│   ├── classification/             # Model comparison bar chart, feature importance, KNN sweep, decision tree
│   ├── clustering/                 # 2D PCA K-Map semantic manifold & Elbow/Silhouette optimization
│   ├── confusion_matrices/         # 10 Normalized confusion matrix heatmaps
│   ├── flowcharts/                 # 10 Publication-grade pipeline and architectural flowcharts
│   └── metrics/                    # CSV benchmark scores and experiment summary JSON
├── scripts/
│   ├── rebuild_pipeline.py         # Master Pipeline CLI Orchestrator (end-to-end execution)
│   ├── rename_pdfs_and_clean_text.py # PDF slug renaming & text noise stripper
│   └── extract_pdf_texts_and_tables.py # Multi-threaded PDF body text & tabular CSV extractor
├── src/sputnik/
│   ├── chatbot/                    # Chatbot engine, query classifier, retriever, CLI
│   ├── navigation/                 # 160-acre campus graph & Dijkstra shortest path routing
│   ├── rag/                        # Vector space document store & grounded answer pipeline
│   ├── ml/                         # Supervised training, K-Means clustering, flowchart scripts
│   ├── preprocessing/              # HTML cleaner, deduplicator & feature extractor
│   └── scraper/                    # Polite crawler, URL normalizer & domain config
└── tests/
    ├── test_ml_pipeline.py         # 9 automated tests for ML pipeline, router, and RAG
    ├── test_scraper.py             # 10 automated tests for URL normalization & crawler safety
    └── test_text_and_pdf_cleaning.py # 6 automated tests for text cleaning & PDF manifest
```

---

## 🚀 Getting Started

### 1. Environment Setup
```bash
# Clone the repository
git clone https://github.com/Dharmendra-05/Sputnik.git
cd Sputnik

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install required dependencies
pip install -r requirements.txt
```

### 2. Run Data Processing & Document Extraction
```bash
# Step 1: Normalize cryptic PDF filenames and strip raw text noise
python scripts/rename_pdfs_and_clean_text.py

# Step 2: Multi-threaded text and structured table extraction from PDFs
python scripts/extract_pdf_texts_and_tables.py

# Step 3: Run HTML boilerplate cleaner & feature extractor
python src/sputnik/preprocessing/cleaner.py
python src/sputnik/preprocessing/feature_extractor.py

# Step 4: Train all 10 models, compute PCA K-Map, and generate plots
python src/sputnik/ml/train_models.py
```

### 3. Run the Test Suite
```bash
# Run the complete test suite (25 unit tests, 100% pass rate):
pytest tests/ -v
```

### 4. Launch the FastAPI REST Service
```bash
# Start backend locally at http://0.0.0.0:8000
./start_api.sh
```

#### Cloud Deployment (Render / Railway / Docker)
Sputnik includes turnkey cloud deployment specifications for zero-downtime microservices:
- **Render.com (Free Tier)**: Preconfigured via [`render.yaml`](render.yaml) (`uvicorn api:app --host 0.0.0.0 --port $PORT`).
- **Railway / Heroku**: Preconfigured via [`Procfile`](Procfile).
- **Containerized**: Production multi-stage [`Dockerfile`](Dockerfile).
- **Active Live Backend**: [`https://sputnik-r2wc.onrender.com`](https://sputnik-r2wc.onrender.com) (Health: `/api/health`, Swagger: `/docs`).
- **Web Companion Interface**: Powers the React 19 web application hosted at [Sputnik — The Companion](https://github.com/Dharmendra-05/Sputnik-The-Companion). See [`DEPLOYMENT.md`](DEPLOYMENT.md) for full instructions.

### 5. Compile the Academic Report
```bash
# Using tectonic:
tectonic report/main.tex --outdir report
```

---

## 📜 License & Academic Integrity
This repository is developed for academic evaluation under ABV-IIITM Gwalior course **ES514: Machine Learning Techniques**. All rights reserved.
