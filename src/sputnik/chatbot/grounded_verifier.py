"""
Sputnik Grounded Knowledge Verifier & Abstention Engine
Selective Classification, Entity Gating, Lexical Coordination & Grounding Verification

Prevents hallucinations and ungrounded 'rubbish' answers across all queries by verifying:
1. Core Entity Gating: If a query asks for specific concepts (e.g. dining/mess,
   medical/dispensary, sports/gym, placement CTC), the candidate passage must
   actually discuss that semantic entity, not merely contain an accidental keyword
   in an administrative form (e.g., rejecting PhD clearance forms for mess queries).
2. Lexical Coordination / Content Coverage: The candidate passage must cover at least 35%
   of the query's non-stopword content words (prevents spurious single-token matches like
   'chip' in 'chocolate chip cookies' matching a microchip patent).
3. Minimum semantic similarity threshold (>= 0.14) to prevent forced false matches.
4. Aspect evidence verification: if a query specifically asks for temporal
   schedules/timings, contact numbers, fee amounts, or curriculum syllabi,
   the candidate passage must actually contain verifiable evidence of that aspect.
5. Zero Citation Leakage on Abstention: When abstaining (e.g. out-of-distribution or
   unlisted notice board circulars), never return misleading document URLs or PDFs.
6. Intelligent Abstention: Cleanly explains what is officially published vs
   what is managed offline on physical campus notice boards or out-of-domain.
"""

from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger("sputnik.verifier")

STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "aren't", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both",
    "but", "by", "can", "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does",
    "doesn't", "doing", "don't", "down", "during", "each", "few", "for", "from", "further", "had",
    "hadn't", "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her",
    "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd",
    "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself",
    "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not", "of", "off",
    "on", "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own",
    "same", "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such",
    "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then", "there",
    "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll",
    "we're", "we've", "were", "weren't", "what", "what's", "when", "when's", "where", "where's",
    "which", "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would", "wouldn't",
    "you", "you'd", "you'll", "you're", "you've", "your", "yours", "yourself", "yourselves",
    "tell", "give", "know", "please", "detail", "details", "info", "information"
}

# Semantic Entity clusters: require candidate passage to actually contain core concepts
ENTITY_CONCEPTS: dict[str, dict[str, Any]] = {
    "mess_dining": {
        "query_triggers": [
            "mess", "dining", "meal", "meals", "food", "canteen", "cafeteria",
            "breakfast", "lunch", "dinner", "snacks", "menu"
        ],
        "passage_required": [
            "mess", "dining", "meal", "meals", "canteen", "cafeteria", "food",
            "breakfast", "lunch", "dinner", "caterer", "catering", "snacks", "menu"
        ],
        "entity_name": "hostel dining & mess facilities",
        "offline_guidance": (
            "Official ABV-IIITM online web records do not contain published documentation "
            "for hostel dining, mess facilities, or daily meal schedules. Daily mess operations, "
            "weekly food menus, and meal timings are managed locally on campus by the student "
            "Mess Committee and Hostel Wardens, and are posted physically on bulletin boards inside "
            "each hostel block (BH-1 to BH-4, GH-1)."
        ),
    },
    "hostel_accommodation": {
        "query_triggers": [
            "hostel room", "hostel allotment", "room allotment", "hostel rules",
            "boys hostel", "girls hostel", "warden contact"
        ],
        "passage_required": [
            "hostel", "hostels", "warden", "accommodation", "hall of residence", "bh-", "gh-", "boys hostel", "girls hostel"
        ],
        "entity_name": "hostel accommodation and residential administration",
        "offline_guidance": (
            "Hostel room allotments, check-in clearances, and daily residential administration are handled "
            "directly by the Chief Warden's Office and respective hostel care-takers."
        ),
    },
    "gym_sports": {
        "query_triggers": [
            "gym", "gymnasium", "workout", "fitness centre", "swimming pool",
            "cricket ground", "football ground", "badminton court", "tennis court"
        ],
        "passage_required": [
            "gym", "gymnasium", "sports", "swimming", "fitness", "ground", "court", "athletics"
        ],
        "entity_name": "sports complex, gymnasium, or recreational facilities",
        "offline_guidance": (
            "Sports equipment allocation and coach schedules are coordinated directly at the Sports Complex "
            "office and Student Activity Council (SAC)."
        ),
    },
    "medical_health": {
        "query_triggers": [
            "health centre", "doctor", "dispensary", "physician", "ambulance",
            "medical emergency", "health center", "consultation timings"
        ],
        "passage_required": [
            "health centre", "health center", "medical", "doctor", "dispensary", "hospital", "physician"
        ],
        "entity_name": "campus Health Centre and medical facilities",
        "offline_guidance": (
            "Emergency medical support and doctor consulting hours are posted directly at the Health Centre "
            "in Block A of the campus."
        ),
    },
    "placement_recruitment": {
        "query_triggers": [
            "highest package", "average package", "placement statistics",
            "internship ctc", "top recruiter", "salary package"
        ],
        "passage_required": [
            "placement", "placements", "recruiter", "recruiters", "package", "ctc", "internship"
        ],
        "entity_name": "placement statistics and corporate recruitment reports",
        "offline_guidance": (
            "Official recruitment statistics and brochures are released through the Training and Placement Cell "
            "(T&P Cell) portal."
        ),
    },
}

