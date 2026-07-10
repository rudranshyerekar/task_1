"""
Nodes for the LangGraph agent.

Each node represents a state in the workflow (e.g., extracting entities, clarifying).
"""

import json
from datetime import date
from pydantic import ValidationError

from app.core.llm_config import get_completion
from app.agent.state import HCPInteractionState
from app.agent.prompts import (
    INTENT_CLASSIFICATION_PROMPT,
    ENTITY_EXTRACTION_PROMPT,
    CLARIFICATION_PROMPT,
    COMPLIANCE_CHECK_PROMPT,
    SUMMARIZATION_PROMPT,
)
from app.agent.tools.resolve_hcp import resolve_hcp
from app.agent.tools.resolve_product import resolve_product
from app.agent.tools.log_interaction import log_interaction_tool
from app.agent.tools.edit_interaction import edit_interaction_tool
from app.agent.tools.get_history import get_history_tool


async def classify_intent_node(state: HCPInteractionState) -> dict:
    """Determine the user's intent from their latest message."""
    latest_msg = state["messages"][-1]["content"] if state.get("messages") else ""
    
    if state.get("pending_confirmation"):
        msg_lower = latest_msg.lower().strip()
        if any(word in msg_lower for word in ["yes", "sure", "ok", "go ahead", "log it", "do it", "confirm"]):
            return {"mode": "confirm_log"}
        elif any(word in msg_lower for word in ["no", "wait", "cancel", "stop", "nevermind"]):
            return {"mode": "general_chat", "pending_confirmation": False, "draft_interaction": {}}
    
    prompt = INTENT_CLASSIFICATION_PROMPT.format(user_message=latest_msg)
    response = get_completion([{"role": "user", "content": prompt}], json_mode=True)
    response_text = response.choices[0].message.content
    
    try:
        data = json.loads(response_text)
        intent = data.get("intent", "general_chat")
    except json.JSONDecodeError:
        intent = "general_chat"
        
    return {"mode": intent}


async def extract_entities_node(state: HCPInteractionState) -> dict:
    """Extract interaction details into the draft_interaction state."""
    latest_msg = state["messages"][-1]["content"]
    context = "\n".join([f"{m['role']}: {m['content']}" for m in state["messages"][:-1]])
    
    prompt = ENTITY_EXTRACTION_PROMPT.format(
        user_message=latest_msg,
        conversation_context=context,
        today_date=date.today().isoformat()
    )
    
    response = get_completion([{"role": "user", "content": prompt}], json_mode=True)
    response_text = response.choices[0].message.content
    
    try:
        extracted = json.loads(response_text)
    except json.JSONDecodeError:
        extracted = {}
        
    # Merge extracted details into existing draft
    draft = state.get("draft_interaction", {})
    for key, value in extracted.items():
        if value:  # Only update if the LLM found something
            if key in ["products_discussed", "samples_distributed", "materials_shared", "follow_up_actions"]:
                if isinstance(value, list):
                     # keep existing but extend
                     existing = draft.get(key, [])
                     draft[key] = existing + value
            else:
                 draft[key] = value
                 
    return {"draft_interaction": draft}


async def resolve_entities_node(state: HCPInteractionState) -> dict:
    """Resolve extracted HCP names and Products against the database."""
    draft = state.get("draft_interaction", {})
    updates = {}
    
    # Resolve HCP if we don't have one yet, but we extracted a name
    if "hcp_id" not in draft and "hcp_name" in draft and draft["hcp_name"]:
         matches = await resolve_hcp(draft["hcp_name"])
         if matches:
             # Just picking the top match for now. A production system might prompt to disambiguate.
             updates["resolved_hcp_id"] = matches[0]["id"]
             updates["resolved_hcp_name"] = matches[0]["name"]
             draft["hcp_id"] = matches[0]["id"]
             
    # Resolve Products
    resolved_prods = state.get("resolved_products", [])
    if "products_discussed" in draft:
        for p_name in draft["products_discussed"]:
            # If string, try to resolve
            if isinstance(p_name, str):
                matches = await resolve_product(p_name)
                if matches and not any(rp["id"] == matches[0]["id"] for rp in resolved_prods):
                    resolved_prods.append(matches[0])
                    
    updates["resolved_products"] = resolved_prods
    updates["draft_interaction"] = draft
    return updates


