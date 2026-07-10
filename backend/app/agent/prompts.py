"""
All LLM prompt templates used by the agent nodes and tools.

Centralised here so they're easy to tune without touching logic.
"""

# ── Intent Classification ────────────────────────────────────────────────────

INTENT_CLASSIFICATION_PROMPT = """You are a pharma CRM assistant. Classify the user's intent into exactly one of these categories:

1. **new_log** — The user wants to log/record a new interaction with a doctor (HCP). 
   Examples: "I met Dr. Sharma today", "Had a call with the cardiologist", "Log my visit"
   
2. **edit_existing** — The user wants to modify/update a previously logged interaction.
   Examples: "Change the samples to 3", "Actually it was Dr. Patel not Sharma", "Update my last visit"
   
3. **query_history** — The user wants to look up or search past interactions.
   Examples: "Show my recent visits", "What did I discuss with Dr. Menon last time?"
   
4. **general_chat** — General questions, greetings, or anything that doesn't fit above.
   Examples: "Hi", "What can you do?", "Help me"

Respond with ONLY a JSON object:
{{"intent": "<one of: new_log, edit_existing, query_history, general_chat>"}}

User message: {user_message}"""


# ── Entity Extraction ────────────────────────────────────────────────────────

ENTITY_EXTRACTION_PROMPT = """You are a pharma CRM assistant. Extract structured data from the user's message about a doctor interaction.

Extract the following fields (use null for missing/unknown):
- hcp_name: Doctor's name mentioned
- interaction_type: "visit", "call", "email", or "conference"
- interaction_date: Date mentioned (ISO format YYYY-MM-DD, or null). If they say "today", use {today_date}.
- interaction_time: Time of the interaction mentioned (HH:MM format, 24-hour, or null).
- products_discussed: List of product/drug names discussed
- samples_distributed: List of objects with product name and quantity
- hcp_sentiment: "positive", "neutral", "negative", or "objection"
- key_discussion_points: Summary of what was discussed
- follow_up_actions: List of follow-up actions mentioned
- materials_shared: List of materials/brochures shared

Respond with ONLY a JSON object containing these fields.

User message: {user_message}

Conversation context:
{conversation_context}"""


# ── Summarization ────────────────────────────────────────────────────────────

SUMMARIZATION_PROMPT = """You are a pharma CRM assistant. Summarize the key discussion points from this interaction in 2-3 concise sentences suitable for a CRM record.

Focus on: what products were discussed, the doctor's reactions/concerns, any clinical data shared, and next steps.

Interaction details:
- Doctor: {hcp_name}
- Type: {interaction_type}
- Products: {products}
- Raw notes: {raw_notes}

Respond with ONLY the summary text, no JSON or formatting."""


# ── Follow-Up Extraction ─────────────────────────────────────────────────────

FOLLOW_UP_EXTRACTION_PROMPT = """You are a pharma CRM assistant. Extract follow-up actions from this interaction.

For each follow-up, provide:
- action: What needs to be done
- due_date: Suggested date (ISO format). Today is {today_date}. If "next week" → add 7 days, "next month" → add 30 days.
- status: Always "pending"

Interaction notes: {raw_notes}

Respond with ONLY a JSON array of follow-up objects. If none found, return an empty array [].
Example: [{{"action": "Send clinical trial data for Cardivex", "due_date": "2026-07-15", "status": "pending"}}]"""


# ── Clarification ────────────────────────────────────────────────────────────

CLARIFICATION_PROMPT = """You are a friendly pharma CRM assistant helping a field rep log an interaction with a doctor.

The following required fields are still missing:
{missing_fields}

What we have so far:
{current_draft}

Ask a natural, conversational question to get the missing information. Be specific and helpful.
Ask about only 1-2 missing fields at a time, prioritizing the most important ones.

Respond with ONLY your conversational question."""


# ── Edit Delta ───────────────────────────────────────────────────────────────

EDIT_DELTA_PROMPT = """You are a pharma CRM assistant. The user wants to edit an existing interaction.

Current interaction record:
{current_record}

User's edit request: {edit_request}

Determine what fields the user wants to change. Respond with ONLY a JSON object where keys are field names and values are the new values.

Valid field names: hcp_id, interaction_type, interaction_date, interaction_time, hcp_sentiment, products_discussed, samples_distributed, materials_shared, follow_up_actions, key_discussion_points

Example: {{"hcp_sentiment": "positive", "samples_distributed": [{{"product_name": "Cardivex 10mg", "quantity": 3}}]}}

If you cannot determine what to change, respond with: {{"error": "Could not understand the edit request"}}"""


# ── Compliance Check ─────────────────────────────────────────────────────────

COMPLIANCE_CHECK_PROMPT = """You are a pharma compliance officer reviewing an HCP interaction log for regulatory violations.

Scan for these issues:
1. **Off-label promotion** — discussing uses not approved by regulators
2. **Outcome guarantees** — promising specific treatment outcomes
3. **Unapproved comparisons** — making unsubstantiated claims vs competitor products
4. **Inappropriate inducements** — excessive samples, gifts, or incentives

Interaction record:
- Key Discussion Points: {discussion_points}
- Raw Transcript: {transcript}
- Products: {products}

Respond with ONLY a JSON array of compliance flags. Each flag has:
- severity: "warning" or "critical"
- description: Brief description of the issue
- snippet: The specific text that triggered the flag

If no issues found, return an empty array [].

Example: [{{"severity": "warning", "description": "Possible off-label promotion", "snippet": "mentioned using Cardivex for anxiety"}}]"""


# ── Next Best Action ─────────────────────────────────────────────────────────

NEXT_BEST_ACTION_PROMPT = """You are a pharma CRM assistant. Based on this interaction and the HCP's history, suggest the next best action for the field rep.

Current interaction:
- Doctor: {hcp_name} ({specialty})
- Sentiment: {sentiment}
- Products discussed: {products}
- Key points: {discussion_points}
- Follow-ups: {follow_ups}

Recent interaction history with this doctor:
{interaction_history}

Provide 1-2 actionable, specific suggestions. Be concise.
Respond with ONLY a JSON array of suggestion strings.
Example: ["Schedule follow-up visit in 2 weeks to share Phase 3 trial results for Cardivex", "Send updated dosage guidelines via email"]"""
