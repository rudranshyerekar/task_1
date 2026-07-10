"""
Pydantic v2 schemas for Interaction — the most complex schema set.

Includes nested schemas for JSON fields (products discussed, samples, etc.)
and separate Create / Read / Update / Diff schemas.
"""

from datetime import date, datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


# ── Nested schemas for JSON columns ──────────────────────────────────────────

class ProductDiscussed(BaseModel):
    """A product discussed during the interaction."""
    product_id: str
    product_name: str
    sentiment: str | None = None  # positive, neutral, negative
    notes: str | None = None


class SampleDistributed(BaseModel):
    """A product sample given to the HCP."""
    product_id: str
    product_name: str
    quantity: int = 0


class MaterialShared(BaseModel):
    """A marketing/clinical material shared with the HCP."""
    material_name: str


class FollowUpAction(BaseModel):
    """A follow-up task arising from the interaction."""
    action: str
    due_date: str | None = None  # ISO date string
    status: str = "pending"  # pending, completed, cancelled


# ── Create schema (from form or agent) ───────────────────────────────────────

class InteractionCreate(BaseModel):
    """Schema for creating a new interaction (from form or chat agent)."""

    hcp_id: str
    interaction_type: str = Field(
        ..., description="visit, call, email, or conference"
    )
    interaction_date: date
    hcp_sentiment: str | None = None

    products_discussed: list[Any] = Field(default_factory=list)
    samples_distributed: list[Any] = Field(default_factory=list)
    materials_shared: list[Any] = Field(default_factory=list)
    follow_up_actions: list[Any] = Field(default_factory=list)

    key_discussion_points: str | None = None
    raw_transcript: str | None = None
    raw_input_mode: str = "form"  # 'form' or 'chat'


# ── Read schema (API response) ──────────────────────────────────────────────

class InteractionRead(BaseModel):
    """Schema returned when reading an interaction record."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    hcp_id: str
    rep_id: str
    interaction_type: str
    interaction_date: date
    hcp_sentiment: str | None = None

    products_discussed: list[dict] | None = None
    samples_distributed: list[dict] | None = None
    materials_shared: list[dict] | None = None
    follow_up_actions: list[dict] | None = None

    key_discussion_points: str | None = None
    raw_transcript: str | None = None
    raw_input_mode: str
    is_edited: bool

    created_at: datetime
    updated_at: datetime

    # Joined HCP info (optional, populated when fetched with join)
    hcp_name: str | None = None
    hcp_specialty: str | None = None


# ── Update schema (partial updates) ─────────────────────────────────────────

class InteractionUpdate(BaseModel):
    """Schema for updating an existing interaction (all fields optional)."""

    hcp_id: str | None = None
    interaction_type: str | None = None
    interaction_date: date | None = None
    interaction_time: str | None = None
    hcp_sentiment: str | None = None

    products_discussed: list[Any] | None = None
    samples_distributed: list[Any] | None = None
    materials_shared: list[Any] | None = None
    follow_up_actions: list[Any] | None = None

    key_discussion_points: str | None = None


# ── Diff schema (for edit audit trail) ───────────────────────────────────────

class FieldDiff(BaseModel):
    """A single field change in an interaction edit."""
    field: str
    old_value: str | None = None
    new_value: str | None = None


class InteractionDiff(BaseModel):
    """Summary of changes made during an interaction edit."""
    interaction_id: str
    changes: list[FieldDiff] = Field(default_factory=list)
    total_fields_changed: int = 0
