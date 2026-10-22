# Sputnik — Project Context Document
**ABV-IIITM Gwalior | ES514 Machine Learning Techniques | Sem 1 Masters Project**

---

## 1. Project Identity

| Field | Detail |
|---|---|
| **Name** | Sputnik (Спутник — Russian for "companion") |
| **Type** | AI Chatbot + Campus Navigation System |
| **Institution** | ABV-IIITM Gwalior |
| **Course** | ES514 – Machine Learning Techniques |
| **Mentor** | Dr. Yashwant Singh Patel (Department of Engineering Sciences) |
| **Team** | Dharmendra Pradhan · Ajay Choudhary · Srinjan Sanyal |
| **Documentation** | Overleaf (LaTeX) — every phase documented |
| **Version Control** | GitHub (public repo, all code + results) |
| **Hosting** | Free tier — GitHub Pages / Hugging Face Spaces / Vercel |

---

## 2. Problem Statement

Campus information at IIITM Gwalior is fragmented across:
- Multiple sub-pages of the official website
- PDF documents, notices, rulebooks
- Physical notice boards
- Word-of-mouth (especially harmful for new students)

General chatbots (ChatGPT etc.) hallucinate campus-specific answers with false confidence. Sputnik fixes this by grounding every answer in verified campus data using RAG (Retrieval-Augmented Generation).

---

## 3. Target Users

| User | Need |
|---|---|
| **New students (freshers)** | Navigation, hostel rules, what's where, starter-pack orientation |
| **Existing students** | Events, cafeteria status, quick Q&A from college website |
| **Professors** | Same Q&A access to campus info |
| **Testing phase** | Open to all (no login) |
| **Production** | College ID login only (to protect internal data) |

---

## 4. Core Features (Phase 1 Scope)

1. **Chat interface** — ask anything about IIITM Gwalior, get a grounded answer
2. **Campus location knowledge** — hostels, departments, cafeterias, sports complex, etc.
3. **Event awareness** — upcoming college events, scraped from website/calendar
4. **Website Q&A** — answers drawn from scraped + cleaned IIITM web content
5. **College ID login** — auth gate for production (open for testing)
6. **Mobile/web browser support**

**Phase 2 (future):** Live/real-time updates, student-submitted reports, unsafe road alerts

---

## 5. ML Pipeline (What You Must Build and Document)

This is the academic core of the project. Every step must be documented in Overleaf.

### 5.1 Data Collection
- **Web scraper** — crawl IIITM Gwalior website and all sub-pages
  - Use a semi-structured scraper (e.g., Scrapy or BeautifulSoup) so raw data is messy enough to practice cleaning
  - Tools to consider: Scrapy, BeautifulSoup4, Playwright (for JS-rendered pages)
- **Manual collection** — hostel rules, mess menus (you collect directly)
- **Campus map** — from a senior student or find online
- **Existing documents** — timetables, rulebooks, PDFs, FAQs
- **Location data** — GPS coordinates of key campus points, cross-checked with Google Maps
- **Evaluation set** — ~100 Q&A pairs with verified correct answers (for benchmarking)

### 5.2 Data Preprocessing & Cleaning
Map these directly to class concepts:

| Step | What You Do | Class Concept |
|---|---|---|
| **Deduplication** | Remove repeated paragraphs from scraping same page multiple times | Data cleaning |
| **Noise removal** | Strip HTML tags, nav menus, footers, cookie notices | Data preprocessing |
| **Normalization** | Lowercase, remove special chars, fix encoding | Data transformation |
| **Tokenization** | Split text into words/sentences | NLP basics |
| **Chunking** | Split documents into fixed-size overlapping chunks | Text segmentation |
| **Embedding** | Convert chunks to vectors using sentence-transformers | Feature extraction / dimensionality |

### 5.3 Data Transformation
- Convert raw scraped HTML → clean plain text
- Structure location data into a JSON/CSV format with fields: name, category, GPS, description
- Build a vector store (FAISS or ChromaDB) from text chunks

### 5.4 Model Training / Fine-tuning
- **Baseline:** RAG-only (no fine-tuning) — use an open-source LLM via Ollama
- **Fine-tuned model:** Use LoRA (via Unsloth) on a small open-source model
- **Cloud fallback:** Hugging Face Inference API or Groq (free tier)
- **GPU:** Google Colab (free) as the training environment

### 5.5 Evaluation
Map to class concepts:

| Metric | What It Measures | Class Concept |
|---|---|---|
| **Accuracy** | Correct answers on 100-Q eval set | Classification metrics |
| **Hallucination rate** | Answers not supported by source | Specificity / precision |
| **Retrieval precision** | Did RAG fetch the right chunks? | KNN / similarity |
| **Speed** | Response time per query | Efficiency trade-off |
| **Overfitting check** | Train vs val accuracy gap | Overfitting / underfitting |

---

## 6. Tech Stack

### ML & Data
| Tool | Purpose |
|---|---|
| Python | Everything |
| BeautifulSoup / Scrapy | Web scraping |
| Pandas / NumPy | Data cleaning, transformation |
| sentence-transformers | Generate embeddings (MiniLM, mpnet, bge-small) |
| FAISS / ChromaDB | Vector store for RAG retrieval |
| Hugging Face Transformers | Model loading and inference |
| Unsloth + LoRA | Efficient fine-tuning on free GPU |
| Ollama | Local model inference |
| Scikit-learn | PCA, KNN, evaluation metrics |
| Google Colab | Free GPU for training |

### Web & Maps
| Tool | Purpose |
|---|---|
| React | Frontend chat UI |
| OpenStreetMap | Campus map (free) |
| Google Maps API | GPS cross-checking |
| A* / Dijkstra | Path-finding on campus road graph |
| Vercel / HF Spaces | Free hosting |

