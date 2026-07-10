"""
Agent API endpoint for POST /api/agent/chat.

Handles incoming chat messages, converts them into LangGraph State format,
runs the graph, and returns the structured ChatResponse schema.
"""

import logging
from fastapi import APIRouter, Depends

from app.api.deps import get_db, get_current_rep_id
from app.schemas.agent import ChatRequest, ChatResponse, ComplianceFlag
from app.agent.graph import agent_app
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory session store for this prototype (would be Redis in prod)
session_store = {}


@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
    rep_id: str = Depends(get_current_rep_id),
):
    """
    Process a chat message using the LangGraph AI agent.

    Maintains session history in memory and returns agent replies,
    draft interactions, missing fields, and compliance flags.
    """
    session_id = body.session_id

    # Retrieve or init state
    if session_id not in session_store:
        session_store[session_id] = {
            "messages": [],
            "draft_interaction": {},
            "session_id": session_id,
            "rep_id": rep_id,
        }

    state = session_store[session_id]
    state["messages"].append({"role": "user", "content": body.message})
    
    # Clear ephemeral output fields from previous turns
    state.pop("response", None)
    state.pop("compliance_flags", None)
    state.pop("missing_fields", None)

    # Run LangGraph Agent
    logger.info(f"Invoking graph for session {session_id}")
    final_state = await agent_app.ainvoke(state)

    # Re-save to store
    session_store[session_id] = final_state

    # Format reply
    reply = final_state.get("response") or "Processing complete."
    if final_state.get("pending_confirmation") and not final_state.get("response"):
         reply = "All details look good! Do you want me to save this interaction?"
         
    # Convert compliance flags
    flags = []
    for f in final_state.get("compliance_flags", []):
         flags.append(ComplianceFlag(
              severity=f.get("severity", "warning"),
              description=f.get("description", "Unknown issue"),
              snippet=f.get("snippet")
         ))

    return ChatResponse(
        reply=reply,
        draft_interaction=final_state.get("draft_interaction", {}),
        missing_fields=final_state.get("missing_fields", []),
        confirmation_required=final_state.get("pending_confirmation", False),
        compliance_flags=flags,
        suggestions=final_state.get("suggestions", []),
    )
