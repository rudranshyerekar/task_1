"""
Shared FastAPI dependencies — injected into route handlers.

Provides:
- `get_db`: async database session
- `get_current_rep_id`: hardcoded rep ID (no auth for this build)
"""

from app.core.database import get_db  # noqa: F401 — re-export for convenience
from app.core.config import settings


async def get_current_rep_id() -> str:
    """
    Returns the current rep's ID.

    In production this would decode a JWT token.
    For this build, returns a hardcoded constant — no auth.
    """
    return settings.DEFAULT_REP_ID
