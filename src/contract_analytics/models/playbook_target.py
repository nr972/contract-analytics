"""PlaybookTarget ORM model."""

from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from contract_analytics.database import Base


class PlaybookTarget(Base):
    __tablename__ = "playbook_targets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    term_type: Mapped[str] = mapped_column(String(50))
    term_subtype: Mapped[str | None] = mapped_column(String(100), nullable=True)
    target_value_text: Mapped[str] = mapped_column(String(500))
    target_value_numeric: Mapped[float | None] = mapped_column(Float, nullable=True)
    target_value_unit: Mapped[str | None] = mapped_column(String(50), nullable=True)
    direction: Mapped[str] = mapped_column(String(20), default="at_or_below")
    target_max_numeric: Mapped[float | None] = mapped_column(Float, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )
