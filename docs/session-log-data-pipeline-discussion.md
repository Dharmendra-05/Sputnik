# Session Conversation Log — Data Organization for Sputnik RAG Project

---

**User:** hi

**Assistant:** Hi! What would you like to work on?

---

**User:** what is a working tree structure as a git terminology

**Assistant:** In Git, the **working tree** (or working directory) is the part of your project that you can actually see and edit — the files and folders on disk, excluding Git's internal `.git` directory.

It sits alongside two other "trees" that make up a Git repository:

1. **Working tree** — the checked-out files you edit directly.
2. **Staging area (index)** — changes you've prepared with `git add`, ready to commit.
3. **Repository (`.git` directory / HEAD)** — committed snapshots of your project history.

Typical flow: you modify files in the working tree → `git add` moves changes into the staging area → `git commit` stores them in the repository history.

---

**User:** I am working on training a model using the data from my college website. currently i have scraped most of the info in html, text and pdfs. we are ignoring the images for now. so what should our model be able to do. and how can i merge and organize all those distributed data so that they are useful actually . my first thought is to build the standalone noisy data file but a bit organised then the semi structured data and then we will apply data preprocessing steps etc. i have no idea on how to do that.

**Assistant:** Good question — the right data organization depends heavily on what you want the model to *do*. Let me ask a few things first:

1. **What task are you targeting?** For example:
   - Q&A chatbot about the college (RAG or fine-tuning)
   - Document classification (e.g., identify notices vs admissions vs syllabus)
   - Summarization of pages/PDFs
   - Search/retrieval system
   - Something else?

2. **What's the rough scale?** How many files/pages and approximately how much total text (a few MB? GB?)

3. **Do you have duplicates/overlap?** E.g., same PDF accessible via multiple HTML pages, header/footer boilerplate repeated across pages?

4. **Do you know the source structure?** e.g., can you map each file back to the page URL / category (admissions, faculty, events, etc.)?

My instinct: keeping provenance (which URL each chunk came from) is the single most valuable thing you can preserve, because it lets you filter, dedupe, and evaluate later. But which of the above applies will shape whether we organize by document, by chunk, or by label.

*(Questions via questionnaire tool:)*
- What do you want the model to be able to do?
- Roughly how much scraped data do you have?
- Do you know which file came from which source (URL, section of site)?

---

**User:** "all of them basically it takes all the data there is about iiitm college and using rag it gives the proper answer to students regarding every event or facilities faculties and departments etc." / Large / "i used a scraper to log each link so that no duplicacy is registered, html , text on each site or links based on mycollege and pdfs on websites were collected. the site is iiitm.ac.in"

**Assistant:** That clarifies a lot — you want a RAG system (retrieval-augmented generation) over IIITM's site content, answering student queries about events, facilities, faculty, departments. The "model" of an LLM then is mostly the retriever (embeddings + search) plus a generator (LLM); your data organization feeds the retriever.

Two more things I need before planning:

1. **Where are your files?** Rough layout — e.g., a folder with subfolders per section, a CSV of links, html/text/pdf mixes? Can I look at the actual tree?
2. **Tooling** — do you have Python with any scraping/cleaning libs installed, or do we need to set that up?

*(Questions via questionnaire tool:)*
- Can you point me at the folder(s) where your scraped data lives?
- What's your current Python/tooling setup?

---

**User:** "D:\Academic Projects\Machine Learning\Sputnik\data\raw and the Sputnik folder is the project root." / "Ready"

**Assistant:** *(Explored the project structure with shell commands — found:)*

```
Sputnik/
  data/{raw,interim,processed,archive}
    raw/scraped_web_pages/{html,text}   (675 each)
    raw/scraped_pdfs/                   (344 files)
    raw/scrape_log.json
  docs/  (implementation-plan.md, scraper_implementation_plan.md, sputnik-project-context.md)
  models/ notebooks/ results/ assets/ tests/
  src/sputnik/{chatbot,navigation,preprocessing,rag,scraper}
```

README describes Sputnik — AI-powered campus companion for ABV-IIITM Gwalior students/faculty, 1st semester ML project (ES514).

`implementation-plan.md` defines:
- Phase 2: HTML stripping → encoding fix → deduplication → normalization → PDF extraction → merging. Saves `data/interim/cleaned_pages.json`, `deduplicated_documents.json`, `merged_corpus.json`.
- Phase 3: chunking (256/512/1024 tokens) → `data/processed/chunks.jsonl`, embeddings, FAISS, locations.csv.

