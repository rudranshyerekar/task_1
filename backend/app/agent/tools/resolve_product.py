"""
Tool to fetch Products for the agent to resolve names.
"""

from sqlalchemy import select
from app.core.database import async_session_factory
from app.models.product import Product

async def resolve_product(name_query: str) -> list[dict]:
    """Retrieve Products matching the given name query for the LLM to disambiguate."""
    async with async_session_factory() as session:
        stmt = select(Product)
        result = await session.execute(stmt)
        all_products = result.scalars().all()
        
        from rapidfuzz import fuzz
        scored = []
        for prod in all_products:
            score = fuzz.partial_ratio(name_query.lower(), prod.name.lower())
            if score >= 40:
                scored.append({
                    "id": prod.id,
                    "name": prod.name,
                    "therapeutic_area": prod.therapeutic_area,
                    "score": score
                })
        
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:5]  # Return top 5 matches
