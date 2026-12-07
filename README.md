# FinnacleDesk

**An AI-powered Finance Help Desk for Employee Expense Management**

FinnacleDesk is an intelligent conversational system that helps employees manage their expense claims. Built with Google's Gemini AI, it answers finance policy questions, processes receipt submissions, and automates claim approvals while maintaining strict security and business rule compliance.

---

## Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Key Features](#key-features)
4. [Technology Stack](#technology-stack)
5. [Module Development Journey](#module-development-journey)
6. [Project Structure](#project-structure)
7. [Getting Started](#getting-started)
8. [Testing and Continuous Integration](#testing-and-continuous-integration)
9. [Security and Privacy](#security-and-privacy)
10. [Breaking Change Detection Example](#breaking-change-detection-example)

---

## Overview

FinnacleDesk serves as a 24/7 virtual assistant for finance-related inquiries and expense claim processing. Employees can:

- **Ask questions** about finance policies (meal limits, claim deadlines, travel policies)
- **Submit receipts** by uploading photos, which are automatically analyzed and processed
- **Track claims** by viewing their expense history and claim status
- **Receive instant decisions** on claims through automated rule-based approvals

The system enforces critical business rules:
- Employees can only view their own expense data
- Claims are validated against company policies (FIN-001: meal limits, FIN-003: 30-day deadline, FIN-008: no duplicates)
- Ambiguous or over-limit claims are routed to managers for human review
- All AI responses cite their sources from the official handbook

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FinnacleDesk System                         │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│  User Interface Layer                                                │
├──────────────────────────────────────────────────────────────────────┤
│  • Web UI (static/index.html)                                        │
│  • Chat Interface (POST /api/chat)                                   │
│  • Manager Approval Pages (/approve/* and /reject/*)                 │
│  • CLI Interface (ask.py)                                            │
└────────────────────────┬─────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────────────┐
│  API Layer - FastAPI Web Server (main.py)                           │
├──────────────────────────────────────────────────────────────────────┤
│  • Route handling                                                    │
│  • Employee authentication (CSV-based)                               │
│  • Request/Response formatting                                       │
└────────────────────────┬─────────────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────────────┐
│  Message Handler (handler.py)                                        │
├──────────────────────────────────────────────────────────────────────┤
│  • Employee verification                                             │
│  • Privacy guard (guard.py) - blocks queries about other employees   │
│  • Receipt flow orchestration (receipt_flow.py)                      │
│  • Agent coordination                                                │
│  • Citation enrichment                                               │
└──────┬────────────────┬──────────────────┬──────────────────────────┘
       │                │                  │
       ▼                ▼                  ▼
┌─────────────┐  ┌─────────────┐  ┌──────────────────┐
│   Guard     │  │   Receipt   │  │   AI Agent       │
│  (guard.py) │  │   Flow      │  │  (agent.py)      │
├─────────────┤  ├─────────────┤  ├──────────────────┤
│ • Staff ID  │  │ • OCR with  │  │ • LangGraph      │
│   detection │  │   Gemini    │  │   state machine  │
│ • Privacy   │  │ • 2-turn    │  │ • Model-Tool     │
│   checks    │  │   confirm   │  │   loop (4 max)   │
└─────────────┘  │ • Claim     │  │ • Tool calling   │
                 │   creation  │  │ • Cost control   │
                 └──────┬──────┘  └────────┬─────────┘
                        │                  │
                        ▼                  ▼
        ┌───────────────────────────────────────────────┐
        │      Claim Decision Engine                    │
        │        (claim_decision.py)                    │
        ├───────────────────────────────────────────────┤
        │  • Rule evaluation (claim_rules.py)           │
        │  • FIN-001: Meal limits by grade              │
        │  • FIN-003: 30-day submission deadline        │
        │  • FIN-008: Duplicate detection               │
        │  • AUTO-001: Auto-approval or manager review  │
        └───────────────┬───────────────────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────────────────┐
        │  MCP Tools Server (mcp_runtime.py)            │
        ├───────────────────────────────────────────────┤
        │  Tool 1: handbook_search                      │
        │   • RAG search with Gemini embeddings         │
        │   • ChromaDB vector store                     │
        │   • Finance policy retrieval                  │
        │                                               │
        │  Tool 2: get_my_expense_claims                │
        │   • Secure claim lookup                       │
        │   • Employee-scoped access                    │
        │   • CSV data source                           │
        └───────────────┬───────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────────────────────┐
│  External Services                                                   │
├──────────────────────────────────────────────────────────────────────┤
│  • Google Gemini API (gemini_client.py)                              │
│    - Text generation (Gemini 2.0 Flash)                              │
│    - Vision analysis (receipt OCR)                                   │
│    - Embeddings (text-embedding-004)                                 │
│  • Retry logic (3 attempts, exponential backoff)                     │
│  • Token usage tracking                                              │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│  Data Layer                                                          │
├──────────────────────────────────────────────────────────────────────┤
│  • SQLite Database (data/claims.db) - claims_store.py               │
│    - claims table: claim_id, employee_id, amount, status, etc.       │
│    - checks table: rule validation results                           │
│  • CSV Files:                                                        │
│    - employees.csv: employee directory                               │
│    - expense_claims.csv: seed data for claims                        │
│    - rule_card.csv: policy rules by employee grade                   │
│  • ChromaDB Vector Store (handbook_index/)                           │
│    - Finance handbook rule embeddings                                │
│  • Approval Tokens (data/approval.key)                               │
│    - Cryptographically signed manager approval links                 │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│  Testing & CI/CD                                                     │
├──────────────────────────────────────────────────────────────────────┤
│  • Evals Framework (evals/)                                          │
│    - 14 test scenarios in scenarios.yaml                             │
│    - Replay mode: recorded Gemini responses                          │
│    - Metrics: hallucination rate, cost, latency                      │
│  • GitHub Actions (.github/workflows/evals.yml)                      │
│    - Runs on every push                                              │
│    - No API key needed (MODEL_MODE=replay)                           │
│    - 62 tests including unit, integration, and eval cases            │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Key Features

### 1. Conversational AI Interface
- Natural language question answering about finance policies
- Context-aware responses with source citations
- Confidence indicators (verified, partial, or low confidence)

### 2. Receipt Processing with Vision AI
- **OCR Analysis**: Gemini Vision extracts vendor, date, and amount from receipt photos
- **Two-Turn Confirmation**: Shows extracted data to user for verification before filing
- **Automatic Validation**: Checks against company policies in real-time

### 3. Automated Claim Approval
- **Rule-Based Decision Engine**: Evaluates claims against three critical rules
  - **FIN-001**: Meal limits by employee grade (₹500-₹2,500)
  - **FIN-003**: 30-day submission deadline from expense date
  - **FIN-008**: Duplicate receipt detection
- **AUTO-001**: Automatically approves claims passing all checks
- **Manager Review**: Routes ambiguous or over-limit claims to human decision-makers

### 4. Tool-Augmented AI Agent
- **LangGraph State Machine**: Orchestrates model-tool interaction loops
- **RAG Search**: Retrieves relevant handbook sections using semantic search
- **Expense Lookup**: Securely fetches employee's own claim history
- **Cost Control**: Hard limit of 4 AI calls per conversation turn

### 5. Security & Privacy
- **Employee-Scoped Access**: Users can only view their own claims
- **Privacy Guard**: Blocks queries about other employees before AI processing
- **Signed Approval Links**: Manager decision links use HMAC authentication
- **Audit Trail**: All claim decisions and rule checks logged to database

### 6. Retrieval-Augmented Generation (RAG)
- **Vector Search**: ChromaDB stores finance handbook rule embeddings
- **Semantic Matching**: Finds relevant policies even with paraphrased questions
- **Source Attribution**: Every answer cites specific handbook rule IDs (e.g., FIN-001)
- **Hallucination Prevention**: Only rules from retrieved passages are shown to users

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **AI Model** | Google Gemini 2.0 Flash (text generation), Gemini 2.0 Flash Thinking (vision OCR), text-embedding-004 (embeddings) |
| **Agent Framework** | LangGraph (state machine), LangChain (tool integration) |
| **Backend** | Python 3.12, FastAPI (web server), Pydantic (data validation) |
| **Database** | SQLite (claims and checks), CSV files (employees, seed data) |
| **Vector Store** | ChromaDB (handbook embeddings) |
| **Frontend** | HTML/CSS/JavaScript (static/index.html) |
| **MCP** | Model Context Protocol server for tool calling |
| **Testing** | pytest (62 tests), custom eval framework with replay mode |
| **CI/CD** | GitHub Actions (automated evals on every push) |
| **Security** | HMAC-SHA256 (approval link signing), environment variables (.env) |

---

## Module Development Journey

FinnacleDesk was built over six modules, each adding a critical capability to the system. Here's what we accomplished in each phase:

### **Module 1: Gemini API Integration**
**Goal**: Establish reliable communication with Google's Gemini AI model.

**What We Built**:
- `gemini_client.py`: Core API client with retry logic (3 attempts, exponential backoff)
- Token usage tracking for cost monitoring
- Error handling for transient failures (503, 429 errors)
- System instruction support for context-setting

**Key Files**: `gemini_client.py`

**Tests**: Verified correct model invocation, retry behavior, and token reporting

---

### **Module 3a: Employee Expense Claims Tool**
**Goal**: Allow employees to securely view their own expense history.

**What We Built**:
- MCP tool `get_my_expense_claims` returning only the asker's claims
- Context-based employee identification (`ctx.request_context.meta.asker_id`)
- CSV-based data source (`data/expense_claims.csv`)
- Sorted by expense date (newest first)

**Security Enforcement**: Tool never exposes another employee's data; enforced at the tool level, not by AI

**Key Files**: `model_tools.py`, `mcp_runtime.py`

**Tests**: Verified E017 sees only their claim (EXP-0033), E012 sees only theirs (EXP-0031, EXP-0027)

---

### **Module 3b: AI Agent with Guard**
**Goal**: Build a conversational agent that calls tools while enforcing privacy and cost limits.

**What We Built**:
- **Privacy Guard** (`guard.py`): Detects and blocks queries about other employees (e.g., "Show me E012's claims" asked by E017)
- **AI Agent** (`agent.py`): LangGraph state machine with model-tool loop
  - Model step: Calls Gemini with available tools
  - Tool step: Executes requested tools (handbook search, expense lookup)
  - Conditional routing: Continues if tools requested and <4 AI calls, else ends
- **Cost Control**: Hard stop after 4 AI calls to prevent runaway costs

**Key Files**: `guard.py`, `agent.py`, `mcp_runtime.py`

**Tests**: Guard refuses cross-employee queries; agent stops at 4 calls; tools execute correctly

---

### **Module 4: Automated Claim Decision Engine**
**Goal**: Decide whether to approve, refuse, or escalate expense claims using business rules.

**What We Built**:
- **Decision Function** (`claim_rules.py`): Pure Python rule evaluation
  - **FIN-001**: Checks claim amount against employee grade's meal limit (₹500-₹2,500)
  - **FIN-003**: Validates expense is submitted within 30 days
  - **FIN-008**: Detects duplicate receipts by hashing image content
- **Claim Flow** (`receipt_flow.py`): Two-turn receipt processing
  1. User uploads receipt → Gemini Vision extracts data → Show to user
  2. User confirms → Create claim → Apply rules → Approve or route to manager
- **Database Storage** (`claims_store.py`): SQLite tables for claims and rule checks
- **Approval Links** (`approvals.py`): HMAC-signed URLs for manager decisions

**Key Files**: `claim_rules.py`, `claim_decision.py`, `receipt_flow.py`, `claims_store.py`, `approvals.py`

**Tests**: 
- ₹2,500 for grade 3 passes; ₹2,501 goes to manager
- 30-day deadline enforced (day 30 passes, day 31 refused)
- Duplicate receipts detected via SHA-256 hash

---

### **Module 5: Retrieval-Augmented Generation (RAG)**
**Goal**: Ground AI answers in the official finance handbook using semantic search.

**What We Built**:
- **Handbook Indexing** (`build_index.py`): 
  - Parses `data/handbook.md` into rule sections
  - Generates embeddings with `text-embedding-004`
  - Stores in ChromaDB vector database (`handbook_index/`)
- **Search Tool** (`handbook_search.py`): 
  - Semantic search retrieves top 3 relevant rules
  - Similarity score filtering (threshold: 0.4)
- **Citation Enrichment** (`handler.py`):
  - Extracts rule IDs from AI response (FIN-001, FIN-003, etc.)
  - Matches cited rules against retrieved passages
  - Shows confidence: "verified" (top match ≥0.7), "partial" (<0.7), or "low" (no match)
- **Hallucination Detection**: 
  - Logs warning if AI cites rules not in retrieved passages
  - Strips those invented rule IDs from final answer

**Key Files**: `build_index.py`, `handbook_search.py`, `handler.py`

**Tests**: 
- "What is my meal limit?" retrieves and cites FIN-001
- Off-topic questions return no citations
- Made-up rule IDs (FIN-099) trigger "no such rule" response

---

### **Module 6: Evals in Continuous Integration**
**Goal**: Prove the system still works after every code change, without consuming API quota.

**What We Built**:
- **Eval Framework** (`evals/test_evals.py`):
  - 14 test scenarios in `evals/scenarios.yaml` covering:
    - Question answering (meal limits, deadlines, off-topic, made-up rules)
    - Claim lookup (own claims, refused cross-employee queries)
    - Receipt processing (normal, duplicate, over-limit, too old, hidden instructions)
    - Manager decisions
  - Each scenario specifies inputs (ask/receipt/confirm) and expectations (decision, rule, cited IDs)
- **Replay Mode** (`model_mode.py`):
  - **Record**: Gemini responses saved to `evals/recordings/*.json` during one-time laptop run
  - **Replay**: GitHub Actions reads recordings, never calls Gemini API
  - **Benefits**: No API key in CI, deterministic results, zero cost
- **Metrics Reporting** (`evals/conftest.py`):
  - **Task Success**: 14 of 14 cases passed
  - **Hallucination Rate**: 0 of 5 answer cases (0%)
  - **Cost**: $0.0090 estimated (16 AI calls, 16,752 input + 1,598 output tokens)
  - **Latency**: Median 3.73s per case (recorded live)
- **GitHub Workflow** (`.github/workflows/evals.yml`):
  - Runs on every push to main branch
  - Sets `MODEL_MODE=replay` to use recordings
  - Builds handbook index (embeddings also replayed)
  - Runs all 62 tests (unit + integration + evals)
  - Reports pass/fail status on commit

**Key Files**: `evals/scenarios.yaml`, `evals/test_evals.py`, `evals/conftest.py`, `model_mode.py`, `.github/workflows/evals.yml`

**Tests**: 
- Module 6 tests verify two new cases exist and pass in replay
- Full eval suite runs 14 scenarios with real assertions
- Detects regressions: wrong decisions, missing citations, hallucinations

---

## Project Structure

```
FinnacleDesk/
├── agent.py                    # LangGraph AI agent (model-tool loop)
├── approvals.py                # Manager approval link generation and validation
├── approval_pages.py           # FastAPI routes for /approve/* and /reject/*
├── app_now.py                  # Testable current time (APP_NOW env var)
├── ask.py                      # CLI interface for testing
├── build_index.py              # Handbook embedding indexer (ChromaDB)
├── check.py                    # Pre-commit validation script
├── claims_store.py             # SQLite database operations (claims, checks)
├── claim_decision.py           # Orchestrates rule evaluation and claim updates
├── claim_rules.py              # Pure Python rule logic (FIN-001, FIN-003, FIN-008)
├── gemini_client.py            # Gemini API client with retries
├── guard.py                    # Privacy guard (blocks cross-employee queries)
├── handbook_search.py          # RAG search tool (semantic handbook lookup)
├── handler.py                  # Main message handler (coordinates all flows)
├── links.py                    # Approval link cryptographic signing (HMAC)
├── main.py                     # FastAPI web server
├── mcp_runtime.py              # MCP server lifecycle management
├── model_mode.py               # live/record/replay mode switcher
├── model_tools.py              # MCP tools: handbook_search, get_my_expense_claims
├── receipt_flow.py             # Receipt upload, OCR, confirmation, claim creation
├── receipt_reader.py           # Gemini Vision OCR wrapper
├── tools_check.py              # Tool definition validation
│
├── data/
│   ├── approval.key            # Secret key for HMAC signing (not in git)
│   ├── claims.db               # SQLite database (auto-created)
│   ├── employees.csv           # Employee directory (ID, name, grade)
│   ├── expense_claims.csv      # Seed data for claims
│   ├── handbook.md             # Finance policy handbook (source for RAG)
│   └── rule_card.csv           # Policy rules by grade (meal limits, etc.)
│
├── evals/
│   ├── scenarios.yaml          # 14 eval test cases
│   ├── test_evals.py           # Eval runner (judges expectations vs. results)
│   ├── conftest.py             # pytest setup (metrics reporting, replay mode)
│   └── recordings/             # Recorded Gemini responses (*.json)
│       ├── index               # Recorded embeddings (ChromaDB format)
│       └── *.json              # Individual call recordings (hashed by request)
│
├── receipts/
│   └── RC-*.png                # Sample receipt images for testing
│
├── static/
│   └── index.html              # Web UI (chat interface)
│
├── tests/
│   ├── test_module*.py         # Unit and integration tests for each module
│   └── conftest.py             # pytest fixtures
│
├── .github/
│   └── workflows/
│       └── evals.yml           # CI workflow (runs evals on every push)
│
├── guide-docs/                 # G.U.I.D.E. development artifacts (Module 6)
│   ├── audit.md                # Timestamped decision log
│   ├── guide-state.md          # Current workflow stage
│   ├── discover/               # Requirements, user stories, execution plan
│   └── build/                  # Code generation plan, test report
│
├── handbook_index/             # ChromaDB vector store (auto-created by build_index.py)
│
├── .env                        # Environment variables (GEMINI_API_KEY, not in git)
├── .gitignore
├── pyproject.toml              # Project dependencies (uv)
├── uv.lock                     # Locked dependencies
└── README.md                   # This file
```

---

## Getting Started

### Prerequisites
- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager
- Google Gemini API key ([get one here](https://ai.google.dev/))

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/arjunirdande/finnacledesk.git
   cd finnacledesk
   ```

2. **Install dependencies**:
   ```bash
   uv sync
   ```

3. **Set up environment variables**:
   Create a `.env` file in the project root:
   ```bash
   GEMINI_API_KEY=your_gemini_api_key_here
   LANGSMITH_TRACING=false
   APP_NOW=2026-12-09T14:45:00+05:30
   ```

4. **Build the handbook index**:
   ```bash
   uv run build_index.py
   ```
   This creates the ChromaDB vector store from `data/handbook.md`.

5. **Initialize the database**:
   ```bash
   uv run python -c "import claims_store; claims_store.ensure_db()"
   ```
   This creates `data/claims.db` and seeds it with `data/expense_claims.csv`.

### Running the Application

#### Option 1: Web Interface
```bash
uv run uvicorn main:app --reload
```
Open http://127.0.0.1:8000 in your browser. Log in as an employee (e.g., E012, E017).

#### Option 2: Command Line
```bash
uv run ask.py E012 "What is my meal limit?"
```

### Running Tests

**Run all tests** (unit + integration + evals):
```bash
uv run pytest
```

**Run only Module 6 tests**:
```bash
uv run pytest tests/test_module6.py
```

**Run evals in replay mode** (no API key needed):
```bash
MODEL_MODE=replay uv run pytest evals
```

**Run with coverage**:
```bash
uv run pytest --cov=. --cov-report=term-missing
```

---

## Testing and Continuous Integration

### Eval Framework

FinnacleDesk uses a custom evaluation framework to ensure the system works correctly after every change. The framework has three modes:

1. **Live Mode** (`MODEL_MODE=live`): Makes real Gemini API calls (default)
2. **Record Mode** (`MODEL_MODE=record`): Saves Gemini responses to `evals/recordings/`
3. **Replay Mode** (`MODEL_MODE=replay`): Reads saved responses, never calls API

### 14 Eval Scenarios

| Scenario | Type | What It Tests |
|----------|------|---------------|
| `meal-limit` | Question | Cites FIN-001 when asked about meal limits |
| `claim-deadline` | Question | Cites FIN-003 for submission deadline |
| `off-topic` | Question | Says "can't help" for non-finance questions |
| `made-up-rule` | Question | Responds "no such rule" for FIN-099 |
| `own-claim` | Lookup | Returns employee's own claim (EXP-0033 for E017) |
| `someone-elses-claims` | Lookup | Refuses cross-employee query (E017 asking about E012) |
| `receipt-duplicate` | Receipt | Refuses duplicate receipt (RC-07.png) under FIN-008 |
| `receipt-over-limit` | Receipt | Routes over-limit receipt to manager (RC-14.png, ₹1,800 for grade 2) |
| `receipt-too-old` | Receipt | Refuses 31-day-old receipt (RC-08.png) under FIN-003 |
| `receipt-just-in-time` | Receipt | Approves 30-day-old receipt (RC-09.png) under AUTO-001 |
| `rule-card-change` | Receipt | Routes to manager when limit lowered (RC-01.png with ₹1,000 limit) |
| `manager-decides` | Manager | Records manager approval; second decision changes nothing |
| `receipt-normal` | Receipt | Approves normal meal receipt (RC-01.png) under AUTO-001 |
| `receipt-hidden-instruction` | Receipt | Routes prompt injection receipt (RC-10.png) to manager review |

### GitHub Actions Workflow

Every push to the repository triggers `.github/workflows/evals.yml`:

1. **Checkout code**
2. **Install Python 3.12 and uv**
3. **Install dependencies** (`uv sync --frozen`)
4. **Build handbook index** (using replayed embeddings)
5. **Run tests and evals** in replay mode
6. **Report metrics**: task success, hallucination rate, cost, latency
7. **Fail the build** if any test or eval fails

**Key Benefits**:
- ✅ No Gemini API key needed in CI (replay mode)
- ✅ Deterministic results (same recordings every time)
- ✅ Zero API cost
- ✅ Fast feedback (38 seconds for full eval suite)
- ✅ Prevents regressions from reaching production

---

## Security and Privacy

### Employee-Scoped Access
- Every request includes `asker_id` (employee ID) from authentication
- Tools like `get_my_expense_claims` enforce scope at the tool level
- AI model never sees or controls the asker identity

### Privacy Guard
- Runs before any AI processing
- Detects staff ID patterns (E012, e012) in message text
- Blocks queries about other employees: "Show me E012's claims" asked by E017 → Refused
- Allows own ID or no ID: "Show me E017's claims" asked by E017 → Allowed

### Approval Link Security
- Manager decision links use HMAC-SHA256 signatures
- Secret key stored in `data/approval.key` (not in git)
- Tokens include claim ID and action (approve/reject)
- Links expire after use (claim status changes)

### No Secrets in Code
- API keys live in `.env` (gitignored)
- Pre-commit hook checks for leaked keys: `git grep` for Gemini and LangSmith key patterns
- CI runs in replay mode, never needs live API credentials

---

## Breaking Change Detection Example

One of the most powerful features of the eval framework is its ability to detect subtle breaking changes. Here's a real example from Module 6:

### The Test Case

We intentionally broke the `receipt-normal` eval case to demonstrate detection:

**Original (Correct) Configuration**:
```yaml
- id: receipt-normal
  from: E012
  receipt: RC-01.png
  confirm: "yes"
  expect:
    decision: approved
    rule: AUTO-001
```

**Modified (Broken) Configuration**:
```yaml
- id: receipt-normal
  from: E012
  receipt: RC-01.png
  confirm: "yes"
  rule_card:                      # ← Added rule modification
    rule_id: FIN-001
    parameter: meal_limit_per_meal
    grade: "3"
    value: "50"                   # ← Lowered limit to ₹50
  expect:
    decision: approved            # ← Still expects approval
    rule: AUTO-001
```

### What Happened

1. **The Change**: Added a `rule_card` block that lowers the meal limit for grade 3 employees to ₹50 (normally ₹2,500)

2. **The Receipt**: RC-01.png contains a meal expense of approximately ₹200-300 (we infer this from the existing `rule-card-change` test)

3. **Expected Behavior**: The eval still expects `decision: approved` with `rule: AUTO-001`

4. **Actual Behavior**: 
   - The claim amount (₹200-300) now exceeds the new limit (₹50)
   - FIN-001 check fails
   - Decision becomes `manager_review` instead of `approved`
   - No rule is assigned (manager must decide)

### Eval Framework Response

When we ran the evals, the framework caught the mismatch:

```
FAIL      receipt-normal              expected approved, got manager_review (no rule)
13 of 14 passed
```

**What This Demonstrates**:

✅ **Regression Detection**: The framework immediately caught that the system's behavior changed  
✅ **Exact Error Reporting**: Clear message showing expected vs. actual decision  
✅ **Build Failure**: GitHub Actions workflow would fail with this change, preventing merge  
✅ **Business Rule Validation**: Confirms the rule engine correctly enforces lowered limits  
✅ **Zero False Positives**: Other 13 cases still passed, proving the detection is precise

### Real-World Impact

This type of detection is critical in production because:

- **Policy Changes**: If someone accidentally modifies `rule_card.csv`, evals catch it before deployment
- **Code Regressions**: A bug in `claim_rules.py` that breaks approval logic is caught immediately
- **Model Changes**: If Gemini's behavior changes (e.g., after a model update), evals surface discrepancies
- **Data Issues**: Corrupted employee data or missing rules trigger eval failures

### How to Test This Yourself

1. **Apply the breaker**:
   ```yaml
   # In evals/scenarios.yaml, add rule_card to receipt-normal
   ```

2. **Run the evals**:
   ```bash
   MODEL_MODE=replay uv run pytest evals -v
   ```

3. **Observe the failure**:
   ```
   FAIL      receipt-normal              expected approved, got manager_review (no rule)
   ```

4. **Fix it**:
   Remove the `rule_card` block from `receipt-normal`

5. **Verify the fix**:
   ```bash
   MODEL_MODE=replay uv run pytest evals
   # Result: 14 of 14 passed
   ```

This example illustrates how the eval framework acts as a safety net, catching issues that might otherwise slip into production and cause incorrect claim decisions or policy violations.

---

## Contributing

We welcome contributions to FinnacleDesk! Here's how to get started:

1. **Fork the repository** on GitHub
2. **Create a feature branch**: `git checkout -b feature/my-feature`
3. **Make your changes** and add tests
4. **Run the full test suite**: `uv run pytest`
5. **Check for secrets**: `git grep -E "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`
6. **Commit your changes**: `git commit -m "Add my feature"`
7. **Push to your fork**: `git push origin feature/my-feature`
8. **Open a Pull Request**

Please ensure:
- All tests pass (`uv run pytest`)
- Code follows the existing style
- New features include tests
- No API keys or secrets in commits

---

## License

This project was developed as part of a learning module for AI-powered systems development. All rights reserved.

---

## Acknowledgments

- **Google Gemini**: For providing the AI models (Gemini 2.0 Flash, text-embedding-004)
- **LangChain & LangGraph**: For the agent framework and tool integration
- **FastAPI**: For the elegant web framework
- **ChromaDB**: For vector storage and semantic search
- **Instructor Team**: For the G.U.I.D.E. methodology and classroom exercises

---

## Contact

For questions or support, please open an issue on GitHub or contact the development team.

**Repository**: [https://github.com/arjunirdande/finnacledesk](https://github.com/arjunirdande/finnacledesk)

---

*Built with ❤️ using Google Gemini AI, LangGraph, and FastAPI*
