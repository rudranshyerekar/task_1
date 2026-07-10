"""
Pydantic v2 schemas — re-export all schemas for convenient imports.

Usage:
    from app.schemas import HCPRead, InteractionCreate, ChatRequest
"""

from app.schemas.hcp import HCPRead, HCPSearchResult  # noqa: F401
from app.schemas.product import ProductRead  # noqa: F401
from app.schemas.interaction import (  # noqa: F401
    ProductDiscussed,
    SampleDistributed,
    MaterialShared,
    FollowUpAction,
    InteractionCreate,
    InteractionRead,
    InteractionUpdate,
    InteractionDiff,
    FieldDiff,
)
from app.schemas.agent import ChatRequest, ChatResponse, ComplianceFlag  # noqa: F401

__all__ = [
    "HCPRead", "HCPSearchResult",
    "ProductRead",
    "ProductDiscussed", "SampleDistributed", "MaterialShared", "FollowUpAction",
    "InteractionCreate", "InteractionRead", "InteractionUpdate", "InteractionDiff", "FieldDiff",
    "ChatRequest", "ChatResponse", "ComplianceFlag",
]
