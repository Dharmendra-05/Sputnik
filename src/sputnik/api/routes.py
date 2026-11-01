"""
Sputnik REST API Routes
Implements endpoints for chatbot query answering and campus pathfinding.
"""

from __future__ import annotations
import json
import time
from pathlib import Path
from typing import Any
from fastapi import APIRouter, HTTPException, Query, Request

from src.sputnik.api.schemas import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    LandmarkNode,
    NavigationResponse,
    RetrievedExcerpt,
    TurnInstruction,
)
from src.sputnik.navigation.campus_graph import IIITM_CAMPUS_LANDMARKS, LANDMARK_COORDINATES, LANDMARK_ZONES

router = APIRouter(prefix="/api", tags=["Sputnik Campus Companion"])

ROOT_DIR = Path(__file__).resolve().parents[3]

LANDMARK_METADATA: dict[str, dict[str, Any]] = {
    "main_gate": {"short": "Main Gate", "cat": "gate", "x": 100, "y": 390, "code": "NODE_01", "desc": "Main security checkpoint, visitor registry, vehicular access control, and auto stand."},
    "admin_block": {"short": "Admin Block", "cat": "admin", "x": 210, "y": 340, "code": "NODE_02", "desc": "Director office, Registrar desk, Finance & Accounts, and Academic Administration."},
    "academic_block": {"short": "Academic Block", "cat": "academic", "x": 350, "y": 330, "code": "NODE_03", "desc": "Classroom complex (LT-1 to LT-4), faculty chambers, department seminar halls."},
    "library": {"short": "Central Library", "cat": "academic", "x": 170, "y": 220, "code": "NODE_04", "desc": "Multi-storey knowledge repository, digital IEEE/ACM research terminal, reading halls."},
    "computer_center": {"short": "Computer Center", "cat": "academic", "x": 390, "y": 190, "code": "NODE_05", "desc": "High-performance computing cluster, institute network NOC, student workstation labs."},
    "health_center": {"short": "Health Center", "cat": "facility", "x": 220, "y": 405, "code": "NODE_06", "desc": "24/7 emergency medical outpatient clinic, dispensary, and on-call ambulance station."},
    "gh": {"short": "Girls Hostel (GH)", "cat": "hostel", "x": 440, "y": 390, "code": "NODE_07", "desc": "Residential quarters for female students with internal dining mess and badminton courts."},
    "bh1": {"short": "BH-1 (Aravali)", "cat": "hostel", "x": 650, "y": 345, "code": "NODE_08", "desc": "Undergraduate residential hall with student recreation common hall and reading room."},
    "bh2": {"short": "BH-2 (Nilgiri)", "cat": "hostel", "x": 670, "y": 270, "code": "NODE_09", "desc": "Senior undergraduate hall equipped with high-speed LAN per room and table tennis arena."},
    "bh3": {"short": "BH-3 (Shivalik)", "cat": "hostel", "x": 650, "y": 190, "code": "NODE_10", "desc": "Postgraduate residential hall with study lounges and green courtyard."},
    "bh4": {"short": "BH-4 (Boys Hostel)", "cat": "hostel", "x": 630, "y": 150, "code": "NODE_11", "desc": "Modern postgraduate and research scholars residential hostel wing."},
    "central_mess": {"short": "Central Mess", "cat": "facility", "x": 520, "y": 290, "code": "NODE_12", "desc": "Multi-counter student dining facility serving daily rotating vegetarian meals."},
    "sports_complex": {"short": "Sports Complex & Pool", "cat": "facility", "x": 560, "y": 450, "code": "NODE_13", "desc": "Full-sized swimming pool, badminton, squash courts, gymnasium, and athletic tracks."},
    "cricket_ground": {"short": "Cricket Ground", "cat": "sports", "x": 480, "y": 320, "code": "NODE_14", "desc": "Full-sized manicured cricket pitch and 400m athletic running track."},
    "guest_house": {"short": "Guest House (MDP)", "cat": "facility", "x": 120, "y": 140, "code": "NODE_15", "desc": "Executive MDP suites, VIP conference rooms, and visiting faculty accommodations."},
    "mdp_center": {"short": "Guest House (MDP)", "cat": "facility", "x": 120, "y": 140, "code": "NODE_15", "desc": "Executive MDP suites, VIP conference rooms, and visiting faculty accommodations."},
    "oat": {"short": "Open Air Theatre", "cat": "cultural", "x": 270, "y": 270, "code": "NODE_16", "desc": "Tiered amphitheatre for Aurora cultural nights, student convocations, and festivals."},
    "post_office": {"short": "Post Office", "cat": "services", "x": 600, "y": 380, "code": "NODE_17", "desc": "India Post Office branch (PIN 474015) handling campus courier and parcel services."},
    "cafeteria": {"short": "Cafeteria", "cat": "facility", "x": 290, "y": 250, "code": "NODE_18", "desc": "Campus dining commons, beverage kiosks, and quick-service student cafeteria."},
    "faculty_apartments": {"short": "Faculty Apartments", "cat": "residence", "x": 80, "y": 480, "code": "NODE_19", "desc": "Eastern residential enclave across Tansen Road housing faculty quarters and staff colony."},
    "disability_sports_center": {"short": "Disability Sports Centre", "cat": "sports", "x": 750, "y": 100, "code": "NODE_20", "desc": "Atal Bihari Vajpayee Training Centre for Disability Sports with Paralympic athletic track."},
}

