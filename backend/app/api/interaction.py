"""
Interaction API endpoints — the core CRUD for the Log Interaction screen.

Routes:
    POST  /api/interactions          — create interaction from structured form
    GET   /api/interactions          — list recent interactions (paginated)
    GET   /api/interactions/{id}     — single interaction with joined HCP data
    PATCH /api/interactions/{id}     — edit interaction + audit trail
"""

import json
import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_rep_id
from app.models.interaction import Interaction
from app.models.audit_log import InteractionAuditLog
from app.models.hcp import HCP
from app.schemas.interaction import (
    InteractionCreate,
    InteractionRead,
    InteractionUpdate,
    InteractionDiff,
    FieldDiff,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ── Helpers ──────────────────────────────────────────────────────────────────

def _serialize(value) -> str | None:
    """Serialize a value to a JSON string for audit log storage."""
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=str)
    return str(value)


def _build_interaction_response(interaction: Interaction) -> InteractionRead:
    """Convert an Interaction ORM object to an InteractionRead schema with joined HCP info."""
    data = {
        "id": interaction.id,
        "hcp_id": interaction.hcp_id,
        "rep_id": interaction.rep_id,
        "interaction_type": interaction.interaction_type,
        "interaction_date": interaction.interaction_date,
        "interaction_time": interaction.interaction_time,
        "hcp_sentiment": interaction.hcp_sentiment,
        "products_discussed": interaction.products_discussed,
        "samples_distributed": interaction.samples_distributed,
        "materials_shared": interaction.materials_shared,
        "follow_up_actions": interaction.follow_up_actions,
        "key_discussion_points": interaction.key_discussion_points,
        "raw_transcript": interaction.raw_transcript,
        "raw_input_mode": interaction.raw_input_mode,
        "is_edited": interaction.is_edited,
        "created_at": interaction.created_at,
        "updated_at": interaction.updated_at,
        "hcp_name": interaction.hcp.name if interaction.hcp else None,
        "hcp_specialty": interaction.hcp.specialty if interaction.hcp else None,
    }
    return InteractionRead(**data)


# ── POST /api/interactions ───────────────────────────────────────────────────

@router.post("/interactions", response_model=InteractionRead, status_code=201)
async def create_interaction(
    body: InteractionCreate,
    db: AsyncSession = Depends(get_db),
    rep_id: str = Depends(get_current_rep_id),
):
    """
    Create a new interaction from the structured form.

    Validates required fields, sets rep_id from the hardcoded constant,
    and returns the created record with joined HCP data.
    """
    # Validate HCP exists or resolve by name
    hcp = None
    if body.hcp_id:
        hcp_stmt = select(HCP).where(HCP.id == body.hcp_id)
        hcp = (await db.execute(hcp_stmt)).scalar_one_or_none()
    elif body.hcp_name:
        hcp_stmt = select(HCP).where(HCP.name == body.hcp_name)
        hcp = (await db.execute(hcp_stmt)).scalars().first()
        if not hcp:
            hcp = HCP(id=str(uuid.uuid4()), name=body.hcp_name)
            db.add(hcp)
            await db.flush()
            
    if not hcp:
        raise HTTPException(status_code=400, detail="Must provide hcp_id or a valid hcp_name")

    # Build the interaction record
    interaction = Interaction(
        hcp_id=hcp.id,
        rep_id=rep_id,
        interaction_type=body.interaction_type,
        interaction_date=body.interaction_date,
        interaction_time=body.interaction_time,
        hcp_sentiment=body.hcp_sentiment,
        products_discussed=body.products_discussed,
        samples_distributed=body.samples_distributed,
        materials_shared=body.materials_shared,
        follow_up_actions=body.follow_up_actions,
        key_discussion_points=body.key_discussion_points,
        raw_transcript=body.raw_transcript,
        raw_input_mode=body.raw_input_mode,
    )

    db.add(interaction)
    await db.flush()  # Populate ID and defaults
    await db.refresh(interaction)

    logger.info(f"Created interaction {interaction.id} for HCP {hcp.name}")
    return _build_interaction_response(interaction)


