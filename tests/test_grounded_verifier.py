"""
Sputnik Grounded Knowledge Verifier & Abstention Test Suite
Verifies selective classification, aspect validation, and hallucination prevention.
"""

import sys
from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.sputnik.chatbot.grounded_verifier import SputnikGroundedVerifier
from src.sputnik.chatbot.engine import SputnikChatbot
from src.sputnik.rag import CampusRAGPipeline


def test_aspect_detection():
    # Temporal
    aspects = SputnikGroundedVerifier.detect_requested_aspects(
        "What are the hostel dining mess facilities and timings?"
    )
    assert "temporal" in aspects

    # Contact
    aspects = SputnikGroundedVerifier.detect_requested_aspects(
        "What is the contact number and helpline to call the admissions office?"
    )
    assert "contact" in aspects

    # Financial
    aspects = SputnikGroundedVerifier.detect_requested_aspects(
        "What is the exact fee amount for MBA 1st year?"
    )
    assert "financial" in aspects

    # Curriculum
    aspects = SputnikGroundedVerifier.detect_requested_aspects(
        "Where can I find the detailed syllabus breakdown for data structures?"
    )
    assert "curriculum" in aspects


def test_abstention_on_missing_aspect():
    # Passage contains general hostel info, but NO daily timings
    mock_passage = {
        "text": "The institute has 5 student hostels with in-house mess facilities. Sports grounds and Wi-Fi are provided.",
        "category": "Campus Facilities & Hostels",
        "similarity_score": 0.45,
    }
    
    audit = SputnikGroundedVerifier.verify_passage_grounding(
        query="What are the hostel dining mess facilities and timings?",
        category="Campus Facilities & Hostels",
        top_passage=mock_passage,
    )
    
    assert audit["should_abstain"] is True
    assert audit["reason"] == "missing_salient_aspect"
    assert "temporal" in audit["unmet_aspects"]
    assert "notice board" in audit["abstention_message"].lower()


def test_acceptance_when_aspect_present():
    # Passage DOES contain time evidence
    mock_passage = {
        "text": "The central library reading hall timings: 8:00 AM to 10:00 PM on weekdays and 9:00 AM to 5:00 PM on Sundays.",
        "category": "Campus Facilities & Hostels",
        "similarity_score": 0.52,
    }
    
    audit = SputnikGroundedVerifier.verify_passage_grounding(
        query="What are the library timings and open hours?",
        category="Campus Facilities & Hostels",
        top_passage=mock_passage,
    )
    
    assert audit["should_abstain"] is False
    assert audit["is_grounded"] is True
    assert audit["reason"] == "verified_grounded_answer"


def test_abstention_on_low_similarity_ood():
    # Extremely low similarity (random irrelevant match)
    mock_passage = {
        "text": "ABV-IIITM Gwalior was established by the Government of India in 1997.",
        "category": "Administration & Governance",
        "similarity_score": 0.08,
    }
    
    audit = SputnikGroundedVerifier.verify_passage_grounding(
        query="What is the average temperature on planet Saturn?",
        category="Administration & Governance",
        top_passage=mock_passage,
    )
    
    assert audit["should_abstain"] is True
    assert audit["reason"] == "insufficient_similarity"


def test_entity_gating_rejects_phd_clearance_form_for_dining_mess():
    # Passage contains "hostel" in clearance table, but zero words regarding mess/dining/food
    phd_clearance_passage = {
        "text": (
            "### Table from No Dues Form Clearance Form For Phd Scholars (Page 1) "
            "Source: no-dues-form-clearance-form-for-phd-scholars.pdf | Dimensions: 16 rows × 4 columns "
            "| S.No. | Section | Remarks | Signature | "
            "| 1 | Hostel Warden | Room keys returned and dues cleared | Signature |"
        ),
        "url": "https://www.iiitm.ac.in/public/uploads/media_uploads/1770272862_No-Dues.pdf",
        "category": "Campus Facilities & Hostels",
        "similarity_score": 0.38,
    }

    audit = SputnikGroundedVerifier.verify_passage_grounding(
        query="What are the hostel dining mess facilities and timings?",
        category="Campus Facilities & Hostels",
        top_passage=phd_clearance_passage,
    )

    assert audit["should_abstain"] is True
    assert audit["reason"] == "missing_core_entity"
    assert audit["unmet_entity"] == "mess_dining"
    # Citations must NOT contain the No-Dues PDF URL!
    assert "no-dues" not in str(audit["citations"]).lower()
    assert audit["citations"] == ["https://www.iiitm.ac.in"]
    # Abstention message must be clean and not leak clearance table markdown
    assert "table from" not in audit["abstention_message"].lower()
    assert "notice board" in audit["abstention_message"].lower()


def test_zero_citations_on_out_of_distribution_query():
    # Candidate passage weakly matched by a single token
    mock_passage = {
        "text": "Dr. Manisha Pattanaik is a professor in the Department of Information Technology working on VLSI chip design.",
        "url": "https://www.iiitm.ac.in/staff/Faculty/prof-manisha-pattanaik",
        "category": "Academics & Curriculum",
        "similarity_score": 0.28,
    }

    audit = SputnikGroundedVerifier.verify_passage_grounding(
        query="How do I bake chocolate chip cookies?",
        category="Academics & Curriculum",
        top_passage=mock_passage,
    )

    assert audit["should_abstain"] is True
    assert audit["reason"] == "insufficient_content_coverage"
    # Zero citations! Must NOT cite Dr. Manisha Pattanaik for chocolate chip cookies!
    assert audit["citations"] == []


def test_chatbot_abstention_integration():
    bot = SputnikChatbot()
    bot.initialize()
    
    # 1. Mess Query: Must abstain without leaking No-Dues PDF links
    res = bot.ask("What are the hostel dining mess facilities and timings?")
    assert res["category"] == "Campus Facilities & Hostels"
    assert "notice" in res["answer"].lower() or "offline" in res["answer"].lower()
    assert not any(".pdf" in s.lower() for s in res["sources"])
    assert not any("no-dues" in s.lower() for s in res["sources"])

    # 2. OOD Query: Must abstain with completely empty sources
    res_ood = bot.ask("How do I bake chocolate chip cookies?")
    assert res_ood["sources"] == []


def test_rag_pipeline_routing_and_abstention():
    rag = CampusRAGPipeline()
    rag.initialize()
    
    # 1. Mess Query: Must abstain without leaking No-Dues PDF links
    res = rag.answer_query("What are the hostel dining mess facilities and timings?")
    assert res["top_category"] == "Campus Facilities & Hostels"
    assert res["abstention"] is True
    assert "notice" in res["answer"].lower() or "offline" in res["answer"].lower()
    assert not any(".pdf" in c.lower() for c in res["citations"])
    assert not any("no-dues" in c.lower() for c in res["citations"])

    # 2. OOD Query: Must abstain with completely empty citations
    res_ood = rag.answer_query("How do I bake chocolate chip cookies?")
    assert res_ood["abstention"] is True
    assert res_ood["citations"] == []


