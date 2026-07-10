"""
Pydantic v2 schemas for the Agent (chat) API endpoint.
"""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request body for POST /api/agent/chat."""
    session_id: str = Field(..., description="UUID identifying the chat session")
    message: str = Field(..., min_length=1, description="User's chat message")


class ComplianceFlag(BaseModel):
    """A compliance issue flagged by the agent."""
    severity: str = "warning"  # warning, critical
    description: str = ""
    snippet: str | None = None  # The text that triggered the flag


class ChatResponse(BaseModel):
    """Response body from POST /api/agent/chat."""
    reply: str = Field(..., description="Agent's text response to the user")
    draft_interaction: dict | None = Field(
        default=None,
        description="Partially or fully built interaction record"
    )
    missing_fields: list[str] = Field(
        default_factory=list,
        description="Fields still needed before the interaction can be saved"
    )
    confirmation_required: bool = Field(
        default=False,
        description="True when the agent is asking the user to confirm before saving"
    )
    compliance_flags: list[ComplianceFlag] = Field(
        default_factory=list,
        description="Compliance issues detected in the interaction"
    )
    suggestions: list[str] = Field(
        default_factory=list,
        description="Next-best-action suggestions from the agent"
    )
