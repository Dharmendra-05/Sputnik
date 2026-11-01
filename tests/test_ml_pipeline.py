"""
Sputnik Machine Learning Pipeline Test Suite
Phase 4 - Verification & DoD Gate

Tests:
1. Data cleaning output integrity
2. Tabular feature dataset dimensions and zero-null assertions
3. Model evaluation benchmarks and metric sanity
4. Visual diagnostic artifacts (K-Map, Confusion Matrices)
5. Jupyter Notebook structure and execution completeness
"""

import json
import sys
from pathlib import Path
import pandas as pd
import pytest

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def test_cleaned_corpus_integrity():
    corpus_path = Path("data/interim/cleaned_corpus.json")
    assert corpus_path.exists(), "Cleaned corpus JSON does not exist"
    with open(corpus_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) >= 500, f"Expected >= 500 cleaned documents, found {len(data)}"
    
    categories = set(d["category"] for d in data)
    assert len(categories) == 5, f"Expected 5 campus categories, found {len(categories)}"
    for item in data[:20]:
        assert len(item["clean_text"]) > 20, "Cleaned text too short"
        assert item["word_count"] > 5, "Word count too small"


def test_processed_dataset_integrity():
    dataset_path = Path("data/processed/sputnik_ml_dataset.csv")
    assert dataset_path.exists(), "Processed ML dataset does not exist"
    df = pd.read_csv(dataset_path)
    assert df.shape[0] >= 500, f"Expected >= 500 rows, got {df.shape[0]}"
    assert df.shape[1] >= 20, f"Expected >= 20 feature columns, got {df.shape[1]}"
    assert set(df["label"].unique()) == {0, 1, 2, 3, 4}, "Target labels must be {0, 1, 2, 3, 4}"
    assert df.isnull().sum().sum() == 0, "Dataset must contain zero null/NaN values"


def test_model_benchmark_results():
    results_path = Path("results/metrics/model_benchmark_comparison.csv")
    if not results_path.exists():
        results_path = Path("results/model_benchmark_comparison.csv")
    assert results_path.exists(), "Model benchmark comparison CSV does not exist"
    df = pd.read_csv(results_path)
    assert len(df) >= 5, "Expected at least 5 benchmarked models"
    
    model_names = set(df["Model"].str.lower())
    assert any("logistic" in m for m in model_names), "Logistic Regression missing"
    assert any("tree" in m for m in model_names), "Decision Tree missing"
    assert any("forest" in m for m in model_names), "Random Forest missing"
    assert any("neighbors" in m or "knn" in m for m in model_names), "KNN missing"
    assert any("ensemble" in m for m in model_names), "Ensemble learning missing"
    
    best_acc = df["Accuracy"].max()
    assert best_acc >= 0.85, f"Best model accuracy too low: {best_acc:.2%}"


def test_visual_artifacts_and_kmap():
    kmap_fig = Path("results/clustering/kmap_pca_clusters.png")
    if not kmap_fig.exists():
        kmap_fig = Path("results/kmap_pca_clusters.png")

    elbow_fig = Path("results/clustering/kmeans_elbow_silhouette.png")
    if not elbow_fig.exists():
        elbow_fig = Path("results/kmeans_elbow_silhouette.png")

    cm_dir = Path("results/confusion_matrices")
    
    assert kmap_fig.exists() and kmap_fig.stat().st_size > 10000, "K-Map PCA plot missing or empty"
    assert elbow_fig.exists() and elbow_fig.stat().st_size > 10000, "Elbow plot missing or empty"
    assert cm_dir.exists(), "Confusion matrices directory missing"
    
    cm_files = list(cm_dir.glob("*.png"))
    assert len(cm_files) >= 5, f"Expected >= 5 confusion matrix plots, found {len(cm_files)}"

    dt_fig = Path("results/classification/decision_tree_visualization.png")
    if not dt_fig.exists():
        dt_fig = Path("results/decision_tree_visualization.png")
    assert dt_fig.exists() and dt_fig.stat().st_size > 10000, "Decision Tree visualization plot missing or empty"

    barchart = Path("results/classification/model_comparison_barchart.png")
    if not barchart.exists():
        barchart = Path("results/model_comparison_barchart.png")
    assert barchart.exists() and barchart.stat().st_size > 10000, "Model comparison bar chart missing"

    feat_fig = Path("results/classification/feature_importance.png")
    if not feat_fig.exists():
        feat_fig = Path("results/feature_importance.png")
    assert feat_fig.exists() and feat_fig.stat().st_size > 10000, "Feature importance plot missing"

    summary_json = Path("results/metrics/experiment_summary.json")
    if not summary_json.exists():
        summary_json = Path("results/experiment_summary.json")
    assert summary_json.exists() and summary_json.stat().st_size > 500, "Experiment summary JSON missing"

    flowchart_dir = Path("results/flowcharts")
    assert flowchart_dir.exists(), "Flowcharts directory missing in results/flowcharts"
    flowcharts = list(flowchart_dir.glob("*.png"))
    assert len(flowcharts) >= 10, f"Expected >= 10 flowcharts, found {len(flowcharts)}"