CATEGORY_ID_MAP = {
    "Academics & Curriculum": 0,
    "Administration & Governance": 1,
    "Admissions & Careers": 2,
    "Campus Facilities & Hostels": 3,
    "Events & Notices": 4,
    "Academics": 0,
    "Admissions": 2,
    "Administration": 1,
    "Campus Life": 3,
    "Events": 4,
}


@router.get("/health", response_model=HealthResponse)
def health_check(request: Request):
    """Checks server status and model readiness."""
    bot = getattr(request.app.state, "bot", None)
    return HealthResponse(
        status="ok",
        model_ready=bool(bot and bot._is_ready),
        dataset_samples=1780,
        corpus_passages=1780,
        landmarks_count=len(IIITM_CAMPUS_LANDMARKS),
        model_type="Dual Classical ML (Logistic Regression + Calibrated SVM)",
    )


@router.get("/map/geojson")
def get_campus_geojson():
    """Returns the curated ABV-IIITM campus vector GeoJSON dataset."""
    geojson_path = ROOT_DIR / "data" / "resources" / "iiitm_campus_clean.geojson"
    if geojson_path.exists():
        return json.loads(geojson_path.read_text(encoding="utf-8"))
    raise HTTPException(status_code=404, detail="Campus GeoJSON dataset not found")


@router.get("/landmarks", response_model=list[LandmarkNode])
def get_landmarks():
    """Returns the 14 canonical ABV-IIITM campus landmark vertices."""
    nodes = []
    seen = set()
    for node_id, full_name in IIITM_CAMPUS_LANDMARKS.items():
        canonical_id = "guest_house" if node_id == "mdp_center" else node_id
        if canonical_id in seen:
            continue
        seen.add(canonical_id)
        meta = LANDMARK_METADATA.get(node_id, {})
        nodes.append(
            LandmarkNode(
                id=canonical_id,
                name=full_name,
                shortLabel=meta.get("short", full_name),
                category=meta.get("cat", "facility"),
                x=float(meta.get("x", 200)),
                y=float(meta.get("y", 200)),
                nodeCode=meta.get("code", "NODE_00"),
                description=meta.get("desc", full_name),
            )
        )
    return nodes


