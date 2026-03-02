"""Pydantic schemas for playbook target endpoints."""

from datetime import datetime

from pydantic import BaseModel


class PlaybookTargetCreate(BaseModel):
    term_type: str
    term_subtype: str | None = None
    target_value_text: str
    target_value_numeric: float | None = None
    target_value_unit: str | None = None
    direction: str = "at_or_below"
    target_max_numeric: float | None = None
    description: str | None = None


class PlaybookTargetUpdate(BaseModel):
    target_value_text: str | None = None
    target_value_numeric: float | None = None
    target_value_unit: str | None = None
    direction: str | None = None
    target_max_numeric: float | None = None
    description: str | None = None


class PlaybookTargetResponse(BaseModel):
    id: int
    term_type: str
    term_subtype: str | None
    target_value_text: str
    target_value_numeric: float | None
    target_value_unit: str | None
    direction: str
    target_max_numeric: float | None
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
