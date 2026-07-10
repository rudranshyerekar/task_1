"""
Tool 3: Get History

Fetches the previous interactions for a specific HCP to context the LLM.
"""

from app.models.interaction import Interaction
from sqlalchemy import select
from app.core.database import async_session_factory
import logging

logger = logging.getLogger(__name__)


async def get_history_tool(hcp_id: str, limit: int = 3) -> list[dict]:
    """Retrieve the most recent interactions for an HCP."""
    async with async_session_factory() as session:
        stmt = (
            select(Interaction)
            .where(Interaction.hcp_id == hcp_id)
            .order_by(Interaction.interaction_date.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        interactions = result.scalars().all()
        
        history = []
        for i in interactions:
            history.append({
                "date": i.interaction_date.isoformat(),
                "type": i.interaction_type,
                "sentiment": i.hcp_sentiment,
                "products": i.products_discussed,
                "notes": i.key_discussion_points,
                "follow_ups": i.follow_up_actions
            })
            
        return history