def test_jupyter_notebook_completeness():
    nb_path = Path("notebooks/sputnik_machine_learning_pipeline.ipynb")
    assert nb_path.exists(), "Jupyter Notebook does not exist"
    with open(nb_path, "r", encoding="utf-8") as f:
        nb_data = json.load(f)
    assert nb_data.get("nbformat") == 4, "Notebook must be nbformat v4"
    assert len(nb_data.get("cells", [])) >= 10, "Notebook has insufficient cells"
    
    # Check algorithms mentioned in markdown
    all_content = json.dumps(nb_data).lower()
    for term in ["random forest", "knn", "confusion matrix", "k-means", "logistic regression", "ensemble"]:
        assert term in all_content, f"Required term '{term}' not found in notebook content"


def test_chatbot_engine():
    from src.sputnik.chatbot.engine import SputnikChatbot
    bot = SputnikChatbot()
    response = bot.ask("What are the hostel rules and mess timings?")
    assert "answer" in response, "Response must contain 'answer'"
    assert "category" in response, "Response must contain 'category'"
    assert "sources" in response, "Response must contain sources list"
    assert len(response["sources"]) > 0, "Response must cite at least one source document"
    assert response["confidence"] >= 0.0, "Confidence must be non-negative"


def test_rag_pipeline():
    from src.sputnik.rag import CampusRAGPipeline
    rag = CampusRAGPipeline()
    res = rag.answer_query("Where is the hostel mess?")
    assert "answer" in res
    assert "citations" in res
    assert len(res["citations"]) > 0


def test_campus_navigation_router():
    from src.sputnik.navigation import CampusRouter
    router = CampusRouter()
    nav = router.find_shortest_path("main_gate", "sports_complex")
    assert nav["distance_meters"] > 0
    assert len(nav["path_nodes"]) >= 2
    assert len(nav["instructions"]) >= 1
    assert "path_coordinates" in nav
    assert len(nav["path_coordinates"]) >= 2
    assert "zones_traversed" in nav
    assert "main_campus" in nav["zones_traversed"]

    # Test multi-campus route across Tansen Road to faculty residences
    nav_fac = router.find_shortest_path("main_gate", "faculty_apartments")
    assert nav_fac["distance_meters"] > 0
    assert "faculty_campus" in nav_fac["zones_traversed"]

    # Test route to disability sports center
    nav_dis = router.find_shortest_path("bh1", "disability_sports_center")
    assert nav_dis["distance_meters"] > 0
    assert "disability_sports_campus" in nav_dis["zones_traversed"]


def test_latex_report_pdf():
    pdf_path = Path("report/report.pdf")
    assert pdf_path.exists(), "Compiled LaTeX report PDF must exist at report/report.pdf"
    assert pdf_path.stat().st_size > 1_000_000, f"Report PDF too small ({pdf_path.stat().st_size} bytes)"


if __name__ == "__main__":
    test_cleaned_corpus_integrity()
    print("✅ test_cleaned_corpus_integrity passed")
    test_processed_dataset_integrity()
    print("✅ test_processed_dataset_integrity passed")
    test_model_benchmark_results()
    print("✅ test_model_benchmark_results passed")
    test_visual_artifacts_and_kmap()
    print("✅ test_visual_artifacts_and_kmap passed")
    test_jupyter_notebook_completeness()
    print("✅ test_jupyter_notebook_completeness passed")
    test_chatbot_engine()
    print("✅ test_chatbot_engine passed")
    test_latex_report_pdf()
    print("✅ test_latex_report_pdf passed")
    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")
