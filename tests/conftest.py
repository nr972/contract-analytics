"""Shared test fixtures."""

from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from contract_analytics.database import Base, get_db
from contract_analytics.main import app
from contract_analytics.models.contract import Contract, ContractStatus
from contract_analytics.models.extracted_term import ExtractedTerm
from contract_analytics.models.playbook_target import PlaybookTarget

FIXTURES_DIR = Path(__file__).parent / "fixtures"

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@pytest.fixture()
def db():
    """Provide a clean database session for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db):
    """Provide a FastAPI test client with database override."""
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def sample_contract(db):
    """Create a sample contract in the database."""
    contract = Contract(
        filename="test_contract.pdf",
        file_path="/tmp/test_contract.pdf",
        file_type="pdf",
        file_size_bytes=1024,
        counterparty_name="Acme Corp",
        contract_type="SaaS Agreement",
        contract_value=240000,
        currency="USD",
        status=ContractStatus.COMPLETED,
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)
    return contract


@pytest.fixture()
def sample_terms(db, sample_contract):
    """Create sample extracted terms for the sample contract."""
    terms = [
        ExtractedTerm(
            contract_id=sample_contract.id,
            term_type="liability_cap",
            term_subtype="absolute_cap",
            value_text="$1,000,000",
            value_numeric=1_000_000,
            value_unit="usd",
            source_clause="Aggregate liability shall not exceed $1,000,000.",
            confidence=0.95,
        ),
        ExtractedTerm(
            contract_id=sample_contract.id,
            term_type="payment_terms",
            term_subtype="net_days",
            value_text="Net 30",
            value_numeric=30,
            value_unit="days",
            source_clause="Payment is due within 30 days of invoice.",
            confidence=0.98,
        ),
        ExtractedTerm(
            contract_id=sample_contract.id,
            term_type="warranty",
            term_subtype="warranty_period",
            value_text="12 months",
            value_numeric=12,
            value_unit="months",
            source_clause="Warranty period of 12 months from delivery.",
            confidence=0.90,
        ),
        ExtractedTerm(
            contract_id=sample_contract.id,
            term_type="termination",
            term_subtype="notice_period",
            value_text="30 days",
            value_numeric=30,
            value_unit="days",
            source_clause="Either party may terminate with 30 days notice.",
            confidence=0.92,
        ),
        ExtractedTerm(
            contract_id=sample_contract.id,
            term_type="sla",
            term_subtype="uptime_sla",
            value_text="99.9%",
            value_numeric=99.9,
            value_unit="percent",
            source_clause="Service availability of 99.9% uptime.",
            confidence=0.97,
        ),
    ]
    for t in terms:
        db.add(t)
    db.commit()
    return terms


@pytest.fixture()
def sample_targets(db):
    """Create sample playbook targets."""
    targets = [
        PlaybookTarget(
            term_type="liability_cap",
            term_subtype="absolute_cap",
            target_value_text="$1,000,000",
            target_value_numeric=1_000_000,
            target_value_unit="usd",
            direction="at_or_below",
        ),
        PlaybookTarget(
            term_type="payment_terms",
            term_subtype="net_days",
            target_value_text="Net 30",
            target_value_numeric=30,
            target_value_unit="days",
            direction="at_or_below",
        ),
    ]
    for t in targets:
        db.add(t)
    db.commit()
    return targets


@pytest.fixture()
def sample_pdf(tmp_path) -> Path:
    """Create a minimal test PDF file."""
    # Use fitz to create a small PDF
    import fitz

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Sample Contract\n\nThis is a test contract.")
    pdf_path = tmp_path / "test.pdf"
    doc.save(str(pdf_path))
    doc.close()
    return pdf_path


@pytest.fixture()
def sample_docx(tmp_path) -> Path:
    """Create a minimal test DOCX file."""
    from docx import Document

    doc = Document()
    doc.add_heading("Sample Contract", level=0)
    doc.add_paragraph("This is a test contract between Company A and Company B.")
    doc.add_paragraph("Payment terms: Net 30.")
    docx_path = tmp_path / "test.docx"
    doc.save(str(docx_path))
    return docx_path
