"""
Pydantic v2 schemas for HCP request/response validation.
"""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class HCPRead(BaseModel):
    """Schema returned when reading an HCP record."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    specialty: str | None = None
    hospital_affiliation: str | None = None
    tier: str | None = None
    contact_preference: str | None = None
    created_at: datetime
    updated_at: datetime


class HCPSearchResult(BaseModel):
    """Schema for fuzzy search results — includes match confidence score."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    specialty: str | None = None
    hospital_affiliation: str | None = None
    tier: str | None = None
    score: float = 0.0  # Fuzzy match confidence (0-100)
