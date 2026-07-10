# AI-First CRM — HCP Module — Log Interaction Screen

**An intelligent interaction logging system for pharmaceutical field representatives featuring dual-mode input (structured form + conversational AI) powered by LangGraph and Groq.**

---

## 📋 Model Deviation Notice

The brief specifies `gemma2-9b-it`, which Groq deprecated on Oct 8, 2025 (its announced successor `llama-3.1-8b-instant` was also deprecated June 17, 2026). We used `llama-3.3-70b-versatile` instead — a model the brief itself names as an acceptable alternative — confirmed active on Groq at implementation time. Since Groq announced this model's deprecation on June 17, 2026 as well (shutdown date not yet published), the model name is fully config-driven (`GROQ_MODEL_NAME` env var) so it can be swapped to `openai/gpt-oss-120b` (Groq's recommended successor) with zero code changes if it goes offline.

---

## 🎯 Project Overview

This project implements the **Log Interaction Screen** of an AI-first CRM's HCP (Healthcare Professional) module — the interface pharmaceutical field representatives use to record doctor visits and calls. The system supports two equivalent entry modes that write to the same underlying data model:

1. **Structured Form Mode** — Traditional form with dropdowns and fields for HCP name, date, interaction type, products discussed, samples distributed, materials shared, and follow-up actions.

2. **Conversational Chat Mode** — AI-powered chat interface where reps can type naturally like *"Met Dr. Sharma today, discussed Cardivex 10mg, left 2 samples, she wants follow-up data on drug interactions next week"* — and a LangGraph agent parses this into structured data, asks clarifying questions if needed, and requests confirmation before saving.

---

## 🛠 Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend** | React 18 + Redux Toolkit | UI with RTK Query for API calls, Redux slices for state management |
| **Styling** | CSS + Inter Font | Clean, modern interface with Google Inter font |
| **Backend** | Python + FastAPI | Async REST API with Pydantic v2 models |
| **Agent Framework** | LangGraph | StateGraph with conditional routing for AI workflows |
| **LLM Provider** | Groq | `llama-3.3-70b-versatile` with config-driven model selection |
| **Database** | MySQL 8.0+ | JSON columns for flexible entity storage |
| **ORM** | SQLAlchemy 2.0 (async) + Alembic | Database operations with `aiomysql` async driver |

---

## 🏗 Architecture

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

## 📁 Project Structure

```
task_1/
├── backend/
│   ├── app/
│   │   ├── agent/              # LangGraph agent implementation
│   │   │   ├── graph.py         # StateGraph orchestration
│   │   │   ├── nodes.py         # Individual workflow nodes
│   │   │   ├── prompts.py       # LLM prompts for each node
│   │   │   ├── state.py         # TypedDict state definition
│   │   │   └── tools/           # LangGraph tools
│   │   │       ├── log_interaction.py
│   │   │       ├── edit_interaction.py
│   │   │       ├── resolve_hcp.py
│   │   │       ├── resolve_product.py
│   │   │       └── get_history.py
│   │   ├── api/                 # FastAPI endpoints
│   │   │   ├── agent.py         # /api/agent/chat endpoint
│   │   │   ├── interaction.py   # CRUD for interactions
│   │   │   ├── hcp.py           # HCP endpoints
│   │   │   ├── product.py       # Product endpoints
│   │   │   └── insights.py      # AI insights endpoints
│   │   ├── core/                # Configuration
│   │   │   ├── config.py        # Settings management
│   │   │   ├── database.py      # Database connection
│   │   │   └── llm_config.py    # Groq LLM configuration
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── hcp.py
│   │   │   ├── product.py
│   │   │   ├── interaction.py
│   │   │   └── audit_log.py
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── seed/                # Database seeding scripts
│   │   └── main.py              # FastAPI application entry
│   ├── alembic/                 # Database migrations
│   ├── requirements.txt         # Python dependencies
│   └── venv/                    # Virtual environment
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   │   ├── Chat/           # Chat interface
│   │   │   ├── layout/         # Layout components
│   │   │   └── ui/             # UI components (Button, Card, etc.)
│   │   ├── pages/               # Page components
│   │   │   ├── LogInteraction.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── HCPDirectory.jsx
│   │   │   └── HCPProfile.jsx
│   │   ├── store/               # Redux store
│   │   │   ├── api.js          # RTK Query API slice
│   │   │   ├── interactionDraftSlice.js
│   │   │   └── chatSlice.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── .env.example                # Environment variables template
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.14+** (for backend)
- **Node.js 20+** (for frontend)
- **MySQL 8.0+** (for database)
- **Groq API Key** (get one at https://console.groq.com/)

### 1. Database Setup

Create a MySQL database:

```sql
CREATE DATABASE ai_crm;
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env