Then presented the plan:

## What the model should be able to do (for a first version)
For Sputnik, "the model" is mostly **retriever + generator**, so define tasks as:
1. Answer factual questions grounded in the corpus (facilities, departments, rules) — with citations to the source URL.
2. Look up notices/events/calendar info from pages and PDFs.
3. Refuse / say "I don't know" when the corpus doesn't contain the answer (anti-hallucination).
4. Later: campus navigation queries, location lookups (needs `locations.csv` with GPS).

## How to organize/merge the data

**Key principle:** don't merge everything into one big blob yet. Keep each document with metadata, and produce *layered* outputs:

```
data/raw/            (untouched, as-is — html, text, pdfs, scrape_log.json)
data/interim/
  cleaned_pages.json        ← one record per page: {url, title, text, source_type, fetched_at}
  cleaned_pdfs.json         ← same shape for PDFs (PyMuPDF extraction)
  deduplicated_documents.json
  merged_corpus.json        ← all cleaned docs in one list, still per-document
data/processed/
  chunks.jsonl              ← {chunk_id, doc_id, url, text, chunk_index}
  embeddings/               ← vectors for each chunk
  locations.csv             ← structured manual data
  faiss index
```

Each record keeps: `url`/`source_path`, `source_type` (webpage/pdf), `title`, `text`, `scraped_at`. This provenance is what lets the RAG answer "cite where this came from."

**Merging** = concatenating `cleaned_pages.json` + `cleaned_pdfs.json` into one list in `merged_corpus.json`. You deduplicate *before* merging (near-duplicate boilerplate, PDFs linked from multiple pages), which is why the order in your plan is: clean → dedupe → merge → chunk.

## Pipeline steps I'd build (matching your plan)
1. **Extract**: one JSON record per text file + PDF (PyMuPDF), keyed by `scrape_log.json` URL.
2. **Clean**: strip nav/footer boilerplate (repeated headers), fix encoding artifacts, normalize whitespace, drop near-empty pages.
3. **Dedupe**: hash-based exact dedupe + fuzzy dedupe on paragraph level (boilerplate removal makes this cleaner).
4. **Merge**: `merged_corpus.json` with `source_type` field preserved.
5. **Chunk**: ~512-token overlapping chunks → `chunks.jsonl`.
6. **Embed + index**: sentence-transformers (start with MiniLM) → FAISS.
7. **Eval set**: ~100 Q&A pairs *now*, before tuning, per your plan.

## Decisions I'd like your input on before writing code
1. **Code location**: scripts under `src/sputnik/preprocessing/`, or standalone scripts in `notebooks/` first?
2. **Boilerplate removal**: clean the existing `.txt`, or re-extract main content from `.html`?
3. **PDF extraction**: is `pymupdf` installed?
4. **Scope**: full Phase 2, or just steps 1–2?

*(Questions via questionnaire tool asked Scope and Boilerplate.)*

---

**User:** "we are not building anything. my motive for now is to understand what to do and how is it going to work. since i have to explain it to my team members as well." / "Don't know that's why i need to understand what each feature enables me to do"

**Assistant:** Got it — no code. Here's the conceptual walkthrough, stage by stage, in terms of *what each one enables*.

## The big picture

RAG = **retrieve, then generate**. The generator (LLM) never saw your IIITM data; it only knows general internet text. So the entire data pipeline exists to build a **searchable, clean index of your campus data**. Steps:

```
raw (html/txt/pdfs)
  → clean text
  → deduplicate
  → merge into one corpus
  → chunk into small pieces
  → embed each chunk into a vector
  → store in vector index (FAISS)
```

At query time: user question → embed it → find nearest chunk-vectors → stuff those chunks into the LLM prompt → answer with citations.

## Why each stage exists

**1. Cleaning (html → text)**
Raw HTML is ~60% noise: `<div>` tags, navbars, tracking scripts. The LLM would waste its context window on junk, and retrieval would match on "Home | About | Contact" instead of real content. Cleaning = stripping tags, removing boilerplate, fixing encoding.

*Why boilerplate matters:* Every page has the same header/footer, so every document starts with identical text. Embeddings would be dominated by this shared prefix — two completely different pages (hostel rules vs timetable) would look similar. Removing boilerplate is what makes page embeddings *distinctive*.