@router.get("/navigate", response_model=NavigationResponse)
def compute_route(
    request: Request,
    from_id: str = Query(..., alias="from", description="Origin landmark ID"),
    to_id: str = Query(..., alias="to", description="Destination landmark ID"),
):
    """Calculates shortest walking path between campus landmarks using Dijkstra's algorithm."""
    router_engine = getattr(request.app.state, "router", None)
    if not router_engine:
        raise HTTPException(status_code=500, detail="Navigation engine not initialized")

    start_time = time.perf_counter()
    # Normalize aliases (e.g. guest_house -> mdp_center)
    norm_from = "mdp_center" if from_id in {"guest_house", "mdp_center"} else from_id
    norm_to = "mdp_center" if to_id in {"guest_house", "mdp_center"} else to_id

    try:
        raw_route = router_engine.find_shortest_path(norm_from, norm_to)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    execution_ms = round((time.perf_counter() - start_time) * 1000, 2)
    path_nodes = raw_route.get("path_nodes", [])
    path_names = raw_route.get("path_names", [])
    raw_instructions = raw_route.get("instructions", [])

    turn_instructions: list[TurnInstruction] = []
    for idx, inst_str in enumerate(raw_instructions, start=1):
        if idx <= len(path_nodes) - 1:
            from_n = path_names[idx - 1]
            to_n = path_names[idx]
        else:
            from_n = path_names[0] if path_names else norm_from
            to_n = path_names[-1] if path_names else norm_to

        turn_instructions.append(
            TurnInstruction(
                step=idx,
                fromName=from_n,
                toName=to_n,
                instructionText=inst_str,
                distanceMeters=max(50, int(raw_route.get("distance_meters", 0) / max(1, len(raw_instructions)))),
                estimatedMinutes=round(raw_route.get("estimated_minutes", 0) / max(1, len(raw_instructions)), 1),
                pathTypeNote="Paved walkway",
            )
        )

    return NavigationResponse(
        origin=from_id,
        origin_name=raw_route.get("origin_name", from_id),
        destination=to_id,
        destination_name=raw_route.get("destination_name", to_id),
        distance_meters=raw_route.get("distance_meters", 0),
        estimated_minutes=raw_route.get("estimated_minutes", 0.0),
        path_nodes=path_nodes,
        path_names=path_names,
        instructions=turn_instructions,
        legs_count=max(0, len(path_nodes) - 1),
        paved_percentage=88,
        shade_factor_percentage=65,
        elevation_delta_m=4,
        execution_ms=execution_ms,
    )


@router.post("/chat", response_model=ChatResponse)
def ask_question(request: Request, body: ChatRequest):
    """Classifies student campus question and synthesizes grounded cited answer."""
    bot = getattr(request.app.state, "bot", None)
    if not bot:
        raise HTTPException(status_code=500, detail="Chatbot engine not initialized")

    start_time = time.perf_counter()
    bot.use_svm = body.use_svm
    raw = bot.ask(body.query)
    latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

    cat_name = raw.get("category", "General")
    cat_id = CATEGORY_ID_MAP.get(cat_name, 0)
    conf = float(raw.get("confidence", 1.0))
    model_name = "Calibrated Linear SVM" if body.use_svm else "Multinomial Logistic Regression"

    excerpts: list[RetrievedExcerpt] = []
    for item in raw.get("retrieved_excerpts", []):
        excerpts.append(
            RetrievedExcerpt(
                doc_id=item.get("doc_id", "doc_iiitm"),
                category=item.get("category", cat_name),
                url=item.get("url", "https://www.iiitm.ac.in"),
                similarity_score=float(item.get("similarity_score", 0.0)),
                adjusted_score=float(item.get("adjusted_score", 0.0)),
                text=item.get("text", ""),
                cluster_id=item.get("cluster_id"),
            )
        )

    routing = raw.get("routing_details", {})
    probs = routing.get("probabilities", {})
    is_fallback = conf < 0.45 or cat_name in {"General", "Conversation"}

    return ChatResponse(
        query=body.query,
        answer=raw.get("answer", ""),
        category=cat_name,
        category_id=cat_id,
        confidence=round(conf, 3),
        model_type=model_name,
        domain_boost_applied=True,
        is_low_confidence_fallback=is_fallback,
        sources=raw.get("sources", []),
        retrieved_excerpts=excerpts,
        probabilities=probs,
        latency_ms=latency_ms,
    )