async def check_missing_fields_node(state: HCPInteractionState) -> dict:
    """Determine what mandatory fields are still missing from the draft."""
    draft = state.get("draft_interaction", {})
    
    required = {
        "hcp_id": "Doctor's Name",
        "interaction_type": "Type of Interaction (Visit, Call, Email, Conference)",
        "interaction_date": "Date of Interaction",
    }
    
    missing = []
    for field, human_name in required.items():
        if not draft.get(field):
            missing.append(human_name)
            
    # Set confirmation if nothing is missing
    is_ready = len(missing) == 0
    return {
        "missing_fields": missing,
        "pending_confirmation": is_ready
    }


async def clarify_node(state: HCPInteractionState) -> dict:
    """Ask the user to provide the missing fields."""
    missing = state.get("missing_fields", [])
    draft = state.get("draft_interaction", {})
    
    if not missing:
        return {"response": "I have everything I need. Shall I log this interaction?"}
        
    prompt = CLARIFICATION_PROMPT.format(
        missing_fields=", ".join(missing),
        current_draft=json.dumps(draft, indent=2)
    )
    
    response = get_completion([{"role": "user", "content": prompt}])
    response_text = response.choices[0].message.content
    return {"response": response_text}


async def compliance_check_node(state: HCPInteractionState) -> dict:
    """Check the interaction draft for compliance issues."""
    draft = state.get("draft_interaction", {})
    
    # We only care about points, transcript, products
    points = draft.get("key_discussion_points", "")
    transcript = "\n".join([f"{m['role']}: {m['content']}" for m in state.get("messages", [])])
    products_str = json.dumps(draft.get("products_discussed", []))
    
    prompt = COMPLIANCE_CHECK_PROMPT.format(
        discussion_points=points,
        transcript=transcript[:2000],  # send up to 2k chars
        products=products_str
    )
    
    response = get_completion([{"role": "user", "content": prompt}], json_mode=True)
    response_text = response.choices[0].message.content
    try:
        data = json.loads(response_text)
        # Handle cases where LLM returns {"flags": [...]} vs [...] directly
        if isinstance(data, dict) and "flags" in data:
             flags = data["flags"]
        elif isinstance(data, list):
             flags = data
        else:
             flags = [data] if data else []
    except Exception:
        flags = []
        
    return {"compliance_flags": flags}


async def general_chat_node(state: HCPInteractionState) -> dict:
    """Handle generic queries or pleasantries."""
    latest_msg = state["messages"][-1]["content"] if state.get("messages") else ""
    system_prompt = "You are a helpful CRM assistant for a pharma field rep."
    # Basic wrap around the chat msg
    prompt = f"{system_prompt}\nUser says: {latest_msg}\nRespond helpfully."
    
    response = get_completion([{"role": "user", "content": prompt}])
    res = response.choices[0].message.content
    return {"response": res}


async def execute_log_interaction_node(state: HCPInteractionState) -> dict:
    """Executes the log interaction tool after user confirmation."""
    rep_id = state.get("rep_id", "default")
    draft = state.get("draft_interaction", {})
    
    res = await log_interaction_tool(draft, rep_id)
    if res.get("success"):
        return {
            "response": res["message"],
            "pending_confirmation": False,
            "draft_interaction": {} # Clear draft after successful log
        }
    return {"response": f"Failed to log interaction: {res.get('error')}"}


async def edit_interaction_node(state: HCPInteractionState) -> dict:
    """Handles edit requests, extracting deltas and upgrading the draft."""
    latest_msg = state["messages"][-1]["content"] if state.get("messages") else ""
    draft = state.get("draft_interaction", {})
    
    from app.agent.prompts import EDIT_DELTA_PROMPT
    prompt = EDIT_DELTA_PROMPT.format(
        current_record=json.dumps(draft, indent=2),
        edit_request=latest_msg
    )
    
    response = get_completion([{"role": "user", "content": prompt}], json_mode=True)
    response_text = response.choices[0].message.content
    
    try:
        delta = json.loads(response_text)
        if "error" in delta:
             return {"response": delta["error"]}
             
        # Merge changes
        for k, v in delta.items():
            draft[k] = v
            
        return {
            "draft_interaction": draft,
            "response": "I've updated the interaction details. Does it look good now?"
        }
    except Exception as e:
        return {"response": "Sorry, I couldn't process that edit right now."}


async def query_history_node(state: HCPInteractionState) -> dict:
    """Fetches HCP history and summarizes it."""
    # Simplified version for prototyping
    # We would extract HCP name, resolve it, fetch history, and then summarize it.
    return {"response": "Querying past interaction history is coming soon. Please log a new interaction for now."}
