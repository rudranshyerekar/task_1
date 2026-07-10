"""
Agent state definition — the shared data structure for the LangGraph StateGraph.

Every node in the graph reads from and writes to this TypedDict.
LangGraph uses it as the "state" passed between nodes.
"""

from typing import TypedDict


class HCPInteractionState(TypedDict, total=False):
    """
    Shared agent state flowing through the LangGraph StateGraph.

    Fields:
        messages: Conversation history (user + agent messages).
        draft_interaction: Partially or fully built interaction record.
        missing_fields: Fields still needed before the interaction can be saved.
        resolved_hcp_id: Matched HCP UUID after entity resolution.
        resolved_hcp_name: Matched HCP name for display.
        resolved_products: Matched product records [{id, name}].
        mode: Current intent — 'new_log', 'edit_existing', 'query_history', 'general_chat'.
        pending_confirmation: Whether the agent is waiting for user to confirm.
        session_id: UUID identifying this chat session.
        rep_id: The field rep's ID (hardcoded).
        response: The agent's text reply to the user.
        compliance_flags: List of compliance issues detected.
        suggestions: Next-best-action suggestions.
        target_interaction_id: For edits — the interaction being modified.
        error: Error message if something went wrong.
    """
    messages: list
    draft_interaction: dict
    missing_fields: list
    resolved_hcp_id: str
    resolved_hcp_name: str
    resolved_products: list
    mode: str
    pending_confirmation: bool
    session_id: str
    rep_id: str
    response: str
    compliance_flags: list
    suggestions: list
    target_interaction_id: str
    error: str
