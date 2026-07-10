"""
Tool 2: Edit Interaction

Applies a patch delta (handled by LLM) to an existing interaction.
"""

from app.models.interaction import Interaction
from app.models.audit_log import InteractionAuditLog
from sqlalchemy import select
from app.core.database import async_session_factory
import logging
import json

logger = logging.getLogger(__name__)


def _serialize(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=str)
    return str(value)


async def edit_interaction_tool(interaction_id: str, updates: dict, rep_id: str) -> dict:
    """
    Updates an existing interaction with field-level audit trail.
    """
    async with async_session_factory() as session:
        stmt = select(Interaction).where(Interaction.id == interaction_id)
        result = await session.execute(stmt)
        interaction = result.scalar_one_or_none()
        
        if not interaction:
            return {"error": f"Interaction {interaction_id} not found."}
            
        updatable_fields = [
            "hcp_id", "interaction_type", "interaction_date", "hcp_sentiment",
            "products_discussed", "samples_distributed", "materials_shared",
            "follow_up_actions", "key_discussion_points",
        ]
        
        changes = 0
        for field in updatable_fields:
            if field in updates:
                old_value = getattr(interaction, field)
                new_value = updates[field]
                
                old_ser = _serialize(old_value)
                new_ser = _serialize(new_value)
                
                if old_ser != new_ser:
                    audit = InteractionAuditLog(
                        interaction_id=interaction_id,
                        changed_field=field,
                        old_value=old_ser,
                        new_value=new_ser,
                        changed_by=rep_id,
                        change_reason="Updated via AI Agent chat"
                    )
                    session.add(audit)
                    setattr(interaction, field, new_value)
                    changes += 1
                    
        if changes > 0:
            interaction.is_edited = True
            try:
                await session.commit()
                return {"success": True, "message": f"Updated {changes} fields successfully."}
            except Exception as e:
                await session.rollback()
                return {"error": str(e)}
        else:
            return {"success": True, "message": "No changes needed based on your request."}
