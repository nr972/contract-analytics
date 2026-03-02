"""Pydantic schemas for extracted term responses."""

from datetime import datetime

from pydantic import BaseModel


class ExtractedTermResponse(BaseModel):
    id: int
    contract_id: int
    term_type: str
    term_subtype: str | None
    value_text: str | None
    value_numeric: float | None
    value_unit: str | None
    scope_description: str | None
    source_clause: str | None
    confidence: float | None
    page_number: int | None
    created_at: datetime

    model_config = {"from_attributes": True}