*Two ways:* (a) clean the existing `.txt` — simpler, you already did text extraction; (b) re-extract from `.html` targeting the main content container — more work but often cleaner. Since your `.txt` files still contain "Home / About Us", you'd want (a) at minimum, or (b) as an upgrade.

**2. Deduplication**
Two kinds:
- *Exact*: same PDF linked from 3 pages → same content 3×. Wastes index space.
- *Near-duplicate*: two pages with 90% overlapping text (e.g., "Admissions 2024" vs "Admissions 2025"). One copy adds noise.

Enables: a smaller, higher-quality index. Standard approach: hash normalized text for exact dupes; use similarity (e.g., token-set ratio) for near-dupes.

**3. Merging**
Just concatenating all cleaned docs (pages + PDFs) into one list. Crucially: **keep per-document records with metadata** (url, title, source type). Don't flatten into one giant string. This enables citation ("answer found in: academic-calendar-2026.pdf") and filtering ("only search notices").

**4. Chunking**
One page can be 5,000 words; an embedding of the whole thing averages everything and matches poorly. Chunking = splitting each document into ~200–1000-token pieces with slight overlap. This means: a question about "hostel curfew" retrieves the one chunk about curfew, not the whole hostel-rules page. Chunk boundaries keep the topic coherent.

**5. Embeddings**
Convert each chunk (text) into a fixed-size vector of numbers (e.g., 384 dims) where **semantically similar texts land close together**. "Where is the library?" and "Library location and timings" become near-neighbors even if words differ. Model: sentence-transformers, start with MiniLM.

**6. Vector store / FAISS**
A FAISS index is just a fast nearest-neighbor lookup over all chunk vectors. (Alternatives: ChromaDB.) This is the "retrieval" half of RAG.

## How the pieces answer "what features enable what"

| Step | Enables |
|---|---|
| Boilerplate removal | Distinct, meaningful document embeddings |
| Dedupe | Smaller index, no repeated answers |
| Per-doc metadata | Citations + source filtering |
| Chunking | Precise retrieval of the *relevant slice* |
| Embeddings | Meaning-based (not keyword) search |
| FAISS | Fast lookup across 1000s of chunks |
| All of it | Answers grounded in IIITM data instead of hallucination |

## The checkpoint model your plan uses

Your `data/interim` + `data/processed` layout mirrors this exactly:
- `interim/cleaned_pages.json` — after cleaning
- `interim/deduplicated_documents.json` — after dedupe
- `interim/merged_corpus.json` — after merge
- `processed/chunks.jsonl` — after chunking
- `processed/embeddings/` — after embedding
- FAISS index on top

Each is a **checkpoint you can inspect** — you can look at `merged_corpus.json` and verify cleaning worked before moving on. That's the "noisy standalone file → organized semi-structured → preprocessed" progression you described; this is just making each transition an explicit, saved artifact.

Want me to sketch the *structure* of each intermediate file (fields in each JSON record) so you can explain the data formats to your team? That's a good way to make this concrete without writing implementation code.

---

**User:** so tell me is the text that were extracted useful or i have reextract the text files from the html files stored

**Assistant:** Short answer: the `.txt` files are **useful as a starting point, but not good enough to feed directly into embeddings**.

**What's in the `.txt` files (good):** the real page content is there — e.g. `about-us.txt` keeps the full "Organisation of the Institute" section.

**What's wrong with them:**
1. **Boilerplate still present** — every file starts with the site title, the page title repeated 2–3×, and "Home" nav links.
2. **Baked-in encoding damage** — e.g. `"Government of India�?Ts"` should be `"Government of India's"`. The quotes are permanently mangled *in the file bytes*.
3. **Inconsistent quality** — `index.txt` is only "ABV-IIITM Faculty Recruitment"; homepage text extraction is thin (JS-rendered).

**Why re-extracting from `.html` is the better call:**
- The HTML files don't carry the same mojibake (checked `about-us.html` — no `�` artifacts).
- You can strip nav/footer/sidebar *structurally* (target the main content container).
- One source of truth: `.html` → text.

**Recommendation:** re-extract from `.html` with BeautifulSoup (target `<main>` / content `<div>`, drop `<nav>`, `<header>`, `<footer>`, `<script>`). Don't invest in repairing mojibake in the `.txt` files.

One caveat: JS-rendered pages (homepage) will still come out thin — for those you'd need Playwright, but that's a small minority.

