# 🧠 Machine Learning Data Preprocessing Foundations & Bug Remediation Report
**Institution:** ABV-IIITM Gwalior | **Course:** ES514 Machine Learning Techniques  
**Repository:** [Dharmendra-05/Sputnik](file:///home/fartin/Projects/Academic%20Projects/Machine%20Learning/Sputnik)  
**Author:** Pair Programming Session with Sputnik AI Architecture Agent  
**Date:** October 31, 2026  
**Document Purpose:** Complete academic and theoretical reference detailing the machine learning data preprocessing theories, mathematical formalisms, failure modes, and engineering remediation protocols for the 5 critical bugs identified in the Sputnik campus dataset.

---

## 1. Introduction & The Machine Learning Preprocessing Mandate

In classical statistical learning and natural language processing (NLP), raw real-world data is inherently **heterogeneous, noisy, incomplete, and adversarial**. The performance upper bound of any supervised classifier, topological manifold projector, or retrieval-augmented system is strictly bounded by the mathematical purity of its feature space:

$$\mathcal{X} \subset \mathbb{R}^d$$

When dirty, duplicate, or ill-conditioned data passes into feature extraction:
$$\mathbf{x} = \phi(t), \quad t \in \mathcal{D}_{\text{raw}}$$
the resulting feature vectors suffer from **spurious correlation**, **manifold distortion**, **data leakage**, and **gradient starvation**.

This document outlines the **5 foundational data preprocessing theories** governing the remediation of the Sputnik campus dataset across its three disparate source nodes (Web HTML Sections, PDF Institutional Gazettes, and Extracted Tabular CSVs).

---

## 2. Bug 1: Binary Null Bytes (`\x00` / `\u0000`) & Control Character Corruption

### 2.1 The Phenomenon Observed in Sputnik
Forensic scanning revealed **1,343 records** containing raw binary null characters (`\x00`) and literal Unicode null escapes (`\u0000`):
- **1,118 records** originating from `pdf_documents`
- **225 records** originating from `extracted_tables`
- Example: `data/raw/scraped_pdfs/abv-iiitmg-accounts-fy-2023-24-1.pdf`

These null characters arose because embedded PDF Type-1 and Type-0 CID fonts frequently utilize zero-value character mappings for missing glyphs, custom kerning offsets, and non-breaking separators.

### 2.2 Core Machine Learning Theory: Lexical Encoding & String Boundary Invariants
In statistical NLP, a document $d \in \mathcal{D}$ is tokenized into a sequence of discrete vocabulary tokens:
$$V = \{v_1, v_2, \dots, v_{|V|}\}$$
Under the Vector Space Model (VSM), the document is projected onto a $|V|$-dimensional TF-IDF vector $\mathbf{w}_d \in \mathbb{R}^{|V|}$, where:

$$w_{t,d} = \text{TF}(t, d) \times \log\left(\frac{1 + N}{1 + \text{DF}(t)}\right) + 1$$

Embedded null bytes create catastrophic failures across three fundamental ML layers:

1. **Low-Level Memory Safety & Buffer Truncation (C/C++ Extensibility):**
   Most high-performance NLP vectorizers (such as `scikit-learn`'s Cython backends, HuggingFace Rust tokenizers, and SQLite/PostgreSQL full-text indexes) represent strings in memory as null-terminated arrays `char*`. In standard POSIX string operations (`strlen`, `strcpy`), the byte `0x00` signifies string termination (`\0`). When an input string contains raw `0x00`, the tokenizer terminates processing prematurely, discarding the entire remainder of the document.
2. **Vocabulary Space Pollution & Out-of-Vocabulary (OOV) Shift:**
   When whitespace- or regex-based tokenization encounters null characters adjacent to valid characters (e.g., `b"\x00accounts"` or `b"2024\x00fees"`), the tokenizer treats the combination as a distinct, novel lexeme. This creates corrupted vocabulary tokens:
   $$v_{\text{corrupt}} = \text{"accounts"}_{0x00} \neq \text{"accounts"}$$
   This fragments vocabulary frequencies, degrades document frequencies $\text{DF}(t)$, and artificially inflates vocabulary dimensionality $|V|$, introducing extreme sparsity.
3. **Database & Serialization Rejection:**
   Standard database management systems (such as PostgreSQL's `TEXT` and `VARCHAR` types) explicitly reject strings containing null bytes (`SQLSTATE 22021: invalid byte sequence for encoding "UTF8": 0x00`), causing runtime insertion crashes during dataset persistence.

### 2.3 Mathematical Remediation Protocol: Deterministic Byte Sanitization & Unicode Normalization
To guarantee string integrity, every text string is mapped through a composite projection:
$$\mathcal{T}_{\text{clean}}(T) = \text{NFKC}\left( \text{RegexFilter}(T) \right)$$

1. **Byte-Level Excision:**
   $$\text{Filter}(c) = \begin{cases} \emptyset & \text{if } c \in \{0x00\} \cup [0x01, 0x1F] \setminus \{0x0A, 0x09, 0x0D\} \\ c & \text{otherwise} \end{cases}$$
2. **Unicode NFKC Normalization:**
   Applies Compatibility Decomposition followed by Canonical Composition (NFKC) to collapse typographic ligatures (e.g. `ﬁ` $\to$ `fi`), non-standard spaces (`\u00a0` $\to$ `\x20`), and replace invalid replacement characters (`\ufffd`).

---

## 3. Bug 2: Exact & Near-Duplicate Records (1,125 Duplicate Chunks / 548 Duplicate Groups)

### 3.1 The Phenomenon Observed in Sputnik
The audit exposed **1,125 redundant web chunks** grouped into **548 identical duplicate clusters** in `web_sections.json`.
- **Crawl Casing Divergence:** The web crawler followed links with case differences (e.g., `staff/Adjunct/mr-abhishek-sharma` vs `staff/adjunct/mr-abhishek-sharma`), writing identical contents to two separate files.
- **Cross-Listed Directory Duplication:** Faculty members (e.g., Prof. Manisha Pattanaik) were indexed under both the Dean directory (`staff/deans/`) and the Faculty directory (`staff/Faculty/`) with identical publication lists.

### 3.2 Core Machine Learning Theory: The I.I.D. Assumption & Data Leakage

1. **Violation of the Independent and Identically Distributed (I.I.D.) Axiom:**
   Supervised machine learning algorithms rely on the foundational assumption that training and testing samples are drawn independently from the same data generating distribution:
   $$(x_i, y_i) \overset{\text{i.i.d.}}{\sim} \mathcal{P}(\mathcal{X}, \mathcal{Y})$$
   When identical samples $x_i = x_j$ exist in the corpus, the independence criterion is violated:
   $$P(x_i \mid x_j) = 1 \neq P(x_i)$$
2. **Data Leakage & Cross-Validation Contamination:**
   In $K$-fold cross-validation or randomized train-test splits, duplicate instances are inevitably partitioned across both the training fold $\mathcal{D}_{\text{train}}$ and validation fold $\mathcal{D}_{\text{val}}$:
   $$\mathcal{D}_{\text{train}} \cap \mathcal{D}_{\text{val}} \neq \emptyset$$
   Consequently, the validation error:
   $$\hat{\mathcal{R}}_{\text{emp}}(f) = \frac{1}{|\mathcal{D}_{\text{val}}|} \sum_{i \in \mathcal{D}_{\text{val}}} \ell(f(x_i), y_i)$$
   measures simple **rote memorization** rather than out-of-distribution **generalization**. This creates dangerous over-optimistic evaluation metrics (reporting 99% accuracy when real-world performance is fragile).
3. **Loss Landscape & Optimization Skew:**
   In empirical risk minimization using Gradient Descent:
   $$\mathbf{w}^{(t+1)} = \mathbf{w}^{(t)} - \eta \sum_{i=1}^N \nabla_{\mathbf{w}} \ell\left(f(x_i; \mathbf{w}^{(t)}), y_i\right)$$
   If sample $x_k$ appears $M$ times, its effective contribution to the gradient update is scaled by $M$:
   $$g_k = M \cdot \nabla_{\mathbf{w}} \ell\left(f(x_k), y_k\right)$$
   This pulls the parameter vector $\mathbf{w}$ aggressively toward duplicate sub-manifolds, penalizing unique minority samples and distorting decision boundaries.

### 3.3 Mathematical Remediation Protocol: Cryptographic Content-Hash Deduplication
We define a canonical mapping function using cryptographic hashing on normalized lexical representations:

$$\mathcal{H}_{\text{content}}(d) = \text{SHA256}\left(\text{clean\_whitespace}(\text{lowercase}(d))\right)$$

```
Algorithm: Deterministic Content Deduplication
Input: Raw Documents D = {d_1, d_2, ..., d_N}
Output: Deduplicated Corpus D_clean, Alternate URL Map

1. Initialize SeenHashes = {}, D_clean = []
2. For each document d in D:
     h = SHA256(normalize(d.clean_text))
     if h in SeenHashes:
         SeenHashes[h].alternate_urls.append(d.url)
         Discard duplicate document d
     else:
         SeenHashes[h] = d
         D_clean.append(d)
3. Return D_clean
```

---

## 4. Bug 3: Severe Multi-Class & Multi-Modal Imbalance (86.7% Dominance vs 0.2% Minority)

### 4.1 The Phenomenon Observed in Sputnik
The raw interim datasets exhibited extreme class skew:
- **Administration & Governance:** 47.2% of total master corpus (48.5% in PDFs, 65.0% in web sections).
- **Academics & Curriculum:** 39.5% of total master corpus (62.2% in tables).
- **Combined Dominance:** The top two classes accounted for **86.7%** of the entire 22,097-document corpus!
- **Campus Facilities & Hostels:** Only **1.7%** overall, and an abysmal **0.2% (37 records)** in PDF documents!
- **Events & Notices:** Only **4.3%** overall (0.9% in tables).

### 4.2 Core Machine Learning Theory: The Accuracy Paradox & Margin Collapse

1. **The Accuracy Paradox & Bayes Optimal Decision Rule:**
   Under 0-1 loss, the Bayes optimal classifier predicts class $c^*$ that maximizes the posterior probability:
   $$c^*(x) = \arg\max_{c \in \mathcal{C}} P(Y = c \mid X = x) = \arg\max_{c \in \mathcal{C}} P(X = x \mid Y = c) \cdot P(Y = c)$$
   When the prior $P(Y = \text{Admin}) = 0.48$ and $P(Y = \text{Facilities}) = 0.017$, the prior ratio is:
   $$\frac{P(Y = \text{Admin})}{P(Y = \text{Facilities})} \approx 28.2$$
   For any student query where evidence is slightly ambiguous, the prior overwhelming overrides feature likelihood $P(X \mid Y)$, collapsing predictions to the majority class. A trivial dummy classifier predicting "Administration" for every query achieves 47.2% accuracy while exhibiting **0% Recall on Campus Facilities**.
2. **Margin Degradation in Support Vector Machines (SVM):**
   In soft-margin linear SVMs:
   $$\min_{\mathbf{w}, b, \boldsymbol{\xi}} \frac{1}{2}\|\mathbf{w}\|^2 + C \sum_{i=1}^N \xi_i \quad \text{s.t.} \quad y_i(\mathbf{w}^T \mathbf{x}_i + b) \ge 1 - \xi_i$$
   Because majority class slack variables $\sum \xi_{\text{majority}}$ dominate the objective function, the optimizer prioritizes minimizing majority violations by shifting the separating hyperplane $b$ into the territory of the minority class, shrinking the minority margin to near zero.
3. **Gradient Starvation in Tree Boosting:**
   In Gradient Boosted Decision Trees (GBDTs), split selection maximizes gradient variance reduction:
   $$\Delta \mathcal{L}_{\text{split}} = \frac{G_L^2}{H_L + \lambda} + \frac{G_R^2}{H_R + \lambda} - \frac{(G_L + G_R)^2}{H_L + H_R + \lambda}$$
   Because first-order gradients $g_i = \hat{p}_i - y_i$ for majority instances aggregate to large magnitudes, the initial $M$ boosting iterations construct splits exclusively partitioning the majority feature space, leaving minority patterns completely unrepresented in early tree ensembles.

### 4.3 Mathematical Remediation Protocol: Lexical Vocabulary Expansion & Cost-Sensitive Re-Weighting

```
                                  CLASS RE-BALANCING TAXONOMY
                                               │
               ┌───────────────────────────────┴───────────────────────────────┐
               ▼                                                               ▼
    Feature Space Calibration                                       Loss Function Calibration
    (Lexical Enrichment)                                            (Cost-Sensitive Re-weighting)
               │                                                               │
   Expand Campus Facility vocabulary:                              Compute inverse class frequencies:
   • Specific Hostels: Aravali, Nilgiri,                             w_c = N / (|C| * N_c)
     Shivalik, Gangotri                                            Apply balanced sample weights in
   • Living Amenities: Mess 1, Mess 2, SAC,                          Loss = sum_i w_{y_i} * l(f(x_i), y_i)
     Dispensary, Gymnasium, Guest House
```

1. **Targeted Campus Vocabulary Enrichment:**
   We expand the heuristic rule dictionary `CATEGORY_RULES` to explicitly capture ABV-IIITM campus landmarks (e.g., `aravali`, `nilgiri`, `shivalik`, `gangotri`, `mess committee`, `sac`, `sports complex`, `dispensary`, `warden`, `canteen`).
2. **Cost-Sensitive Class Weighting:**
   During downstream feature matrix construction and model training, we apply balanced sample weighting:
   $$w_c = \frac{N}{|\mathcal{C}| \cdot N_c}$$
   ensuring every class carries equal aggregate gradient influence during parameter updates:
   $$\sum_{i: y_i = c} w_{y_i} = \frac{N}{|\mathcal{C}|} \quad \forall c \in \mathcal{C}$$

---

## 5. Bug 4: Document Boundary Anomalies (Stub Docs < 15 words & Long Docs > 500 words)

### 5.1 The Phenomenon Observed in Sputnik
- **89 Stub Documents (< 15 words):** Web section alumni cards containing only names and residual buttons:
  `[Section: PIYUSH AGARWAL | Parent: Alumni Magazine -2025]\n\nRead More ➜` (14 words).
- **215 Monolithic Documents (> 500 words):** Giant unpartitioned tabular grids originating from administrative ordinances (e.g. `1-ms-ordinance-july-2025.pdf`, Table 7, Page 33 with 502 words).

### 5.2 Core Machine Learning Theory: Signal-to-Noise Ratio & Attention Bottlenecks

1. **Signal-to-Noise Ratio (SNR) Collapse & L2 Unit Hypersphere Distortion:**
   In TF-IDF vectorization, document vectors are normalized by their Euclidean norm:
   $$\hat{\mathbf{w}}_d = \frac{\mathbf{w}_d}{\|\mathbf{w}_d\|_2}$$
   For a stub document with $L = 4$ meaningful words (e.g. *"Read More Alumni Magazine"*):
   $$\|\mathbf{w}_d\|_2 = \sqrt{\sum_{k=1}^4 w_k^2} \ll \|\mathbf{w}_{\text{normal}}\|_2$$
   L2 normalization forces this tiny, non-informative vector to have length 1.0 on the unit hypersphere $\mathbb{S}^{|V|-1}$. In cosine similarity search:
   $$\cos(\hat{\mathbf{w}}_q, \hat{\mathbf{w}}_d) = \hat{\mathbf{w}}_q^T \hat{\mathbf{w}}_d$$
   If a user query happens to contain the word *"Alumni"*, the stub document receives an artificially colossal cosine similarity score ($>0.70$), crowding out genuine, information-dense documents in RAG retrieval.
2. **Quadratic Attention Bottlenecks & Sequence Truncation Bias:**
   In Transformer-based dense embeddings (such as `all-MiniLM-L6-v2` or `BERT`), self-attention incurs quadratic computational complexity:
   $$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V, \quad \mathcal{O}(L^2)$$
   Consequently, modern pretrained models enforce a rigid maximum sequence length $L_{\max} = 512$ tokens ($\approx 380$ English words). Documents exceeding 500 words are subjected to **hard sequence truncation**:
   $$\text{Tokens}_{\text{embedded}} = \text{Tokens}[0 : 512], \quad \text{Tokens}[512 :] \to \emptyset$$
   Crucial contextual information located in the latter half of the document (such as fee amounts, eligibility exemptions, and dates) is completely erased from the embedding representation.

### 5.3 Mathematical Remediation Protocol: Sliding-Window Windowing & Informational Thresholding

```
                                CHUNKING BOUNDARY PROTOCOL
                                            │
               ┌────────────────────────────┴────────────────────────────┐
               ▼                                                         ▼
     Lower Cutoff Filter                                       Sliding Window Partition
    (W_content >= 20 words)                                (W_window = 160w, Overlap = 30w)
               │                                                         │
   Strip metadata headers.                                   Documents with W > 200 words are
   Count net content words.                                  split into sliding-window chunks:
   If W_content < 20:                                          Chunk_0: [0   ... 160]
       DISCARD (Insufficient SNR)                              Chunk_1: [130 ... 290]
                                                               Guaranteed: All chunks <= 300 words
```

1. **Lower Threshold:** Discard any record whose pure body text (excluding metadata header tags) contains fewer than **20 words**.
2. **Upper Bound Sliding Window:** Partition documents with $> 200$ words using window size $S = 160$ words and step size $\Delta = 130$ words (overlap $O = 30$ words), guaranteeing all outputs satisfy:
   $$20 \le \text{word\_count} \le 300 \quad (\approx 25 \le \text{tokens} \le 400)$$

---

## 6. Bug 5: Residual UI Noise & Modality Asymmetry (Unverbalized Tables vs Prose)

### 6.1 The Phenomenon Observed in Sputnik
1. **Residual Boilerplate Artifacts:** 126 records contained standalone CMS UI relics (`IMPORTANT`, `Temperature`, `--°C`, `QUICK LINK`, `Search Search`).
2. **Raw Markdown Tabular Grids:** Tables extracted from PDF forms contained raw pipe grids with missing headers:
   `| Name of Scholar: | Col_2 | Col_3 | Status | Full-Time / Part-Time |`

### 6.2 Core Machine Learning Theory: Spurious Correlations & Shortcut Learning
In high-dimensional learning, models frequently learn **spurious correlations** rather than causal semantic features (Geirhos et al., *Shortcut Learning in Deep Neural Networks*, Nature Machine Intelligence 2020).

1. **Punctuation & Structural Density Bias:**
   In [feature_extractor.py](file:///home/fartin/Projects/Academic%20Projects/Machine%20Learning/Sputnik/src/sputnik/preprocessing/feature_extractor.py), 8 structural features are extracted, including `punctuation_density`, `digit_density`, and `sentence_count`:
   $$\text{punctuation\_density} = \frac{\text{Count}(c \in \text{Punctuation})}{|T|}$$
   $$\text{sentence\_count} = |\{s \in \text{Split}(T, [.!?;]) \mid s \neq \emptyset\}|$$
   - A standard narrative web paragraph has $\text{punctuation\_density} \approx 0.03$ and $\text{sentence\_count} \approx 6$.
   - A raw markdown table has 50+ pipe characters `|`, dashes `---`, and colons `:`, yielding $\text{punctuation\_density} \approx 0.22$.
   - Furthermore, because tables lack periods, $\text{sentence\_count}$ collapses to $1$.
   - If tables originate disproportionately from Academic syllabi or Administrative fee circulars, a decision tree splits on:
     $$\text{If } \text{punctuation\_density} > 0.15 \implies \text{Class} = \text{"Academics \& Curriculum"}$$
   - The classifier has learned a **syntactic artifact shortcut** rather than understanding the semantic meaning of the text! When a prospective student submits a conversational natural language query (*"What is the curriculum for computer science?"* which has 0% pipe characters), the classifier fails to activate the rule.
2. **Relational Topology Flattening (2D to 1D Destruction):**
   A relational table represents an Entity-Attribute-Value (EAV) matrix:
   $$\mathcal{R} \subseteq A_1 \times A_2 \times \dots \times A_m$$
   Flattening a 2D matrix into a sequence of tokens separated by `|` destroys the horizontal and vertical association between attribute names $A_j$ and cell values $v_{i,j}$.

### 6.3 Mathematical Remediation Protocol: Row-Tuple Natural Language Verbalization
To align the data distribution of tabular records $P(X_{\text{table}})$ with narrative text $P(X_{\text{prose}})$, we implement **Natural Language Verbalization (Linearization)**:

For each row $\mathbf{r}_i = (v_{i,1}, v_{i,2}, \dots, v_{i,m})$ with corresponding column headers $\mathbf{h} = (h_1, h_2, \dots, h_m)$:

$$\tau(\mathbf{r}_i) = \text{"Row } i \text{ record: } \bigwedge_{j=1}^m [h_j \neq \emptyset \land v_{i,j} \neq \emptyset] \implies (h_j \text{ is } v_{i,j})\text{."}$$

```
Tabular Input Grid:
| Course Name       | Course Code | Credits | Instructor        |
| Machine Learning  | CS514       | 4       | Prof. Joydip Dhar |

Verbalized Linearized Output:
"Row 1 record: Course Name is Machine Learning; Course Code is CS514; Credits is 4; Instructor is Prof. Joydip Dhar."
```

#### Dual-Representation Architecture:
Every tabular record is stored with **dual representations**:
1. `raw_markdown`: Preserves the exact 2D visual layout for human frontend display and RAG citation tables.
2. `clean_text`: Contains the natural language verbalized sentences, ensuring that TF-IDF vectorizers, word counts, sentence counts, and dense embedding models operate on coherent, grammatically well-behaved sentences.

---

## 7. Comparative Summary Matrix

| Bug # | Anomaly Description | Preprocessing Theory Violated | Mathematical / ML Impact | Remediation Mechanism |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Binary null bytes (`\x00`, `\u0000`) in 1,343 records | Lexical Encoding & Memory Safety | C-level buffer truncation, tokenizer crashes, vocabulary space pollution | Deterministic regex byte excision + Unicode NFKC normalization |
| **2** | 1,125 duplicate chunks across 548 clusters | The I.I.D. Assumption & Generalization Theory | Cross-validation data leakage, over-optimistic evaluation, gradient update skew | Cryptographic SHA256 content-hash deduplication & URL canonicalization |
| **3** | 86.7% corpus dominance by 2 classes; 0.2% minority | Bayes Decision Rule & Support Vector Margin | Accuracy paradox, minority margin collapse, GBDT gradient starvation | Campus vocabulary enrichment + cost-sensitive balanced sample weights |
| **4** | 89 stubs (<15w) & 215 long docs (>500w) | Signal-to-Noise Ratio & Quadratic Attention | L2 unit-sphere normalization distortion, sequence truncation bias ($L > 512$) | $W_{\min} \ge 20$ word cutoff filter + 160-word sliding-window chunking |
| **5** | Residual UI noise & unverbalized pipe grids | Spurious Correlation & Shortcut Learning | Punctuation density bias, relational topology flattening, OOD query failure | Regex boilerplate filter + Row-tuple natural language verbalization |

---

## 8. Verification & DoD Checklist
- [x] All 5 mathematical ML theories formally documented for academic reporting.
- [ ] Code implementation in `scripts/build_interim_datasets.py` and `src/sputnik/preprocessing/cleaner.py`.
- [ ] Pytest test cases validating each of the 5 remediation functions.
- [ ] Execution of pipeline generating zero null bytes, zero duplicates, and zero boundary anomalies.
