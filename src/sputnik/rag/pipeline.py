"""
Campus RAG Pipeline
Retrieval-Augmented Grounding Pipeline: Pairs document retrieval with
grounded answer synthesis and verifiable institutional citation.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from src.sputnik.chatbot.grounded_verifier import SputnikGroundedVerifier
from src.sputnik.chatbot.intent_classifier import SputnikIntentClassifier
from src.sputnik.rag.document_store import CampusDocumentStore

logger = logging.getLogger("sputnik.rag.pipeline")


class CampusRAGPipeline:
    """End-to-end Classical RAG orchestration for ABV-IIITM campus intelligence."""

    def __init__(
        self,
        corpus_path: Path | str = "data/interim/cleaned_corpus.json",
        dataset_path: Path | str = "data/processed/sputnik_ml_dataset.csv",
    ):
        self.doc_store = CampusDocumentStore(corpus_path)
        self.classifier = SputnikIntentClassifier(dataset_path)

    def initialize(self) -> CampusRAGPipeline:
        """Initializes and builds document vectors and classifier weights."""
        self.doc_store.load_and_index()
        try:
            self.classifier.fit()
        except Exception as e:
            logger.warning(f"Intent classifier warm-up skipped: {e}")
        return self

    def answer_query(
        self,
        query: str,
        category: str | None = None,
        top_k: int = 3,
    ) -> dict[str, Any]:
        """
        Executes query retrieval and formats grounded response with official citations.
        Enforces domain-routing and selective abstention verification.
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

        # Step 1: Automatic Intent Classification if category is not explicitly passed
        routing_info = None
        if not category:
            try:
                if not self.classifier.is_trained:
                    self.classifier.fit()
                routing_info = self.classifier.predict(clean_query)
                category = routing_info["category"]
            except Exception as e:
                logger.debug(f"Classifier routing skipped: {e}")

        # Step 2: Domain-Filtered Retrieval
        passages = self.doc_store.search(clean_query, top_k=top_k, category_filter=category)

        # Step 3: Grounded Verification & Selective Abstention
        top_doc = passages[0] if passages else None
        target_category = category or (top_doc["category"] if top_doc else "General")
        if top_doc and top_doc.get("category") and top_doc.get("similarity_score", 0.0) >= 0.50:
            target_category = top_doc["category"]

        audit = SputnikGroundedVerifier.verify_passage_grounding(
            clean_query, category=target_category, top_passage=top_doc
        )

        if audit["should_abstain"]:
            return {
                "query": clean_query,
                "answer": audit["abstention_message"],
                "top_category": target_category,
                "confidence": top_doc["similarity_score"] if top_doc else 0.0,
                "passages": [] if audit["reason"] in {"insufficient_content_coverage", "insufficient_similarity"} else passages,
                "citations": audit.get("citations", []),
                "abstention": True,
                "audit_reason": audit["reason"],
            }

        citations = audit.get("citations") or (
            list(dict.fromkeys([p["url"] for p in passages if p.get("url")]))
            if passages
            else ["https://www.iiitm.ac.in"]
        )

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
            "abstention": False,
        }
