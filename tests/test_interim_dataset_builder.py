import pytest
from pathlib import Path
from scripts.build_interim_datasets import (
    convert_and_verbalize_csv_table,
    sanitize_text,
    infer_category,
    load_url_mappings,
    count_sentences,
    CATEGORIES,
    CATEGORY_RULES
)


def test_sanitize_text_null_bytes_and_noise():
    # Bug 1 & Bug 5 Verification: Null bytes and residual boilerplate
    dirty_text = (
        "Search Search\n"
        "IMPORTANT\n"
        "Course details with embedded\x00null bytes and \\u0000escaped nulls.\n"
        "Temperature\n"
        "--°C\n"
        "Last Updated: 2026-10-31\n"
        "Normal body sentence describing student life.\n"
        "Read More ➜\n"
    )
    clean = sanitize_text(dirty_text)
    assert "\x00" not in clean
    assert "\\u0000" not in clean
    assert "Search Search" not in clean
    assert "IMPORTANT" not in clean
    assert "Temperature" not in clean
    assert "--°C" not in clean
    assert "Read More" not in clean
    assert "Course details with embeddednull bytes and escaped nulls." in clean
    assert "Normal body sentence describing student life." in clean


def test_markdown_and_verbalize_table_conversion(tmp_path):
    # Bug 5 & Modality Harmonization Verification: Dual table representation
    csv_file = tmp_path / "test_table.csv"
    csv_file.write_text(
        "Course,Credits,Faculty\n"
        "Machine Learning,4,Prof. Joydip Dhar\n"
        "Data Mining,3,Dr. W. Godfrey\n",
        encoding="utf-8"
    )
    md_table, verbalized, rows, cols = convert_and_verbalize_csv_table(csv_file)
    assert rows == 3
    assert cols == 3
    # Markdown grid
    assert "| Course | Credits | Faculty |" in md_table
    assert "| --- | --- | --- |" in md_table
    assert "| Machine Learning | 4 | Prof. Joydip Dhar |" in md_table
    # Natural language verbalization
    assert "Entry 1: Course: Machine Learning; Credits: 4; Faculty: Prof. Joydip Dhar." in verbalized
    assert "Entry 2: Course: Data Mining; Credits: 3; Faculty: Dr. W. Godfrey." in verbalized


def test_infer_category_expanded_campus_landmarks():
    # Bug 3 Verification: Expanded hostel and campus landmark categorization
    cat_aravali = infer_category(
        "https://www.iiitm.ac.in/campus/hostels/aravali",
        "Aravali Boys Hostel Information",
        "The warden and mess committee oversee the residential quarters and dining facilities."
    )
    assert cat_aravali == "Campus Facilities & Hostels"

    cat_dispensary = infer_category(
        "https://www.iiitm.ac.in/facilities/health",
        "Campus Dispensary and Medical Care",
        "Consultation hours at the health centre for students."
    )
    assert cat_dispensary == "Campus Facilities & Hostels"

    cat_sac = infer_category(
        "https://www.iiitm.ac.in/facilities/sac",
        "Student Activity Centre",
        "Gymnasium, badminton, squash and recreational amenities."
    )
    assert cat_sac == "Campus Facilities & Hostels"

    # Admissions
    cat_adm = infer_category(
        "https://www.iiitm.ac.in/admissions/btech",
        "Admission Eligibility Criteria",
        "Candidates must qualify JEE Advanced and participate in JoSAA counselling."
    )
    assert cat_adm == "Admissions & Careers"

    # Administration
    cat_bog = infer_category(
        "https://www.iiitm.ac.in/committees/bog",
        "Minutes of Board of Governors Meeting",
        "The Director and Registrar presented the annual financial audit report."
    )
    assert cat_bog == "Administration & Governance"

    # Events
    cat_event = infer_category(
        "https://www.iiitm.ac.in/events/workshop",
        "International Workshop and Conference",
        "Annual convocation and hackathon schedule for students."
    )
    assert cat_event == "Events & Notices"

    # Academics
    cat_acad = infer_category(
        "https://www.iiitm.ac.in/academics/curriculum",
        "B.Tech Computer Science Syllabus",
        "Course outline, grading system, and credit requirements."
    )
    assert cat_acad == "Academics & Curriculum"


def test_count_sentences():
    text = "First sentence here. Second sentence follows! Third one? Yes, indeed."
    assert count_sentences(text) == 4


def test_load_url_mappings():
    web_urls, pdf_urls = load_url_mappings()
    assert len(web_urls) >= 400, f"Expected >= 400 Web URLs, got {len(web_urls)}"
    assert len(pdf_urls) > 300, f"Expected > 300 PDF URLs, got {len(pdf_urls)}"
    assert "whos-who" in web_urls
    assert web_urls["whos-who"].startswith("https://")
