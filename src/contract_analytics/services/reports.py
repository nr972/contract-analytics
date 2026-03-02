"""Report generation service for portfolio and single-contract exports."""

import csv
import io
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from contract_analytics.models.contract import Contract, ContractStatus
from contract_analytics.models.extracted_term import ExtractedTerm
from contract_analytics.services.analytics import (
    get_playbook_deviations,
    get_portfolio_summary,
)


def generate_portfolio_csv(
    db: Session,
    date_from=None,
    date_to=None,
) -> str:
    """Generate a CSV report of all extracted terms across the portfolio."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Contract ID",
        "Filename",
        "Counterparty",
        "Contract Type",
        "Effective Date",
        "Contract Value",
        "Currency",
        "Term Type",
        "Term Subtype",
        "Value (Text)",
        "Value (Numeric)",
        "Unit",
        "Source Clause",
        "Confidence",
    ])

    query = (
        db.query(ExtractedTerm, Contract)
        .join(Contract)
        .filter(Contract.status == ContractStatus.COMPLETED)
        .order_by(Contract.id, ExtractedTerm.term_type)
    )
    if date_from:
        query = query.filter(Contract.effective_date >= date_from)
    if date_to:
        query = query.filter(Contract.effective_date <= date_to)

    for term, contract in query.all():
        writer.writerow([
            contract.id,
            contract.filename,
            contract.counterparty_name or "",
            contract.contract_type or "",
            contract.effective_date.isoformat() if contract.effective_date else "",
            contract.contract_value or "",
            contract.currency,
            term.term_type,
            term.term_subtype or "",
            term.value_text or "",
            term.value_numeric or "",
            term.value_unit or "",
            term.source_clause or "",
            term.confidence or "",
        ])

    return output.getvalue()


def generate_portfolio_json(
    db: Session,
    date_from=None,
    date_to=None,
) -> dict:
    """Generate a JSON portfolio report."""
    summary = get_portfolio_summary(db, date_from, date_to)

    query = (
        db.query(Contract)
        .filter(Contract.status == ContractStatus.COMPLETED)
        .order_by(Contract.id)
    )
    if date_from:
        query = query.filter(Contract.effective_date >= date_from)
    if date_to:
        query = query.filter(Contract.effective_date <= date_to)

    contracts_data = []
    for contract in query.all():
        terms_data = [
            {
                "term_type": t.term_type,
                "term_subtype": t.term_subtype,
                "value_text": t.value_text,
                "value_numeric": t.value_numeric,
                "value_unit": t.value_unit,
                "scope_description": t.scope_description,
                "source_clause": t.source_clause,
                "confidence": t.confidence,
            }
            for t in contract.terms
        ]
        contracts_data.append({
            "id": contract.id,
            "filename": contract.filename,
            "counterparty_name": contract.counterparty_name,
            "contract_type": contract.contract_type,
            "effective_date": (
                contract.effective_date.isoformat()
                if contract.effective_date
                else None
            ),
            "expiration_date": (
                contract.expiration_date.isoformat()
                if contract.expiration_date
                else None
            ),
            "contract_value": contract.contract_value,
            "currency": contract.currency,
            "terms": terms_data,
        })

    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "summary": summary,
        "contracts": contracts_data,
    }


def generate_contract_report(db: Session, contract: Contract) -> dict:
    """Generate a JSON report for a single contract."""
    terms_data = [
        {
            "term_type": t.term_type,
            "term_subtype": t.term_subtype,
            "value_text": t.value_text,
            "value_numeric": t.value_numeric,
            "value_unit": t.value_unit,
            "scope_description": t.scope_description,
            "source_clause": t.source_clause,
            "confidence": t.confidence,
        }
        for t in contract.terms
    ]

    # Get deviations for this contract's term types
    deviations = get_playbook_deviations(db)
    contract_deviations = [
        d for d in deviations["deviations"] if d["contract_id"] == contract.id
    ]

    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "contract": {
            "id": contract.id,
            "filename": contract.filename,
            "counterparty_name": contract.counterparty_name,
            "contract_type": contract.contract_type,
            "effective_date": (
                contract.effective_date.isoformat()
                if contract.effective_date
                else None
            ),
            "expiration_date": (
                contract.expiration_date.isoformat()
                if contract.expiration_date
                else None
            ),
            "contract_value": contract.contract_value,
            "currency": contract.currency,
            "term_months": contract.term_months,
            "terms": terms_data,
        },
        "playbook_deviations": contract_deviations,
    }
