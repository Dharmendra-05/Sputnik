"""
Campus Document Store & Vector Space Index
Classical TF-IDF and Inverted Indexing for ABV-IIITM campus documents.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger("sputnik.rag.store")


class CampusDocumentStore:
    """Manages passage indexing and statistical vector space similarity search."""

    def __init__(self, corpus_path: Path | str = "data/interim/cleaned_corpus.json"):
        path = Path(corpus_path)
        if not path.exists():
            if (Path("..") / path).exists():
                path = Path("..") / path
            elif (Path(__file__).resolve().parent.parent.parent.parent / path).exists():
                path = Path(__file__).resolve().parent.parent.parent.parent / path
        self.corpus_path = path
        self.documents: list[dict[str, Any]] = []
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True,
            stop_words="english",
        )
        self.tfidf_matrix: np.ndarray | None = None
        self._is_indexed = False

    def load_and_index(self) -> CampusDocumentStore:
        """Loads cleaned corpus and builds TF-IDF vector matrix."""
        if not self.corpus_path.exists():
            raise FileNotFoundError(f"Corpus file not found: {self.corpus_path}")

        with open(self.corpus_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        texts = [doc.get("clean_text", "") for doc in self.documents]
        logger.info(f"Indexing {len(texts)} documents in CampusDocumentStore...")
        self.tfidf_matrix = self.vectorizer.fit_transform(texts)
        self._is_indexed = True
        logger.info("Vector space matrix construction complete.")
        return self

    def search(
        self,
        query: str,
        top_k: int = 3,
        category_filter: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Calculates cosine similarity between query vector and indexed document vectors.
        Returns top-k most similar passages with metadata and source citations.
        """
        if not self._is_indexed or self.tfidf_matrix is None:
            self.load_and_index()

        q_vec = self.vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self.tfidf_matrix)[0]

        # Apply category filter if provided
        ranked_indices = np.argsort(sims)[::-1]
        results: list[dict[str, Any]] = []

        for idx in ranked_indices:
            score = float(sims[idx])
            doc = self.documents[idx]
            cat = doc.get("category", "General")

            if category_filter and cat.lower() != category_filter.lower():
                continue

            results.append({
                "doc_id": doc.get("doc_id", f"doc_{idx}"),
                "category": cat,
                "text": doc.get("clean_text", ""),
                "similarity_score": round(score, 4),
                "url": doc.get("url", "https://www.iiitm.ac.in"),
            })

            if len(results) >= top_k:
                break

        return results
