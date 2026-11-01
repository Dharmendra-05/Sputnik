# Sputnik — Implementation Plan
*Derived from full project interview + context. Last updated: October 2026.*

---

## Phase 0 — Repo Setup (Current, Week 1)

- [x] Create folder structure
- [ ] Create `.gitignore`
- [ ] Create `README.md`
- [ ] Create `LICENSE` (MIT)
- [ ] Create `.env.example`
- [ ] Create `requirements.txt`
- [ ] Create `pyproject.toml`
- [ ] `git init` + first commit
- [ ] Push to GitHub (public repo)
- [ ] Move `sputnik-project-context.md` → `docs/project-context.md`
- [ ] Open Overleaf project and create document structure

---

## Phase 1 — Data Collection (Week 1–2)

### 1.1 Web Scraper
- Build scraper for `iiitmgwalior.ac.in` and all sub-pages
- Tools: BeautifulSoup4 + Requests (start simple), upgrade to Scrapy if needed
- Save raw HTML to `data/raw/scraped_web_pages/`
- Never modify raw files after saving

### 1.2 PDF Collection
- Download all public PDFs (rulebooks, timetables, notices)
- Save to `data/raw/pdfs/`

### 1.3 Manual Data
- Hostel rules, mess menus — collect manually, save as `.txt` or `.json`
- Save to `data/raw/manual_data/`

### 1.4 Location Data
- List all key campus locations: hostels, departments, cafeterias, sports complex, etc.
- Add GPS coordinates (cross-check with Google Maps)
- Save as `data/raw/locations.csv`

### 1.5 Evaluation Set
- Write ~100 Q&A pairs with verified correct answers
- Do this NOW, before any model training
- Save as `data/raw/evaluation_questions.json`

---

## Phase 2 — Data Preprocessing & Cleaning (Week 2)

Steps (in order, each documented in Overleaf):

1. **HTML stripping** — remove tags, navbars, footers, cookie notices
2. **Encoding fix** — handle UTF-8 issues from scraped pages
3. **Deduplication** — detect and remove duplicate paragraphs/pages
4. **Normalization** — lowercase, remove special characters, fix whitespace
5. **PDF text extraction** — extract text from PDFs using `pdfplumber` or `PyMuPDF`
6. **Merging** — combine all cleaned sources into one unified dataset

Save outputs at each stage:
- After cleaning → `data/interim/cleaned_pages.json`
- After dedup → `data/interim/deduplicated_documents.json`
- After merging → `data/interim/merged_corpus.json`

---

## Phase 3 — Data Transformation & Chunking (Week 2–3)

1. **Chunking** — split documents into overlapping fixed-size chunks
   - Test chunk sizes: 256, 512, 1024 tokens
   - Save chunks → `data/processed/chunks.jsonl`
2. **Embedding** — convert chunks to vectors
   - Test: MiniLM vs mpnet vs bge-small
   - Save embeddings → `data/processed/embeddings/`
3. **Vector store** — index embeddings using FAISS or ChromaDB
4. **Location DB** — structured CSV/JSON of campus locations with GPS
   - Save → `data/processed/locations.csv`

---

## Phase 4 — Baseline Chatbot (Week 2)

- Build RAG pipeline without any fine-tuning
- Components: query → embed → retrieve chunks → pass to LLM → answer
- Use Ollama locally for LLM inference (free, offline)
- Test on evaluation set → record baseline accuracy

---

## Phase 5 — Experiments (Week 3–4)

Run each experiment, save results to `results/experiments/`:

| Experiment | What to vary | Metric |
|---|---|---|
| Embedding comparison | MiniLM vs mpnet vs bge-small | Retrieval precision |
| Chunk size | 256 / 512 / 1024 tokens | Answer accuracy |
| K in retrieval | K=1 / 3 / 5 | Answer quality |
| Model comparison | RAG-only vs fine-tuned vs Groq cloud | Accuracy, speed, cost |
| PCA visualisation | Plot embedding clusters | Visual check |
| Query classification | Classify query type before routing | Classification accuracy |

---

## Phase 6 — Fine-Tuning (Week 4)

- Use LoRA via Unsloth on Google Colab (free GPU)
- Base model: small open-source LLM (e.g. Mistral-7B or Llama-3.2-3B)
- Training data: cleaned campus corpus
- Monitor: training loss vs validation loss (overfitting check)
- Save checkpoints → `models/fine_tuned/`

---

## Phase 7 — Web Frontend (Week 4–5)

- Chat interface: React
- Campus map: OpenStreetMap + location markers
- Routing: A* or Dijkstra on campus road graph
- Auth: open for testing; college ID gate for production
- Deploy: Vercel (free)

---

## Phase 8 — Evaluation & Polish (Week 5)

- Run all experiments end-to-end
- Compute final metrics: accuracy, hallucination rate, speed, cost
- Save evaluation report → `results/evaluation/evaluation_report.md`
- Fix mobile UI issues
- Deploy polished version to Vercel

---

## Phase 9 — User Testing + Report (Week 6)

- Test with 10+ student volunteers
- Collect feedback, fix critical bugs
- Lock dataset (no more changes after this)
- Finalise Overleaf report (all sections)
- Prepare demo and presentation slides

---

## Overleaf Report Structure

1. Introduction
2. Dataset & Data Collection
3. Data Preprocessing Pipeline
4. Feature Engineering (embeddings, chunking)
5. Model Architecture (RAG diagram, LoRA config)
6. Experiments (tables + graphs for each)
7. Results & Analysis
8. Conclusion & Future Work
9. Appendix (sample Q&A pairs, scraper snippet, config)

---

## What NOT to build in Phase 1

- 3D Blender campus model → stretch goal only
- Unsafe road alerts / student report moderation → Phase 2
- Real-time live updates → Phase 2
- College ID auth → Phase 2 (use open access for now)