# Edit .env with your configuration
# - GROQ_API_KEY=your_groq_api_key_here
# - DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/ai_crm
# - SECRET_KEY=your_secret_key_here

# Run database migrations
alembic upgrade head

# Seed database with sample data
python -m app.seed.seed_data

# Start backend server
uvicorn app.main:app --reload --port 8000
```

Backend will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at `http://localhost:5173`

### 4. Access the Application

Open your browser to `http://localhost:5173` and navigate to the "Log Interaction" page.

---

## 🤖 LangGraph Agent

### Agent Role

The LangGraph agent serves as the **conversational brain** that transforms free-text input into structured database records. It:

1. **Parses unstructured text** into structured fields (HCP name, products, dates, sentiment)
2. **Identifies missing required fields** and asks targeted follow-up questions
3. **Resolves entities** against master data (fuzzy-matching "Dr Sharma" to actual HCP records)
4. **Routes to appropriate tools** based on user intent (log new, edit existing, query history)
5. **Requests confirmation** before saving — critical for pharmaceutical compliance

### Graph Structure

```
START
  → classify_intent (new_log | edit_existing | query_history | general_chat)
      ├─ new_log        → extract_entities → resolve_entities → check_missing_fields
      │                                         ├─ missing → clarify → (loop back)
      │                                         └─ complete → compliance_check → END
      ├─ edit_existing   → edit_interaction_node → END
      ├─ query_history   → query_history_node → END
      └─ general_chat    → general_chat_node → END
```

### State Management

The agent maintains a `HCPInteractionState` TypedDict containing:
- `messages`: Conversation history
- `draft_interaction`: Partially structured interaction data
- `missing_fields`: List of required fields not yet provided
- `resolved_hcp_id`: Matched HCP from database
- `resolved_products`: Matched products from database
- `mode`: Current interaction mode (new_log, edit_existing, etc.)
- `pending_confirmation`: Whether user confirmation is needed

---

## 🔧 The Five LangGraph Tools

### Tool 1: `log_interaction`

**Purpose:** Persist a new interaction record from either form or chat input.

**Implementation:**
- Accepts structured JSON payload from form or draft state from chat
- Validates required fields (hcp_id, interaction_type, interaction_date)
- Inserts into `interactions` table with `raw_input_mode` and `raw_transcript`
- Returns created record for frontend confirmation

**File:** `backend/app/agent/tools/log_interaction.py`

### Tool 2: `edit_interaction`

**Purpose:** Modify an existing interaction with full audit trail.

**Implementation:**
- Accepts `interaction_id` and field updates
- Performs field-by-field diff between old and new values
- Writes each change to `interaction_audit_log` table
- Sets `is_edited = TRUE` on the interaction
- Returns human-readable diff summary

**File:** `backend/app/agent/tools/edit_interaction.py`

### Tool 3: `resolve_hcp`

**Purpose:** Fuzzy-match HCP names against master data.

**Implementation:**
- Uses `rapidfuzz` for string similarity matching
- Returns top 5 candidates with confidence scores
- Enables agent to disambiguate when multiple matches exist

**File:** `backend/app/agent/tools/resolve_hcp.py`

### Tool 4: `resolve_product`

**Purpose:** Fuzzy-match product names against master data.

**Implementation:**
- Uses `rapidfuzz` for string similarity matching
- Returns top 5 candidates with therapeutic area context
- Ensures accurate product identification in interactions

**File:** `backend/app/agent/tools/resolve_product.py`

### Tool 5: `get_history`

**Purpose:** Retrieve past interactions for an HCP to provide context.

**Implementation:**
- Fetches most recent N interactions for a given HCP
- Returns structured history including dates, types, sentiment, products
- Used by agent to understand relationship context

**File:** `backend/app/agent/tools/get_history.py`

---

## 🎨 Frontend Features

### Dual-Mode Interface

The Log Interaction page features two side-by-side interfaces:

1. **Structured Form (Left):**
   - HCP name input
   - Interaction type dropdown (Meeting, Email, Phone Call)
   - Date and time pickers
   - Products discussed (comma-separated)
   - Topics discussed textarea
   - Materials shared input
   - Samples distributed input
   - HCP sentiment radio buttons (Positive, Neutral, Negative)
   - Follow-up actions textarea

2. **AI Chat Interface (Right):**
   - Real-time chat with LangGraph agent
   - Automatic form population from chat
   - Typing indicators
   - Message history
   - Reset conversation button

### State Management

- **interactionDraftSlice:** Shared state between form and chat modes
- **chatSlice:** Chat message history and loading states
- **API Slice:** RTK Query for backend API calls

### Key Features