### Documentation
| Tool | Purpose |
|---|---|
| Overleaf (LaTeX) | Full project report |
| GitHub | Code + version control + README |

---

## 7. Experiment Plan

These are the experiments you run and report in Overleaf:

| Experiment | What You Compare | Why It Matters Academically |
|---|---|---|
| **Embedding comparison** | MiniLM vs mpnet vs bge-small on retrieval quality | Feature extraction, similarity metrics |
| **Chunk size tuning** | Chunk size 256 vs 512 vs 1024 tokens | Data preprocessing decisions |
| **Model comparison** | RAG-only vs fine-tuned (Ollama) vs cloud (Groq/HF) on accuracy, hallucination, speed, cost | Training vs inference tradeoffs |
| **KNN in retrieval** | K=1 vs K=3 vs K=5 retrieved chunks on answer quality | KNN algorithm applied to NLP |
| **Overfitting analysis** | Training loss vs validation loss during fine-tuning | Overfitting / underfitting |
| **PCA for embeddings** | Visualise embedding clusters before/after cleaning | PCA, dimensionality reduction |
| **Classification** | Classify query type (location / event / general) to route to right tool | Classification, perceptron |

---

## 8. Data Sources

| Source | Type | Priority | How to Get |
|---|---|---|---|
| iiitmgwalior.ac.in + sub-pages | Web (HTML) | HIGH | Build scraper |
| College PDFs (rulebooks, timetables) | PDF | HIGH | Download manually |
| Campus map | Image / PDF | HIGH | Ask senior / search online |
| Location GPS coordinates | JSON | HIGH | Google Maps, manual survey |
| Hostel rules, mess menu | Text | MEDIUM | Collect manually / ask supervisor |
| Event calendar | Web | MEDIUM | Scrape calendar page |
| Student FAQs | Text | MEDIUM | Create ~100 Q&A pairs manually |

---

## 9. Team Roles (Suggested Split)

| Person | Primary Responsibility |
|---|---|
| **Dharmendra** | Data pipeline lead — scraping, cleaning, deduplication, chunking |
| **Ajay** | ML lead — embeddings, RAG pipeline, model fine-tuning, experiments |
| **Srinjan** | Web & integration lead — frontend, map, hosting, GitHub CI |

All three contribute to documentation on Overleaf and evaluation Q&A creation.

---

## 10. 6-Week Timeline

| Week | Goal | Key Deliverable |
|---|---|---|
| **W1** | Data collection | Scraper working, raw data collected, GitHub repo set up, website skeleton live |
| **W2** | Data cleaning + baseline | Clean dataset, 100 Q&A eval pairs, basic chatbot (no RAG), location DB populated |
| **W3** | RAG pipeline | RAG integrated, chunking done, vector store built, location markers on map |
| **W4** | Fine-tuning + experiments | LoRA fine-tune done on Colab, embedding comparison run, model comparison started |
| **W5** | Full evaluation + polish | All experiments complete, metrics documented, mobile-friendly UI deployed on Vercel |
| **W6** | User testing + report | 10+ student testers, bugs fixed, Overleaf report finalised, slides and demo ready |

---

## 11. What Must Go in the Overleaf Report

Each section maps to a class concept:

1. **Introduction** — problem, motivation, target users
2. **Dataset** — sources, scraping method, size (# documents, # tokens)
3. **Data Preprocessing** — pipeline diagram, cleaning steps, before/after examples
4. **Feature Engineering** — embedding choice, chunk strategy, why you chose it
5. **Model Architecture** — RAG diagram, fine-tuning setup (LoRA config)
6. **Experiments** — each experiment from Section 7 with tables and graphs
7. **Results & Analysis** — accuracy, hallucination rate, speed, overfitting curves
8. **Conclusion** — what worked, what didn't, future work (real-time updates)
9. **Appendix** — sample Q&A pairs, scraper code snippet, vector store config

---

## 12. Risks and Mitigations

| Risk | Impact | Fix |
|---|---|---|
| IIITM website blocks scraper | High — no data | Add polite delays, rotate user-agent, scrape in off-hours |
| Colab session times out during training | Medium — slow progress | Save checkpoints every N steps, use Colab Pro if needed (free tier first) |
| College ID auth is complex to build | Medium — delays login feature | Keep auth optional for testing; add in W5 only if time allows |
| Model hallucination is too high | High — bad product | Improve RAG retrieval first (chunk size, K value) before fine-tuning |
| Campus map not available digitally | Medium | Use OpenStreetMap + manually place markers |
| Team member unavailable | Medium | Document everything in GitHub issues; any member can pick up any task |

---

## 13. Honest Assessment of the Proposal

**What works well:**
- RAG is the right approach — avoids hallucination, no expensive training needed for the core product
- Scope is realistic for 6 weeks with 3 people
- Embedding comparison and chunk tuning directly demonstrate ML class concepts
- Free hosting strategy is sound

**What is weak / needs fixing:**
- The 3D Blender campus model is a huge time sink with low ML value — drop it from Phase 1 or treat it as a stretch goal
- "Unsafe road alerts from student reports" requires a moderation workflow — too complex for 6 weeks; push to Phase 2
- The evaluation set of 100 Q&A pairs must be built *before* you train, not after — otherwise you're grading your own exam
- LoRA fine-tuning is optional for the chatbot to work well — RAG alone may be enough for 6 weeks; fine-tuning is the stretch goal
- Overleaf documentation must happen weekly, not at the end — assign one person per week to write up what was done

---

*Last updated: October 2026 | Document maintained in Claude Project: Sputnik*
