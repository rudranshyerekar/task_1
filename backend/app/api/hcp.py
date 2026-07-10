"""
HCP API endpoints.

Routes:
    GET /api/hcps          — list all HCPs (optional fuzzy search)
    GET /api/hcps/{id}     — single HCP detail
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.hcp import HCP
from app.schemas.hcp import HCPRead, HCPSearchResult

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/hcps", response_model=list[HCPRead | HCPSearchResult])
async def list_hcps(
    search: str | None = Query(None, description="Fuzzy search HCPs by name"),
    db: AsyncSession = Depends(get_db),
):
    """
    List all HCPs, optionally filtered by fuzzy name search.

    If `search` is provided, results are ranked by fuzzy match score
    using rapidfuzz (replaces Postgres pg_trgm).
    """
    if search and search.strip():
        # Step 1: Broad SQL LIKE filter — name OR specialty OR hospital
        like_pattern = f"%{search.strip()}%"
        stmt = select(HCP).where(
            HCP.name.ilike(like_pattern) |
            HCP.specialty.ilike(like_pattern) |
            HCP.hospital_affiliation.ilike(like_pattern)
        )
        result = await db.execute(stmt)
        sql_matches = result.scalars().all()

        # Step 2: If SQL LIKE returns nothing, fetch ALL and fuzzy-match in Python
        if not sql_matches:
            stmt = select(HCP)
            result = await db.execute(stmt)
            all_hcps = result.scalars().all()
        else:
            all_hcps = sql_matches

        # Step 3: Fuzzy rank with rapidfuzz
        from rapidfuzz import fuzz

        scored = []
        for hcp in all_hcps:
            score = fuzz.partial_ratio(search.strip().lower(), hcp.name.lower())
            if score >= 40:  # Minimum threshold
                scored.append(
                    HCPSearchResult(
                        id=hcp.id,
                        name=hcp.name,
                        specialty=hcp.specialty,
                        hospital_affiliation=hcp.hospital_affiliation,
                        tier=hcp.tier,
                        score=round(score, 1),
                    )
                )

        # Sort by score descending
        scored.sort(key=lambda x: x.score, reverse=True)
        return scored

    # No search — return all
    stmt = select(HCP).order_by(HCP.name)
    result = await db.execute(stmt)
    hcps = result.scalars().all()
    return [HCPRead.model_validate(hcp) for hcp in hcps]


@router.get("/hcps/{hcp_id}", response_model=HCPRead)
async def get_hcp(
    hcp_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single HCP by ID."""
    stmt = select(HCP).where(HCP.id == hcp_id)
    result = await db.execute(stmt)
    hcp = result.scalar_one_or_none()

    if not hcp:
        raise HTTPException(status_code=404, detail=f"HCP {hcp_id} not found")

    return HCPRead.model_validate(hcp)
