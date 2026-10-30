"""
Generate high-resolution publication-quality flowchart figures for Sputnik report:
1. crawler_bfs_flowchart.png
2. system_architecture_flowchart.png
3. campus_navigation_topology.png
"""
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

OUTPUT_DIR = Path("report/assets")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]


def draw_crawler_flowchart():
    fig, ax = plt.subplots(figsize=(14.5, 8.8), dpi=300)
    ax.set_xlim(0, 14.5)
    ax.set_ylim(0, 8.8)
    ax.axis("off")

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Title
    ax.text(7.25, 8.35, "Breadth-First Search (BFS) Web Crawler Architecture & Failure Diagnostics", 
            ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(7.25, 7.95, "src/sputnik/scraper/crawler.py — Resumable Frontier Queue, Polite Delays, Noise Stripping, and Error Taxonomy", 
            ha="center", va="center", fontsize=10.5, color="#475569")

    def draw_card(x, y, w, h, title, subtitle_lines, bg="#F1F5F9", border="#64748B", text_color="#0F172A", title_color=None):
        if title_color is None:
            title_color = text_color
        box = patches.FancyBboxPatch(
            (x - w/2, y - h/2), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.1",
            linewidth=1.5, edgecolor=border, facecolor=bg, zorder=2
        )
        ax.add_patch(box)
        
        # Position title at top of box
        top_y = y + h/2 - 0.28
        ax.text(x, top_y, title, ha="center", va="center", fontsize=10, fontweight="bold", color=title_color, zorder=3)
        
        # Position subtitle lines below title
        if subtitle_lines:
            sub_y = top_y - 0.25 - 0.12 * (len(subtitle_lines) - 1) / 2
            ax.text(x, sub_y, "\n".join(subtitle_lines), ha="center", va="center", fontsize=8.2, 
                    color=text_color, zorder=3, linespacing=1.25)

    # Row 1: BFS Frontier Lifecycle (y = 6.7)
    draw_card(2.3, 6.7, 2.8, 1.1, "1. Seed & Resumability", 
              ["ROOT: https://www.iiitm.ac.in", "Load scrape_log.json (resumable)"], 
              bg="#EFF6FF", border="#3B82F6", text_color="#1E3A8A")
    
    ax.annotate("", xy=(4.2, 6.7), xytext=(3.7, 6.7),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#475569"), zorder=1)
    ax.text(3.95, 6.95, "Init", ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")

    draw_card(5.6, 6.7, 2.6, 1.1, "2. FIFO Frontier Queue", 
              ["collections.deque()", "popleft() next pending URL"], 
              bg="#F0FDF4", border="#16A34A", text_color="#14532D")

    ax.annotate("", xy=(7.4, 6.7), xytext=(6.9, 6.7),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#475569"), zorder=1)
    ax.text(7.15, 6.95, "Dequeue", ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")

    draw_card(8.8, 6.7, 2.6, 1.1, "3. Polite Rate Limiter", 
              ["robots.txt parse permission", "Uniform delay U(1.0, 3.0)s"], 
              bg="#FEF3C7", border="#D97706", text_color="#78350F")

    ax.annotate("", xy=(10.6, 6.7), xytext=(10.1, 6.7),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#475569"), zorder=1)
    ax.text(10.35, 6.95, "GET", ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")

    draw_card(12.2, 6.7, 2.8, 1.1, "4. HTTP Session Fetch", 
              ["requests.Session() with retries", "Exponential backoff (1..3)"], 
              bg="#EDE9FE", border="#7C3AED", text_color="#4C1D95")

    # Row 2: HTTP Response & Triage (y = 4.8)
    draw_card(12.2, 4.8, 2.8, 1.0, "HTTP Response Triage", 
              ["Inspect Status Code & Headers", "Content-Type Verification"], 
              bg="#F8FAFC", border="#64748B", text_color="#0F172A")
    
    ax.annotate("", xy=(12.2, 5.3), xytext=(12.2, 6.15),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#475569"), zorder=1)

    # Success to Left: Raw HTML archive
    ax.annotate("", xy=(10.2, 4.8), xytext=(10.8, 4.8),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#0284C7"), zorder=1)
    ax.text(10.5, 5.05, "200 OK", ha="center", va="center", fontsize=8, fontweight="bold", color="#0284C7")

    draw_card(8.8, 4.8, 2.6, 1.0, "HTML Archive Storage", 
              ["Write raw UTF-8 HTML payload", "data/raw/scraped_html/"], 
              bg="#E0F2FE", border="#0284C7", text_color="#0369A1")

    # Text extraction & noise stripping
    ax.annotate("", xy=(6.9, 4.8), xytext=(7.5, 4.8),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#4F46E5"), zorder=1)
    ax.text(7.2, 5.05, "Parse DOM", ha="center", va="center", fontsize=8, fontweight="bold", color="#4F46E5")

    draw_card(5.6, 4.8, 2.6, 1.0, "DOM Noise Stripping", 
              ["BeautifulSoup4: strip nav, footer,", "headers, styles, and scripts"], 
              bg="#E0E7FF", border="#4F46E5", text_color="#3730A3")

    # Text output
    ax.annotate("", xy=(3.7, 4.8), xytext=(4.3, 4.8),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#059669"), zorder=1)
    ax.text(4.0, 5.05, "Save Text", ha="center", va="center", fontsize=8, fontweight="bold", color="#059669")

    draw_card(2.3, 4.8, 2.6, 1.0, "Clean Text Repository", 
              ["Save substantive plain text", "data/raw/scraped_text/"], 
              bg="#ECFDF5", border="#059669", text_color="#065F46")

    # Failure Branch (Down from Triage)
    ax.annotate("", xy=(12.2, 3.5), xytext=(12.2, 4.3),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#DC2626"), zorder=1)
    ax.text(12.8, 3.9, "Failed / Filtered", ha="center", va="center", fontsize=8, fontweight="bold", color="#DC2626")

    draw_card(12.2, 2.1, 3.4, 2.2, "Failure Taxonomy Diagnostics", 
              ["• Empty Dynamic DOM: 606 (65.1%)", 
               "   (Zero-token unhydrated JS templates)", 
               "• Socket Timeouts: 218 (23.4%)", 
               "   (Decommissioned old.iiitm.ac.in)", 
               "• Non-Text Binaries: 107 (11.5%)", 
               "   (Images, archives, CAD files)", 
               "Logged to data/raw/scrape_log.json"], 
              bg="#FEF2F2", border="#DC2626", text_color="#7F1D1D", title_color="#991B1B")

    # Row 3: Hyperlink Extraction & Queue Feedback (y = 2.4)
    ax.annotate("", xy=(5.6, 3.25), xytext=(5.6, 4.3),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#CA8A04"), zorder=1)
    ax.text(5.6, 3.75, "Find <a href>", ha="center", va="center", fontsize=8, fontweight="bold", color="#CA8A04",
            bbox=dict(boxstyle="square,pad=0.1", facecolor="#FFFFFF", edgecolor="none"))

    draw_card(5.6, 2.4, 2.8, 1.4, "5. URL Normalization & Triage", 
              ["Collapse // and strip /index.php", 
               "Reject legacy .php & dead subdomains", 
               "Filter Scopus/ORCID & binary media"], 
              bg="#FEF9C3", border="#CA8A04", text_color="#713F12")

    # To Domain & Visited Filter
    ax.annotate("", xy=(3.8, 2.4), xytext=(4.2, 2.4),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#475569"), zorder=1)

    draw_card(2.3, 2.4, 2.8, 1.4, "Domain & Duplicate Guard", 
              ["Whitelist: *.iiitm.ac.in", 
               "Deduplicate against visited set", 
               "PDF duplicate alias detection", 
               "Stream if size <= 25MB"], 
              bg="#F1F5F9", border="#475569", text_color="#1E293B")

    # Clean Loopback Path: From (0.9, 2.4) -> (0.4, 2.4) -> (0.4, 7.5) -> (5.6, 7.5) -> (5.6, 7.25) into Queue
    ax.plot([0.9, 0.4, 0.4, 5.6], [2.4, 2.4, 7.5, 7.5], color="#16A34A", lw=1.8, ls="--", zorder=1)
    ax.annotate("", xy=(5.6, 7.25), xytext=(5.6, 7.5),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.8, color="#16A34A"), zorder=1)
    
    ax.text(2.6, 7.5, "Enqueue Unvisited Discovered URLs (FIFO Order)", ha="center", va="center", 
            fontsize=8.5, fontweight="bold", color="#16A34A",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#F0FDF4", edgecolor="#16A34A", lw=1.0), zorder=4)

    # Footnote Summary Banner
    summary_box = patches.FancyBboxPatch(
        (0.6, 0.35), 13.3, 0.7,
        boxstyle="round,pad=0.1,rounding_size=0.08",
        linewidth=1.2, edgecolor="#CBD5E1", facecolor="#F8FAFC", zorder=2
    )
    ax.add_patch(summary_box)
    ax.text(7.25, 0.7, "Frontier Execution Summary:  2,324 Total URLs Scheduled   |   1,393 Successfully Ingested (59.94%)   |   931 Failure Taxonomy Categorized (40.06%)",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color="#1E293B", zorder=3)

    plt.tight_layout()
    out_path = OUTPUT_DIR / "crawler_bfs_flowchart.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.savefig(RESULTS_DIR / "crawler_bfs_flowchart.png", dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


def draw_system_architecture_flowchart():
    fig, ax = plt.subplots(figsize=(15, 9.5), dpi=300)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9.5)
    ax.axis("off")

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Title
    ax.text(7.5, 9.05, "Sputnik End-to-End System Architecture & File-by-File Data Pipeline", 
            ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(7.5, 8.65, "Complete pipeline trace mapping source files, mathematical representations, trained models, RAG retrieval, and Dijkstra routing", 
            ha="center", va="center", fontsize=10.0, color="#475569")

    def draw_card(x, y, w, h, title, subtitle_lines, bg="#F1F5F9", border="#64748B", text_color="#0F172A"):
        box = patches.FancyBboxPatch(
            (x - w/2, y - h/2), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.1",
            linewidth=1.4, edgecolor=border, facecolor=bg, zorder=2
        )
        ax.add_patch(box)
        top_y = y + h/2 - 0.25
        ax.text(x, top_y, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color=text_color, zorder=3)
        if subtitle_lines:
            sub_y = top_y - 0.22 - 0.11 * (len(subtitle_lines) - 1) / 2
            ax.text(x, sub_y, "\n".join(subtitle_lines), ha="center", va="center", fontsize=8.0, 
                    color=text_color, zorder=3, linespacing=1.2)

    # Column Headers
    ax.text(2.5, 8.1, "Stage 1: Acquisition & Extraction", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E293B")
    ax.text(7.5, 8.1, "Stage 2: Machine Learning & Modeling", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E293B")
    ax.text(12.5, 8.1, "Stage 3: Grounded Inference & Router", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E293B")

    # Column 1: Scraper & Preprocessing (4 cards)
    draw_card(2.5, 7.3, 4.0, 0.95, "src/sputnik/scraper/crawler.py", 
              ["Polite BFS crawler over iiitm.ac.in", "URL normalization, alias & duplicate guard"], 
              bg="#EFF6FF", border="#3B82F6", text_color="#1E3A8A")

    ax.annotate("", xy=(2.5, 6.55), xytext=(2.5, 6.8),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.5, color="#475569"), zorder=1)

    draw_card(2.5, 6.05, 4.0, 0.95, "scripts/rename_pdfs & extract_tables", 
              ["Rename hashed PDFs to clean semantic slugs", "pdfplumber & pypdf: extract pdf_texts & pdf_tables"], 
              bg="#F5F3FF", border="#8B5CF6", text_color="#4C1D95")

    ax.annotate("", xy=(2.5, 5.35), xytext=(2.5, 5.55),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.5, color="#475569"), zorder=1)

    draw_card(2.5, 4.85, 4.0, 0.95, "src/sputnik/preprocessing/cleaner.py", 
              ["Boilerplate & empty-state purge, hash dedup", "Outputs: cleaned_corpus.json (1,780 items)"], 
              bg="#F0FDF4", border="#16A34A", text_color="#14532D")

    ax.annotate("", xy=(2.5, 4.15), xytext=(2.5, 4.35),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.5, color="#475569"), zorder=1)

    draw_card(2.5, 3.65, 4.0, 0.95, "src/sputnik/preprocessing/feature_extractor.py", 
              ["8 structural metrics + 5 keyword densities + 60 TF-IDF", "Outputs: sputnik_ml_dataset.csv (76 cols)"], 
              bg="#FEF3C7", border="#D97706", text_color="#78350F")

    # Column 2: Machine Learning Models & Topology
    draw_card(7.5, 7.0, 4.6, 1.1, "src/sputnik/ml/train_models.py", 
              ["10 ML Models Benchmarked (Gradient Boosting 92.98%)", "5-Fold Stratified CV, Metrics & Confusion Heatmaps"], 
              bg="#EDE9FE", border="#7C3AED", text_color="#4C1D95")

    # Arrow from feature extractor to train_models
    ax.plot([4.5, 5.1, 5.1], [3.65, 3.65, 7.0], color="#7C3AED", lw=1.6, ls="-", zorder=1)
    ax.annotate("", xy=(5.2, 7.0), xytext=(5.1, 7.0),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#7C3AED"), zorder=1)
    ax.text(5.1, 5.3, "76 Features\nMatrix", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#7C3AED",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="#EDE9FE", edgecolor="#7C3AED", lw=0.8), zorder=4)

    draw_card(7.5, 5.3, 4.4, 1.1, "Unsupervised Topology & 2D PCA K-Map", 
              ["K-Means (K=5) clustering, Inertia Elbow, Silhouette score", "Outputs: results/kmap_pca_clusters.png"], 
              bg="#FCE7F3", border="#DB2777", text_color="#831843")
    
    ax.annotate("", xy=(7.5, 5.85), xytext=(7.5, 6.45),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#475569"), zorder=1)

    draw_card(7.5, 3.65, 4.4, 1.1, "notebooks/sputnik_machine_learning_pipeline.ipynb", 
              ["Executed 24-cell reproducible research notebook (2.1 MB)", "End-to-end interactive evaluation suite"], 
              bg="#E0F2FE", border="#0284C7", text_color="#0369A1")
    
    ax.annotate("", xy=(7.5, 4.2), xytext=(7.5, 4.75),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#475569"), zorder=1)

    # Column 3: Inference, RAG & Navigation (4 cards)
    draw_card(12.5, 7.25, 4.2, 0.95, "src/sputnik/rag/document_store.py", 
              ["TF-IDF Inverted Vector Index", "Grounding & Top-k Passages with Citation URLs"], 
              bg="#ECFDF5", border="#059669", text_color="#065F46")
    
    # Path from cleaner.py to document_store (routing above train_models box)
    ax.plot([4.5, 4.8, 4.8, 10.3], [4.85, 4.85, 7.85, 7.85], color="#059669", lw=1.5, ls="--", zorder=1)
    ax.annotate("", xy=(10.4, 7.85), xytext=(10.2, 7.85),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.5, color="#059669"), zorder=1)
    ax.text(7.5, 7.85, "cleaned_corpus.json -> Inverted Document Store", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#059669",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="#ECFDF5", edgecolor="#059669", lw=0.8), zorder=4)

    draw_card(12.5, 6.05, 4.2, 0.95, "src/sputnik/navigation/router.py", 
              ["CampusGraph (14 landmarks, 20 pathways)", "Dijkstra Shortest Path Routing & Walking Duration"], 
              bg="#FFF7ED", border="#EA580C", text_color="#7C2D12")

    draw_card(12.5, 4.85, 4.2, 0.95, "src/sputnik/chatbot/engine.py & cli.py", 
              ["Query Intent Routing (SVM / Logistic Regression)", "Dual Dispatch: Campus Navigation OR Grounded RAG"], 
              bg="#F3E8FF", border="#9333EA", text_color="#581C87")

    draw_card(12.5, 3.65, 4.2, 0.95, "api.py & start_api.sh (FastAPI)", 
              ["RESTful Microservice with CORS on port 8000", "Endpoints: /health, /api/classify, /api/route"], 
              bg="#EFF6FF", border="#2563EB", text_color="#1D4ED8")

    # Bypass arrow from document_store to chatbot engine
    ax.plot([10.4, 10.1, 10.1, 10.4], [7.0, 7.0, 4.85, 4.85], color="#059669", lw=1.5, ls="-", zorder=1)
    ax.annotate("", xy=(10.4, 4.85), xytext=(10.2, 4.85),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.5, color="#059669"), zorder=1)
    ax.text(10.1, 5.9, "RAG\nGround", ha="center", va="center", fontsize=7.0, fontweight="bold", color="#059669",
            bbox=dict(boxstyle="round,pad=0.12", facecolor="#ECFDF5", edgecolor="#059669", lw=0.8), zorder=4)

    # Downward arrow from router to chatbot engine
    ax.annotate("", xy=(12.5, 5.35), xytext=(12.5, 5.55),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#EA580C"), zorder=1)

    # Downward arrow from chatbot engine to api.py
    ax.annotate("", xy=(12.5, 4.15), xytext=(12.5, 4.35),
                arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.45", lw=1.6, color="#2563EB"), zorder=1)

    # Bottom Delivery & Verification Banner
    draw_card(7.5, 1.6, 13.6, 1.4, "Automated Verification Suite & Academic Monograph Deliverables", 
              ["• tests/: 25/25 Passing Tests across Scraper (URL Normalization, Aliases), Cleaning & ML Pipelines", 
               "• report/report.pdf: 35-page compiled LaTeX monograph with official ABV-IIITM emblem, failure taxonomy, mathematical formulations & code appendix", 
               "• results/: Model benchmark comparison CSV, CART decision tree hierarchy, feature importance ranking, 2D PCA K-Map, and confusion heatmaps"], 
              bg="#F8FAFC", border="#475569", text_color="#0F172A")

    ax.annotate("", xy=(4.0, 2.3), xytext=(2.5, 2.95),
                arrowprops=dict(arrowstyle="->,head_width=0.3,head_length=0.4", lw=1.4, color="#64748B"), zorder=1)
    ax.annotate("", xy=(7.5, 2.3), xytext=(7.5, 2.95),
                arrowprops=dict(arrowstyle="->,head_width=0.3,head_length=0.4", lw=1.4, color="#64748B"), zorder=1)
    ax.annotate("", xy=(11.0, 2.3), xytext=(12.5, 2.95),
                arrowprops=dict(arrowstyle="->,head_width=0.3,head_length=0.4", lw=1.4, color="#64748B"), zorder=1)

    plt.tight_layout()
    out_path = OUTPUT_DIR / "system_architecture_flowchart.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.savefig(RESULTS_DIR / "system_architecture_flowchart.png", dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


def draw_campus_navigation_topology():
    fig, ax = plt.subplots(figsize=(14.5, 8.8), dpi=300)
    ax.set_xlim(0, 14.5)
    ax.set_ylim(0, 8.8)
    ax.axis("off")

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    ax.text(7.25, 8.35, "ABV-IIITM Campus Topological Walking Graph & Dijkstra Routing", 
            ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(7.25, 7.95, "src/sputnik/navigation/ — 14 Institutional Landmarks, 20 Measured Pathway Edges (Distance in Meters)", 
            ha="center", va="center", fontsize=10.5, color="#475569")

    # Nodes with generous spacing
    nodes = {
        "mdp_center": (1.3, 6.2, "MDP Center", "#64748B"),
        "main_gate": (1.3, 4.0, "Main Gate", "#3B82F6"),
        "admin_block": (3.8, 6.0, "Admin Block", "#6366F1"),
        "library": (4.4, 4.2, "Central Library", "#EC4899"),
        "academic_block": (6.7, 6.2, "Academic Block", "#8B5CF6"),
        "computer_center": (6.9, 4.2, "Computer Center", "#F43F5E"),
        "bh1": (9.4, 6.2, "Aravali (BH-1)", "#EAB308"),
        "bh2": (11.5, 6.2, "Nilgiri (BH-2)", "#F59E0B"),
        "bh3": (12.8, 4.6, "Shivalik (BH-3)", "#D97706"),
        "health_center": (3.0, 2.5, "Health Center", "#0EA5E9"),
        "cafeteria": (5.2, 2.5, "Cafeteria", "#06B6D4"),
        "gh": (8.8, 2.5, "Gangotri (GH)", "#10B981"),
        "mess": (10.2, 4.2, "Central Mess", "#14B8A6"),
        "sports_complex": (12.5, 2.5, "Sports Complex", "#16A34A"),
    }

    # Shortest path: main_gate -> health_center (180m) -> gh (curved bypass 240m) -> sports_complex (280m)
    edges = [
        ("main_gate", "admin_block", 250, False, 0.0),
        ("main_gate", "health_center", 180, True, 0.0),
        ("main_gate", "mdp_center", 200, False, 0.0),
        ("admin_block", "mdp_center", 150, False, 0.0),
        ("admin_block", "library", 120, False, 0.0),
        ("admin_block", "academic_block", 180, False, 0.0),
        ("library", "computer_center", 100, False, 0.0),
        ("academic_block", "computer_center", 110, False, 0.0),
        ("academic_block", "bh1", 220, False, 0.0),
        ("library", "cafeteria", 160, False, 0.0),
        ("health_center", "cafeteria", 140, False, 0.0),
        ("health_center", "gh", 240, True, -0.2), # curve down to avoid cafeteria box
        ("cafeteria", "mess", 260, False, 0.0),
        ("computer_center", "mess", 210, False, 0.0),
        ("bh1", "bh2", 150, False, 0.0),
        ("bh2", "bh3", 120, False, 0.0),
        ("bh1", "mess", 140, False, 0.0),
        ("bh2", "mess", 160, False, 0.0),
        ("gh", "mess", 130, False, 0.0),
        ("gh", "sports_complex", 280, True, 0.0),
        ("bh3", "sports_complex", 220, False, 0.0),
        ("mess", "sports_complex", 250, False, 0.0),
    ]

    # Draw edges
    for u, v, w, is_sp, curve in edges:
        x1, y1, _, _ = nodes[u]
        x2, y2, _, _ = nodes[v]
        color = "#16A34A" if is_sp else "#CBD5E1"
        lw = 3.6 if is_sp else 1.5
        z = 2 if is_sp else 1
        
        if curve != 0.0:
            # Curved path using FancyArrowPatch
            arrow = patches.FancyArrowPatch(
                (x1, y1), (x2, y2),
                connectionstyle=f"arc3,rad={curve}",
                color=color, lw=lw, zorder=z
            )
            ax.add_patch(arrow)
            # Label position below cafeteria
            mx = (x1 + x2) / 2
            my = ((y1 + y2) / 2) - 0.55
        else:
            ax.plot([x1, x2], [y1, y2], color=color, lw=lw, zorder=z, ls="-" if is_sp else "--")
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2
        
        weight_box_color = "#DCFCE7" if is_sp else "#FFFFFF"
        weight_text_color = "#14532D" if is_sp else "#475569"
        weight_border = "#16A34A" if is_sp else "#CBD5E1"
        ax.text(mx, my, f"{w}m", ha="center", va="center", fontsize=7.5, fontweight="bold" if is_sp else "normal",
                color=weight_text_color,
                bbox=dict(boxstyle="round,pad=0.15", facecolor=weight_box_color, edgecolor=weight_border, lw=1.0),
                zorder=4)

    # Draw nodes
    for k, (x, y, label, c) in nodes.items():
        is_highlight = k in ["main_gate", "health_center", "gh", "sports_complex"]
        node_border = "#14532D" if is_highlight else c
        node_bg = "#86EFAC" if is_highlight else "#F8FAFC"
        
        node_patch = patches.FancyBboxPatch(
            (x - 0.72, y - 0.28), 1.44, 0.56,
            boxstyle="round,pad=0.08,rounding_size=0.1",
            linewidth=2.0 if is_highlight else 1.5,
            edgecolor=node_border, facecolor=node_bg, zorder=5
        )
        ax.add_patch(node_patch)
        ax.text(x, y, label, ha="center", va="center", fontsize=8.5, 
                fontweight="bold" if is_highlight else "bold", color="#0F172A", zorder=6)

    # Shortest path legend card
    card = patches.FancyBboxPatch(
        (0.6, 0.35), 13.3, 1.25,
        boxstyle="round,pad=0.12,rounding_size=0.1",
        linewidth=1.5, edgecolor="#16A34A", facecolor="#F0FDF4", zorder=3
    )
    ax.add_patch(card)
    ax.text(1.0, 1.25, "Dijkstra Optimal Route Execution Example: Main Gate -> Sports Complex", 
            ha="left", va="center", fontsize=11, fontweight="bold", color="#14532D", zorder=4)
    ax.text(1.0, 0.8, "Computed Shortest Path: Main Gate -> Health Center (180m) -> Gangotri Girls Hostel (240m) -> Sports Complex (280m)\n"
                       "Total Distance: 700 meters  |  Estimated Walking Time: ~8.8 minutes (at 80 m/min)  |  Algorithmic Complexity: O(|E| + |V| log |V|)",
            ha="left", va="center", fontsize=9.2, color="#166534", zorder=4, linespacing=1.3)

    plt.tight_layout()
    out_path = OUTPUT_DIR / "campus_navigation_topology.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.savefig(RESULTS_DIR / "campus_navigation_topology.png", dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


def draw_preprocessing_flowchart():
    fig, ax = plt.subplots(figsize=(14.5, 8.8), dpi=300)
    ax.set_xlim(0, 14.5)
    ax.set_ylim(0, 8.8)
    ax.axis("off")

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Title
    ax.text(7.25, 8.35, "Data Preprocessing, Text Sanitization & Feature Extraction Pipeline", 
            ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(7.25, 7.95, "src/sputnik/preprocessing/cleaner.py & feature_extractor.py — Boilerplate Removal, Sliding Windows & 76-Dim Representation", 
            ha="center", va="center", fontsize=10.5, color="#475569")

    def draw_card(x, y, w, h, title, subtitle_lines, bg="#F1F5F9", border="#64748B", text_color="#0F172A", title_color=None):
        if title_color is None:
            title_color = text_color
        box = patches.FancyBboxPatch(
            (x - w/2, y - h/2), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.1",
            linewidth=1.5, edgecolor=border, facecolor=bg, zorder=2
        )
        ax.add_patch(box)
        top_y = y + h/2 - 0.28
        ax.text(x, top_y, title, ha="center", va="center", fontsize=10, fontweight="bold", color=title_color, zorder=3)
        if subtitle_lines:
            sub_y = top_y - 0.25 - 0.12 * (len(subtitle_lines) - 1) / 2
            ax.text(x, sub_y, "\n".join(subtitle_lines), ha="center", va="center", fontsize=8.2, 
                    color=text_color, zorder=3, linespacing=1.25)

    # Row 1: Cleaning & Normalization (y = 6.4)
    draw_card(2.1, 6.4, 2.7, 1.4, "1. Raw Web Corpus", 
              ["data/raw/scraped_web_pages/", "1,393 HTML Pages + 344 PDFs", "Filtered scrape_log.json metadata"], 
              bg="#EFF6FF", border="#3B82F6", text_color="#1E3A8A")

    draw_card(5.5, 6.4, 2.7, 1.4, "2. PDF Slug Renaming", 
              ["scripts/rename_pdfs_and_clean_text.py", "Timestamp/hash -> clean slugs", "Generates pdf_rename_manifest.json", "Synchronizes scrape_log.json"], 
              bg="#F5F3FF", border="#8B5CF6", text_color="#4C1D95")

    draw_card(8.9, 6.4, 2.7, 1.4, "3. Text & Table Extraction", 
              ["scripts/extract_pdf_texts_and_tables.py", "pdfplumber & pypdf parser", "Outputs: data/raw/pdf_texts/", "Outputs: data/raw/pdf_tables/ CSVs"], 
              bg="#EEF2FF", border="#6366F1", text_color="#312E81")

    draw_card(12.3, 6.4, 2.7, 1.4, "4. Noise & DOM Stripping", 
              ["cleaner.py: strip boilerplate & chrome", "Purge empty states ('Data Not Found')", "Excise CTAs ('Know More', 'Click Here')", "Filter stubs (< 15 words) & dedup hash"], 
              bg="#FFFBEB", border="#F59E0B", text_color="#78350F")

    # Arrows for Row 1
    ax.annotate("", xy=(4.05, 6.4), xytext=(3.55, 6.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#2563EB", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(7.45, 6.4), xytext=(6.95, 6.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#4F46E5", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(10.85, 6.4), xytext=(10.35, 6.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#059669", mutation_scale=14), zorder=3)

    # Connect Row 1 to Row 2
    curve = patches.FancyArrowPatch((12.3, 5.6), (12.3, 4.3),
                                    connectionstyle="arc3,rad=-0.4",
                                    arrowstyle="-|>", lw=1.8, color="#D97706", mutation_scale=14, zorder=3)
    ax.add_patch(curve)

    # Row 2: Segmentation & Feature Extraction (y = 3.5)
    draw_card(12.3, 3.5, 2.7, 1.4, "5. Sliding Window Split", 
              ["Window Size: W = 180 words", "Stride: S = 140 words", "Overlap: O = 40 words", "Preserves boundary semantic context"], 
              bg="#FFF1F2", border="#F43F5E", text_color="#881337")

    draw_card(8.9, 3.5, 2.7, 1.4, "6. Cleaned Corpus JSON", 
              ["data/interim/cleaned_corpus.json", "Standardized knowledge passages", "Deduplicated knowledge vectors", "Ground truth domain categorization"], 
              bg="#F0FDF4", border="#16A34A", text_color="#14532D")

    draw_card(5.5, 3.5, 2.7, 1.4, "7. Feature Extraction", 
              ["src/sputnik/preprocessing/feature_extractor.py", "• 8 Surface structural stats", "• 5 Domain keyword densities", "• 60 Salient TF-IDF n-grams"], 
              bg="#FAF5FF", border="#A855F7", text_color="#581C87")

    draw_card(2.1, 3.5, 2.7, 1.4, "8. Processed ML Dataset", 
              ["data/processed/sputnik_ml_dataset.csv", "Normalized feature columns", "73 Continuous feature inputs", "1 Ground truth target label (0-4)"], 
              bg="#F0FDF4", border="#22C55E", text_color="#15803D")

    # Arrows for Row 2 (right to left)
    ax.annotate("", xy=(10.35, 3.5), xytext=(10.85, 3.5), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#E11D48", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(6.95, 3.5), xytext=(7.45, 3.5), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#16A34A", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(3.55, 3.5), xytext=(4.05, 3.5), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#9333EA", mutation_scale=14), zorder=3)

    # Bottom Summary Box
    summary_box = patches.FancyBboxPatch(
        (0.7, 0.4), 13.1, 1.7,
        boxstyle="round,pad=0.12,rounding_size=0.1",
        linewidth=1.5, edgecolor="#0284C7", facecolor="#F0F9FF", zorder=3
    )
    ax.add_patch(summary_box)
    ax.text(1.1, 1.75, "Key Engineering Advantages of Sputnik Preprocessing Pipeline:", 
            ha="left", va="center", fontsize=11, fontweight="bold", color="#0369A1", zorder=4)
    ax.text(1.1, 1.15, 
            "• PDF Renaming & Tabular Extraction transforms unreadable timestamp/hash filenames into semantic slugs, text, and CSV tables.\n"
            "• Advanced Boilerplate & Empty State Purge strips video fallbacks, framework shells ('Data Not Found'), and UI navigation chrome.\n"
            "• Hash Deduplication (hd = Hash(T[0:500])) eliminates duplicate institutional circulars, preventing test set data leakage.\n"
            "• Sliding Window (W=180, S=140, O=40 words) transforms long administrative documents into uniform, high-granularity passage embeddings.\n"
            "• 76-Dimensional Feature Engineering balances macro document structure, keyword densities, and micro-level TF-IDF n-gram semantics.",
            ha="left", va="center", fontsize=8.6, color="#0C4A6E", zorder=4, linespacing=1.3)

    plt.tight_layout()
    out_path = OUTPUT_DIR / "preprocessing_flowchart.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.savefig(RESULTS_DIR / "preprocessing_flowchart.png", dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


def draw_ml_pipeline_flowchart():
    fig, ax = plt.subplots(figsize=(14.5, 8.8), dpi=300)
    ax.set_xlim(0, 14.5)
    ax.set_ylim(0, 8.8)
    ax.axis("off")

    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Title
    ax.text(7.25, 8.35, "Machine Learning Training, Spatial Clustering & Evaluation Pipeline", 
            ha="center", va="center", fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(7.25, 7.95, "src/sputnik/ml/train_models.py — 10 Supervised Classifiers, 5-Fold Stratified CV, 2D PCA K-Map & Ensembles", 
            ha="center", va="center", fontsize=10.5, color="#475569")

    def draw_card(x, y, w, h, title, subtitle_lines, bg="#F1F5F9", border="#64748B", text_color="#0F172A", title_color=None):
        if title_color is None:
            title_color = text_color
        box = patches.FancyBboxPatch(
            (x - w/2, y - h/2), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.1",
            linewidth=1.5, edgecolor=border, facecolor=bg, zorder=2
        )
        ax.add_patch(box)
        top_y = y + h/2 - 0.28
        ax.text(x, top_y, title, ha="center", va="center", fontsize=10, fontweight="bold", color=title_color, zorder=3)
        if subtitle_lines:
            sub_y = top_y - 0.25 - 0.12 * (len(subtitle_lines) - 1) / 2
            ax.text(x, sub_y, "\n".join(subtitle_lines), ha="center", va="center", fontsize=8.2, 
                    color=text_color, zorder=3, linespacing=1.25)

    # Row 1: Training Setup & Supervised Models (y = 6.4)
    draw_card(2.1, 6.4, 2.7, 1.4, "1. Data Stratification", 
              ["1,780 instances x 73 features", "80/20 Stratified Train/Test split", "5-Fold Stratified Cross-Validation", "Preserves class ratio balance"], 
              bg="#EFF6FF", border="#3B82F6", text_color="#1E3A8A")

    draw_card(5.5, 6.4, 2.7, 1.4, "2. StandardScaler", 
              ["Z-score normalization:", "z = (x - mu) / sigma", "Standardizes all 73 continuous dims", "Guarantees L2-regularization stability"], 
              bg="#EEF2FF", border="#6366F1", text_color="#312E81")

    draw_card(8.9, 6.4, 2.7, 1.4, "3. Supervised Model Zoo", 
              ["Trains 10 distinct architectures:", "• Multinomial Logistic Regression", "• Linear & RBF Kernel SVM", "• Decision Tree, Random Forest, KNN"], 
              bg="#FAF5FF", border="#A855F7", text_color="#581C87")

    draw_card(12.3, 6.4, 2.7, 1.4, "4. Hyperparameter Sweeps", 
              ["Tree depth regularization (d=10)", "KNN neighbor sweep K in [1, 15]", "L-BFGS quasi-Newton solver", "Gini split impurity minimization"], 
              bg="#FFFBEB", border="#F59E0B", text_color="#78350F")

    # Arrows for Row 1
    ax.annotate("", xy=(4.05, 6.4), xytext=(3.55, 6.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#2563EB", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(7.45, 6.4), xytext=(6.95, 6.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#4F46E5", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(10.85, 6.4), xytext=(10.35, 6.4), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#9333EA", mutation_scale=14), zorder=3)

    # Connect Row 1 to Row 2
    curve = patches.FancyArrowPatch((12.3, 5.6), (12.3, 4.3),
                                    connectionstyle="arc3,rad=-0.4",
                                    arrowstyle="-|>", lw=1.8, color="#D97706", mutation_scale=14, zorder=3)
    ax.add_patch(curve)

    # Row 2: Ensembles, Geometry & Evaluation (y = 3.5)
    draw_card(12.3, 3.5, 2.7, 1.4, "5. Ensemble Superiority", 
              ["Gradient Boosting: 92.98% Test Acc", "Soft Voting Classifier: 93.26% CV", "Bagging: 91.57% Test Acc", "Consensus cancels individual bias"], 
              bg="#F0FDF4", border="#16A34A", text_color="#14532D")

    draw_card(8.9, 3.5, 2.7, 1.4, "6. Unsupervised K-Means", 
              ["K-Means clustering (K=5)", "Silhouette validation: s = 0.412", "Elbow WCSS minimization", "Validates 5 structural domains"], 
              bg="#ECFDF5", border="#10B981", text_color="#064E3B")

    draw_card(5.5, 3.5, 2.7, 1.4, "7. 2D PCA K-Map", 
              ["Principal Component Analysis", "Preserves 64% latent variance", "Projects clusters onto 2D manifold", "results/kmap_pca_clusters.png"], 
              bg="#FDF4FF", border="#D946EF", text_color="#701A75")

    draw_card(2.1, 3.5, 2.7, 1.4, "8. Export & Diagnostics", 
              ["results/model_benchmark_comparison.csv", "Normalized confusion matrix heatmaps", "Gini feature importance ranking", "Saved weights in models/*.joblib"], 
              bg="#F8FAFC", border="#64748B", text_color="#0F172A")

    # Arrows for Row 2 (right to left)
    ax.annotate("", xy=(10.35, 3.5), xytext=(10.85, 3.5), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#16A34A", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(6.95, 3.5), xytext=(7.45, 3.5), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#059669", mutation_scale=14), zorder=3)
    ax.annotate("", xy=(3.55, 3.5), xytext=(4.05, 3.5), arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#C026D3", mutation_scale=14), zorder=3)

    # Bottom Summary Box
    summary_box = patches.FancyBboxPatch(
        (0.7, 0.4), 13.1, 1.7,
        boxstyle="round,pad=0.12,rounding_size=0.1",
        linewidth=1.5, edgecolor="#16A34A", facecolor="#F0FDF4", zorder=3
    )
    ax.add_patch(summary_box)
    ax.text(1.1, 1.75, "Empirical Validation Highlights from Model Benchmarking:", 
            ha="left", va="center", fontsize=11, fontweight="bold", color="#15803D", zorder=4)
    ax.text(1.1, 1.15, 
            "• Gradient Boosting achieved 92.98% test accuracy, iteratively reducing pseudo-residuals on boundary text passages.\n"
            "• Soft Voting Ensemble achieved 93.26% 5-fold cross-validation accuracy by fusing linear, margin, and instance probability spaces.\n"
            "• Multinomial Logistic Regression delivered 91.01% test accuracy with ultra-low latency (<1.2 ms/query) for production serving.\n"
            "• K-Means (K=5) and 2D PCA confirm distinct spatial separation between Admissions, Academics, Administration, Campus Life, and Research.",
            ha="left", va="center", fontsize=8.8, color="#14532D", zorder=4, linespacing=1.35)

    plt.tight_layout()
    out_path = OUTPUT_DIR / "ml_pipeline_flowchart.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.savefig(RESULTS_DIR / "ml_pipeline_flowchart.png", dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


if __name__ == "__main__":
    draw_crawler_flowchart()
    draw_system_architecture_flowchart()
    draw_campus_navigation_topology()
    draw_preprocessing_flowchart()
    draw_ml_pipeline_flowchart()

