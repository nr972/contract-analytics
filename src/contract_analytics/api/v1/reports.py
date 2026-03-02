"""Report export endpoints."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse, Response
from sqlalchemy.orm import Session

from contract_analytics.database import get_db
from contract_analytics.services.contracts import get_contract
from contract_analytics.services.reports import (
    generate_contract_report,
    generate_portfolio_csv,
    generate_portfolio_json,
)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/portfolio")
def portfolio_report(
    format: str = Query("json", pattern="^(json|csv)$"),
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    """Generate and download a portfolio report."""
    if format == "csv":
        csv_content = generate_portfolio_csv(db, date_from, date_to)
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=portfolio_report.csv"
            },
        )
    else:
        data = generate_portfolio_json(db, date_from, date_to)
        return JSONResponse(content=data)


@router.get("/contract/{contract_id}")
def contract_report(
    contract_id: int,
    db: Session = Depends(get_db),
):
    """Generate a single contract report."""
    contract = get_contract(db, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    data = generate_contract_report(db, contract)
    return JSONResponse(content=data)