# ── GET /api/interactions ────────────────────────────────────────────────────

@router.get("/interactions", response_model=list[InteractionRead])
async def list_interactions(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
    rep_id: str = Depends(get_current_rep_id),
):
    """
    List recent interactions for the current rep, paginated.
    Sorted by interaction_date descending (most recent first).
    """
    offset = (page - 1) * page_size

    stmt = (
        select(Interaction)
        .where(Interaction.rep_id == rep_id)
        .order_by(Interaction.interaction_date.desc(), Interaction.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )

    result = await db.execute(stmt)
    interactions = result.scalars().all()
    return [_build_interaction_response(i) for i in interactions]


# ── GET /api/interactions/{id} ───────────────────────────────────────────────

@router.get("/interactions/{interaction_id}", response_model=InteractionRead)
async def get_interaction(
    interaction_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single interaction with joined HCP data."""
    stmt = select(Interaction).where(Interaction.id == interaction_id)
    result = await db.execute(stmt)
    interaction = result.scalar_one_or_none()

    if not interaction:
        raise HTTPException(status_code=404, detail=f"Interaction {interaction_id} not found")

    return _build_interaction_response(interaction)


# ── PATCH /api/interactions/{id} ─────────────────────────────────────────────

@router.patch("/interactions/{interaction_id}", response_model=dict)
async def update_interaction(
    interaction_id: str,
    body: InteractionUpdate,
    db: AsyncSession = Depends(get_db),
    rep_id: str = Depends(get_current_rep_id),
):
    """
    Update an existing interaction with field-level audit trail.

    - Computes diff for each changed field
    - Writes each change to `interaction_audit_log`
    - Sets `is_edited = TRUE`
    - Returns updated record + diff summary
    """
    # Fetch existing interaction
    stmt = select(Interaction).where(Interaction.id == interaction_id)
    result = await db.execute(stmt)
    interaction = result.scalar_one_or_none()

    if not interaction:
        raise HTTPException(status_code=404, detail=f"Interaction {interaction_id} not found")

    # Fields that can be updated
    updatable_fields = [
        "hcp_id", "interaction_type", "interaction_date", "hcp_sentiment",
        "products_discussed", "samples_distributed", "materials_shared",
        "follow_up_actions", "key_discussion_points",
    ]

    changes: list[FieldDiff] = []
    update_data = body.model_dump(exclude_unset=True)

    for field in updatable_fields:
        if field not in update_data:
            continue

        old_value = getattr(interaction, field)
        new_value = update_data[field]

        # Serialize nested Pydantic models to dicts for JSON fields
        if isinstance(new_value, list) and new_value and hasattr(new_value[0], "model_dump"):
            new_value = [item.model_dump() for item in new_value]

        # Skip if no actual change
        old_serialized = _serialize(old_value)
        new_serialized = _serialize(new_value)
        if old_serialized == new_serialized:
            continue

        # Record the diff
        changes.append(FieldDiff(
            field=field,
            old_value=old_serialized,
            new_value=new_serialized,
        ))

        # Write audit log entry
        audit_entry = InteractionAuditLog(
            interaction_id=interaction_id,
            changed_field=field,
            old_value=old_serialized,
            new_value=new_serialized,
            changed_by=rep_id,
        )
        db.add(audit_entry)

        # Apply the change
        setattr(interaction, field, new_value)

    if not changes:
        return {
            "message": "No changes detected",
            "interaction": _build_interaction_response(interaction).model_dump(),
            "diff": InteractionDiff(
                interaction_id=interaction_id,
                changes=[],
                total_fields_changed=0,
            ).model_dump(),
        }

    # Mark as edited
    interaction.is_edited = True

    await db.flush()
    await db.refresh(interaction)

    diff = InteractionDiff(
        interaction_id=interaction_id,
        changes=changes,
        total_fields_changed=len(changes),
    )

    logger.info(
        f"Updated interaction {interaction_id}: {len(changes)} field(s) changed"
    )

    return {
        "message": f"Updated {len(changes)} field(s)",
        "interaction": _build_interaction_response(interaction).model_dump(),
        "diff": diff.model_dump(),
    }
