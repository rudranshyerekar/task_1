"""
Interaction model — the core table recording each HCP interaction.

Each row represents a single visit/call/email/conference with a doctor,
logged either via the structured form or via the conversational AI agent.

Maps to the `interactions` table in MySQL.
JSON columns store nested data (products discussed, samples, follow-ups).
"""

import uuid
from datetime import datetime, date

from sqlalchemy import (
    String, Text, Boolean, Date, DateTime, JSON,
    ForeignKey, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    # ── Primary key ──────────────────────────────────────────────────────────
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )

    # ── Foreign keys ─────────────────────────────────────────────────────────
    hcp_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("hcps.id"), nullable=False, index=True
    )
    rep_id: Mapped[str] = mapped_column(
        String(36), nullable=False, index=True,
        comment="Hardcoded for this build — no auth"
    )

    # ── Core fields ──────────────────────────────────────────────────────────
    interaction_type: Mapped[str] = mapped_column(
        String(50), nullable=False,
        comment="visit, call, email, or conference"
    )
    interaction_date: Mapped[date] = mapped_column(Date, nullable=False)
    interaction_time: Mapped[str | None] = mapped_column(String(10), nullable=True)
    hcp_sentiment: Mapped[str | None] = mapped_column(
        String(50), nullable=True,
        comment="positive, neutral, negative, objection"
    )

    # ── JSON columns (MySQL JSON type) ───────────────────────────────────────
    products_discussed: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, default=list,
        comment="[{product_id, product_name, sentiment, notes}]"
    )
    samples_distributed: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, default=list,
        comment="[{product_id, product_name, quantity}]"
    )
    materials_shared: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, default=list,
        comment="[material_name, ...]"
    )
    follow_up_actions: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, default=list,
        comment="[{action, due_date, status}]"
    )

    # ── Text fields ──────────────────────────────────────────────────────────
    key_discussion_points: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_transcript: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="Full chat transcript if logged via conversational mode"
    )

    # ── Mode tracking ────────────────────────────────────────────────────────
    raw_input_mode: Mapped[str] = mapped_column(
        String(10), nullable=False, default="form",
        comment="'form' or 'chat'"
    )
    is_edited: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # ── Timestamps ───────────────────────────────────────────────────────────
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # ── Relationships ────────────────────────────────────────────────────────
    hcp: Mapped["HCP"] = relationship("HCP", back_populates="interactions", lazy="selectin")
    audit_logs: Mapped[list["InteractionAuditLog"]] = relationship(
        "InteractionAuditLog", back_populates="interaction", lazy="selectin"
    )

    def __repr__(self) -> str:
        return (
            f"<Interaction(id={self.id!r}, hcp_id={self.hcp_id!r}, "
            f"type={self.interaction_type!r}, date={self.interaction_date!r})>"
        )
