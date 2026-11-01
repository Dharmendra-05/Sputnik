"""
Sputnik Classical Knowledge Retriever
Vector Space Model & Cluster Search Engine

Implements TF-IDF Cosine Similarity and K-Means cluster-directed indexing over
1,780 cleaned campus passages without neural embeddings or deep learning models.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sputnik.retriever")


class SputnikKnowledgeRetriever:
    """Retrieves verified campus knowledge excerpts using TF-IDF cosine similarity."""

    def __init__(
        self,
        corpus_path: Path | str = "data/interim/cleaned_corpus.json",
        n_clusters: int = 5,
    ):
        self.corpus_path = Path(corpus_path)
        self.n_clusters = n_clusters
        self.documents: list[dict[str, Any]] = []
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            max_features=2500,
            sublinear_tf=True,
        )
        self.tfidf_matrix = None
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        self.cluster_assignments = None
        self.is_indexed = False

    def build_index(self) -> SputnikKnowledgeRetriever:
        """Builds TF-IDF vector matrix and K-Means cluster indices over campus documents."""
        if not self.corpus_path.exists():
            raise FileNotFoundError(f"Cleaned corpus not found at {self.corpus_path}")

        with open(self.corpus_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        texts = [doc["clean_text"] for doc in self.documents]
        logger.info(f"Indexing {len(texts)} campus knowledge passages...")

        self.tfidf_matrix = self.vectorizer.fit_transform(texts)
        self.cluster_assignments = self.kmeans.fit_predict(self.tfidf_matrix)

        for i, doc in enumerate(self.documents):
            doc["cluster_id"] = int(self.cluster_assignments[i])

        self.is_indexed = True
        logger.info("TF-IDF Vector Space and K-Means Index built successfully.")
        return self

    def retrieve(
        self,
        query: str,
        category: str | None = None,
        top_k: int = 3,
        min_similarity: float = 0.05,
    ) -> list[dict[str, Any]]:
        """
        Retrieves the top-K most relevant text passages for a given query.
        Filters by category if specified.
        """
        if not self.is_indexed:
            self.build_index()

        query_vec = self.vectorizer.transform([query])
        sim_scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()

        # If category is provided, prioritize matching domain
        ranked_indices = np.argsort(sim_scores)[::-1]

        category_results = []
        global_results = []

        for idx in ranked_indices:
            score = float(sim_scores[idx])
            if score < min_similarity:
                continue

            doc = self.documents[idx]
            doc_cat = doc.get("category", "")
            
            entry = {
                "doc_id": doc.get("doc_id", ""),
                "category": doc_cat,
                "url": doc.get("url", "https://www.iiitm.ac.in"),
                "text": doc.get("clean_text", ""),
                "similarity_score": round(score, 4),
                "adjusted_score": round(score, 4),
                "cluster_id": doc.get("cluster_id", 0),
            }

            if category and doc_cat.lower() == category.lower():
                category_results.append(entry)
                if len(category_results) >= top_k:
                    break
            else:
                if len(global_results) < top_k:
                    global_results.append(entry)

        # Prefer strictly category-matched passages; fallback to global if none found
        if category_results:
            return category_results[:top_k]
        return global_results[:top_k]
