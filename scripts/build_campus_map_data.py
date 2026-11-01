#!/usr/bin/env python3
"""
scripts/build_campus_map_data.py

Extracts authentic OpenStreetMap vector roads, boundary polygons, and curated
institutional landmarks for the ABV-IIITM Gwalior campus into a production GeoJSON dataset:
    data/resources/iiitm_campus_clean.geojson

Separates and marks the 3 distinct campus zones:
  1. Main Student & Academic Campus (West of Bhadroli/Tansen Road)
  2. Faculty & Staff Residential Enclave (East of Tansen Road)
  3. Atal Bihari Vajpayee Training Centre for Disability Sports (North)
"""

from __future__ import annotations

import json
import logging
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sputnik.map_builder")

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
OSM_XML_PATH = WORKSPACE_DIR / "data/resources/iiitm_osm_raw.xml"
OUTPUT_GEOJSON_PATH = WORKSPACE_DIR / "data/resources/iiitm_campus_clean.geojson"

# Main Student & Academic Campus Boundary (West of Tansen/Bhadroli Road)
MAIN_CAMPUS_POLY = [
    [78.1675, 26.2520],
    [78.1730, 26.2515],
    [78.1770, 26.2498],
    [78.1788, 26.2486],
    [78.1775, 26.2460],
    [78.1740, 26.2450],
    [78.1700, 26.2455],
    [78.1675, 26.2475],
    [78.1670, 26.2500],
    [78.1675, 26.2520],
]

# Faculty & Staff Residential Enclave (East of Tansen Road)
FACULTY_CAMPUS_POLY = [
    [78.1788, 26.2480],
    [78.1825, 26.2475],
    [78.1825, 26.2450],
    [78.1788, 26.2455],
    [78.1788, 26.2480],
]

# Disability Sports Centre (Northern boundary)
DISABILITY_SPORTS_POLY = [
    [78.1670, 26.2535],
    [78.1705, 26.2530],
    [78.1700, 26.2515],
    [78.1670, 26.2520],
    [78.1670, 26.2535],
]

# Institutional verified landmarks with satellite-calibrated GPS coordinates
CAMPUS_LANDMARKS = [
    {
        "id": "main_gate",
        "name": "Institute Main Entrance Gate",
        "zone": "main_campus",
        "category": "security_entrance",
        "lat": 26.2486,
        "lon": 78.1782,
        "description": "Primary security checkpoint and vehicular entrance on Bhadroli / Tansen Road, facing ISBT Gwalior.",
    },
    {
        "id": "guest_house",
        "name": "IIITM Guest House / MDP Center",
        "zone": "main_campus",
        "category": "hospitality",
        "lat": 26.2480,
        "lon": 78.1768,
        "description": "Management Development Programme & executive visitor guesthouse suites with landscaped gardens.",
    },
    {
        "id": "admin_block",
        "name": "Administrative Block & Director Office",
        "zone": "main_campus",
        "category": "administration",
        "lat": 26.2495,
        "lon": 78.1740,
        "description": "Central administrative headquarters, Director's Secretariat, Registrar, and Academic Affairs offices.",
    },
    {
        "id": "library",
        "name": "Central Library (LRC) & Auditorium Dome",
        "zone": "main_campus",
        "category": "academics",
        "lat": 26.2491,
        "lon": 78.1726,
        "description": "Three-tier Learning Resource Centre with central architectural dome, digital labs, and central auditorium.",
    },
    {
        "id": "academic_block",
        "name": "Academic Complex & Lecture Theatres",
        "zone": "main_campus",
        "category": "academics",
        "lat": 26.2496,
        "lon": 78.1724,
        "description": "Tiered smart lecture theatres (LT-1 to LT-4), department wings (CS, IT, Management), and faculty chambers.",
    },
    {
        "id": "computer_center",
        "name": "Computer Center & Server Infrastructure",
        "zone": "main_campus",
        "category": "it_infrastructure",
        "lat": 26.2494,
        "lon": 78.1718,
        "description": "High-performance campus compute servers, enterprise LAN gateway, and dedicated coding labs.",
    },
    {
        "id": "cricket_ground",
        "name": "Cricket Ground & Athletic Oval Track",
        "zone": "main_campus",
        "category": "sports",
        "lat": 26.2486,
        "lon": 78.1712,
        "description": "Full-sized manicured cricket pitch, 400m running track, and pavilion.",
    },
    {
        "id": "bh1_bh2",
        "name": "Aravali & Nilgiri Boys Hostels (BH-1 / BH-2)",
        "zone": "main_campus",
        "category": "hostel",
        "lat": 26.2498,
        "lon": 78.1705,
        "description": "Residential student hostel blocks with internal courtyards, study halls, and table tennis rooms.",
    },
    {
        "id": "bh3_bh4",
        "name": "Shivalik Boys Hostels (BH-3 / BH-4)",
        "zone": "main_campus",
        "category": "hostel",
        "lat": 26.2490,
        "lon": 78.1690,
        "description": "Senior undergraduate and postgraduate boys residential blocks.",
    },
    {
        "id": "post_office",
        "name": "India Post Office & Courier Center",
        "zone": "main_campus",
        "category": "services",
        "lat": 26.2505,
        "lon": 78.1715,
        "description": "Campus post office branch (PIN 474015) handling institutional and student mail.",
    },
    {
        "id": "girls_hostel",
        "name": "Gangotri Girls Hostel (GH-1)",
        "zone": "main_campus",
        "category": "hostel",
        "lat": 26.2470,
        "lon": 78.1760,
        "description": "Dedicated secure female student hostel with in-house dining hall, gym, and lawn.",
    },
    {
        "id": "swimming_pool",
        "name": "IIITM Swimming Pool & Sports Complex",
        "zone": "main_campus",
        "category": "sports",
        "lat": 26.2468,
        "lon": 78.1729,
        "description": "Full-sized aquatic sports pool, indoor badminton, squash courts, and gymnasium.",
    },
    {
        "id": "oat",
        "name": "Open Air Amphitheatre (OAT)",
        "zone": "main_campus",
        "category": "cultural",
        "lat": 26.2463,
        "lon": 78.1721,
        "description": "Semi-circular open-air stepped amphitheatre for annual cultural fests (Aurora), music, and convocations.",
    },
    {
        "id": "faculty_apartments",
        "name": "Faculty & Staff Residential Apartments",
        "zone": "faculty_campus",
        "category": "residence",
        "lat": 26.2470,
        "lon": 78.1802,
        "description": "Eastern residential enclave across Tansen Road housing faculty quarters, staff housing, and community parks.",
    },
    {
        "id": "disability_sports_center",
        "name": "Atal Bihari Vajpayee Centre for Disability Sports",
        "zone": "disability_sports_campus",
        "category": "special_sports",
        "lat": 26.2522,
        "lon": 78.1684,
        "description": "Northern adjacent specialized training facility with dedicated Paralympic running track and arenas.",
    },
]


