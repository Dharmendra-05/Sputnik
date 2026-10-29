"""
Pydantic Schemas for Sputnik FastAPI Microservice
Matches frontend TypeScript data contracts in sputnik.ts
"""

from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(..., description="Student or campus natural language question", min_length=1)
    use_svm: bool = Field(default=False, description="Toggle between Logistic Regression and Calibrated Linear SVM")


class RetrievedExcerpt(BaseModel):
    doc_id: str
    category: str
    url: str
    similarity_score: float
    adjusted_score: float
    text: str
    cluster_id: int | None = None


class ChatResponse(BaseModel):
    query: str
    answer: str
    category: str
    category_id: int
    confidence: float
    model_type: Literal["Multinomial Logistic Regression", "Calibrated Linear SVM"]
    domain_boost_applied: bool = True
    is_low_confidence_fallback: bool = False
    sources: list[str] = Field(default_factory=list)
    retrieved_excerpts: list[RetrievedExcerpt] = Field(default_factory=list)
    probabilities: dict[str, float] = Field(default_factory=dict)
    latency_ms: float


class TurnInstruction(BaseModel):
    step: int
    fromName: str
    toName: str
    instructionText: str
    distanceMeters: int
    estimatedMinutes: float
    pathTypeNote: str = "Paved walkway"


class NavigationResponse(BaseModel):
    origin: str
    origin_name: str
    destination: str
    destination_name: str
    distance_meters: int
    estimated_minutes: float
    path_nodes: list[str]
    path_names: list[str]
    instructions: list[TurnInstruction]
    legs_count: int
    paved_percentage: int = 88
    shade_factor_percentage: int = 65
    elevation_delta_m: int = 4
    execution_ms: float = 1.2


class LandmarkNode(BaseModel):
    id: str
    name: str
    shortLabel: str
    category: str
    x: float
    y: float
    nodeCode: str
    description: str


class HealthResponse(BaseModel):
    status: str = "ok"
    model_ready: bool = True
    dataset_samples: int = 1780
    corpus_passages: int = 1780
    landmarks_count: int = 14
    model_type: str = "Dual classical ML (LogReg + Calibrated SVM)"
