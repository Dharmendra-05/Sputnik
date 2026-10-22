"""
Sputnik Data Preprocessing & Feature Extraction Package
Phase 1 & 2 - Cleaning, Deduplication, Sliding Windows, and 76-Dim Vectorization
"""

from src.sputnik.preprocessing.cleaner import (
    clean_line,
    is_boilerplate,
    infer_category,
    clean_scraped_corpus,
    CATEGORIES,
)
from src.sputnik.preprocessing.feature_extractor import (
    compute_linguistic_features,
    compute_keyword_densities,
    build_ml_feature_matrix,
)

__all__ = [
    "clean_line",
    "is_boilerplate",
    "infer_category",
    "clean_scraped_corpus",
    "CATEGORIES",
    "compute_linguistic_features",
    "compute_keyword_densities",
    "build_ml_feature_matrix",
]
