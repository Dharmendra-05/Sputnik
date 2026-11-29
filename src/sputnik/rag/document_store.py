"""
Campus Document Store & Vector Space Index
Classical TF-IDF and Inverted Indexing for ABV-IIITM campus documents.
"""

from __future__ import annotations

import json
import logging
import re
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
            ngram_range=(1, 1),
            stop_words="english",
            min_df=2,
            sublinear_tf=True,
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
        sims = cosine_similarity(q_vec, self.tfidf_matrix)[0].copy()

        # Exact token and entity boosting
        q_tokens = [
            t.lower() for t in re.findall(r"[a-zA-Z0-9]+", query)
            if len(t) >= 3 and t.lower() not in {"who", "the", "and", "for", "about", "tell", "what", "where", "which"}
        ]
        if q_tokens:
            for idx, doc in enumerate(self.documents):
                txt_low = doc.get("clean_text", "").lower() + " " + doc.get("title", "").lower()
                matched_cnt = sum(1 for tok in q_tokens if tok in txt_low)
                if matched_cnt == len(q_tokens):
                    sims[idx] += 0.40
                elif matched_cnt >= 2:
                    sims[idx] += 0.15

                if doc.get("source_type") in {"faculty_directory", "faculty_biography", "laboratory_profile"} and matched_cnt >= 1:
                    sims[idx] += 0.10

        ranked_indices = np.argsort(sims)[::-1]
        category_results: list[dict[str, Any]] = []
        global_results: list[dict[str, Any]] = []

        for idx in ranked_indices:
            score = float(sims[idx])
            doc = self.documents[idx]
            cat = doc.get("category", "General")

            entry = {
                "doc_id": doc.get("doc_id", f"doc_{idx}"),
                "category": cat,
                "text": doc.get("clean_text", ""),
                "similarity_score": round(score, 4),
                "url": doc.get("url", "https://www.iiitm.ac.in"),
            }

            if category_filter and cat.lower() == category_filter.lower():
                category_results.append(entry)
                if len(category_results) >= top_k:
                    break
            else:
                if len(global_results) < top_k:
                    global_results.append(entry)

        # Global fallback if global top match is significantly stronger than category result
        if category_results and global_results:
            if global_results[0]["similarity_score"] >= 0.50 and global_results[0]["similarity_score"] - category_results[0]["similarity_score"] >= 0.15:
                return global_results[:top_k]

        if category_results:
            return category_results[:top_k]
        return global_results[:top_k]
