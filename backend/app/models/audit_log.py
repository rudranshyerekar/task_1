"""
InteractionAuditLog model — tracks every field-level change to an interaction.

Each row records a single field change (old → new) for full edit traceability.
Maps to the `interaction_audit_log` table in MySQL.
"""

import uuid
from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class InteractionAuditLog(Base):
    __tablename__ = "interaction_audit_log"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    interaction_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("interactions.id"), nullable=False, index=True
    )
    changed_field: Mapped[str] = mapped_column(
        String(255), nullable=False,
        comment="Name of the field that was changed"
    )
    old_value: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="Previous value (JSON-serialized for complex fields)"
    )
    new_value: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="New value (JSON-serialized for complex fields)"
    )
    changed_by: Mapped[str] = mapped_column(
        String(36), nullable=False,
        comment="rep_id of who made the change"
    )
    change_reason: Mapped[str | None] = mapped_column(
        String(500), nullable=True,
        comment="Optional reason for the edit"
    )
    changed_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # ── Relationship ─────────────────────────────────────────────────────────
    interaction: Mapped["Interaction"] = relationship(
        "Interaction", back_populates="audit_logs"
    )

    def __repr__(self) -> str:
        return (
            f"<AuditLog(id={self.id!r}, interaction={self.interaction_id!r}, "
            f"field={self.changed_field!r})>"
        )
