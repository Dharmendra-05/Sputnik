# Sputnik 🛰️
> AI-powered campus companion for ABV-IIITM Gwalior students and faculty.

Sputnik answers questions about the campus — locations, events, rules, and more — using verified college data instead of guessing. Built as a 1st semester ML project (ES514).

---

## What it does
- Chat interface to ask anything about IIITM Gwalior
- Campus navigation — hostels, departments, cafeterias, sports complex
- Event and notice awareness from the college website
- Grounded answers using RAG (no hallucination)

## Team
Dharmendra Pradhan · Ajay Choudhary · Srinjan Sanyal

**Mentor:** Dr. Yashwant Singh Patel  
**Institution:** ABV-IIITM Gwalior | ES514 Machine Learning Techniques

---

## Project Structure

```text
sputnik/
├── data/                       # Data pipeline storage
│   ├── raw/                    # Scraped HTML, PDFs, hostel & campus raw data
│   ├── interim/                # Cleaned, deduplicated, and normalized text
│   ├── processed/              # Vector store indices & 100 Q&A benchmark evaluation set
│   └── archive/                # Backups and historical datasets
├── docs/                       # Technical documentation & project context
│   └── sputnik-project-context.md # Master context, ML pipeline specs & experiment plan
├── models/                     # Trained model checkpoints & LoRA adapter weights
├── notebooks/                  # Jupyter notebooks for EDA, embedding benchmarks & PCA
├── results/                    # Metric logs, experiment tables, and evaluation reports
├── src/sputnik/                # Core Python source package
│   ├── chatbot/                # Query routing, LoRA fine-tuning & LLM inference engine
│   ├── navigation/             # Campus location graph & pathfinding algorithms
│   ├── preprocessing/          # Data cleaning, deduplication & chunking pipeline
│   ├── rag/                    # Sentence embeddings & FAISS vector store retrieval
│   └── scraper/                # Web scraping scripts for IIITM website & PDFs
├── assets/                     # Campus maps, UI mockups, and visual assets
└── tests/                      # Unit and integration tests
```


## Tech Stack
- **ML:** Python, Hugging Face Transformers, sentence-transformers, FAISS
- **Fine-tuning:** LoRA via Unsloth on Google Colab
- **Inference:** Ollama (local), Groq / HF Inference API (cloud fallback)
- **Web:** React, OpenStreetMap, Vercel
- **Scraping:** BeautifulSoup / Scrapy

## Status
✅ **Phase 1 & 2 Complete — Data Cleaning, Feature Engineering & Machine Learning Pipeline**:
- **Dataset Built**: 1,780 curated samples across 5 campus domains, 76 engineered features (`data/processed/sputnik_ml_dataset.csv`).
- **Unsupervised Learning & K-Map**: K-Means clustering ($K=5$) with 2D PCA K-Map visualization (`results/kmap_pca_clusters.png`) and Elbow/Silhouette analysis.
- **Supervised Models Trained & Benchmarked**:
  - 🥇 **Ensemble (Gradient Boosting)**: **92.98% Accuracy** (CV: 91.08%)
  - 🥈 **Ensemble (Voting Soft)**: **91.85% Accuracy** (CV: 93.26%)
  - 🥉 **Ensemble (Bagging)**: **91.57% Accuracy** (CV: 90.94%)
  - **KNN (K=5)**: **91.29% Accuracy** (CV: 90.87%)
  - **Logistic Regression**: **91.01% Accuracy** (CV: 92.06%)
  - **Random Forest**: **89.89% Accuracy** (CV: 90.87%)
  - **Decision Tree**: **89.33% Accuracy** (CV: 86.24%)
- **Diagnostic Visuals**: Confusion matrices for all models saved in [`results/confusion_matrices/`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/results/confusion_matrices).
- **Interactive Jupyter Notebook**: Fully executed, self-documenting pipeline at [`notebooks/sputnik_machine_learning_pipeline.ipynb`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/notebooks/sputnik_machine_learning_pipeline.ipynb).
- **Test Suite**: 100% automated test coverage in [`tests/test_ml_pipeline.py`](file:///run/media/fartin/40881d36-c6fa-46cd-b3f8-a9a56e84378c/home/fartincat/Documents/D%20drive%20stuffs/Academic%20Projects/Machine%20Learning/Sputnik/tests/test_ml_pipeline.py).

*All code and results are publicly available. Academic use only.*