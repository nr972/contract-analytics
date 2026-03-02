"""AI-powered contract term extraction using Claude tool_use."""

from datetime import UTC, date, datetime

import anthropic
from sqlalchemy.orm import Session

from contract_analytics.config import settings
from contract_analytics.models.contract import Contract, ContractStatus
from contract_analytics.models.extracted_term import ExtractedTerm
from contract_analytics.services.parsing import parse_document

# Maximum characters to send to Claude (~45K tokens, well within Sonnet's 200K)
MAX_CHARS = 180_000

SYSTEM_PROMPT = """\
You are a legal contract analyst specializing in commercial contract terms.
Your task is to extract key commercial terms from executed contracts.

Instructions:
1. Read the entire contract text carefully.
2. Extract ALL identifiable terms across these categories:
   - Liability caps (absolute dollar amounts and as percentage of contract value)
   - Indemnity provisions (scope, who indemnifies whom, carve-outs)
   - Payment terms (Net 30, Net 60, milestone-based, etc.)
   - Warranty periods and scope
   - Termination provisions (for cause, for convenience, notice periods, auto-renewal)
   - SLA commitments (uptime, response times, remedies/credits)
   - Contract value (total, annual)
   - Term/duration (initial term, renewal terms)
3. For each term, quote the EXACT source clause text.
4. Provide normalized numeric values where applicable.
5. Rate your confidence (0.0-1.0) for each extraction.
6. If a term category is not present in the contract, simply omit it.

Use the extract_contract_terms tool to return your findings."""

EXTRACTION_TOOL = {
    "name": "extract_contract_terms",
    "description": (
        "Extract key commercial terms from a contract. "
        "Analyze the full contract text and extract all identifiable terms "
        "across the specified categories."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "contract_metadata": {
                "type": "object",
                "description": "High-level contract metadata",
                "properties": {
                    "counterparty_name": {
                        "type": "string",
                        "description": "Name of the counterparty/other party",
                    },
                    "contract_type": {
                        "type": "string",
                        "description": (
                            "Type of contract (e.g., SaaS Agreement, MSA, SOW)"
                        ),
                    },
                    "effective_date": {
                        "type": "string",
                        "description": "Effective date in YYYY-MM-DD format",
                    },
                    "expiration_date": {
                        "type": "string",
                        "description": "Expiration date in YYYY-MM-DD format",
                    },
                    "contract_value": {
                        "type": "number",
                        "description": "Total contract value in the contract's currency",
                    },
                    "currency": {
                        "type": "string",
                        "description": "Currency code (e.g., USD, EUR). Default USD.",
                    },
                    "term_months": {
                        "type": "integer",
                        "description": "Contract duration in months",
                    },
                },
                "required": ["counterparty_name", "contract_type"],
            },
            "extracted_terms": {
                "type": "array",
                "description": "List of all extracted commercial terms",
                "items": {
                    "type": "object",
                    "properties": {
                        "term_type": {
                            "type": "string",
                            "enum": [
                                "liability_cap",
                                "indemnity",
                                "payment_terms",
                                "warranty",
                                "termination",
                                "sla",
                                "contract_value",
                                "term_duration",
                            ],
                            "description": "Category of the commercial term",
                        },
                        "term_subtype": {
                            "type": "string",
                            "description": "More specific classification",
                            "enum": [
                                "absolute_cap",
                                "percentage_cap",
                                "mutual_indemnity",
                                "one_way_indemnity",
                                "ip_indemnity",
                                "carve_out",
                                "net_days",
                                "milestone",
                                "warranty_period",
                                "warranty_scope",
                                "for_cause",
                                "for_convenience",
                                "notice_period",
                                "auto_renewal",
                                "uptime_sla",
                                "response_time_sla",
                                "sla_credits",
                                "sla_remedy",
                                "total_value",
                                "annual_value",
                                "initial_term",
                                "renewal_term",
                            ],
                        },
                        "value_text": {
                            "type": "string",
                            "description": (
                                "Human-readable value (e.g., '$2,000,000', "
                                "'Net 60', '12 months', '99.9%')"
                            ),
                        },
                        "value_numeric": {
                            "type": "number",
                            "description": (
                                "Normalized numeric value. Dollars: raw number. "
                                "Days: number of days. Months: number of months. "
                                "Percentages: the percentage value."
                            ),
                        },
                        "value_unit": {
                            "type": "string",
                            "enum": [
                                "usd",
                                "eur",
                                "gbp",
                                "days",
                                "months",
                                "years",
                                "percent",
                                "other",
                            ],
                            "description": "Unit of the numeric value",
                        },
                        "scope_description": {
                            "type": "string",
                            "description": (
                                "For indemnity/warranty: what is covered/excluded"
                            ),
                        },
                        "source_clause": {
                            "type": "string",
                            "description": (
                                "Exact text from the contract containing this term"
                            ),
                        },
                        "confidence": {
                            "type": "number",
                            "description": "Confidence level from 0.0 to 1.0",
                        },
                    },
                    "required": [
                        "term_type",
                        "value_text",
                        "source_clause",
                        "confidence",
                    ],
                },
            },
        },
        "required": ["contract_metadata", "extracted_terms"],
    },
}


