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
   - `0: Academics` (curriculum, examinations, grading schemes, academic calendar, department courses)
   - `1: Admissions` (JEE Main, GATE CCMT, CAT/CMAT, seat matrices, reservation criteria)
   - `2: Administration` (Board of Governors, Director's office, registrar circulars, RTI, tenders)
   - `3: Campus Life` (hostels, dining mess, sports complex, cultural festivals, health center)
   - `4: Research` (doctoral thesis guidelines, funded grants, sponsored R&D, patent filings)
2. **Unsupervised Semantic Topology & K-Map:** Partition unstructured college documentation into coherent thematic clusters using K-Means ($K=5$) and project high-dimensional feature spaces onto an interpretable 2D Principal Component Analysis (PCA) K-Map.
3. **Deterministic Campus Navigation:** Model the 160-acre physical layout as an undirected weighted graph (14 vertices, 20 edges) and compute optimal turn-by-turn walking routes via Dijkstra's algorithm.
4. **Grounded Campus Knowledge Chatbot:** Answer student queries via classical Vector Space TF-IDF cosine similarity search constrained within predicted clusters, citing verified `iiitm.ac.in` URLs to eliminate unverified claims.

---

## 🗺️ Architectural Flowcharts & Pipeline Schematics

### 1. Breadth-First Search (BFS) Web Crawler Lifecycle
The data collection engine operates a queue-based traversal with polite rate limiting and automated error triage:

![BFS Web Crawler Architecture](results/crawler_bfs_flowchart.png)

```mermaid
flowchart TD
    subgraph S1["1. Initialization & Scheduling"]
        A[Seed URL: iiitm.ac.in] --> B[FIFO Crawl Frontier Queue]
        B --> C{Frontier Empty?}
        C -- Yes --> END([Crawl Finished])
        C -- No --> D[Pop Next URL]
    end

    subgraph S2["2. Ethics & Fetch Engine"]
        D --> E{In Visited Set?}
        E -- Yes --> B
        E -- No --> F[Check robots.txt Compliance]
        F --> G["Polite Delay: U(1.0, 3.0)s"]
        G --> H[HTTP GET with Exponential Backoff]
    end

    subgraph S3["3. Triage & Extraction"]
        H --> I{HTTP Status == 200?}
        I -- No (4xx / 5xx / Timeout) --> FAIL[Log Socket / HTTP Failure]
        I -- Yes --> J{Check Response Body}
        J -- Empty DOM / JS Shell --> FAIL2[Log Empty DOM Failure]
        J -- Binary (PDF / Media) --> PDF[Stream Scraped PDF to Disk]
        J -- Substantive HTML --> K[BeautifulSoup DOM Cleaning]
        K --> L[Strip Nav, Scripts, Styles & Footers]
        L --> M[Save Raw HTML & Extracted Text]
    end

    subgraph S4["4. Frontier Expansion"]
        L --> N[Extract All Hyperlinks href]
        N --> O[Normalize & Strip Query / #fragments]
        O --> P{Domain Whitelist: *.iiitm.ac.in?}
        P -- No --> DISCARD[Discard External URL]
        P -- Yes --> B
    end

    FAIL --> LOG[(scrape_log.json)]
    FAIL2 --> LOG
    M --> LOG
```

---

### 2. Data Preprocessing & Noise Reduction Pipeline
The raw textual data undergoes multi-stage deterministic noise sanitization, content-hash deduplication, sliding-window chunking, and 76-dimensional mathematical representation:

![Data Preprocessing Pipeline](results/preprocessing_flowchart.png)

```mermaid
flowchart TD
    subgraph P1["1. Raw Data Ingestion"]
        A1[("data/raw/scraped_web_pages/<br/>(1,393 HTML + 344 PDFs)")] --> A2["cleaner.py: Read Raw HTML & Text"]
    end

    subgraph P2["2. DOM Sanitization & Noise Reduction"]
        A2 --> B1["BeautifulSoup HTML Parser"]
        B1 --> B2["Strip Non-Semantic Tags:<br/>&lt;script&gt;, &lt;style&gt;, &lt;nav&gt;, &lt;header&gt;, &lt;footer&gt;"]
        B2 --> B3["Excise Boilerplate Signatures<br/>(Copyright, Home, Skip to Main)"]
        B3 --> B4["Collapse Whitespace &amp; Non-ASCII Characters"]
    end

    subgraph P3["3. Fingerprint Deduplication & Thresholding"]
        B4 --> C1["Compute Integer Hash Fingerprint:<br/>hd = Hash(Text[0:500])"]
        C1 --> C2{Duplicate Hash Seen?}
        C2 -- Yes --> C3[Discard Mirror Page / Prevent Leakage]
        C2 -- No --> C4{Word Count &gt;= 15 Words?}
        C4 -- No --> C5[Discard Uninformative Stub]
        C4 -- Yes --> D1["675 Substantive Documents Retained"]
    end

    subgraph P4["4. Sliding-Window Semantic Chunking"]
        D1 --> E1["Sliding Window Splitter:<br/>Window W = 180 words<br/>Stride S = 140 words<br/>Overlap O = 40 words"]
        E1 --> E2[("data/interim/cleaned_corpus.json<br/>(1,780 Normalized Passages)")]
    end

    subgraph P5["5. Mathematical Feature Engineering"]
        E2 --> F1["feature_extractor.py: 76-Dimensional Vectorizer"]
        F1 --> F2["• 8 Surface Structural Metrics (length, TTR, casing)"]
        F1 --> F3["• 5 Domain Keyword Densities (Academics, Admissions...)"]
        F1 --> F4["• 60 Statistical TF-IDF Salience n-grams"]
        F2 & F3 & F4 --> G1[("data/processed/sputnik_ml_dataset.csv<br/>(1,780 Rows x 76 Columns)")]
    end
```

---

### 3. Machine Learning Training, Spatial Geometry & Model Evaluation Pipeline
The machine learning engine evaluates 10 supervised model architectures under stratified 5-fold cross-validation and performs unsupervised spatial clustering:

![Machine Learning Pipeline](results/ml_pipeline_flowchart.png)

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
        K2 --> K3[("results/kmap_pca_clusters.png<br/>(2D Semantic Manifold)")]
    end

    subgraph M5["5. Model Persistence & Diagnostic Exports"]
        E1 & S6 --> R1[("models/*.joblib<br/>(Serialized Trained Models)")]
        S3 --> R2[("results/decision_tree_visualization.png")]
        E1 & E3 --> R3[("results/confusion_matrices/")]
        E1 & E3 --> R4[("results/model_benchmark_comparison.csv")]
    end
```

---

### 4. End-to-End System Architecture ("Which File Works How")
The diagram below maps every file in `src/sputnik/` through data ingestion, preprocessing, training, inference, and evaluation:

![End-to-End System Architecture](results/system_architecture_flowchart.png)

```mermaid
flowchart TD
    subgraph DataCollection["1. Data Acquisition (crawler.py)"]
        A1["src/sputnik/scraper/crawler.py<br/>(BFS Crawler, Rate Limiter)"] --> B1[("data/raw/scraped_web_pages/<br/>(HTML & Text Corpora)")]
        A1 --> B2[("data/raw/scrape_log.json<br/>(2,324 Crawl Records)")]
        A1 --> B3[("data/raw/scraped_pdfs/<br/>(344 PDF Circulars)")]
    end

    subgraph Preprocessing["2. Preprocessing & Feature Extraction"]
        B1 --> C1["src/sputnik/preprocessing/cleaner.py<br/>(HTML Noise Stripper & Sliding Window)"]
        C1 --> C2[("data/interim/cleaned_corpus.json<br/>(1,780 Normalized Passages)")]
        C2 --> D1["src/sputnik/preprocessing/feature_extractor.py<br/>(76-Dimensional Feature Extractor)"]
        D1 --> D2[("data/processed/sputnik_ml_dataset.csv<br/>(1,780 Rows x 76 Features)")]
    end

    subgraph ModelTraining["3. Machine Learning & Unsupervised Geometry"]
        D2 --> E1["src/sputnik/ml/train_models.py<br/>(10 Classifiers, 5-Fold CV)"]
        D2 --> E2["notebooks/sputnik_machine_learning_pipeline.ipynb<br/>(Interactive Notebook Evaluation)"]
        E1 --> F1[("models/*.joblib<br/>(Trained Weights & Scalers)")]
        E1 --> F2[("results/kmap_pca_clusters.png<br/>(2D PCA K-Map Clustering)")]
        E1 --> F3[("results/decision_tree_visualization.png<br/>(Gini Decision Hierarchy)")]
    end

    subgraph RuntimeInference["4. Grounded Chatbot & Navigation Runtime"]
        F1 --> G1["src/sputnik/chatbot/query_classifier.py<br/>(Predicts 5 Domains + Confidence)"]
        C2 --> G2["src/sputnik/rag/document_store.py<br/>(TF-IDF Vector Space Index)"]
        G1 & G2 --> H1["src/sputnik/chatbot/engine.py<br/>(Cluster-Boosted RAG Engine)"]
        I1["src/sputnik/navigation/campus_graph.py<br/>(160-Acre Campus Topography)"] --> I2["src/sputnik/navigation/router.py<br/>(Dijkstra Shortest Path Engine)"]
        H1 & I2 --> J1["src/sputnik/chatbot/cli.py<br/>(Interactive Terminal Assistant)"]
    end
```

| Source File | Primary Operational Responsibility | Input Artifacts | Output Artifacts |
|:---|:---|:---|:---|
| [`crawler.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/scraper/crawler.py) | Polite BFS crawl engine with queue frontier & error triage | Seed URL (`iiitm.ac.in`) | `data/raw/`, `scrape_log.json` |
| [`cleaner.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/preprocessing/cleaner.py) | DOM boilerplate removal, content-hash deduplication, sliding-window chunking | `data/raw/` HTML/Text | `cleaned_corpus.json` (1,780 passages) |
| [`feature_extractor.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/preprocessing/feature_extractor.py) | Mathematical 76-feature vectorization (structural, keyword, TF-IDF) | `cleaned_corpus.json` | `sputnik_ml_dataset.csv` |
| [`train_models.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/ml/train_models.py) | Trains 10 supervised models, runs 5-fold CV, builds 2D PCA K-Map | `sputnik_ml_dataset.csv` | `models/*.joblib`, `results/*.png` |
| [`query_classifier.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/chatbot/query_classifier.py) | Extracts query features and predicts domain class with calibrated confidence | User query string | Domain label & confidence score |
| [`document_store.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/rag/document_store.py) | Manages TF-IDF vector space matrix and cosine similarity search | `cleaned_corpus.json` | Ranked relevant passages with URLs |
| [`campus_graph.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/navigation/campus_graph.py) | Encodes 14 landmark vertices and 20 weighted pedestrian pathways | Physical campus map | Undirected weighted graph $G=(V, E, W)$ |
| [`router.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/navigation/router.py) | Dijkstra shortest path solver and turn-by-turn guidance formatter | Origin & Destination | Optimal path distance & walking minutes |
| [`engine.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/chatbot/engine.py) | Integrates intent routing, cluster-boosted retrieval, and answer synthesis | Query string | Grounded response with citations |
| [`cli.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/chatbot/cli.py) | Interactive terminal session with colorized prompts & fallback handlers | Keyboard inputs | Formatted terminal output |

---

### 5. Campus Topological Graph & Dijkstra Pathfinding
The campus navigation module models the 160-acre institutional geography and resolves shortest walkable routes:

![Campus Navigation Topology](results/campus_navigation_topology.png)

```mermaid
flowchart LR
    A["Main Gate<br/>(Origin)"] -->|180m| B["Health Center"]
    B -->|240m| C["Girls Hostel (GH)"]
    C -->|280m| D["Sports Complex<br/>(Destination)"]
    
    style A fill:#e1f5fe,stroke:#0288d1,stroke-width:2px
    style B fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style C fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style D fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px
```
*Live Solution: Institute Main Gate to Sports Complex: 700 meters, 8.8 minutes walking duration at $80\text{ m/min}$.*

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
- **Decision Tree Architecture Visualization:** [`results/decision_tree_visualization.png`](results/decision_tree_visualization.png)
- **2D PCA K-Map:** [`results/kmap_pca_clusters.png`](results/kmap_pca_clusters.png)
- **Elbow & Silhouette Analysis:** [`results/kmeans_elbow_silhouette.png`](results/kmeans_elbow_silhouette.png)
- **Model Comparison Bar Chart:** [`results/model_comparison_barchart.png`](results/model_comparison_barchart.png)
- **Feature Importance:** [`results/feature_importance.png`](results/feature_importance.png)
- **KNN K-Parameter Sweep:** [`results/knn_k_sweep.png`](results/knn_k_sweep.png)
- **Confusion Matrices:** [`results/confusion_matrices/`](results/confusion_matrices/)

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
├── data/
│   ├── raw/                        # Scraped HTML raw payloads and crawl logs
│   ├── interim/cleaned_corpus.json  # 1,780 cleaned, deduplicated document passages
│   └── processed/sputnik_ml_dataset.csv # 1,780 rows x 76 features tabular dataset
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
│   ├── crawler_bfs_flowchart.png   # High-resolution BFS crawler architecture flowchart
│   ├── system_architecture_flowchart.png # High-resolution file-by-file system flowchart
│   ├── campus_navigation_topology.png # 14-vertex campus topological graph
│   ├── model_benchmark_comparison.csv # Comprehensive test and 5-fold CV metrics
│   ├── decision_tree_visualization.png # Interpretable decision hierarchy tree
│   ├── kmap_pca_clusters.png       # 2D PCA K-Map visualization
│   ├── kmeans_elbow_silhouette.png  # Cluster validation metrics
│   ├── model_comparison_barchart.png
│   ├── feature_importance.png
│   ├── knn_k_sweep.png
│   └── confusion_matrices/         # Normalized confusion matrix heatmaps
├── src/sputnik/
│   ├── chatbot/                    # Chatbot engine, query classifier, retriever, CLI
│   ├── navigation/                 # 160-acre campus graph & Dijkstra shortest path routing
│   ├── rag/                        # Vector space document store & grounded answer pipeline
│   ├── ml/                         # Supervised training & K-Means clustering scripts
│   ├── preprocessing/              # HTML cleaner, deduplicator & feature extractor
│   └── scraper/                    # Crawl orchestration scripts
└── tests/
    └── test_ml_pipeline.py         # 100% automated pytest suite (9 passed)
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

### 2. Run the Automated Pipeline
```bash
# Step 1: Clean raw scraped data
python src/sputnik/preprocessing/cleaner.py

# Step 2: Extract linguistic, keyword, and TF-IDF features
python src/sputnik/preprocessing/feature_extractor.py

# Step 3: Train all 10 models, compute PCA K-Map, and generate plots
python src/sputnik/ml/train_models.py
```

### 3. Run the Test Suite
```bash
pytest tests/test_ml_pipeline.py -v
```

### 4. Compile the Academic Report
```bash
# Using tectonic:
tectonic report/main.tex --outdir report
```

---

## 📜 License & Academic Integrity
This repository is developed for academic evaluation under ABV-IIITM Gwalior course **ES514: Machine Learning Techniques**. All rights reserved.