"""
Defines the LangGraph StateGraph orchestration.

Controls how the LLM routes between nodes based on Intent and missing fields.
"""

import logging
from langgraph.graph import StateGraph, END
from app.agent.state import HCPInteractionState
from app.agent.nodes import (
    classify_intent_node,
    extract_entities_node,
    resolve_entities_node,
    check_missing_fields_node,
    clarify_node,
    compliance_check_node,
    general_chat_node,
    execute_log_interaction_node,
    edit_interaction_node,
    query_history_node
)

logger = logging.getLogger(__name__)


def route_by_intent(state: HCPInteractionState) -> str:
    """Routing function after classification."""
    intent = state.get("mode", "general_chat")
    if intent == "new_log":
        return "extract_entities"
    if intent == "confirm_log":
        return "execute_log"
    if intent == "edit_existing":
        return "edit_existing"
    if intent == "query_history":
        return "query_history"
    return "general_chat"


def route_after_checks(state: HCPInteractionState) -> str:
    """Routing function after missing fields are checked."""
    if state.get("missing_fields"):
        return "clarify"
    return "compliance_check"


def build_agent_graph():
    workflow = StateGraph(HCPInteractionState)

    # ── Add Nodes ────────────────────────────────────────────────────────────
    workflow.add_node("classify_intent", classify_intent_node)
    
    # Path: new_log
    workflow.add_node("extract_entities", extract_entities_node)
    workflow.add_node("resolve_entities", resolve_entities_node)
    workflow.add_node("check_missing", check_missing_fields_node)
    workflow.add_node("clarify", clarify_node)
    workflow.add_node("compliance_check", compliance_check_node)
    workflow.add_node("execute_log", execute_log_interaction_node)
    
    # Other paths
    workflow.add_node("edit_existing", edit_interaction_node)
    workflow.add_node("query_history", query_history_node)
    workflow.add_node("general_chat", general_chat_node)

    # ── Define Edges ─────────────────────────────────────────────────────────
    workflow.set_entry_point("classify_intent")

    workflow.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "extract_entities": "extract_entities",
            "execute_log": "execute_log",
            "edit_existing": "edit_existing",
            "query_history": "query_history",
            "general_chat": "general_chat",
        }
    )
    
    workflow.add_edge("extract_entities", "resolve_entities")
    workflow.add_edge("resolve_entities", "check_missing")
    
    workflow.add_conditional_edges(
        "check_missing",
        route_after_checks,
        {
            "clarify": "clarify",
            "compliance_check": "compliance_check"
        }
    )
    
    workflow.add_edge("clarify", END)
    workflow.add_edge("compliance_check", END)
    workflow.add_edge("execute_log", END)
    workflow.add_edge("edit_existing", END)
    workflow.add_edge("query_history", END)
    workflow.add_edge("general_chat", END)

    return workflow.compile()

agent_app = build_agent_graph()
