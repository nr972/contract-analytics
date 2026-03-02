"""Pydantic schemas for analytics responses."""

from datetime import date

from pydantic import BaseModel


class PortfolioSummary(BaseModel):
    total_contracts: int
    completed_extractions: int
    pending_extractions: int
    failed_extractions: int
    total_terms_extracted: int
    unique_counterparties: int
    total_contract_value: float | None
    avg_contract_value: float | None
    date_range_start: date | None
    date_range_end: date | None


class DistributionBucket(BaseModel):
    label: str
    count: int
    percentage: float
    contract_ids: list[int]


class DistributionStats(BaseModel):
    min: float | None
    max: float | None
    mean: float | None
    median: float | None
    count: int


class DistributionResponse(BaseModel):
    term_type: str
    term_subtype: str | None
    total_contracts: int
    buckets: list[DistributionBucket]
    stats: DistributionStats


class TrendPoint(BaseModel):
    period: str
    avg_value: float | None
    min_value: float | None
    max_value: float | None
    count: int


class TrendResponse(BaseModel):
    term_type: str
    term_subtype: str | None
    granularity: str
    data_points: list[TrendPoint]


class CounterpartyTermSummary(BaseModel):
    counterparty: str
    avg_value: float | None
    min_value: float | None
    max_value: float | None
    count: int
    values: list[float]


class CounterpartyComparisonResponse(BaseModel):
    term_type: str
    term_subtype: str | None
    counterparties: list[CounterpartyTermSummary]


class DeviationItem(BaseModel):
    contract_id: int
    counterparty: str | None
    term_type: str
    term_subtype: str | None
    actual_value: float | None
    actual_text: str | None
    target_value: float | None
    target_text: str
    deviation_pct: float | None
    direction: str
    in_compliance: bool


class PlaybookDeviationResponse(BaseModel):
    term_type: str | None
    total_terms_evaluated: int
    in_compliance_count: int
    out_of_compliance_count: int
    compliance_rate: float
    deviations: list[DeviationItem]
