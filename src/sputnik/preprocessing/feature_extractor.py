"""
Sputnik Feature Extraction & Transformation Pipeline
Phase 2 - 76-Dimensional Structured ML Feature Matrix Builder

Transforms cleaned campus text into a tabular dataset combining:
1. Statistical & linguistic features (word counts, punctuation, uppercase ratio, lexical diversity)
2. Domain-specific keyword density metrics across 5 campus categories
3. TF-IDF vector representations (top informative unigrams and bigrams)
4. Label-encoded multi-class targets (0 to 4)

Output: data/processed/sputnik_ml_dataset.csv
"""

from __future__ import annotations

import json
import logging
import re
import string
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder

from src.sputnik.preprocessing.cleaner import CATEGORIES, CATEGORY_RULES

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sputnik.features")


def compute_linguistic_features(text: str) -> dict[str, float]:
    """Compute structural and vocabulary richness metrics for a text snippet."""
    char_count = len(text)
    words = text.split()
    word_count = len(words)
    safe_word_count = max(word_count, 1)
    safe_char_count = max(char_count, 1)

    avg_word_len = sum(len(w) for w in words) / safe_word_count
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    sentence_count = max(len(sentences), 1)

    upper_count = sum(1 for c in text if c.isupper())
    digit_count = sum(1 for c in text if c.isdigit())
    punct_count = sum(1 for c in text if c in string.punctuation)

    uppercase_ratio = upper_count / safe_char_count
    digit_density = digit_count / safe_char_count
    punctuation_density = punct_count / safe_char_count

    lower_words = [w.lower().strip(string.punctuation) for w in words if w.strip(string.punctuation)]
    unique_words = set(lower_words)
    lexical_diversity = len(unique_words) / safe_word_count

    return {
        "char_count": float(char_count),
        "word_count": float(word_count),
        "avg_word_length": round(avg_word_len, 3),
        "sentence_count": float(sentence_count),
        "uppercase_ratio": round(uppercase_ratio, 4),
        "digit_density": round(digit_density, 4),
        "punctuation_density": round(punctuation_density, 4),
        "lexical_diversity": round(lexical_diversity, 4),
    }


# Precompiled regex patterns for each campus category, ordered by phrase length descending
_COMPILED_CATEGORY_PATTERNS: dict[str, re.Pattern[str]] = {
    cat_name: re.compile(
        r"\b(?:" + "|".join(re.escape(kw) for kw in sorted(kws, key=len, reverse=True)) + r")\b",
        re.IGNORECASE,
    )
    for cat_name, kws in CATEGORY_RULES.items()
    if kws
}


def compute_keyword_densities(text: str) -> dict[str, float]:
    """Compute frequency density for each of the 5 campus thematic domains using precompiled regex."""
    text_lower = text.lower()
    words = text_lower.split()
    safe_word_count = max(len(words), 1)

    densities: dict[str, float] = {}
    key_mapping = {
        "Academics & Curriculum": "kw_academic_density",
        "Campus Facilities & Hostels": "kw_facility_density",
        "Admissions & Careers": "kw_admission_density",
        "Events & Notices": "kw_event_density",
        "Administration & Governance": "kw_admin_density",
    }

    for cat_name, col_name in key_mapping.items():
        pat = _COMPILED_CATEGORY_PATTERNS.get(cat_name)
        match_count = len(pat.findall(text_lower)) if pat else 0
        densities[col_name] = round((match_count / safe_word_count) * 100.0, 3)

    return densities


def build_ml_feature_matrix(
    interim_json: Path,
    output_csv: Path,
    max_tfidf_features: int = 60,
) -> tuple[pd.DataFrame, list[str]]:
    """
    Transforms interim corpus JSON into a rich tabular machine learning dataset.
    """
    interim_json = Path(interim_json)
    output_csv = Path(output_csv)
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    with open(interim_json, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    logger.info(f"Loaded {len(corpus)} documents from {interim_json}")

    texts: list[str] = [doc["clean_text"] for doc in corpus]
    doc_ids: list[str] = [doc["doc_id"] for doc in corpus]
    categories: list[str] = [doc["category"] for doc in corpus]

    # 1. Compute linguistic features
    ling_features = [compute_linguistic_features(t) for t in texts]
    ling_df = pd.DataFrame(ling_features)

    # 2. Compute keyword density features
    kw_features = [compute_keyword_densities(t) for t in texts]
    kw_df = pd.DataFrame(kw_features)

    # 3. Compute TF-IDF representation
    tfidf = TfidfVectorizer(
        max_features=max_tfidf_features,
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
    )
    tfidf_matrix = tfidf.fit_transform(texts).toarray()
    feature_names = [f"tfidf_{re.sub(r'[^a-zA-Z0-9_]', '_', fn)}" for fn in tfidf.get_feature_names_out()]
    tfidf_df = pd.DataFrame(tfidf_matrix, columns=feature_names)

    # 4. Target Label Encoding
    le = LabelEncoder()
    le.fit(CATEGORIES)
    y_encoded = le.transform(categories)

    # Assemble unified DataFrame
    meta_df = pd.DataFrame({
        "doc_id": doc_ids,
        "category": categories,
        "label": y_encoded,
    })

    full_df = pd.concat([meta_df, ling_df, kw_df, tfidf_df], axis=1)

    # Ensure zero nulls
    full_df = full_df.fillna(0.0)

    # Save to CSV
    full_df.to_csv(output_csv, index=False)
    logger.info(
        f"Feature matrix built successfully: {full_df.shape[0]} rows, "
        f"{full_df.shape[1]} columns -> {output_csv}"
    )

    # Save metadata mapping
    label_map_path = output_csv.parent / "label_mapping.json"
    mapping_data = {
        "categories": CATEGORIES,
        "classes": {int(idx): cat for idx, cat in enumerate(le.classes_)},
        "num_features": full_df.shape[1] - 3,  # Exclude doc_id, category, label
        "feature_columns": [c for c in full_df.columns if c not in ("doc_id", "category", "label")],
    }
    with open(label_map_path, "w", encoding="utf-8") as f:
        json.dump(mapping_data, f, indent=2)

    return full_df, mapping_data["feature_columns"]


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build Sputnik ML Feature Dataset")
    parser.add_argument("--input", default="data/interim/cleaned_corpus.json", help="Cleaned corpus JSON")
    parser.add_argument("--output", default="data/processed/sputnik_ml_dataset.csv", help="Processed CSV path")
    args = parser.parse_args()

    build_ml_feature_matrix(Path(args.input), Path(args.output))
