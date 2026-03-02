"""Analytics endpoints for portfolio analysis."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from contract_analytics.database import get_db
from contract_analytics.schemas.analytics import (
    CounterpartyComparisonResponse,
    CounterpartyTermSummary,
    DistributionResponse,
    DistributionStats,
    PlaybookDeviationResponse,
    PortfolioSummary,
    TrendPoint,
    TrendResponse,
)
from contract_analytics.services.analytics import (
    get_counterparty_comparison,
    get_playbook_deviations,
    get_portfolio_summary,
    get_term_distribution,
    get_term_trends,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])

VALID_TERM_TYPES = [
    "liability_cap",
    "indemnity",
    "payment_terms",
    "warranty",
    "termination",
    "sla",
    "contract_value",
    "term_duration",
]


@router.get("/summary", response_model=PortfolioSummary)
def portfolio_summary(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    """Get portfolio-level summary statistics."""
    data = get_portfolio_summary(db, date_from, date_to)
    return PortfolioSummary(**data)


@router.get("/distributions/{term_type}", response_model=DistributionResponse)
def term_distribution(
    term_type: str,
    term_subtype: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    """Get distribution of values for a term type."""
    data = get_term_distribution(db, term_type, term_subtype, date_from, date_to)
    return DistributionResponse(
        term_type=data["term_type"],
        term_subtype=data["term_subtype"],
        total_contracts=data["total_contracts"],
        buckets=data["buckets"],
        stats=DistributionStats(**data["stats"]),
    )


@router.get("/trends/{term_type}", response_model=TrendResponse)
def term_trends(
    term_type: str,
    term_subtype: str | None = None,
    granularity: str = Query("quarter", pattern="^(month|quarter|year)$"),
    db: Session = Depends(get_db),
):
    """Get trend of term values over time."""
    data_points = get_term_trends(db, term_type, term_subtype, granularity)
    return TrendResponse(
        term_type=term_type,
        term_subtype=term_subtype,
        granularity=granularity,
        data_points=[TrendPoint(**dp) for dp in data_points],
    )


@router.get(
    "/counterparty-comparison", response_model=CounterpartyComparisonResponse
)
def counterparty_comparison(
    term_type: str,
    term_subtype: str | None = None,
    counterparties: list[str] | None = Query(None),
    db: Session = Depends(get_db),
):
    """Compare term values across counterparties."""
    data = get_counterparty_comparison(db, term_type, term_subtype, counterparties)
    return CounterpartyComparisonResponse(
        term_type=term_type,
        term_subtype=term_subtype,
        counterparties=[CounterpartyTermSummary(**d) for d in data],
    )


@router.get("/playbook-deviation", response_model=PlaybookDeviationResponse)
def playbook_deviation(
    term_type: str | None = None,
    db: Session = Depends(get_db),
):
    """Get deviation of extracted terms from playbook targets."""
    data = get_playbook_deviations(db, term_type)
    return PlaybookDeviationResponse(**data)
