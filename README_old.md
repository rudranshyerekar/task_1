# PRD: AI-First CRM — HCP Module — Log Interaction Screen

**Prepared for:** Round 1 Technical Assignment
**Deadline:** 36 hours from receipt
**Author role assumed:** Life-science domain expert + full-stack architect

---

## 0. Read This First — Model Deviation Notice (put this in your submission too)

The brief mandates Groq's `gemma2-9b-it`. That model **is dead** — deprecated by Groq on Oct 8, 2025, with `llama-3.1-8b-instant` as the announced successor. That successor was *itself* deprecated on June 17, 2026. The brief separately says *"you may also consider `llama-3.3-70b-versatile` for context"* — and that model is currently live and working on Groq (confirmed against the live model card/Playground), **though Groq announced its deprecation on June 17, 2026 as well**, with no hard shutdown date published yet.

**Decision for this project: use `llama-3.3-70b-versatile` as the single active model for all agent/LLM calls**, since:
- It's explicitly named in the brief (lowest-risk choice — you're using a model the assignment itself sanctioned, not one you substituted in).
- It's confirmed working right now, with tool-calling and JSON mode support — both of which the LangGraph agent needs.
- It has a large context window (131,072 tokens) and 32,768 max output tokens, comfortable headroom for the extraction/summarization prompts in §6.

**Risk to manage:** since it's a deprecating model with no confirmed shutdown date, **do not hardcode the model name anywhere in the code.** Put it in `.env` / a config module (`GROQ_MODEL_NAME=llama-3.3-70b-versatile`) so that if Groq cuts it off mid-build or before you submit, you change one line to `openai/gpt-oss-120b` (Groq's own suggested replacement — same tool-calling/JSON-mode capability, same request/response shape since Groq's API is OpenAI-compatible) and everything else keeps working untouched.

**Submission note** — include this 2-3 line paragraph in your README/write-up:

> "The brief specifies `gemma2-9b-it`, which Groq deprecated on Oct 8, 2025 (its announced successor `llama-3.1-8b-instant` was also deprecated June 17, 2026). We used `llama-3.3-70b-versatile` instead — a model the brief itself names as an acceptable alternative — confirmed active on Groq at implementation time. Since Groq announced this model's deprecation on June 17, 2026 as well (shutdown date not yet published), the model name is fully config-driven (`GROQ_MODEL_NAME` env var) so it can be swapped to `openai/gpt-oss-120b` (Groq's recommended successor) with zero code changes if it goes offline."

This paragraph signals engineering maturity — you read the docs, picked the option the brief itself sanctioned, and built for graceful failover instead of assuming a third-party API stays static.

---

## 1. Objective (restated in your own words for the submission)

Design and prototype the **Log Interaction Screen** of an AI-first CRM's HCP (Healthcare Professional) module — the screen a pharma field rep uses after a doctor visit/call to record what happened. It must support two equivalent entry modes:

1. **Structured Form Mode** — traditional dropdowns/fields (HCP name, date, interaction type, products discussed, samples given, materials shared, next steps).
2. **Conversational Chat Mode** — rep types/speaks free text like *"Met Dr. Sharma today, discussed Cardivex 10mg, left 2 samples, she wants follow-up data on drug interactions next week"* — and a LangGraph agent parses this into the same structured record, asks clarifying questions if data is missing, and lets the rep confirm before saving.

Both modes write to the **same underlying data model**, so reports/analytics don't care how the data entered the system.

---

## 2. Confirmed Tech Stack

