"""
ABV-IIITM Campus Pathfinding Router
Implements Dijkstra's Shortest Path Algorithm for optimal route finding between campus landmarks.
"""

from __future__ import annotations

import heapq
from typing import Any

from src.sputnik.navigation.campus_graph import CampusGraph, IIITM_CAMPUS_LANDMARKS

AVERAGE_WALKING_SPEED_M_PER_MIN = 80.0  # Approx. 4.8 km/h


class CampusRouter:
    """Calculates shortest walking paths and generates navigation guidance across IIITM."""

    def __init__(self, graph: CampusGraph | None = None):
        self.graph = graph or CampusGraph()

    def find_shortest_path(self, origin: str, destination: str) -> dict[str, Any]:
        """
        Calculates the shortest walking route between two campus landmarks using Dijkstra's algorithm.
        """
        origin = origin.strip().lower()
        destination = destination.strip().lower()

        landmarks = self.graph.get_landmarks()
        if origin not in landmarks:
            raise ValueError(f"Unknown origin landmark '{origin}'. Valid: {list(landmarks.keys())}")
        if destination not in landmarks:
            raise ValueError(f"Unknown destination landmark '{destination}'. Valid: {list(landmarks.keys())}")

        if origin == destination:
            return {
                "origin": origin,
                "origin_name": landmarks[origin],
                "destination": destination,
                "destination_name": landmarks[destination],
                "distance_meters": 0,
                "estimated_minutes": 0.0,
                "path_nodes": [origin],
                "path_names": [landmarks[origin]],
                "instructions": ["You are already at your destination."],
            }

        # Dijkstra priority queue: (distance, current_node, path)
        distances: dict[str, float] = {node: float("inf") for node in landmarks}
        distances[origin] = 0.0
        pq: list[tuple[float, str, list[str]]] = [(0.0, origin, [origin])]

        best_path: list[str] = []
        shortest_distance = float("inf")

        while pq:
            current_dist, current_node, path = heapq.heappop(pq)

            if current_dist > distances[current_node]:
                continue

            if current_node == destination:
                shortest_distance = current_dist
                best_path = path
                break

            for neighbor, weight in self.graph.get_neighbors(current_node):
                distance = current_dist + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    heapq.heappush(pq, (distance, neighbor, path + [neighbor]))

        if not best_path:
            return {
                "origin": origin,
                "destination": destination,
                "distance_meters": -1,
                "path_nodes": [],
                "instructions": ["No walkable pathway connects these landmarks."],
            }

        path_names = [landmarks[node] for node in best_path]
        est_minutes = round(shortest_distance / AVERAGE_WALKING_SPEED_M_PER_MIN, 1)

        # Generate human-friendly step-by-step instructions
        instructions: list[str] = []
        for i in range(len(best_path) - 1):
            u, v = best_path[i], best_path[i + 1]
            seg_dist = next(w for n, w in self.graph.get_neighbors(u) if n == v)
            instructions.append(f"Walk {seg_dist}m from {landmarks[u]} to {landmarks[v]}.")

        return {
            "origin": origin,
            "origin_name": landmarks[origin],
            "destination": destination,
            "destination_name": landmarks[destination],
            "distance_meters": int(shortest_distance),
            "estimated_minutes": est_minutes,
            "path_nodes": best_path,
            "path_names": path_names,
            "instructions": instructions,
        }
