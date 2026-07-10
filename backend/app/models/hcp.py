"""
HCP (Healthcare Provider) model — represents doctors that the field rep interacts with.

Maps to the `hcps` table in MySQL.
"""

import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class HCP(Base):
    __tablename__ = "hcps"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    specialty: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hospital_affiliation: Mapped[str | None] = mapped_column(String(255), nullable=True)
    tier: Mapped[str | None] = mapped_column(
        String(50), nullable=True, comment="KOL, high-value, or standard"
    )
    contact_preference: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    interactions: Mapped[list["Interaction"]] = relationship(
        "Interaction", back_populates="hcp", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<HCP(id={self.id!r}, name={self.name!r}, specialty={self.specialty!r})>"
