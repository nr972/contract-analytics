"""Tests for extraction service (with mocked Claude client)."""

from datetime import date
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from contract_analytics.models.contract import Contract, ContractStatus
from contract_analytics.models.extracted_term import ExtractedTerm
from contract_analytics.services.extraction import (
    _prepare_text,
    _safe_parse_date,
    extract_terms_from_text,
    process_extraction,
)

MOCK_EXTRACTION_RESULT = {
    "contract_metadata": {
        "counterparty_name": "Acme Corp",
        "contract_type": "SaaS Agreement",
        "effective_date": "2024-01-15",
        "expiration_date": "2025-01-14",
        "contract_value": 240000,
        "currency": "USD",
        "term_months": 12,
    },
    "extracted_terms": [
        {
            "term_type": "liability_cap",
            "term_subtype": "absolute_cap",
            "value_text": "$1,000,000",
            "value_numeric": 1000000,
            "value_unit": "usd",
            "source_clause": "Aggregate liability shall not exceed $1,000,000.",
            "confidence": 0.95,
        },
        {
            "term_type": "payment_terms",
            "term_subtype": "net_days",
            "value_text": "Net 30",
            "value_numeric": 30,
            "value_unit": "days",
            "source_clause": "Payment due within 30 days.",
            "confidence": 0.98,
        },
    ],
}


def test_prepare_text_short():
    text = "Short contract text"
    assert _prepare_text(text) == text


def test_prepare_text_long():
    text = "x" * 200_000
    result = _prepare_text(text)
    assert len(result) < 200_000
    assert "truncated" in result


def test_safe_parse_date_valid():
    assert _safe_parse_date("2024-01-15") == date(2024, 1, 15)


def test_safe_parse_date_none():
    assert _safe_parse_date(None) is None


def test_safe_parse_date_invalid():
    assert _safe_parse_date("not-a-date") is None


@patch("contract_analytics.services.extraction.anthropic.Anthropic")
def test_extract_terms_from_text(mock_anthropic_class):
    """Test that extract_terms_from_text correctly calls Claude and parses response."""
    # Set up mock
    mock_client = MagicMock()
    mock_anthropic_class.return_value = mock_client

    mock_tool_use = MagicMock()
    mock_tool_use.type = "tool_use"
    mock_tool_use.name = "extract_contract_terms"
    mock_tool_use.input = MOCK_EXTRACTION_RESULT

    mock_response = MagicMock()
    mock_response.content = [mock_tool_use]
    mock_client.messages.create.return_value = mock_response

    result = extract_terms_from_text("contract text here", "test.pdf")

    assert result["contract_metadata"]["counterparty_name"] == "Acme Corp"
    assert len(result["extracted_terms"]) == 2
    assert result["extracted_terms"][0]["term_type"] == "liability_cap"


@patch("contract_analytics.services.extraction.extract_terms_from_text")
def test_process_extraction(mock_extract, db):
    """Test the full extraction pipeline with mocked Claude."""
    mock_extract.return_value = MOCK_EXTRACTION_RESULT

    contract = Contract(
        filename="test.pdf",
        file_path="/tmp/test.pdf",
        file_type="pdf",
        file_size_bytes=1024,
        raw_text="This is the contract text.",
        page_count=1,
        status=ContractStatus.PENDING,
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)

    result = process_extraction(db, contract)

    assert result.status == ContractStatus.COMPLETED
    assert result.counterparty_name == "Acme Corp"
    assert result.contract_value == 240000
    assert result.effective_date == date(2024, 1, 15)

    terms = db.query(ExtractedTerm).filter_by(contract_id=contract.id).all()
    assert len(terms) == 2
    assert terms[0].term_type == "liability_cap"


@patch("contract_analytics.services.extraction.extract_terms_from_text")
def test_process_extraction_failure(mock_extract, db):
    """Test that extraction failure is handled gracefully."""
    mock_extract.side_effect = Exception("API error")

    contract = Contract(
        filename="test.pdf",
        file_path="/tmp/test.pdf",
        file_type="pdf",
        file_size_bytes=1024,
        raw_text="Contract text.",
        page_count=1,
        status=ContractStatus.PENDING,
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)

    with pytest.raises(Exception, match="API error"):
        process_extraction(db, contract)

    db.refresh(contract)
    assert contract.status == ContractStatus.FAILED
    assert "API error" in contract.extraction_error
