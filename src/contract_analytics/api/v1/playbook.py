"""Playbook target CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from contract_analytics.database import get_db
from contract_analytics.models.playbook_target import PlaybookTarget
from contract_analytics.schemas.playbook import (
    PlaybookTargetCreate,
    PlaybookTargetResponse,
    PlaybookTargetUpdate,
)
from contract_analytics.services.seed import seed_default_targets

router = APIRouter(prefix="/playbook", tags=["playbook"])


@router.get("/", response_model=list[PlaybookTargetResponse])
def list_targets(db: Session = Depends(get_db)):
    """List all playbook targets."""
    return db.query(PlaybookTarget).order_by(PlaybookTarget.term_type).all()


@router.post("/", response_model=PlaybookTargetResponse, status_code=201)
def create_target(
    target: PlaybookTargetCreate,
    db: Session = Depends(get_db),
):
    """Create a new playbook target."""
    db_target = PlaybookTarget(**target.model_dump())
    db.add(db_target)
    db.commit()
    db.refresh(db_target)
    return db_target


@router.put("/{target_id}", response_model=PlaybookTargetResponse)
def update_target(
    target_id: int,
    updates: PlaybookTargetUpdate,
    db: Session = Depends(get_db),
):
    """Update an existing playbook target."""
    db_target = db.get(PlaybookTarget, target_id)
    if not db_target:
        raise HTTPException(status_code=404, detail="Target not found")

    for key, value in updates.model_dump(exclude_unset=True).items():
        setattr(db_target, key, value)

    db.commit()
    db.refresh(db_target)
    return db_target


@router.delete("/{target_id}", status_code=204)
def delete_target(target_id: int, db: Session = Depends(get_db)):
    """Delete a playbook target."""
    db_target = db.get(PlaybookTarget, target_id)
    if not db_target:
        raise HTTPException(status_code=404, detail="Target not found")
    db.delete(db_target)
    db.commit()


@router.post("/seed-defaults")
def seed_defaults(db: Session = Depends(get_db)):
    """Seed default playbook targets (only if none exist)."""
    created = seed_default_targets(db)
    return {"created": created}
