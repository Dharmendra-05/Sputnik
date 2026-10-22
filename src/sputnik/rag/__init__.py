"""
Sputnik Classical Retrieval-Augmented Grounding (RAG) Package
Deterministic, vector-space knowledge retrieval and grounded answer synthesis.
"""

from src.sputnik.rag.document_store import CampusDocumentStore
from src.sputnik.rag.pipeline import CampusRAGPipeline

__all__ = ["CampusDocumentStore", "CampusRAGPipeline"]
