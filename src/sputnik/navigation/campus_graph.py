"""
ABV-IIITM Gwalior Campus Topological Graph
Models physical landmarks, walkways, and distances across the 160-acre campus.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Any

IIITM_CAMPUS_LANDMARKS = {
    "main_gate": "Institute Main Entrance Gate",
    "admin_block": "Administrative Block & Director Office",
    "academic_block": "Academic Block & Lecture Theatres",
    "library": "Central Library & Digital Resource Center",
    "computer_center": "Computer Center & Server Room",
    "sports_complex": "Sports Complex, Gymnasium & Athletic Grounds",
    "bh1": "Aravali Boys Hostel (BH-1)",
    "bh2": "Nilgiri Boys Hostel (BH-2)",
    "bh3": "Shivalik Boys Hostel (BH-3)",
    "gh": "Gangotri Girls Hostel (GH)",
    "central_mess": "Central Dining Mess & Food Court",
    "cafeteria": "Campus Cafeteria & Nescafe Kiosk",
    "health_center": "Institute Health Care Center",
    "mdp_center": "Management Development Programme (MDP) Center",
}

# Distances in meters between connected nodes along primary campus walkways
CAMPUS_EDGES = [
    ("main_gate", "admin_block", 250),
    ("main_gate", "health_center", 180),
    ("admin_block", "academic_block", 150),
    ("admin_block", "library", 120),
    ("academic_block", "library", 80),
    ("academic_block", "computer_center", 90),
    ("academic_block", "cafeteria", 110),
    ("library", "mdp_center", 200),
    ("cafeteria", "central_mess", 140),
    ("central_mess", "bh1", 160),
    ("central_mess", "bh2", 180),
    ("central_mess", "bh3", 220),
    ("central_mess", "gh", 260),
    ("bh1", "bh2", 90),
    ("bh2", "bh3", 100),
    ("bh1", "sports_complex", 210),
    ("bh3", "sports_complex", 190),
    ("gh", "sports_complex", 280),
    ("health_center", "gh", 240),
    ("health_center", "admin_block", 220),
]


@dataclass
class CampusGraph:
    """Undirected weighted graph of ABV-IIITM Gwalior campus pathways."""

    adjacency: dict[str, list[tuple[str, int]]] = field(default_factory=dict)

    def __post_init__(self):
        self._build_graph()

    def _build_graph(self) -> None:
        for u in IIITM_CAMPUS_LANDMARKS:
            self.adjacency[u] = []

        for u, v, weight in CAMPUS_EDGES:
            self.adjacency[u].append((v, weight))
            self.adjacency[v].append((u, weight))

    def get_neighbors(self, node: str) -> list[tuple[str, int]]:
        return self.adjacency.get(node, [])

    def get_landmarks(self) -> dict[str, str]:
        return IIITM_CAMPUS_LANDMARKS.copy()
