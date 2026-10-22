# Sputnik 🛰️
> Statistical Machine Learning Pipeline & Grounded Campus Knowledge Retrieval System for ABV-IIITM Gwalior.

Sputnik is a classical machine learning and statistical information retrieval system designed to classify, cluster, and retrieve domain-specific campus intelligence for Atal Bihari Vajpayee Indian Institute of Information Technology and Management (ABV-IIITM) Gwalior. The system categorizes campus queries into five operational domains, discovers latent semantic thematic clusters, and serves grounded answers cited directly from official university records.

Developed as a semester project for **ES514 Machine Learning Techniques**.

---

## 👥 Authors & Academic Context
- **Investigators:** Dharmendra Pradhan · Ajay Choudhary · Srinjan Sanyal
- **Mentor:** Dr. Yashwant Singh Patel
- **Institution:** ABV-IIITM Gwalior | ES514 Machine Learning Techniques
- **Academic Monograph:** Compiled 34-page LaTeX technical report with official ABV-IIITM emblem available at [`report/report.pdf`](report/report.pdf)

---

## 🎯 System Objectives & Problem Formulation

1. **Campus Domain Intent Classification:** Automatically route natural language queries and campus documents into 5 discrete functional classes:
   - `0: Academics` (curriculum, examinations, grading, grading schemes, academic calendar)
   - `1: Admissions` (JEE Main, GATE CCMT, CAT/CMAT, seat matrices, reservation policies)
   - `2: Administration` (Board of Governors, Director's office, registrar, RTI, tenders)
   - `3: Campus Life` (hostels, dining mess, sports complex, cultural festivals, medical center)
   - `4: Research` (doctoral thesis regulations, funded grants, sponsored R&D, patents)
2. **Unsupervised Semantic Topology & K-Map:** Partition unstructured college documentation into coherent thematic clusters using K-Means ($K=5$) and project high-dimensional feature spaces onto a 2D Principal Component Analysis (PCA) K-Map.
3. **Grounded Campus Knowledge Chatbot:** Answer queries via classical Vector Space TF-IDF cosine similarity search constrained within predicted clusters, citing verified `iiitm.ac.in` URLs to eliminate unverified claims.

---

## 📊 Data Pipeline & Crawl Failure Analysis

The raw data was collected by crawling official ABV-IIITM Gwalior web portals. Out of **2,324 targeted URLs**, **1,393 were successfully retrieved**, while **931 requests failed or were filtered**:

| Root Cause Category | URLs Affected | Percentage | Underlying Technical Explanation |
|:---|:---:|:---:|:---|
| **Empty Dynamic HTML DOM** | 606 | 65.1% | Client-side JavaScript rendering frameworks where the server response returns HTTP 200/404 with an empty root shell (`<div id="root"></div>`) or 0 text characters prior to dynamic DOM hydration. |
| **Legacy Subdomain Socket Timeouts** | 218 | 23.4% | TCP connection failures and timeouts originating from decommissioned legacy campus hosts (`old.iiitm.ac.in`, `intranet.iiitm.ac.in`). |
| **Non-Text Binary Payloads** | 107 | 11.5% | PDF/DOCX attachments and image assets bypassed during textual web extraction. |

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

## 🤖 Campus Companion Chatbot Engine

The companion chatbot coordinates query classification and cluster-directed retrieval:
```
Student Query ────────► Feature Extractor (76 features)
                             │
                             ▼
                    SVM / Logistic Classifier ───► Predicted Domain & Confidence
                             │
                             ▼
                    TF-IDF Knowledge Retriever ──► Cosine Similarity Top Excerpts
                             │
                             ▼
                    Answer Assembly & Official Source Citations
```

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
│   ├── raw/                       # Scraped HTML raw payloads and crawl logs
│   ├── interim/cleaned_corpus.json # 1,780 cleaned, deduplicated document passages
│   └── processed/sputnik_ml_dataset.csv # 1,780 rows x 76 features tabular dataset
├── notebooks/
│   └── sputnik_machine_learning_pipeline.ipynb # Pre-rendered, executed 24-cell pipeline
├── report/
│   ├── main.tex                   # Master academic LaTeX monograph (34 pages)
│   ├── report.pdf                 # Compiled high-resolution PDF monograph (34 pages)
│   ├── frontmatter/               # Title page with IIITM emblem, abstract, TOC
│   ├── chapters/                  # 10 modular chapters (Intro, Crawling, Models, Navigation...)
│   ├── appendices/                # Python code listings appendix
│   └── tables/                    # Fixed-width LaTeX benchmark & failure analysis tables
├── results/
│   ├── model_benchmark_comparison.csv # Comprehensive test and 5-fold CV metrics
│   ├── decision_tree_visualization.png # Interpretable decision hierarchy tree
│   ├── kmap_pca_clusters.png      # 2D PCA K-Map visualization
│   ├── kmeans_elbow_silhouette.png # Cluster validation metrics
│   ├── model_comparison_barchart.png
│   ├── feature_importance.png
│   ├── knn_k_sweep.png
│   └── confusion_matrices/        # Normalized confusion matrix heatmaps
├── src/sputnik/
│   ├── chatbot/                   # Chatbot engine, query classifier, retriever, CLI
│   ├── navigation/                # 160-acre campus graph & Dijkstra shortest path routing
│   ├── rag/                       # Vector space document store & grounded answer pipeline
│   ├── ml/                        # Supervised training & K-Means clustering scripts
│   ├── preprocessing/             # HTML cleaner, deduplicator & feature extractor
│   └── scraper/                   # Crawl orchestration scripts
└── tests/
    └── test_ml_pipeline.py        # 100% automated pytest suite (9 passed)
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