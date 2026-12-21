from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from modules import database
from modules.analyzer import analyze
from modules.nlp import find_skills
from modules.parser import extract_text
from modules.report import build_report

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = (ROOT / "sample_resume.txt").read_text()


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("EDUSKILL_DB", str(tmp_path / "test.db"))


def test_skill_matching():
    assert find_skills("I know JavaScript", ["Java", "JavaScript"]) == ["JavaScript"]
    assert find_skills("HTML/CSS and scikit-learn.", ["HTML", "CSS", "scikit-learn"]) == [
        "HTML", "CSS", "scikit-learn"]


def test_analysis_and_report():
    result = analyze(SAMPLE, "Python Developer", "Python Flask Docker")
    assert 0 < result["score"] <= 100
    assert "docker" in result["match"]["missing"]
    assert result["predicted"][0]["Role"] == "Python Developer"
    assert build_report("a.txt", "Python Developer", result).startswith(b"%PDF")


def test_pdf_and_docx_parsing(tmp_path):
    from docx import Document
    from reportlab.pdfgen import canvas

    pdf, docx = tmp_path / "a.pdf", tmp_path / "a.docx"
    page = canvas.Canvas(str(pdf))
    page.drawString(50, 750, "Python developer with Flask, SQL and Git experience in projects")
    page.save()
    document = Document()
    document.add_paragraph("Python developer with Flask, SQL and Git experience in projects")
    document.save(docx)
    for path in (pdf, docx):
        assert "Flask" in extract_text(path.name, path.read_bytes())


def test_login():
    assert database.register("a@b.com", "secret123")
    assert not database.register("a@b.com", "secret123")
    assert database.login("a@b.com", "secret123")
    assert not database.login("a@b.com", "wrong-pass")


def test_app_starts():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not app.exception
