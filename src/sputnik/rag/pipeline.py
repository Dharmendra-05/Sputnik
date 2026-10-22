"""
Campus RAG Pipeline
Retrieval-Augmented Grounding Pipeline: Pairs document retrieval with
grounded answer synthesis and verifiable institutional citation.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from src.sputnik.rag.document_store import CampusDocumentStore

logger = logging.getLogger("sputnik.rag.pipeline")


class CampusRAGPipeline:
    """End-to-end Classical RAG orchestration for ABV-IIITM campus intelligence."""

    def __init__(self, corpus_path: Path | str = "data/interim/cleaned_corpus.json"):
        self.doc_store = CampusDocumentStore(corpus_path)

    def initialize(self) -> CampusRAGPipeline:
        """Initializes and builds document vectors."""
        self.doc_store.load_and_index()
        return self

    def answer_query(
        self,
        query: str,
        category: str | None = None,
        top_k: int = 3,
    ) -> dict[str, Any]:
        """
        Executes query retrieval and formats grounded response with official citations.
        """
        clean_query = query.strip()
        if not clean_query:
            return {
                "query": query,
                "answer": "Please enter a valid campus inquiry.",
                "passages": [],
                "citations": [],
                "confidence": 0.0,
            }

        passages = self.doc_store.search(clean_query, top_k=top_k, category_filter=category)

        if not passages or passages[0]["similarity_score"] < 0.05:
            return {
                "query": clean_query,
                "answer": (
                    "No exact match was found in the indexed ABV-IIITM documents for this specific phrasing. "
                    "Please refer to the official university portal at https://www.iiitm.ac.in."
                ),
                "passages": [],
                "citations": ["https://www.iiitm.ac.in"],
                "confidence": 0.1,
            }

        top_doc = passages[0]
        citations = list(dict.fromkeys([p["url"] for p in passages if p.get("url")]))

        answer = (
            f"**Information from ABV-IIITM Documentation ({top_doc['category']}):**\n\n"
            f"{top_doc['text']}"
        )

        return {
            "query": clean_query,
            "answer": answer,
            "top_category": top_doc["category"],
            "confidence": top_doc["similarity_score"],
            "passages": passages,
            "citations": citations,
        }
