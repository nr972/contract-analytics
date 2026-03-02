"""Tests for document parsing service."""

import pytest

from contract_analytics.services.parsing import parse_document, parse_docx, parse_pdf


def test_parse_pdf(sample_pdf):
    text, page_count = parse_pdf(sample_pdf)
    assert "Sample Contract" in text
    assert page_count >= 1


def test_parse_docx(sample_docx):
    text, page_count = parse_docx(sample_docx)
    assert "Sample Contract" in text
    assert "Net 30" in text
    assert page_count >= 1


def test_parse_document_pdf(sample_pdf):
    text, page_count = parse_document(str(sample_pdf), "pdf")
    assert "Sample Contract" in text


def test_parse_document_docx(sample_docx):
    text, page_count = parse_document(str(sample_docx), "docx")
    assert "Sample Contract" in text


def test_parse_document_unsupported():
    with pytest.raises(ValueError, match="Unsupported file type"):
        parse_document("/tmp/file.txt", "txt")
