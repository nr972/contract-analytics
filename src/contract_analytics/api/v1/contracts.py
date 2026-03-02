"""Contract CRUD and extraction endpoints."""

from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from contract_analytics.database import get_db
from contract_analytics.models.contract import ContractStatus
from contract_analytics.schemas.contracts import (
    ContractDetailResponse,
    ContractListResponse,
    ContractResponse,
    ContractUpdate,
)
from contract_analytics.schemas.terms import ExtractedTermResponse
from contract_analytics.services.contracts import (
    count_pending,
    create_contract,
    delete_contract,
    get_contract,
    list_contracts,
    save_upload,
    update_contract,
)
from contract_analytics.services.extraction import process_extraction

router = APIRouter(prefix="/contracts", tags=["contracts"])


def _contract_to_response(contract) -> ContractResponse:
    """Convert a Contract ORM object to a response schema."""
    return ContractResponse(
        id=contract.id,
        filename=contract.filename,
        file_type=contract.file_type,
        file_size_bytes=contract.file_size_bytes,
        counterparty_name=contract.counterparty_name,
        contract_type=contract.contract_type,
        effective_date=contract.effective_date,
        expiration_date=contract.expiration_date,
        contract_value=contract.contract_value,
        currency=contract.currency,
        term_months=contract.term_months,
        status=contract.status,
        extraction_error=contract.extraction_error,
        page_count=contract.page_count,
        uploaded_at=contract.uploaded_at,
        extracted_at=contract.extracted_at,
        term_count=len(contract.terms),
    )


def _contract_to_detail(contract) -> ContractDetailResponse:
    """Convert a Contract ORM object to a detail response with terms."""
    terms = [ExtractedTermResponse.model_validate(t) for t in contract.terms]
    return ContractDetailResponse(
        id=contract.id,
        filename=contract.filename,
        file_type=contract.file_type,
        file_size_bytes=contract.file_size_bytes,
        counterparty_name=contract.counterparty_name,
        contract_type=contract.contract_type,
        effective_date=contract.effective_date,
        expiration_date=contract.expiration_date,
        contract_value=contract.contract_value,
        currency=contract.currency,
        term_months=contract.term_months,
        status=contract.status,
        extraction_error=contract.extraction_error,
        page_count=contract.page_count,
        uploaded_at=contract.uploaded_at,
        extracted_at=contract.extracted_at,
        term_count=len(contract.terms),
        terms=terms,
    )


@router.post("/upload", response_model=list[ContractResponse], status_code=201)
async def upload_contracts(
    files: list[UploadFile],
    db: Session = Depends(get_db),
):
    """Upload one or more contract files (PDF or DOCX)."""
    results = []
    for file in files:
        try:
            safe_name, file_path, size, file_type = await save_upload(file)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        contract = create_contract(db, safe_name, file_path, size, file_type)
        results.append(_contract_to_response(contract))
    return results


@router.get("/", response_model=ContractListResponse)
def list_all_contracts(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: ContractStatus | None = None,
    counterparty: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    """List contracts with optional filters."""
    contracts, total = list_contracts(
        db, skip=skip, limit=limit, status=status,
        counterparty=counterparty, date_from=date_from, date_to=date_to,
    )
    items = [_contract_to_response(c) for c in contracts]
    return ContractListResponse(items=items, total=total)


@router.get("/{contract_id}", response_model=ContractDetailResponse)
def get_contract_detail(contract_id: int, db: Session = Depends(get_db)):
    """Get a contract with all its extracted terms."""
    contract = get_contract(db, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return _contract_to_detail(contract)


@router.patch("/{contract_id}", response_model=ContractResponse)
def update_contract_metadata(
    contract_id: int,
    updates: ContractUpdate,
    db: Session = Depends(get_db),
):
    """Update contract metadata."""
    contract = get_contract(db, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    updated = update_contract(
        db, contract, updates.model_dump(exclude_unset=True)
    )
    return _contract_to_response(updated)


@router.delete("/{contract_id}", status_code=204)
def delete_contract_endpoint(contract_id: int, db: Session = Depends(get_db)):
    """Delete a contract, its terms, and the uploaded file."""
    contract = get_contract(db, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    delete_contract(db, contract)


@router.post("/{contract_id}/extract", response_model=ContractResponse)
def extract_contract_terms(contract_id: int, db: Session = Depends(get_db)):
    """Trigger AI term extraction for a single contract."""
    contract = get_contract(db, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    try:
        contract = process_extraction(db, contract)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Extraction failed: {e}"
        )

    return _contract_to_response(contract)


@router.post("/extract-all")
def extract_all_pending(db: Session = Depends(get_db)):
    """Trigger extraction for all contracts with pending status."""
    pending = count_pending(db)
    if pending == 0:
        return {"queued": 0, "message": "No pending contracts to extract"}

    contracts, _ = list_contracts(db, limit=pending, status=ContractStatus.PENDING)
    succeeded = 0
    failed = 0
    for contract in contracts:
        try:
            process_extraction(db, contract)
            succeeded += 1
        except Exception:
            failed += 1

    return {
        "queued": pending,
        "succeeded": succeeded,
        "failed": failed,
    }


@router.get("/{contract_id}/download")
def download_contract(contract_id: int, db: Session = Depends(get_db)):
    """Download the original contract file."""
    contract = get_contract(db, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    file_path = Path(contract.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")

    media_type = (
        "application/pdf"
        if contract.file_type == "pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    return FileResponse(
        path=str(file_path),
        filename=contract.filename,
        media_type=media_type,
    )