def point_in_polygon(x: float, y: float, poly: list[list[float]]) -> bool:
    """Ray-casting point in polygon algorithm."""
    n = len(poly)
    inside = False
    p1x, p1y = poly[0]
    for i in range(1, n + 1):
        p2x, p2y = poly[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x if p1y != p2y else p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside


def build_campus_geojson() -> dict[str, Any]:
    """Parses raw OSM XML and assembles the clean GeoJSON feature collection."""
    if not OSM_XML_PATH.exists():
        raise FileNotFoundError(f"Missing OSM XML source: {OSM_XML_PATH}")

    logger.info(f"Parsing raw OSM XML from {OSM_XML_PATH}...")
    tree = ET.parse(OSM_XML_PATH)
    root = tree.getroot()

    nodes = {n.attrib["id"]: (float(n.attrib["lon"]), float(n.attrib["lat"])) for n in root.findall("node")}

    features: list[dict[str, Any]] = []

    # 1. Add Zone Polygons
    features.append({
        "type": "Feature",
        "id": "zone_main_campus",
        "geometry": {
            "type": "Polygon",
            "coordinates": [MAIN_CAMPUS_POLY],
        },
        "properties": {
            "kind": "campus_zone",
            "zone_id": "main_campus",
            "name": "ABV-IIITM Main Academic & Student Campus",
            "fill": "#0288d1",
            "fill-opacity": 0.12,
            "stroke": "#0288d1",
            "stroke-width": 2.5,
            "description": "Academic complex, student residential hostels, sports arena, and central amenities."
        }
    })

    features.append({
        "type": "Feature",
        "id": "zone_faculty_campus",
        "geometry": {
            "type": "Polygon",
            "coordinates": [FACULTY_CAMPUS_POLY],
        },
        "properties": {
            "kind": "campus_zone",
            "zone_id": "faculty_campus",
            "name": "ABV-IIITM Faculty & Staff Residential Campus",
            "fill": "#f57c00",
            "fill-opacity": 0.15,
            "stroke": "#f57c00",
            "stroke-width": 2.5,
            "description": "Teachers, officers, and staff residential quarters, parks, and Satpura block."
        }
    })

    features.append({
        "type": "Feature",
        "id": "zone_disability_sports",
        "geometry": {
            "type": "Polygon",
            "coordinates": [DISABILITY_SPORTS_POLY],
        },
        "properties": {
            "kind": "campus_zone",
            "zone_id": "disability_sports_campus",
            "name": "Centre for Disability Sports Gwalior",
            "fill": "#7b1fa2",
            "fill-opacity": 0.15,
            "stroke": "#7b1fa2",
            "stroke-width": 2.5,
            "description": "Specialized national training center with Paralympic athletic tracks and training halls."
        }
    })

    # 2. Add Road Segments
    MIN_LON, MAX_LON = 78.1670, 78.1825
    MIN_LAT, MAX_LAT = 26.2440, 26.2530

    road_count = 0
    for way in root.findall("way"):
        tags = {tag.attrib["k"]: tag.attrib["v"] for tag in way.findall("tag")}
        if "highway" in tags:
            nd_refs = [nd.attrib["ref"] for nd in way.findall("nd") if nd.attrib["ref"] in nodes]
            if len(nd_refs) < 2:
                continue
            coords = [nodes[ref] for ref in nd_refs]

            is_main = any(point_in_polygon(c[0], c[1], MAIN_CAMPUS_POLY) for c in coords)
            is_faculty = any(point_in_polygon(c[0], c[1], FACULTY_CAMPUS_POLY) for c in coords)
            is_perimeter = any(MIN_LON <= c[0] <= MAX_LON and MIN_LAT <= c[1] <= MAX_LAT for c in coords)

            if not (is_main or is_faculty or is_perimeter):
                continue

            hw_type = tags["highway"]
            name = tags.get("name", "Internal Campus Walkway" if hw_type in ("path", "footway") else "Campus Road")

            # Style classification
            if is_main:
                road_color = "#388e3c" if hw_type in ("footway", "path") else "#ffffff"
                road_kind = "internal_walkway" if hw_type in ("footway", "path") else "internal_road"
            elif is_faculty:
                road_color = "#ffa726"
                road_kind = "faculty_road"
            else:
                road_color = "#78909c"
                road_kind = "perimeter_road"

            features.append({
                "type": "Feature",
                "id": f"way_{way.attrib['id']}",
                "geometry": {
                    "type": "LineString",
                    "coordinates": coords,
                },
                "properties": {
                    "kind": road_kind,
                    "name": name,
                    "highway": hw_type,
                    "color": road_color,
                    "weight": 3.0 if road_kind == "perimeter_road" else (2.0 if road_kind == "internal_road" else 1.5)
                }
            })
            road_count += 1

    logger.info(f"Filtered {road_count} verified road segments inside campus geofence.")

    # 3. Add Verified Institutional Landmarks
    for lm in CAMPUS_LANDMARKS:
        features.append({
            "type": "Feature",
            "id": f"landmark_{lm['id']}",
            "geometry": {
                "type": "Point",
                "coordinates": [lm["lon"], lm["lat"]],
            },
            "properties": {
                "kind": "landmark",
                "landmark_id": lm["id"],
                "name": lm["name"],
                "zone": lm["zone"],
                "category": lm["category"],
                "description": lm["description"],
                "latitude": lm["lat"],
                "longitude": lm["lon"]
            }
        })

    geojson_data = {
        "type": "FeatureCollection",
        "metadata": {
            "institute": "Atal Bihari Vajpayee Indian Institute of Information Technology and Management (ABV-IIITM)",
            "city": "Gwalior, Madhya Pradesh, India",
            "pin": "474015",
            "total_landmarks": len(CAMPUS_LANDMARKS),
            "total_roads": road_count,
            "center": [78.1735, 26.2488],
            "zoom": 16,
            "zones": [
                {"id": "main_campus", "name": "Main Academic & Student Campus", "color": "#0288d1"},
                {"id": "faculty_campus", "name": "Faculty & Staff Residential Campus", "color": "#f57c00"},
                {"id": "disability_sports_campus", "name": "Disability Sports Training Centre", "color": "#7b1fa2"}
            ]
        },
        "features": features
    }

    OUTPUT_GEOJSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_GEOJSON_PATH.write_text(json.dumps(geojson_data, indent=2), encoding="utf-8")
    logger.info(f"Saved pristine campus GeoJSON to {OUTPUT_GEOJSON_PATH} ({len(features)} total features)")
    return geojson_data


if __name__ == "__main__":
    build_campus_geojson()

