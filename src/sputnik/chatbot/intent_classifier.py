"""
Sputnik Intent & Campus Domain Classifier
Classical Machine Learning Query Routing Engine

Uses Support Vector Machine (Linear SVM) and Multinomial Logistic Regression
trained on engineered linguistic, domain keyword, and TF-IDF features to route
student queries into 5 campus domains without deep learning dependencies.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from src.sputnik.preprocessing.cleaner import CATEGORIES
from src.sputnik.preprocessing.feature_extractor import (
    compute_keyword_densities,
    compute_linguistic_features,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sputnik.classifier")


class SputnikIntentClassifier:
    """Statistical Machine Learning Classifier for routing student campus queries."""

    def __init__(
        self,
        dataset_path: Path | str = "data/processed/sputnik_ml_dataset.csv",
        model_path: Path | str = "models/sputnik_classifier.joblib",
    ):
        d_path = Path(dataset_path)
        if not d_path.exists():
            if (Path("..") / d_path).exists():
                d_path = Path("..") / d_path
            elif (Path(__file__).resolve().parent.parent.parent.parent / d_path).exists():
                d_path = Path(__file__).resolve().parent.parent.parent.parent / d_path
        self.dataset_path = d_path

        m_path = Path(model_path)
        if not m_path.exists():
            if (Path("..") / m_path).exists():
                m_path = Path("..") / m_path
            elif (Path(__file__).resolve().parent.parent.parent.parent / m_path).exists():
                m_path = Path(__file__).resolve().parent.parent.parent.parent / m_path
        self.model_path = m_path
        self.is_trained = False
        self.categories = CATEGORIES
        self.scaler = StandardScaler()
        self.model = LogisticRegression(max_iter=1000, solver="lbfgs", C=1.0, random_state=42)
        base_svm = LinearSVC(C=1.0, random_state=42)
        self.svm_model = CalibratedClassifierCV(base_svm, cv=3)
        self.feature_columns: list[str] = []

    def fit(self) -> SputnikIntentClassifier:
        """Loads serialized model if available, or trains on the preprocessed campus dataset."""
        # 1. Fast load from pre-trained serialized weights
        if self.model_path.exists():
            try:
                import joblib

                artifact = joblib.load(self.model_path)
                self.model = artifact.get("model", self.model)
                self.svm_model = artifact.get("svm_model", self.svm_model)
                self.scaler = artifact.get("scaler", self.scaler)
                self.feature_columns = artifact.get("feature_columns", self.feature_columns)
                if "categories" in artifact:
                    self.categories = artifact["categories"]
                self.is_trained = True
                logger.info(f"Loaded pre-trained classifier from {self.model_path} (<50ms cold start).")
                return self
            except Exception as e:
                logger.warning(f"Could not load serialized model from {self.model_path}: {e}. Training from CSV.")

        # 2. Train from processed CSV dataset
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Processed dataset not found at {self.dataset_path}")

        df = pd.read_csv(self.dataset_path)
        meta_cols = ["doc_id", "category", "label"]
        self.feature_columns = [c for c in df.columns if c not in meta_cols]

        X = df[self.feature_columns].values
        y = df["label"].values

        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.svm_model.fit(X_scaled, y)
        self.is_trained = True
        logger.info(f"IntentClassifier trained on {len(df)} samples across {len(self.feature_columns)} features.")

        # Save model checkpoint for future sub-50ms cold starts
        try:
            import joblib

            self.model_path.parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(
                {
                    "model": self.model,
                    "svm_model": self.svm_model,
                    "scaler": self.scaler,
                    "feature_columns": self.feature_columns,
                    "categories": self.categories,
                },
                self.model_path,
            )
            logger.info(f"Persisted trained model weights to {self.model_path}")
        except Exception as e:
            logger.warning(f"Failed to cache model to {self.model_path}: {e}")

        return self

    def extract_query_features(self, query: str) -> np.ndarray:
        """Transforms a user query into the standard feature vector space."""
        ling = compute_linguistic_features(query)
        kw = compute_keyword_densities(query)

        vec = np.zeros(len(self.feature_columns))
        for idx, col in enumerate(self.feature_columns):
            if col in ling:
                vec[idx] = ling[col]
            elif col in kw:
                vec[idx] = kw[col]
            # TF-IDF query tokens
            elif col.startswith("tfidf_"):
                token = col.replace("tfidf_", "").replace("_", " ")
                if token in query.lower():
                    vec[idx] = 1.0

        return vec

    def predict(self, query: str, use_svm: bool = False) -> dict[str, Any]:
        """Predicts the campus domain and confidence score for a query."""
        if not self.is_trained:
            self.fit()

        vec = self.extract_query_features(query)
        vec_scaled = self.scaler.transform([vec])

        clf = self.svm_model if use_svm else self.model
        probs = clf.predict_proba(vec_scaled)[0]
        pred_idx = int(np.argmax(probs))
        confidence = float(probs[pred_idx])
        predicted_category = self.categories[pred_idx]

        return {
            "query": query,
            "category": predicted_category,
            "category_id": pred_idx,
            "confidence": round(confidence, 4),
            "model_type": "Support Vector Machine (Linear SVM)" if use_svm else "Multinomial Logistic Regression",
            "probabilities": {
                cat: round(float(probs[i]), 4) for i, cat in enumerate(self.categories)
            },
        }
