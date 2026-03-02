"""Pydantic schemas for contract endpoints."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel

from contract_analytics.models.contract import ContractStatus
from contract_analytics.schemas.terms import ExtractedTermResponse


class ContractResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size_bytes: int
    counterparty_name: str | None
    contract_type: str | None
    effective_date: date | None
    expiration_date: date | None
    contract_value: float | None
    currency: str
    term_months: int | None
    status: ContractStatus
    extraction_error: str | None
    page_count: int | None
    uploaded_at: datetime
    extracted_at: datetime | None
    term_count: int = 0

    model_config = {"from_attributes": True}


class ContractDetailResponse(ContractResponse):
    terms: list[ExtractedTermResponse]


class ContractUpdate(BaseModel):
    counterparty_name: str | None = None
    contract_type: str | None = None
    effective_date: date | None = None
    expiration_date: date | None = None
    contract_value: float | None = None
    currency: str | None = None


class ContractListResponse(BaseModel):
    items: list[ContractResponse]
    total: int
