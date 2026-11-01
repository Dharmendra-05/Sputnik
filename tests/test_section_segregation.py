import pytest
from pathlib import Path
from scripts.segregate_html_sections import (
    slugify,
    clean_element_text,
    extract_sections_from_html,
    HTML_DIR
)


def test_slugify():
    assert slugify("Director") == "director"
    assert slugify("Head of Department (HOD)") == "head-of-department-hod"
    assert slugify("Our Mission & Vision 2026!") == "our-mission-vision-2026"
    assert slugify("   Multiple   Spaces   ") == "multiple-spaces"


def test_whos_who_segregation():
    whos_who_path = HTML_DIR / "whos-who.html"
    if not whos_who_path.exists():
        pytest.skip("whos-who.html not found in data/raw")

    content = whos_who_path.read_text(encoding="utf-8", errors="ignore")
    page_title, sections = extract_sections_from_html(content, "whos-who")

    assert page_title == "Who's Who"
    assert len(sections) == 7
    titles = [s[0] for s in sections]
    assert "Director" in titles
    assert "Deans" in titles
    assert "Head of Department (HOD)" in titles
    assert "Associate Deans" in titles
    assert "Faculty Incharge" in titles
    assert "Administration" in titles
    assert "Technical" in titles

    # Director section should contain Prof. Sri Niwas Singh
    director_text = next(txt for title, txt in sections if title == "Director")
    assert "Prof. Sri Niwas Singh" in director_text
    assert "director@iiitm.ac.in" in director_text


def test_vision_and_mission_segregation():
    vm_path = HTML_DIR / "vision-and-mission.html"
    if not vm_path.exists():
        pytest.skip("vision-and-mission.html not found in data/raw")

    content = vm_path.read_text(encoding="utf-8", errors="ignore")
    page_title, sections = extract_sections_from_html(content, "vision-and-mission")

    assert page_title == "Vision and Mission"
    assert len(sections) == 2
    titles = [s[0] for s in sections]
    assert "Vision" in titles
    assert "Our Mission" in titles

    vision_text = next(txt for title, txt in sections if title == "Vision")
    assert "Global excellence in knowledge economy" in vision_text

    mission_text = next(txt for title, txt in sections if title == "Our Mission")
    assert "cross-cultural environments" in mission_text


def test_atomic_page_handling():
    sample_html = """
    <html>
      <body>
        <section id="main-content">
          <h1>Campus Safety Rules</h1>
          <p>All students must carry their identity cards while in campus premises.</p>
          <p>Strict disciplinary action will be taken against violators.</p>
        </section>
      </body>
    </html>
    """
    page_title, sections = extract_sections_from_html(sample_html, "campus-safety")
    assert page_title == "Campus Safety Rules"
    assert len(sections) == 1
    assert "Campus Safety Rules" in sections[0][0]
    assert "identity cards" in sections[0][1]
