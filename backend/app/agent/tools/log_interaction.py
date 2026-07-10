"""
Tool 1: Log Interaction

Used by the agent when the user confirms the draft interaction.
Saves the completed draft to the MySQL database via the exact same
logic as the standard structured POST /api/interactions endpoint.
"""

from fastapi.encoders import jsonable_encoder
from app.models.interaction import Interaction
from app.models.hcp import HCP
from sqlalchemy import select
from app.core.database import async_session_factory
import logging

logger = logging.getLogger(__name__)


async def log_interaction_tool(draft_interaction: dict, rep_id: str) -> dict:
    """
    Saves a completed draft interaction to the database.
    """
    logger.info(f"Using log_interaction tool for HCP {draft_interaction.get('hcp_id')}")
    
    async with async_session_factory() as session:
        # Extra safety check
        hcp_id = draft_interaction.get("hcp_id")
        if not hcp_id:
             return {"error": "Missing hcp_id"}
             
        stmt = select(HCP).where(HCP.id == hcp_id)
        hcp = (await session.execute(stmt)).scalar_one_or_none()
        
        if not hcp:
             return {"error": f"HCP {hcp_id} not found."}
             
        try:
            interaction = Interaction(
                hcp_id=hcp_id,
                rep_id=rep_id,
                interaction_type=draft_interaction.get("interaction_type", "visit"),
                interaction_date=draft_interaction.get("interaction_date"),
                interaction_time=draft_interaction.get("interaction_time"),
                hcp_sentiment=draft_interaction.get("hcp_sentiment"),
                products_discussed=draft_interaction.get("products_discussed", []),
                samples_distributed=draft_interaction.get("samples_distributed", []),
                materials_shared=draft_interaction.get("materials_shared", []),
                follow_up_actions=draft_interaction.get("follow_up_actions", []),
                key_discussion_points=draft_interaction.get("key_discussion_points"),
                raw_transcript=draft_interaction.get("raw_transcript"), # Actually transcript is stored outside draft
                raw_input_mode="chat",
            )
            
            session.add(interaction)
            await session.commit()
            await session.refresh(interaction)
            
            return {
                "success": True,
                "message": f"Successfully logged {interaction.interaction_type} with {hcp.name}.",
                "interaction_id": interaction.id
            }
        except Exception as e:
            await session.rollback()
            logger.error(f"Error saving interaction: {e}")
            return {"error": str(e)}
