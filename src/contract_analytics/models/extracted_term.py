"""ExtractedTerm ORM model."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from contract_analytics.database import Base


class ExtractedTerm(Base):
    __tablename__ = "extracted_terms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    contract_id: Mapped[int] = mapped_column(Integer, ForeignKey("contracts.id"))
    term_type: Mapped[str] = mapped_column(String(50))
    term_subtype: Mapped[str | None] = mapped_column(String(100), nullable=True)
    value_text: Mapped[str | None] = mapped_column(String(500), nullable=True)
    value_numeric: Mapped[float | None] = mapped_column(Float, nullable=True)
    value_unit: Mapped[str | None] = mapped_column(String(50), nullable=True)
    scope_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_clause: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(UTC)
    )

    contract: Mapped[Contract] = relationship(back_populates="terms")