def _prepare_text(raw_text: str) -> str:
    """Truncate text if it exceeds the maximum for Claude's context."""
    if len(raw_text) <= MAX_CHARS:
        return raw_text
    return (
        raw_text[:MAX_CHARS]
        + "\n\n[NOTE: Contract text was truncated due to length. "
        "Extract terms from the text provided above.]"
    )


def extract_terms_from_text(contract_text: str, filename: str) -> dict:
    """Send contract text to Claude and get structured term extraction.

    Returns the parsed tool_use input dict with keys:
    - contract_metadata: dict
    - extracted_terms: list[dict]
    """
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    prepared_text = _prepare_text(contract_text)

    response = client.messages.create(
        model=settings.claude_model,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        tools=[EXTRACTION_TOOL],
        tool_choice={"type": "tool", "name": "extract_contract_terms"},
        messages=[
            {
                "role": "user",
                "content": (
                    f"Please extract all commercial terms from this contract.\n\n"
                    f"Filename: {filename}\n\n---\n\n{prepared_text}"
                ),
            }
        ],
    )

    for block in response.content:
        if block.type == "tool_use" and block.name == "extract_contract_terms":
            return block.input

    raise ValueError("Claude did not return a tool_use response for extraction")


def _safe_parse_date(date_str: str | None) -> date | None:
    """Parse a YYYY-MM-DD string, returning None on failure."""
    if not date_str:
        return None
    try:
        return date.fromisoformat(date_str)
    except (ValueError, TypeError):
        return None


def process_extraction(db: Session, contract: Contract) -> Contract:
    """Full extraction pipeline: parse doc -> send to Claude -> store results."""
    contract.status = ContractStatus.EXTRACTING
    db.commit()

    try:
        # 1. Parse document to text if not already done
        if not contract.raw_text:
            text, page_count = parse_document(contract.file_path, contract.file_type)
            contract.raw_text = text
            contract.page_count = page_count
            db.commit()

        # 2. Send to Claude
        result = extract_terms_from_text(contract.raw_text, contract.filename)

        # 3. Update contract metadata from extraction
        meta = result.get("contract_metadata", {})
        if meta.get("counterparty_name"):
            contract.counterparty_name = meta["counterparty_name"]
        if meta.get("contract_type"):
            contract.contract_type = meta["contract_type"]
        contract.effective_date = _safe_parse_date(meta.get("effective_date"))
        contract.expiration_date = _safe_parse_date(meta.get("expiration_date"))
        if meta.get("contract_value") is not None:
            contract.contract_value = meta["contract_value"]
        if meta.get("currency"):
            contract.currency = meta["currency"]
        if meta.get("term_months") is not None:
            contract.term_months = meta["term_months"]

        # 4. Delete existing terms (re-extraction case)
        db.query(ExtractedTerm).filter(
            ExtractedTerm.contract_id == contract.id
        ).delete()

        # 5. Store extracted terms
        for term_data in result.get("extracted_terms", []):
            term = ExtractedTerm(
                contract_id=contract.id,
                term_type=term_data["term_type"],
                term_subtype=term_data.get("term_subtype"),
                value_text=term_data.get("value_text"),
                value_numeric=term_data.get("value_numeric"),
                value_unit=term_data.get("value_unit"),
                scope_description=term_data.get("scope_description"),
                source_clause=term_data.get("source_clause"),
                confidence=term_data.get("confidence"),
            )
            db.add(term)

        contract.status = ContractStatus.COMPLETED
        contract.extracted_at = datetime.now(UTC)
        contract.extraction_error = None
        db.commit()

    except Exception as e:
        contract.status = ContractStatus.FAILED
        contract.extraction_error = str(e)
        db.commit()
        raise

    return contract
