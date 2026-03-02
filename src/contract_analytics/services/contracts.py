"""Contract CRUD and upload operations."""

import re
import uuid
from datetime import date
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session

from contract_analytics.config import settings
from contract_analytics.models.contract import Contract, ContractStatus
from contract_analytics.services.parsing import parse_document

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def sanitize_filename(filename: str) -> str:
    """Sanitize a filename to prevent path traversal and special characters."""
    # Strip path components
    name = Path(filename).name
    # Replace special characters with underscores
    name = re.sub(r"[^\w\-.]", "_", name)
    # Prepend short UUID to avoid collisions
    return f"{uuid.uuid4().hex[:8]}_{name}"


async def save_upload(file: UploadFile) -> tuple[str, str, int, str]:
    """Save an uploaded file to the uploads directory.

    Returns (sanitized_name, file_path, size_bytes, file_type).
    Raises ValueError for invalid files.
    """
    if not file.filename:
        raise ValueError("No filename provided")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {ext}. Only PDF and DOCX are allowed."
        )

    max_bytes = settings.max_file_size_mb * 1024 * 1024
    contents = await file.read()
    if len(contents) > max_bytes:
        raise ValueError(
            f"File too large: {len(contents)} bytes. "
            f"Maximum: {max_bytes} bytes ({settings.max_file_size_mb} MB)."
        )

    safe_name = sanitize_filename(file.filename)
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    file_path = settings.uploads_dir / safe_name
    file_path.write_bytes(contents)

    file_type = "pdf" if ext == ".pdf" else "docx"
    return safe_name, str(file_path), len(contents), file_type


def create_contract(
    db: Session,
    filename: str,
    file_path: str,
    file_size_bytes: int,
    file_type: str,
) -> Contract:
    """Create a new contract record in the database."""
    # Parse the document to get text and page count
    text, page_count = parse_document(file_path, file_type)

    contract = Contract(
        filename=filename,
        file_path=file_path,
        file_type=file_type,
        file_size_bytes=file_size_bytes,
        raw_text=text,
        page_count=page_count,
        status=ContractStatus.PENDING,
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)
    return contract


def list_contracts(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    status: ContractStatus | None = None,
    counterparty: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> tuple[list[Contract], int]:
    """List contracts with optional filters. Returns (contracts, total_count)."""
    query = db.query(Contract)

    if status:
        query = query.filter(Contract.status == status)
    if counterparty:
        query = query.filter(Contract.counterparty_name.ilike(f"%{counterparty}%"))
    if date_from:
        query = query.filter(Contract.effective_date >= date_from)
    if date_to:
        query = query.filter(Contract.effective_date <= date_to)

    total = query.count()
    contracts = (
        query.order_by(Contract.uploaded_at.desc()).offset(skip).limit(limit).all()
    )
    return contracts, total


def get_contract(db: Session, contract_id: int) -> Contract | None:
    """Get a single contract by ID."""
    return db.get(Contract, contract_id)


def update_contract(
    db: Session, contract: Contract, updates: dict
) -> Contract:
    """Update contract metadata fields."""
    for key, value in updates.items():
        if value is not None and hasattr(contract, key):
            setattr(contract, key, value)
    db.commit()
    db.refresh(contract)
    return contract


def delete_contract(db: Session, contract: Contract) -> None:
    """Delete a contract, its terms, and the uploaded file."""
    # Delete the file from disk
    file_path = Path(contract.file_path)
    if file_path.exists():
        file_path.unlink()

    db.delete(contract)
    db.commit()


def count_pending(db: Session) -> int:
    """Count contracts with pending status."""
    return (
        db.query(func.count(Contract.id))
        .filter(Contract.status == ContractStatus.PENDING)
        .scalar()
        or 0
    )