# Aspect definitions: query trigger words and required evidence patterns in retrieved passage
ASPECT_PATTERNS: dict[str, dict[str, Any]] = {
    "temporal": {
        "triggers": [
            "timing", "timings", "time", "hours", "schedule", "when is",
            "daily timings", "open hours", "closing time", "start time", "end time"
        ],
        "evidence_regex": re.compile(
            r"(\b\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m\.|p\.m\.)\b|"
            r"\b\d{1,2}(?::\d{2})\s*(?:to|-)\s*\d{1,2}(?::\d{2})\b|"
            r"\btimings?\s*:\s*\d|\bhours?\s*:\s*\d|\bopen(?:ing)?\s+(?:at|hours)\b|"
            r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\s*:\s*\d)",
            re.IGNORECASE,
        ),
        "attribute_name": "exact daily timings or schedule",
        "guidance": (
            "Exact operating hours or daily schedules for this facility are not published "
            "on the official ABV-IIITM website. They are typically displayed on physical "
            "notice boards on-site or managed locally by the respective office/committee."
        ),
    },
    "contact": {
        "triggers": [
            "phone number", "mobile number", "contact number", "call", "helpline",
            "extension", "whom to call", "email address", "telephone"
        ],
        "evidence_regex": re.compile(
            r"(\b\d{10}\b|\b0?\d{3,5}[-\s]\d{6,8}\b|[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+|\bext(?:\.|ension)?\s*:?\s*\d{3,5}\b|\bph(?:\.|one)?\s*:?\s*\d)",
            re.IGNORECASE,
        ),
        "attribute_name": "direct phone number or individual contact details",
        "guidance": (
            "Specific direct phone extensions or personal contact details are not listed "
            "in public web circulars. Please check the official institute directory at "
            "https://www.iiitm.ac.in or contact the central EPABX exchange."
        ),
    },
    "financial": {
        "triggers": [
            "fee amount", "exact fee", "how much is the fee", "tuition cost",
            "hostel rent amount", "mess charges amount", "stipend amount"
        ],
        "evidence_regex": re.compile(
            r"((?:rs\.?|inr|₹)\s*[\d,]+|\b\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s*(?:rupees|per semester|per annum|per year|-/)\b)",
            re.IGNORECASE,
        ),
        "attribute_name": "exact fee breakdown or numerical monetary figures",
        "guidance": (
            "Numerical fee breakdowns vary by batch, category, and academic year. "
            "Please refer to the official Fee Structure notification on the IIITM portal or consult the Accounts Section."
        ),
    },
    "curriculum": {
        "triggers": [
            "detailed syllabus", "course syllabus", "curriculum breakdown", "unit 1", "unit 2", "subject list"
        ],
        "evidence_regex": re.compile(
            r"(\bunit\s*[-–:]?\s*(?:[1-5]|[i|v|x]+)\b|\bprerequisites?\b|\bcredits?\s*:\s*\d|\bcourse\s+code\b)",
            re.IGNORECASE,
        ),
        "attribute_name": "detailed modular syllabus units and credit breakdown",
        "guidance": (
            "Detailed course syllabi and subject modules are distributed in the academic curriculum handbook "
            "or available via the student ERP/LMS portal."
        ),
    },
}

