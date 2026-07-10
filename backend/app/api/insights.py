"""
Insights API — additive endpoints that augment interaction data with AI.

Routes:
    POST /api/interactions/{id}/summarize    — AI call summary
    GET  /api/interactions/{id}/insights     — Next best action suggestions
    PATCH /api/interactions/{id}/followups   — Mark a follow-up as done
    GET  /api/hcps/{id}/interactions        — Interaction history for one HCP
"""

import json
import logging
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_rep_id
from app.models.interaction import Interaction
from app.models.hcp import HCP
from app.core.llm_config import get_completion
from app.agent.prompts import SUMMARIZATION_PROMPT, NEXT_BEST_ACTION_PROMPT

logger = logging.getLogger(__name__)
router = APIRouter()


# ── POST /api/interactions/{id}/summarize ────────────────────────────────────

@router.post("/interactions/{interaction_id}/summarize")
async def summarize_interaction(
    interaction_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Generate a concise AI summary of an interaction's notes."""
    stmt = select(Interaction).where(Interaction.id == interaction_id)
    result = await db.execute(stmt)
    interaction = result.scalar_one_or_none()

    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    # Fetch HCP name
    hcp_stmt = select(HCP).where(HCP.id == interaction.hcp_id)
    hcp = (await db.execute(hcp_stmt)).scalar_one_or_none()
    hcp_name = hcp.name if hcp else "Unknown Doctor"

    prompt = SUMMARIZATION_PROMPT.format(
        hcp_name=hcp_name,
        interaction_type=interaction.interaction_type,
        products=json.dumps(interaction.products_discussed or []),
        raw_notes=interaction.key_discussion_points or "No notes provided.",
    )

    response = get_completion([{"role": "user", "content": prompt}])
    summary = response.choices[0].message.content.strip()

    return {"interaction_id": interaction_id, "summary": summary}


# ── GET /api/interactions/{id}/insights ──────────────────────────────────────

@router.get("/interactions/{interaction_id}/insights")
async def get_next_best_action(
    interaction_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Suggest the next best action for the rep based on this interaction."""
    stmt = select(Interaction).where(Interaction.id == interaction_id)
    result = await db.execute(stmt)
    interaction = result.scalar_one_or_none()

    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    hcp_stmt = select(HCP).where(HCP.id == interaction.hcp_id)
    hcp = (await db.execute(hcp_stmt)).scalar_one_or_none()
    hcp_name = hcp.name if hcp else "Unknown"
    specialty = hcp.specialty if hcp else "Unknown"

    # Fetch last 3 interactions for context
    history_stmt = (
        select(Interaction)
        .where(Interaction.hcp_id == interaction.hcp_id, Interaction.id != interaction_id)
        .order_by(Interaction.interaction_date.desc())
        .limit(3)
    )
    history_result = await db.execute(history_stmt)
    past = history_result.scalars().all()
    history_str = "\n".join([
        f"- {i.interaction_date}: {i.interaction_type}, sentiment={i.hcp_sentiment}, notes={i.key_discussion_points or 'N/A'}"
        for i in past
    ]) or "No previous interactions."

    prompt = NEXT_BEST_ACTION_PROMPT.format(
        hcp_name=hcp_name,
        specialty=specialty,
        sentiment=interaction.hcp_sentiment or "unknown",
        products=json.dumps(interaction.products_discussed or []),
        discussion_points=interaction.key_discussion_points or "",
        follow_ups=json.dumps(interaction.follow_up_actions or []),
        interaction_history=history_str,
    )

    response = get_completion([{"role": "user", "content": prompt}], json_mode=True)
    try:
        suggestions = json.loads(response.choices[0].message.content)
        if not isinstance(suggestions, list):
            suggestions = [suggestions]
    except Exception:
        suggestions = ["Schedule a follow-up visit to maintain engagement."]

    return {"interaction_id": interaction_id, "suggestions": suggestions}


# ── PATCH /api/interactions/{id}/followups ───────────────────────────────────

@router.patch("/interactions/{interaction_id}/followups")
async def update_followup_status(
    interaction_id: str,
    body: dict,
    db: AsyncSession = Depends(get_db),
):
    """
    Mark a specific follow-up action as done/pending.
    Body: { "index": 0, "status": "completed" }
    """
    stmt = select(Interaction).where(Interaction.id == interaction_id)
    result = await db.execute(stmt)
    interaction = result.scalar_one_or_none()

    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    followups = list(interaction.follow_up_actions or [])
    idx = body.get("index")
    new_status = body.get("status", "completed")

    if idx is None or idx >= len(followups):
        raise HTTPException(status_code=400, detail="Invalid follow-up index")

    # Follow-ups may be strings or dicts
    if isinstance(followups[idx], dict):
        followups[idx]["status"] = new_status
    else:
        followups[idx] = {"action": followups[idx], "status": new_status}

    interaction.follow_up_actions = followups
    await db.flush()
    await db.refresh(interaction)

    return {"interaction_id": interaction_id, "follow_up_actions": followups}


# ── GET /api/hcps/{id}/interactions ──────────────────────────────────────────

@router.get("/hcps/{hcp_id}/interactions")
async def get_hcp_interactions(
    hcp_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Fetch full interaction history for a specific HCP."""
    hcp_stmt = select(HCP).where(HCP.id == hcp_id)
    hcp = (await db.execute(hcp_stmt)).scalar_one_or_none()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")

    stmt = (
        select(Interaction)
        .where(Interaction.hcp_id == hcp_id)
        .order_by(Interaction.interaction_date.desc())
    )
    result = await db.execute(stmt)
    interactions = result.scalars().all()

    return {
        "hcp": {"id": hcp.id, "name": hcp.name, "specialty": hcp.specialty,
                 "hospital_affiliation": hcp.hospital_affiliation, "tier": hcp.tier,
                 "contact_preference": hcp.contact_preference},
        "interactions": [
            {
                "id": i.id,
                "interaction_type": i.interaction_type,
                "interaction_date": i.interaction_date.isoformat(),
                "interaction_time": i.interaction_time,
                "hcp_sentiment": i.hcp_sentiment,
                "products_discussed": i.products_discussed,
                "materials_shared": i.materials_shared,
                "samples_distributed": i.samples_distributed,
                "follow_up_actions": i.follow_up_actions,
                "key_discussion_points": i.key_discussion_points,
                "is_edited": i.is_edited,
                "created_at": i.created_at.isoformat(),
            }
            for i in interactions
        ]
    }