- **Mode switching:** Start in chat, jump to form to tweak fields, data persists
- **Confirmation pattern:** No auto-save without user review
- **Real-time updates:** Chat responses immediately update form fields
- **Responsive design:** Works on desktop and tablet screens

---

## 📡 API Endpoints

### Interactions
- `POST /api/interactions` - Create new interaction (form mode)
- `GET /api/interactions/{id}` - Get interaction by ID
- `GET /api/interactions` - List all interactions
- `PATCH /api/interactions/{id}` - Update interaction (form mode)

### HCPs
- `GET /api/hcps` - List all HCPs
- `GET /api/hcps/{id}` - Get HCP by ID
- `GET /api/hcps?search={query}` - Search HCPs by name

### Products
- `GET /api/products` - List all products
- `GET /api/products/{id}` - Get product by ID

### Agent
- `POST /api/agent/chat` - Send message to LangGraph agent
  - Body: `{ session_id, message }`
  - Response: `{ reply, draft_interaction, compliance_flags }`

### Insights
- `GET /api/insights/hcp/{hcp_id}/next-action` - Get AI-suggested next action
- `GET /api/insights/interaction/{id}/compliance` - Get compliance check results

---

## 🔐 Environment Variables

Create a `.env` file in the backend directory:

```env
# Groq LLM Configuration
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL_NAME=llama-3.3-70b-versatile
GROQ_FALLBACK_MODEL=openai/gpt-oss-120b

# MySQL Database
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/ai_crm

# Application Security
SECRET_KEY=change_this_to_a_random_secret_string

# CORS Configuration
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

---

## 🧪 Testing the Application

### Test Form Mode

1. Navigate to "Log Interaction" page
2. Fill out the structured form:
   - HCP Name: "Dr. Sarah Johnson"
   - Interaction Type: "Meeting"
   - Date: Select today's date
   - Products: "Cardivex, Neurozen"
   - Topics: "Discussed efficacy data for Cardivex in diabetic patients"
   - Sentiment: "Positive"
3. Click "Log Interaction"
4. Verify success message appears

### Test Chat Mode

1. Navigate to "Log Interaction" page
2. In the chat interface, type: "I had a meeting with Dr. Sarah Johnson today about Cardivex. She was very positive about the efficacy data. I left her some product brochures."
3. Watch the agent:
   - Extract entities (HCP, products, sentiment)
   - Populate the form automatically
   - Ask for any missing information
   - Request confirmation
4. Type "yes" to confirm
5. Verify interaction is saved

### Test Edit via Chat

1. After logging an interaction, type in chat: "Actually, I also left 2 samples of Cardivex 10mg"
2. Watch the agent update the draft
3. Confirm the changes

---

## 🎬 Video Demo Guide

For your video presentation, here are the key sections to cover:

### 1. Frontend Walkthrough
- Show the Log Interaction page layout
- Demonstrate the structured form (left side)
- Demonstrate the AI chat interface (right side)
- Show how both interfaces share the same underlying state
- Highlight the Inter font and modern styling

### 2. LangGraph Tools Demo
- **Tool 1 (log_interaction):** Log a complete interaction via chat
- **Tool 2 (edit_interaction):** Edit an existing interaction via chat
- **Tool 3 (resolve_hcp):** Show fuzzy matching with ambiguous HCP names
- **Tool 4 (resolve_product):** Show product name resolution
- **Tool 5 (get_history):** Query past interactions for context

### 3. Code Explanation
- Briefly explain the project structure (backend/frontend separation)
- Show the LangGraph graph definition (`agent/graph.py`)
- Explain the state management (`agent/state.py`)
- Show how tools are implemented (`agent/tools/`)
- Explain the Redux store structure

### 4. Task Summary
- Explain the objective: dual-mode interaction logging
- Highlight the AI-first approach with LangGraph
- Mention the pharmaceutical compliance features (audit trail, confirmation)
- Note the config-driven model selection for Groq failover

---

## 🔍 Key Technical Decisions

1. **Config-driven LLM selection:** Model name in `.env` allows instant failover if Groq deprecates models
2. **Shared state architecture:** Form and chat modes write to same Redux slice, enabling seamless switching
3. **Audit trail compliance:** All edits logged to `interaction_audit_log` for pharmaceutical regulatory requirements
4. **Fuzzy matching:** Using `rapidfuzz` for natural entity resolution without complex embedding infrastructure
5. **Async throughout:** FastAPI + SQLAlchemy async + aiomysql for scalable database operations
6. **Confirmation pattern:** No auto-saves — agent proposes, human confirms, critical for compliance

---

## 📝 License

This project was built as a technical assignment for Round 1 evaluation.

---

## 🤝 Support

For questions or issues, please refer to the implementation documentation in the codebase comments.
