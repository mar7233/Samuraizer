"""Tests for the summarizer and the Flask API."""

import io
import os
import sys

import pytest
from docx import Document

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402
from summarize_file import SummarizerError, summarize_text  # noqa: E402

SAMPLE_TEXT = (
    "Machine learning is a field of artificial intelligence. "
    "Machine learning models learn patterns from data. "
    "The weather was nice yesterday. "
    "Deep learning is a part of machine learning that uses neural networks. "
    "My cat likes to sleep."
)


def make_docx(text):
    doc = Document()
    for paragraph in text.split(". "):
        doc.add_paragraph(paragraph)
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_summary_has_requested_length_and_keeps_order():
    summary = summarize_text(SAMPLE_TEXT, num_sentences=2)
    sentences = [s for s in summary.split(". ") if s]
    assert len(sentences) == 2
    assert "machine learning" in summary.lower()
    # Sentences appear in their original order
    assert summary.index("Machine learning") < summary.index("Deep learning") or "Deep learning" not in summary


def test_empty_text_raises():
    with pytest.raises(SummarizerError):
        summarize_text("   ")


def test_home_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"<html" in response.data.lower()


def test_unknown_page_returns_404(client):
    assert client.get("/app.py").status_code == 404


def test_api_summarizes_docx(client):
    data = {"file": (make_docx(SAMPLE_TEXT), "notes.docx"), "sentences": "2"}
    response = client.post("/api/summarize", data=data, content_type="multipart/form-data")
    assert response.status_code == 200
    body = response.get_json()
    assert body["filename"] == "notes.docx"
    assert body["sentences"] == 2
    assert "learning" in body["summary"].lower()


def test_api_rejects_missing_file(client):
    response = client.post("/api/summarize", data={}, content_type="multipart/form-data")
    assert response.status_code == 400


def test_api_rejects_unsupported_format(client):
    data = {"file": (io.BytesIO(b"hello"), "notes.txt")}
    response = client.post("/api/summarize", data=data, content_type="multipart/form-data")
    assert response.status_code == 400
