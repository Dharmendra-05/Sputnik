"""
Sputnik Machine Learning Model Suite & K-Map Analysis Engine
Phase 2 - Algorithms, Clustering, and Diagnostics

Implements:
1. Data transformation (StandardScaler, Stratified Split)
2. Unsupervised Clustering & K-Map:
   - K-Means with Elbow & Silhouette analysis
   - PCA 2D projection and Cluster Mapping (K-Map)
3. Supervised Classification:
   - Multinomial Logistic Regression
   - Decision Tree Classifier
   - Random Forest Classifier
   - K-Nearest Neighbors (KNN with K-sweep)
   - Ensemble Learning (Voting, Bagging, Gradient Boosting)
4. Model Evaluation & Diagnostics:
   - Confusion matrices (raw & normalized heatmaps)
   - 5-Fold Stratified Cross-Validation
   - Precision, Recall, F1-Score (Macro & Weighted)
   - Metrics summary tables and visualization plots

Outputs saved to results/ directory.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for headless execution
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.ensemble import (
    BaggingClassifier,
    GradientBoostingClassifier,
    RandomForestClassifier,
    VotingClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    adjusted_rand_score,
    classification_report,
    completeness_score,
    confusion_matrix,
    f1_score,
    homogeneity_score,
    precision_score,
    recall_score,
    silhouette_score,
    v_measure_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, plot_tree

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sputnik.ml")

# Professional Plot Aesthetics
sns.set_theme(style="whitegrid", font="sans-serif")
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "figure.titlesize": 14,
})


def train_and_evaluate_all_models(
    data_path: Path,
    results_dir: Path,
    random_state: int = 42,
) -> dict[str, Any]:
    """
    Orchestrates full ML training, K-Map clustering, and evaluation pipeline.
    """
    data_path = Path(data_path)
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    clustering_dir = results_dir / "clustering"
    clustering_dir.mkdir(parents=True, exist_ok=True)
    classification_dir = results_dir / "classification"
    classification_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir = results_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    cm_dir = results_dir / "confusion_matrices"
    cm_dir.mkdir(parents=True, exist_ok=True)
    flowcharts_dir = results_dir / "flowcharts"
    flowcharts_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Dataset
    logger.info(f"Loading processed dataset from {data_path}...")
    df = pd.read_csv(data_path)
    
    meta_cols = ["doc_id", "category", "label"]
    feature_cols = [c for c in df.columns if c not in meta_cols]
    
    X = df[feature_cols].values
    y = df["label"].values
    categories = sorted(df["category"].unique())
    class_names = [f"C{i}: {cat[:18]}" for i, cat in enumerate(categories)]

    logger.info(f"Dataset shape: {X.shape[0]} samples, {X.shape[1]} features, {len(categories)} classes")

    # 2. Stratified Train / Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=random_state, stratify=y
    )

    # 3. Feature Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    X_all_scaled = scaler.transform(X)

    # -------------------------------------------------------------------------
    # UNSUPERVISED LEARNING: K-Means Clustering & K-Map
    # -------------------------------------------------------------------------
    logger.info("Executing Unsupervised Learning (K-Means & PCA K-Map)...")
    from sklearn.cluster import KMeans

    # K-sweep for Elbow and Silhouette
    k_range = list(range(2, 9))
    inertias: list[float] = []
    silhouettes: list[float] = []

    for k in k_range:
        km_test = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        km_labels = km_test.fit_predict(X_all_scaled)
        inertias.append(float(km_test.inertia_))
        silhouettes.append(float(silhouette_score(X_all_scaled, km_labels, sample_size=3000, random_state=random_state)))

    # Optimal K-Means (K=5)
    optimal_k = 5
    kmeans = KMeans(n_clusters=optimal_k, random_state=random_state, n_init=15)
    cluster_labels = kmeans.fit_predict(X_all_scaled)

    # Cluster vs Ground Truth Evaluation
    cluster_metrics = {
        "silhouette_score": round(float(silhouette_score(X_all_scaled, cluster_labels, sample_size=3000, random_state=random_state)), 4),
        "homogeneity_score": round(float(homogeneity_score(y, cluster_labels)), 4),
        "completeness_score": round(float(completeness_score(y, cluster_labels)), 4),
        "v_measure_score": round(float(v_measure_score(y, cluster_labels)), 4),
        "adjusted_rand_index": round(float(adjusted_rand_score(y, cluster_labels)), 4),
    }
    logger.info(f"K-Means Clustering Metrics (K=5): {cluster_metrics}")

    # PCA 2D Projection for K-Map Visualization
    pca = PCA(n_components=2, random_state=random_state)
    X_pca = pca.fit_transform(X_all_scaled)
    var_exp = pca.explained_variance_ratio_

    # Plot 1: K-Map 2D Cluster Map (Side-by-side: K-Means Clusters vs Ground Truth Classes)
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    scatter1 = axes[0].scatter(
        X_pca[:, 0], X_pca[:, 1], c=cluster_labels, cmap="tab10", alpha=0.6, s=30
    )
    axes[0].set_title(f"Unsupervised K-Means Clusters (K={optimal_k})")
    axes[0].set_xlabel(f"PC1 ({var_exp[0]*100:.1f}% var)")
    axes[0].set_ylabel(f"PC2 ({var_exp[1]*100:.1f}% var)")
    plt.colorbar(scatter1, ax=axes[0], label="Cluster ID")

    scatter2 = axes[1].scatter(
        X_pca[:, 0], X_pca[:, 1], c=y, cmap="viridis", alpha=0.6, s=30
    )
    axes[1].set_title("Ground-Truth Campus Categories")
    axes[1].set_xlabel(f"PC1 ({var_exp[0]*100:.1f}% var)")
    axes[1].set_ylabel(f"PC2 ({var_exp[1]*100:.1f}% var)")
    plt.colorbar(scatter2, ax=axes[1], label="Category ID")

    plt.suptitle("Sputnik Campus Corpus: 2D PCA Dimensionality Reduction & K-Map", fontsize=15)
    plt.tight_layout()
    kmap_fig_path = clustering_dir / "kmap_pca_clusters.png"
    plt.savefig(kmap_fig_path, dpi=300)
    plt.close()

    # Plot 2: K-Means Elbow & Silhouette Curve
    fig, ax1 = plt.subplots(figsize=(8, 5))
    color = "tab:blue"
    ax1.set_xlabel("Number of Clusters (K)")
    ax1.set_ylabel("Inertia (Within-Cluster Sum of Squares)", color=color)
    ax1.plot(k_range, inertias, "o-", color=color, linewidth=2, label="Inertia")
    ax1.tick_params(axis="y", labelcolor=color)

    ax2 = ax1.twinx()
    color = "tab:red"
    ax2.set_ylabel("Silhouette Score", color=color)
    ax2.plot(k_range, silhouettes, "s--", color=color, linewidth=2, label="Silhouette Score")
    ax2.tick_params(axis="y", labelcolor=color)

    plt.title("K-Means Parameter Optimization (Elbow & Silhouette Analysis)")
    plt.tight_layout()
    elbow_fig_path = clustering_dir / "kmeans_elbow_silhouette.png"
    plt.savefig(elbow_fig_path, dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # SUPERVISED LEARNING: Models Definition & Training
    # -------------------------------------------------------------------------
    logger.info("Training Supervised ML Classifiers...")

    # Individual Base Models
    lr_model = LogisticRegression(
        max_iter=1000, solver="lbfgs", C=1.0, random_state=random_state
    )
    dt_model = DecisionTreeClassifier(
        criterion="gini", max_depth=10, min_samples_split=4, random_state=random_state
    )
    rf_model = RandomForestClassifier(
        n_estimators=100, max_depth=14, min_samples_split=3, random_state=random_state, n_jobs=-1
    )
    knn_model = KNeighborsClassifier(
        n_neighbors=5, weights="distance", metric="euclidean"
    )

    # Ensemble Models
    voting_hard = VotingClassifier(
        estimators=[("lr", lr_model), ("rf", rf_model), ("knn", knn_model)],
        voting="hard"
    )
    voting_soft = VotingClassifier(
        estimators=[("lr", lr_model), ("rf", rf_model), ("knn", knn_model)],
        voting="soft"
    )
    bagging_model = BaggingClassifier(
        estimator=DecisionTreeClassifier(max_depth=10, random_state=random_state),
        n_estimators=40,
        random_state=random_state,
        n_jobs=-1
    )
    grad_boost = GradientBoostingClassifier(
        n_estimators=80, learning_rate=0.1, max_depth=4, random_state=random_state
    )

    # Support Vector Machines
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.svm import LinearSVC, SVC
    svm_linear = CalibratedClassifierCV(LinearSVC(C=1.0, random_state=random_state), cv=3)
    svm_rbf = CalibratedClassifierCV(SVC(kernel="rbf", C=1.0, max_iter=2500, random_state=random_state), cv=3)

    models: dict[str, Any] = {
        "Logistic Regression": (lr_model, X_train_scaled, X_test_scaled),
        "Decision Tree": (dt_model, X_train, X_test),
        "Random Forest": (rf_model, X_train, X_test),
        "K-Nearest Neighbors (KNN)": (knn_model, X_train_scaled, X_test_scaled),
        "Support Vector Machine (Linear SVM)": (svm_linear, X_train_scaled, X_test_scaled),
        "Support Vector Machine (RBF SVM)": (svm_rbf, X_train_scaled, X_test_scaled),
        "Ensemble (Voting Soft)": (voting_soft, X_train_scaled, X_test_scaled),
        "Ensemble (Voting Hard)": (voting_hard, X_train_scaled, X_test_scaled),
        "Ensemble (Bagging)": (bagging_model, X_train, X_test),
        "Ensemble (Gradient Boosting)": (grad_boost, X_train, X_test),
    }

    # Evaluate Each Model
    results_records: list[dict[str, Any]] = []
    cv_kfold = StratifiedKFold(n_splits=5, shuffle=True, random_state=random_state)

    for name, (clf, train_x, test_x) in models.items():
        logger.info(f"Training and evaluating: {name}...")
        clf.fit(train_x, y_train)
        y_pred = clf.predict(test_x)

        # Cross Validation on Training Split
        cv_scores = cross_val_score(clf, train_x, y_train, cv=cv_kfold, scoring="accuracy", n_jobs=-1)

        acc = accuracy_score(y_test, y_pred)
        prec_macro = precision_score(y_test, y_pred, average="macro", zero_division=0)
        rec_macro = recall_score(y_test, y_pred, average="macro", zero_division=0)
        f1_macro = f1_score(y_test, y_pred, average="macro", zero_division=0)
        f1_weighted = f1_score(y_test, y_pred, average="weighted", zero_division=0)

        results_records.append({
            "Model": name,
            "Accuracy": round(float(acc), 4),
            "F1-Macro": round(float(f1_macro), 4),
            "F1-Weighted": round(float(f1_weighted), 4),
            "Precision-Macro": round(float(prec_macro), 4),
            "Recall-Macro": round(float(rec_macro), 4),
            "CV-Mean": round(float(cv_scores.mean()), 4),
            "CV-Std": round(float(cv_scores.std()), 4),
        })

        # Generate Confusion Matrix Heatmap
        cm = confusion_matrix(y_test, y_pred)
        cm_norm = confusion_matrix(y_test, y_pred, normalize="true")

        fig, ax = plt.subplots(figsize=(7, 6))
        sns.heatmap(
            cm_norm,
            annot=True,
            fmt=".2%",
            cmap="Blues",
            cbar=False,
            xticklabels=class_names,
            yticklabels=class_names,
            ax=ax,
        )
        ax.set_title(f"Confusion Matrix: {name}\nAccuracy: {acc*100:.2f}% | F1-Macro: {f1_macro:.3f}")
        ax.set_xlabel("Predicted Label")
        ax.set_ylabel("True Ground-Truth Label")
        plt.xticks(rotation=30, ha="right")
        plt.yticks(rotation=0)
        plt.tight_layout()

        safe_name = name.lower().replace(" ", "_").replace("(", "").replace(")", "")
        cm_path = cm_dir / f"cm_{safe_name}.png"
        plt.savefig(cm_path, dpi=250)
        plt.close()

    # Create Comparison DataFrame
    results_df = pd.DataFrame(results_records).sort_values(by="Accuracy", ascending=False)
    results_csv_path = metrics_dir / "model_benchmark_comparison.csv"
    results_df.to_csv(results_csv_path, index=False)
    logger.info(f"Model benchmark results saved to {results_csv_path}")

    # Plot 3: Model Performance Comparison Bar Chart
    plt.figure(figsize=(12, 6))
    plot_df = results_df.melt(
        id_vars=["Model"],
        value_vars=["Accuracy", "F1-Macro", "CV-Mean"],
        var_name="Metric",
        value_name="Score"
    )
    ax = sns.barplot(data=plot_df, x="Model", y="Score", hue="Metric", palette="mako")
    plt.title("Comparative Performance of Machine Learning Classifiers on Sputnik Dataset")
    plt.ylim(0.0, 1.05)
    plt.xticks(rotation=25, ha="right")
    for p in ax.patches:
        h = p.get_height()
        if h > 0.05:
            ax.annotate(f"{h:.2f}", (p.get_x() + p.get_width() / 2.0, h),
                        ha="center", va="bottom", fontsize=8, xytext=(0, 2),
                        textcoords="offset points")
    plt.tight_layout()
    chart_path = classification_dir / "model_comparison_barchart.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()

    # Plot 4: Random Forest Feature Importance
    rf_fitted = models["Random Forest"][0]
    importances = rf_fitted.feature_importances_
    top_indices = np.argsort(importances)[::-1][:15]
    top_features = [feature_cols[i] for i in top_indices]
    top_scores = importances[top_indices]

    plt.figure(figsize=(10, 6))
    sns.barplot(x=top_scores, y=top_features, palette="viridis")
    plt.title("Top 15 Most Informative Features (Random Forest Feature Importances)")
    plt.xlabel("Gini Importance Score")
    plt.tight_layout()
    feat_path = classification_dir / "feature_importance.png"
    plt.savefig(feat_path, dpi=300)
    plt.close()

    # Plot 5: KNN Parameter Tuning (K-Sweep)
    k_vals = [1, 3, 5, 7, 9, 11, 15]
    knn_accs: list[float] = []
    for k in k_vals:
        k_clf = KNeighborsClassifier(n_neighbors=k, weights="distance")
        k_clf.fit(X_train_scaled, y_train)
        knn_accs.append(accuracy_score(y_test, k_clf.predict(X_test_scaled)))

    plt.figure(figsize=(8, 4.5))
    plt.plot(k_vals, knn_accs, "o-", color="purple", linewidth=2, markersize=7)
    plt.title("KNN Performance Across Different K Values (Hyperparameter Tuning)")
    plt.xlabel("Number of Neighbors (K)")
    plt.ylabel("Test Accuracy")
    plt.xticks(k_vals)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    knn_sweep_path = classification_dir / "knn_k_sweep.png"
    plt.savefig(knn_sweep_path, dpi=250)
    plt.close()

    # Plot 6: Decision Tree Visualization
    logger.info("Generating interpretable Decision Tree visualization...")
    dt_fitted = models["Decision Tree"][0]
    fig, ax = plt.subplots(figsize=(24, 11), dpi=300)
    class_labels = [str(c) for c in categories]
    plot_tree(
        dt_fitted,
        max_depth=3,
        feature_names=feature_cols,
        class_names=class_labels,
        filled=True,
        rounded=True,
        fontsize=8,
        ax=ax,
        precision=2,
    )
    plt.title("Sputnik Decision Tree Architecture (Top 3 Decision Hierarchy Levels)", fontsize=16, pad=15)
    plt.tight_layout()
    dt_viz_path = classification_dir / "decision_tree_visualization.png"
    plt.savefig(dt_viz_path, dpi=300, bbox_inches="tight")
    plt.close()

    # Copy to report assets if available
    report_assets = Path("report/assets")
    if report_assets.exists():
        import shutil
        shutil.copy(dt_viz_path, report_assets / "decision_tree_visualization.png")


    # Summary payload
    summary_output = {
        "dataset_samples": len(df),
        "num_features": len(feature_cols),
        "categories": categories,
        "cluster_metrics": cluster_metrics,
        "results": results_records,
        "top_model": results_records[0]["Model"],
        "top_accuracy": results_records[0]["Accuracy"],
    }

    with open(metrics_dir / "experiment_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary_output, f, indent=2)

    # Persist top-performing model weights to models/
    try:
        import joblib

        models_dir = Path("models")
        models_dir.mkdir(parents=True, exist_ok=True)
        top_name = summary_output["top_model"]
        top_clf = models[top_name][0]
        joblib.dump(
            {
                "top_model_name": top_name,
                "model": top_clf,
                "scaler": scaler,
                "feature_columns": feature_cols,
                "categories": categories,
                "accuracy": summary_output["top_accuracy"],
            },
            models_dir / "sputnik_classifier.joblib",
        )
        logger.info(f"Top model '{top_name}' serialized to {models_dir / 'sputnik_classifier.joblib'}")
    except Exception as e:
        logger.warning(f"Failed to serialize top model: {e}")

    logger.info(f"Execution complete! Best model: {summary_output['top_model']} ({summary_output['top_accuracy']*100:.2f}%)")
    return summary_output


# Alias for backward compatibility
train_and_evaluate = train_and_evaluate_all_models


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Train and Evaluate Sputnik ML Models")
    parser.add_argument("--data", default="data/processed/sputnik_ml_dataset.csv", help="Dataset CSV path")
    parser.add_argument("--results-dir", default="results", help="Directory to save charts and metrics")
    args = parser.parse_args()

    train_and_evaluate_all_models(Path(args.data), Path(args.results_dir))
