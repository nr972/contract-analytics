"""Tests for file upload validation and security."""

import pytest

from contract_analytics.services.contracts import sanitize_filename


def test_sanitize_filename_basic():
    result = sanitize_filename("contract.pdf")
    assert result.endswith("_contract.pdf")
    assert len(result) > len("contract.pdf")  # UUID prefix added


def test_sanitize_filename_path_traversal():
    result = sanitize_filename("../../etc/passwd")
    assert ".." not in result
    assert "/" not in result


def test_sanitize_filename_special_chars():
    result = sanitize_filename("my contract (final) v2!.docx")
    # Special chars should be replaced with underscores
    assert "!" not in result
    assert "(" not in result


def test_sanitize_filename_preserves_extension():
    result = sanitize_filename("document.pdf")
    assert result.endswith(".pdf")

    result = sanitize_filename("document.docx")
    assert result.endswith(".docx")


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_term_types(client):
    resp = client.get("/api/v1/term-types")
    assert resp.status_code == 200
    data = resp.json()
    assert "liability_cap" in data
    assert "payment_terms" in data
    assert isinstance(data["liability_cap"], list)
