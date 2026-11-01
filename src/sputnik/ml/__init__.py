"""
Sputnik Machine Learning Package
Phase 3 - Model Training, Benchmarking, PCA K-Map, and Flowchart Generation
"""

from src.sputnik.ml.train_models import train_and_evaluate, train_and_evaluate_all_models
from src.sputnik.ml.generate_flowcharts import (
    draw_crawler_flowchart,
    draw_system_architecture_flowchart,
    draw_campus_navigation_topology,
    draw_preprocessing_flowchart,
    draw_ml_pipeline_flowchart,
)

__all__ = [
    "train_and_evaluate",
    "train_and_evaluate_all_models",
    "draw_crawler_flowchart",
    "draw_system_architecture_flowchart",
    "draw_campus_navigation_topology",
    "draw_preprocessing_flowchart",
    "draw_ml_pipeline_flowchart",
]