MIN_ACCEPTABLE_SIMILARITY = 0.14
MIN_CONTENT_COVERAGE = 0.35


class SputnikGroundedVerifier:
    """
    Evaluates whether a retrieved knowledge passage genuinely answers a query,
    enforcing selective retrieval, entity gating, and abstention to prevent misleading answers.
    """

    @staticmethod
    def extract_content_words(text: str) -> list[str]:
        """Extracts alphabetic content keywords excluding common stopwords."""
        words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
        return [w for w in words if w not in STOP_WORDS]

    @staticmethod
    def detect_requested_aspects(query: str) -> list[str]:
        """Identifies specific operational attributes requested in the query."""
        q_lower = query.lower()
        detected = []
        for aspect, config in ASPECT_PATTERNS.items():
            for trigger in config["triggers"]:
                if trigger in q_lower:
                    detected.append(aspect)
                    break
        return detected

    @staticmethod
    def detect_requested_entities(query: str) -> list[str]:
        """Identifies semantic domain entity clusters required by the query."""
        q_lower = query.lower()
        detected = []
        for entity_id, config in ENTITY_CONCEPTS.items():
            for trigger in config["query_triggers"]:
                if re.search(r"\b" + re.escape(trigger) + r"\b", q_lower):
                    detected.append(entity_id)
                    break
        return detected

    @classmethod
    def verify_passage_grounding(
        cls,
        query: str,
        category: str,
        top_passage: dict[str, Any] | None,
    ) -> dict[str, Any]:
        """
        Audits candidate passage relevance against query demands.
        
        Returns:
            dict containing:
            - is_grounded (bool): True if passage safely answers query.
            - should_abstain (bool): True if system should say NO or abstain.
            - reason (str): Verification outcome explanation.
            - abstention_message (str | None): Tailored abstention guidance.
            - citations (list[str]): Sanitized URLs (empty on OOD, general portal on offline, or doc URL).
        """
        if not top_passage:
            return {
                "is_grounded": False,
                "should_abstain": True,
                "reason": "no_documents_found",
                "citations": ["https://www.iiitm.ac.in"],
                "abstention_message": (
                    f"I could not locate any indexed documents matching your query under **{category}**. "
                    "The requested topic may not be covered in public online campus documentation. "
                    "Please check the official university portal at https://www.iiitm.ac.in."
                ),
            }

        sim_score = top_passage.get("similarity_score", 0.0)
        passage_text = top_passage.get("text", "")
        passage_lower = passage_text.lower()
        passage_url = top_passage.get("url", "https://www.iiitm.ac.in")

        # 1. Similarity score floor check
        if sim_score < MIN_ACCEPTABLE_SIMILARITY:
            return {
                "is_grounded": False,
                "should_abstain": True,
                "reason": "insufficient_similarity",
                "similarity_score": sim_score,
                "citations": [],
                "abstention_message": (
                    f"While your query was routed to **{category}**, our verified records do not contain "
                    f"a sufficiently strong match (best similarity: {sim_score:.2f} < {MIN_ACCEPTABLE_SIMILARITY:.2f}). "
                    "To prevent incorrect assumptions, Sputnik abstains from guessing. "
                    "Please check the official IIITM portal at https://www.iiitm.ac.in."
                ),
            }

        # 2. Core Entity Gating Check (Prevents false matches like No Dues Form for Dining Mess)
        demanded_entities = cls.detect_requested_entities(query)
        for entity_id in demanded_entities:
            entity_cfg = ENTITY_CONCEPTS[entity_id]
            required_tokens = entity_cfg["passage_required"]
            
            # Check if passage contains ANY of the required tokens for this entity
            entity_present = any(
                re.search(r"\b" + re.escape(tok) + r"\b", passage_lower)
                for tok in required_tokens
            )
            
            if not entity_present:
                return {
                    "is_grounded": False,
                    "should_abstain": True,
                    "reason": "missing_core_entity",
                    "unmet_entity": entity_id,
                    "citations": ["https://www.iiitm.ac.in"],  # Only portal link, NO spurious PDF URLs!
                    "abstention_message": (
                        f"**Domain: {category}**\n\n"
                        f"⚠️ **Information Notice (Offline / Internal Notice Board):**\n"
                        f"{entity_cfg['offline_guidance']}\n\n"
                        f"*(Source: verified ABV-IIITM campus documentation)*"
                    ),
                }

        # 3. Lexical Coordination / Content Word Coverage Check (OOD Rejection)
        q_content_words = cls.extract_content_words(query)
        if q_content_words:
            matched_words = [w for w in q_content_words if w in passage_lower]
            coverage = len(matched_words) / len(q_content_words)

            # If user specified 2 or more content words, require at least MIN_CONTENT_COVERAGE and >= 2 words
            if len(q_content_words) >= 2 and (coverage < MIN_CONTENT_COVERAGE or len(matched_words) < 2):
                return {
                    "is_grounded": False,
                    "should_abstain": True,
                    "reason": "insufficient_content_coverage",
                    "coverage": round(coverage, 2),
                    "matched_words": matched_words,
                    "citations": [],  # Zero spurious citations for out-of-distribution queries!
                    "abstention_message": (
                        "This question does not appear to match ABV-IIITM Gwalior institutional campus records "
                        f"(keyword coverage is only {coverage*100:.0f}% with matched term: {matched_words}). "
                        "Sputnik provides verified information regarding ABV-IIITM campus facilities, academics, "
                        "admissions, administration, and events. For unlisted or offline notice board circulars, "
                        "please check the physical departmental/hostel notice boards or the university portal at https://www.iiitm.ac.in."
                    ),
                }

        # 4. Aspect Demand Verification (When entity matches, but specific attribute like timing is missing)
        requested_aspects = cls.detect_requested_aspects(query)
        unmet_aspects = []

        for aspect in requested_aspects:
            config = ASPECT_PATTERNS[aspect]
            evidence_regex: re.Pattern = config["evidence_regex"]
            if not evidence_regex.search(passage_text):
                unmet_aspects.append(aspect)

        if unmet_aspects:
            guidance_notes = " ".join([ASPECT_PATTERNS[a]["guidance"] for a in unmet_aspects])
            
            # If passage is a structured table dump, do not output raw table markdown
            if "structured table" in passage_lower or "| s.no." in passage_lower or passage_text.startswith("### Table"):
                passage_preview = ""
            else:
                clean_snippet = passage_text[:220].strip().replace("\n", " ")
                passage_preview = f"**General Campus Record:**\n> \"{clean_snippet}...\"\n\n"

            abstention_message = (
                f"**Domain: {category}**\n\n"
                f"{passage_preview}"
                f"⚠️ **Information Notice (Offline / Internal Notice Board):**\n"
                f"{guidance_notes}\n\n"
                f"*(Source: verified ABV-IIITM campus documentation)*"
            )

            return {
                "is_grounded": False,
                "should_abstain": True,
                "reason": "missing_salient_aspect",
                "unmet_aspects": unmet_aspects,
                "citations": ["https://www.iiitm.ac.in"],  # General portal link, never misleading PDFs
                "abstention_message": abstention_message,
            }

        # Passed all checks - passage genuinely answers query!
        valid_citations = [passage_url] if passage_url else ["https://www.iiitm.ac.in"]
        return {
            "is_grounded": True,
            "should_abstain": False,
            "reason": "verified_grounded_answer",
            "similarity_score": sim_score,
            "citations": valid_citations,
            "abstention_message": None,
        }
