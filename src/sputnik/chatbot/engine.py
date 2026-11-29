"""
Sputnik Chatbot Engine
Core Dialog Coordinator & Campus Knowledge Answer Engine

Coordinates statistical query classification and TF-IDF cluster retrieval to
deliver grounded campus answers citing verified IIITM Gwalior data sources.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from src.sputnik.chatbot.grounded_verifier import SputnikGroundedVerifier
from src.sputnik.chatbot.intent_classifier import SputnikIntentClassifier
from src.sputnik.chatbot.retriever import SputnikKnowledgeRetriever

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sputnik.engine")

GREETING_PATTERNS = [
    r"^(hi|hello|hey|greetings|good\s+(morning|afternoon|evening))[\s!.]*$"
]

CAMPUS_HOTSPOTS = {
    "hostel": "Hostel facilities at ABV-IIITM include dedicated residential blocks for boys and girls with 24x7 security, LAN/Wi-Fi, and mess facilities.",
    "mess": "The student dining mess operates daily with breakfast, lunch, snacks, and dinner managed by student mess committees.",
    "sports": "The Sports Complex includes cricket ground, football turf, tennis courts, basketball, badminton courts, and gym.",
    "library": "The Central Library houses over 30,000 volumes, digital journals (IEEE, ACM, Springer), and quiet reading halls.",
    "director": "The Director of ABV-IIITM Gwalior serves as the Chief Executive Officer under the Ministry of Education, Government of India.",
    "admission": "Admissions to B.Tech/M.Tech are conducted via JEE Main (CSAB/JoSAA) and GATE (CCMT), while MBA admissions are through CAT/CMAT/MAT.",
}


class SputnikChatbot:
    """End-to-End Campus Companion Chatbot for ABV-IIITM Gwalior."""

    def __init__(
        self,
        dataset_path: Path | str = "data/processed/sputnik_ml_dataset.csv",
        corpus_path: Path | str = "data/interim/cleaned_corpus.json",
        use_svm: bool = False,
    ):
        self.classifier = SputnikIntentClassifier(dataset_path)
        self.retriever = SputnikKnowledgeRetriever(corpus_path)
        self.use_svm = use_svm
        self._is_ready = False

    def initialize(self) -> SputnikChatbot:
        """Loads and pre-trains classifier and vector indices."""
        logger.info("Initializing Sputnik Chatbot Engine...")
        self.classifier.fit()
        self.retriever.build_index()
        self._is_ready = True
        logger.info("Sputnik Chatbot Engine is ready.")
        return self

    def ask(self, query: str) -> dict[str, Any]:
        """
        Processes a student/faculty query and returns grounded response.
        """
        if not self._is_ready:
            self.initialize()

        clean_q = query.strip()
        if not clean_q:
            return {
                "answer": "Please ask a question about ABV-IIITM Gwalior campus, academics, admissions, or events.",
                "category": "General",
                "confidence": 1.0,
                "sources": [],
            }

        # Check for conversational greeting
        for pat in GREETING_PATTERNS:
            if re.match(pat, clean_q, re.IGNORECASE):
                return {
                    "answer": (
                        "Hello! I am Sputnik, your ABV-IIITM Gwalior campus companion. "
                        "You can ask me about campus navigation, hostels, academic courses, "
                        "fee structures, faculty, and upcoming events."
                    ),
                    "category": "Conversation",
                    "confidence": 1.0,
                    "sources": ["https://www.iiitm.ac.in"],
                }

        # Step 1: Statistical Intent / Domain Classification
        routing_info = self.classifier.predict(clean_q, use_svm=self.use_svm)
        predicted_category = routing_info["category"]
        confidence = routing_info["confidence"]

        # Step 2: TF-IDF Knowledge Retrieval
        retrieved_docs = self.retriever.retrieve(
            clean_q, category=predicted_category, top_k=3
        )

        # Step 3: Grounded Verification & Selective Abstention
        top_match = retrieved_docs[0] if retrieved_docs else None
        effective_category = predicted_category
        if top_match and top_match.get("category") and top_match.get("similarity_score", 0.0) >= 0.50:
            effective_category = top_match["category"]

        audit = SputnikGroundedVerifier.verify_passage_grounding(
            clean_q, category=effective_category, top_passage=top_match
        )

        if audit["should_abstain"]:
            answer = audit["abstention_message"]
            sources = audit.get("citations", [])
            retrieved_excerpts = (
                [] if audit["reason"] in {"insufficient_content_coverage", "insufficient_similarity"}
                else retrieved_docs
            )
        else:
            answer = (
                f"**Domain:** {effective_category} (Confidence: {confidence*100:.1f}%)\n\n"
                f"{top_match['text']}"
            )
            sources = audit.get("citations") or list(dict.fromkeys([d["url"] for d in retrieved_docs]))
            retrieved_excerpts = retrieved_docs

        return {
            "query": clean_q,
            "answer": answer,
            "category": effective_category,
            "confidence": confidence,
            "sources": sources,
            "routing_details": routing_info,
            "retrieved_excerpts": retrieved_excerpts,
        }
