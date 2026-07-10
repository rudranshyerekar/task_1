"""
Tool to fetch HCP lists for the agent to resolve names.
"""

from sqlalchemy import select
from app.core.database import async_session_factory
from app.models.hcp import HCP

async def resolve_hcp(name_query: str) -> list[dict]:
    """Retrieve HCPs matching the given name query for the LLM to disambiguate."""
    async with async_session_factory() as session:
        # Rapidfuzz based fuzzy match similar to the API
        stmt = select(HCP)
        result = await session.execute(stmt)
        all_hcps = result.scalars().all()
        
        from rapidfuzz import fuzz
        scored = []
        for hcp in all_hcps:
            score = fuzz.partial_ratio(name_query.lower(), hcp.name.lower())
            if score >= 40:
                scored.append({
                    "id": hcp.id,
                    "name": hcp.name,
                    "specialty": hcp.specialty,
                    "tier": hcp.tier,
                    "score": score
                })
        
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:5]  # Return top 5 matches