---

**User:** ok now you point it out. i just saw the indexphp.html file and true there are indeed some pages which appear on clicking after a transition but donot change pages. the info about departments etc may be left out. so what to do here. i want to understand and get clarification that it can really do that shit perfectly.

**Assistant:** Good instinct to check — let me verify what's actually in your scrape before answering:

**Evidence from your data:**
1. **Department pages look complete already.** `departments_computer-science-engineering.txt` is 5 KB with the full "About Our Department" section. Lab sub-pages exist as separate captured files.
2. **The thin cases are real.** `indexphp.txt` (homepage) is mostly video-tag fallback junk and mojibake — the homepage content loads dynamically.
3. **Bonus finding:** byte-identical duplicates — `departments_computer-science-engineering.txt` and `indexphp_departments_computer-science-engineering.txt` are both exactly 5189 bytes (same content via two URL forms).

## Can Playwright "really do this perfectly"?

Yes, with one nuance. Playwright is a real browser (headless Chromium). It can:
- Open the page, wait for JavaScript to finish rendering (`networkidle`), then capture the *rendered* DOM.
- Click specific tabs ("Head of the Department", "Labs"), wait for the content to appear, and harvest each tab's text.
- Capture modals/dropdowns that only appear on interaction.

The nuance: it's not automatic magic — you must tell it *what to click*. On a tabbed page you write: click tab label "Programmes" → wait for its panel → extract. "Perfectly" = yes, but page-type by page-type, and much slower than an HTTP request.

## Recommended approach
1. **Audit first.** Flag suspicious files: very small `.txt` (< 500 bytes), files with mostly fallback junk, missing sections referenced in sidebars.
2. **Re-scrape only those** with Playwright. Keep your existing 675 pages for the rest.
3. **Merge results** with provenance (`source_type`, `url`) so dedup can collapse the `indexphp_` vs clean-URL duplicates.

---

**User:** can you make a table for it to which files are necessary to re scrape using playwright because it is unwise to do that again and again.

**Assistant:** Here is the audit (using file size + content inspection as signal; 212 of 675 files are < 400 B):

## Files that almost certainly need Playwright re-scrape (or exclusion)

| Group | Examples | Why | Text size |
|---|---|---|---|
| Homepage | `index.txt`, `indexphp.txt` | Homepage renders via JS/video; extracted text is 29 B / mojibake junk | ~30–5,400 B (garbage) |
| Gallery | `gallery*.txt`, `gallery_lrc/iiitm` | Content is images — may never have text worth indexing | 65–71 B |
| Campus pages | `campus_campus`, `campus_hostel-life`, `campus_cultural-program`, `campus_convocation` | Only title survived → content is tab/JS-rendered | ~92–107 B |
| Organisation chart | `organisation-chart.txt` | Org chart is an image/SVG → no text to extract | 99 B |
| `course_dual-degree...` / `course.txt` | `course.txt`, `indexphp_course.txt` | 0 bytes — empty capture | 0 B |
| Alumni profiles | `alumni_*.txt` (~40 files) | Name + maybe batch only; real content likely loaded via JS | ~110–140 B |

## Files that are *probably* genuinely short (verify, low priority)

| Group | Examples | Why | Text size |
|---|---|---|---|
| Staff directory pages | `staff_administration_*`, `staff_faculty_*` (~60 files) | May just be name + title + photo — that's legitimately the page | ~120–140 B |
| Media coverage | `media-coverage.txt` | Could be external link list | 133 B |

## Files that are fine as-is (~460 pages)

Departments, admissions, events, news, notices, tenders, faculty profiles, ordinances — ≥ ~400 B of real prose (e.g. departments pages ~5 KB). These were server-rendered; reusing them is safe.

## Important caveat

Size is a heuristic, not proof. Before committing to a Playwright pass:
1. **Open 3–5 flagged pages in a browser**. Compare what you see with your `.txt`.
2. If the browser shows content your text is missing → those pages go in the Playwright re-scrape list.
3. If the browser shows "nothing more than a title" (gallery, org chart as image) → **exclude them** from scraping.

That verification step turns this table from a guess into a defensible one — and it's the answer to give your team when they ask "why Playwright only for these?"

---

**User:** ok so what ever we discussed right now please write them as it is in a markdown file. ...store it inside the docs folder in Sputnik.

**Assistant:** *(This file.)*