| Layer | Choice | Notes |
|---|---|---|
| Frontend | React 18 + Redux Toolkit | RTK Query for API calls, Redux slices for form/chat state |
| Font | Google Inter | Load via `@fontsource/inter` or Google Fonts CDN |
| Backend | Python + FastAPI | Async, Pydantic v2 models |
| Agent Framework | LangGraph | StateGraph with conditional routing |
| LLM Provider | Groq | `llama-3.3-70b-versatile` primary, config-driven via `GROQ_MODEL_NAME` env var (see §0); `openai/gpt-oss-120b` as documented failover if Groq shuts the model down mid-build |
| Database | MySQL 8.0+ | JSON columns for flexible entity storage (MySQL's native JSON type) |
| ORM | SQLAlchemy 2.0 (async) + Alembic migrations | Uses `aiomysql` async driver |
| Auth | Skipped | Hardcoded `rep_id` for demo — focus on core features & AI workflow |

### 2.1 Model Configuration & Failover (concrete, wire this in first)

Create this as one of the very first files in the backend so every tool/node imports from it — nothing calls Groq directly with a hardcoded string anywhere else in the codebase.

`backend/app/core/llm_config.py`:
```python
import os
from groq import Groq

# Single source of truth for which model the whole app uses.
# Change GROQ_MODEL_NAME in .env if Groq deprecates/shuts down the current model.
GROQ_MODEL_NAME = os.getenv("GROQ_MODEL_NAME", "llama-3.3-70b-versatile")
GROQ_FALLBACK_MODEL = os.getenv("GROQ_FALLBACK_MODEL", "openai/gpt-oss-120b")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_completion(messages, tools=None, json_mode=False, model: str | None = None):
    """
    Central call point for every LLM invocation in the app (used by every
    LangGraph node/tool). If the configured model errors with a
    model_decommissioned code, automatically retries once against the
    documented fallback model and logs a warning so it's visible in demo/logs.
    """
    active_model = model or GROQ_MODEL_NAME
    kwargs = {"model": active_model, "messages": messages}
    if tools:
        kwargs["tools"] = tools
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    try:
        return client.chat.completions.create(**kwargs)
    except Exception as e:
        if "decommissioned" in str(e).lower() or "model_decommissioned" in str(e).lower():
            print(f"[WARN] {active_model} unavailable, falling back to {GROQ_FALLBACK_MODEL}")
            kwargs["model"] = GROQ_FALLBACK_MODEL
            return client.chat.completions.create(**kwargs)
        raise
```

`.env.example`:
```
GROQ_API_KEY=your_key_here
GROQ_MODEL_NAME=llama-3.3-70b-versatile
GROQ_FALLBACK_MODEL=openai/gpt-oss-120b
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/ai_crm
SECRET_KEY=your_secret_key_here
```

Every LangGraph node in §5-6 calls `get_completion(...)` — never `client.chat.completions.create(...)` directly. This is the "properly intact with the workflow" piece: one config point, one failover path, and every tool automatically inherits it without you touching tool code if the model changes mid-build.

---

## 3. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  React + Redux Frontend                                         │
│  ┌───────────────────┐        ┌────────────────────────────┐    │
│  │ Structured Form UI │◄──────►│  Conversational Chat UI     │    │
│  └─────────┬──────────┘        └──────────────┬─────────────┘    │
│            │   Redux store: interactionDraft (shared shape)      │
└────────────┼──────────────────────────────────┼──────────────────┘
             │ REST (RTK Query)                 │ REST/WebSocket
             ▼                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│  FastAPI Backend                                                 │
│  /api/interactions        (CRUD - structured path)                │
│  /api/agent/chat          (LangGraph invoke - conversational path)│
│  /api/hcp, /api/products  (reference/master data)                │
└────────────────────────────┬──────────────────────────────────────┘
                              ▼
                 ┌─────────────────────────┐
                 │   LangGraph Agent Layer  │
                 │  StateGraph(HCPInteractionState) │
                 │  Nodes = Tools (see §5) │
                 └────────────┬────────────┘
                              ▼
                 ┌───────────────────────────────┐
                 │  Groq LLM                      │
                 │  llama-3.3-70b-versatile        │
                 │  (config: GROQ_MODEL_NAME)      │
                 │  tool-calling + JSON mode        │
                 └────────────┬────────────────────┘
                              ▼
                  ┌─────────────────────────┐
                  │  MySQL 8.0+              │
                  │  interactions, hcps,     │
                  │  products, audit_log     │
                  └─────────────────────────┘
```

---

## 4. Data Model (core tables)

```sql
-- hcp (Healthcare Professional master)
CREATE TABLE hcps (
  id CHAR(36) PRIMARY KEY,       -- UUID stored as CHAR(36) in MySQL
  name VARCHAR(255) NOT NULL,
  specialty VARCHAR(255),
  hospital_affiliation VARCHAR(255),
  tier VARCHAR(50),              -- e.g. KOL, high-value, standard
  contact_preference VARCHAR(100)
);

-- products/drugs master
CREATE TABLE products (
  id CHAR(36) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  therapeutic_area VARCHAR(255)
);

-- core interaction record — BOTH form + chat write here
CREATE TABLE interactions (
  id CHAR(36) PRIMARY KEY,
  hcp_id CHAR(36) NOT NULL,
  rep_id CHAR(36),
  interaction_type VARCHAR(50),        -- visit, call, email, conference
  interaction_date DATETIME,
  products_discussed JSON,             -- [{product_id, sentiment, notes}]
  samples_distributed JSON,            -- [{product_id, qty}]
  materials_shared JSON,               -- [leave-behinds, brochures]
  hcp_sentiment VARCHAR(50),           -- positive/neutral/negative/objection
  key_discussion_points TEXT,          -- LLM-generated summary
  follow_up_actions JSON,              -- [{action, due_date}]
  raw_input_mode VARCHAR(10),          -- 'form' | 'chat'
  raw_transcript TEXT,                 -- original chat text if mode=chat
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  is_edited BOOLEAN DEFAULT FALSE,
  FOREIGN KEY (hcp_id) REFERENCES hcps(id)
);

-- audit trail — required so "Edit Interaction" tool is defensible
CREATE TABLE interaction_audit_log (
  id CHAR(36) PRIMARY KEY,
  interaction_id CHAR(36) NOT NULL,
  changed_field VARCHAR(100),
  old_value TEXT,
  new_value TEXT,
  changed_by VARCHAR(100),       -- 'agent' | rep_id
  changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  change_reason TEXT,            -- e.g. "user correction via chat"
  FOREIGN KEY (interaction_id) REFERENCES interactions(id)
);
```

---

## 5. LangGraph Agent — Role & Design

### 5.1 Role of the agent
The LangGraph agent is the **conversational brain** sitting between free-text rep input and the structured `interactions` table. Its job:
1. Parse unstructured speech/text into structured fields.
2. Identify **missing required fields** and ask targeted follow-up questions (not a generic "please provide more info").
3. Resolve entities against master data (fuzzy-match "Dr Sharma" → actual HCP record; "Cardivex" → actual product ID).
4. Call the right **tool** for the right job (log new vs. edit existing vs. summarize vs. suggest).
5. Return a **confirmation payload** to the frontend before final commit — the agent proposes, the rep disposes (critical for compliance in pharma; nothing auto-saves without human confirmation).

### 5.2 Graph shape (conceptual)

```
START
  → classify_intent (new_log | edit_existing | query_history | general_chat)
      ├─ new_log        → extract_entities → check_missing_fields
      │                                         ├─ missing → ask_clarifying_question → (loop back to extract_entities on reply)
      │                                         └─ complete → propose_summary → [human confirm] → log_interaction_tool → END
      ├─ edit_existing   → identify_target_interaction → extract_edit_delta → [human confirm] → edit_interaction_tool → END
      ├─ query_history   → query_interactions_tool → END
      └─ general_chat    → coaching_tool / compliance_check_tool → END
```

State object (`HCPInteractionState`, a `TypedDict`) carries: `messages`, `draft_interaction`, `missing_fields`, `resolved_hcp_id`, `resolved_products`, `mode`, `pending_confirmation`.

---

## 6. The Five (Minimum) Tools

### Tool 1 — `log_interaction` (mandatory, detailed)
**Purpose:** Persist a new interaction record from either form or chat input.

**Behavior:**
- Input: either (a) a fully structured JSON payload from the Form UI, or (b) raw chat transcript + partially-filled draft state.
- If input is raw text: calls the LLM (`llama-3.3-70b-versatile`, via `GROQ_MODEL_NAME` config — see §0) with a structured-output prompt (JSON mode) to perform:
  - **Entity extraction**: HCP name, product names, quantities, dates, sentiment words.
  - **Entity resolution**: fuzzy match extracted names against `hcps`/`products` tables (e.g. via trigram similarity in Postgres `pg_trgm`, or simple embedding similarity — keep it simple for the assignment: `difflib`/`rapidfuzz` string match is enough to demonstrate the concept).
  - **Summarization**: condense rambling input into `key_discussion_points` (1-3 sentences).
  - **Sentiment classification**: map tone to `hcp_sentiment` enum.
  - **Follow-up extraction**: any "call me next week", "send data on X" → `follow_up_actions` with inferred due dates (LLM computes relative dates like "next week" → actual date using current date).
- Validates required fields (hcp_id, interaction_type, interaction_date, at least one product OR explicit "no product discussion" flag). If missing → returns `missing_fields` list, agent asks a clarifying question instead of calling this tool yet.
- On success: INSERTs into `interactions`, writes `raw_input_mode` and `raw_transcript` for traceability, returns the created record to frontend for a "here's what I logged — confirm?" card.

### Tool 2 — `edit_interaction` (mandatory, detailed)
**Purpose:** Modify an already-logged interaction — via form (direct field edit) or chat ("actually it was 3 samples not 2").

**Behavior:**
- Input: `interaction_id` (resolved by `identify_target_interaction` node — e.g. "the Dr Sharma visit from yesterday" → LLM + a lookup query against recent interactions for that rep to disambiguate) + the delta of fields to change.
- Diffs old vs new values field-by-field.
- Writes each changed field as a row in `interaction_audit_log` (old_value, new_value, changed_by, change_reason) — this is the compliance-critical part: pharma CRMs are frequently audited (regulatory bodies care what a rep told a doctor), so silent overwrites are unacceptable.
- Sets `is_edited = TRUE` on the interaction.
- Returns updated record + a human-readable diff summary ("Changed samples_distributed: Cardivex 2 → 3") for the frontend confirmation card.
- Guardrail: if the edit would change `interaction_date` to something implausible (e.g., future date) or the interaction is >N days old (configurable, e.g. 30 days — many real CRMs lock records after a compliance window), the tool returns a warning requiring explicit override reason rather than silently allowing it.

### Tool 3 — `resolve_hcp_entity`
Fuzzy-matches a spoken/typed HCP name + optional context (hospital, specialty mentioned) against the `hcps` master table. Returns top-N candidates with confidence scores; if confidence is low/ambiguous, the agent surfaces a disambiguation question ("Did you mean Dr. Ananya Sharma at Ruby Hall, or Dr. Aniket Sharma at Sassoon?") rather than guessing.

### Tool 4 — `suggest_next_best_action`
Given an HCP's interaction history + sentiment trend + product portfolio, calls the LLM to suggest what the rep should do next (e.g., "HCP has shown positive sentiment on Cardivex twice — consider proposing a CME sponsorship next visit"). This is the "AI-first" differentiator beyond plain CRUD — shows you understood the assignment isn't just "build a form," it's "build an AI-first tool."

### Tool 5 — `compliance_flag_check`
Scans `key_discussion_points` / raw chat transcript for language patterns that could indicate off-label promotion discussion or a promised outcome ("guaranteed to cure", off-label indication mentions) and flags the interaction for compliance review rather than blocking submission — this is realistic for pharma domain and demonstrates the "life-science expert mindset" the brief explicitly asks for.

*(Optional 6th tool if time permits: `query_interaction_history` — natural-language querying of past logs, "how many times did I visit Dr. Sharma this quarter," read-only, good for demoing chat mode's versatility beyond logging.)*

---

## 7. Frontend Design Notes

- **Redux slice structure:** `interactionDraftSlice` (shared shape for both modes), `chatSlice` (message history, pending clarification), `hcpSlice`/`productSlice` (RTK Query cached master data).
- **Mode toggle:** a single top-level toggle/tab ("Fill Form" / "Chat to Log") — both write into the same `interactionDraft` shape so a rep can start in chat, then jump to the form to tweak a field, without losing data.
- **Confirmation-before-save pattern:** whichever mode is used, nothing hits `POST /interactions` without a review card the rep taps "Confirm" on — mirrors tool 1/2 behavior above and is a strong compliance-story point to mention in your write-up.
- **Font:** Inter throughout, per brief.

---

## 8. API Surface (minimum viable)

```
POST   /api/interactions                 # structured form submit
GET    /api/interactions/{id}
PATCH  /api/interactions/{id}            # direct form edit (non-agent path)
GET    /api/hcps?search=
GET    /api/products
POST   /api/agent/chat                   # { session_id, message } -> agent turn response
GET    /api/agent/chat/{session_id}      # conversation history (optional)
```

`POST /api/agent/chat` is where LangGraph gets invoked per turn; keep the LangGraph checkpoint/session keyed by `session_id` so multi-turn clarification works (LangGraph's built-in checkpointer, e.g. `MemorySaver` for the assignment scope — in-memory is sufficient for local demo).

---

## 9. 36-Hour Execution Plan (time-boxed)

| Hours | Task |
|---|---|
| 0–2 | Finalize this PRD, set up repo skeleton (frontend + backend folders), Groq API key, **MySQL local instance** (`CREATE DATABASE ai_crm`). **Immediately test `llama-3.3-70b-versatile` with a real API call to confirm it's still live before building anything on top of it** |
| 2–5 | DB schema + Alembic migration (MySQL/aiomysql) + seed data (5-10 dummy HCPs, 5-10 products) |
| 5–9 | FastAPI CRUD endpoints for interactions/hcp/products (non-AI path first — get structured form working end-to-end) |
| 9–13 | React + Redux structured Form UI wired to CRUD endpoints, Inter font, premium styling |
| 13–15 | LangGraph state graph skeleton — nodes stubbed, wire to FastAPI `/agent/chat` endpoint |
| 15–20 | Implement `log_interaction` tool fully (extraction + resolution + summarization prompts against Groq) |
| 20–23 | Implement `edit_interaction` tool + audit log |
| 23–25 | Implement remaining 3 tools (`resolve_hcp_entity`, `suggest_next_best_action`, `compliance_flag_check`) |
| 25–29 | Chat UI in React (message list, clarifying-question rendering, confirmation card) wired to `/agent/chat` |
| 29–31 | End-to-end test: log via form, log via chat, edit via chat, verify audit log populated. **Re-confirm `llama-3.3-70b-versatile` is still responding** — if it has been cut off, flip `GROQ_MODEL_NAME` to `openai/gpt-oss-120b` in `.env` and re-run this same test pass |
| 31–33 | Write README (architecture, setup, how to run, model-deviation note from §0), record any required demo video/screens |
| 33–35 | Polish, fix bugs, verify no hardcoded API keys committed, `.env.example` present |
| 35–36 | Fill Google Form submission, double-check all required fields, submit early — don't cut it to the wire |

**If time gets tight, cut in this order:** `compliance_flag_check` and `suggest_next_best_action` are the safest to stub/simplify first (they're additive, not core-graded like Tool 1/2). Never cut: form+chat parity, `log_interaction`, `edit_interaction`, DB persistence.

---

## 10. Write-Up / Submission Checklist

- [ ] Architecture diagram (can reuse §3 above, redraw cleanly)
- [ ] LangGraph agent role explanation (§5.1)
- [ ] All 5 tools documented with the "how" detail the brief explicitly asks for (§6)
- [ ] Explicit mention of `log_interaction` and `edit_interaction` internals (LLM usage: extraction, summarization, entity resolution, audit trail)
- [ ] Screenshots/GIF of both Form mode and Chat mode producing the same underlying record
- [ ] Note on Groq model deviation (§0) — don't skip this, it's a credibility signal
- [ ] README with setup steps, `.env.example`, seed script instructions
- [ ] Submitted via the Google Form link before the 36-hr deadline

---

## 11. Notes on "Zero Human-Written Code" Instruction

The brief permits/expects you to use Gemini 2.5 Pro or ChatGPT 5.0 for all code generation. Practically: use this PRD as the prompt/spec you feed to those tools section-by-section (schema → backend → agent → frontend) rather than asking for the whole app in one shot — you'll get more coherent, debuggable output and it also gives you a clean narrative for how you approached the task if asked about it in a follow-up round.