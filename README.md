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
🚧 Week 1 — Setting up repo and data collection pipeline

---

*All code and results are publicly available. Academic use only.*