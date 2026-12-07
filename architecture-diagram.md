# FinnacleDesk System Architecture Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│                          FINNACLEDESK SYSTEM                                │
│                   AI-Powered Finance Help Desk                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │
        ┌─────────────────────────────┼─────────────────────────────┐
        │                             │                             │
        ▼                             ▼                             ▼
┌──────────────┐            ┌──────────────────┐          ┌─────────────────┐
│   Web UI     │            │  Manager Pages   │          │   CLI (ask.py)  │
│ (index.html) │            │ (approve/reject) │          │                 │
└──────┬───────┘            └────────┬─────────┘          └────────┬────────┘
       │                             │                             │
       │                             │                             │
       └─────────────────────────────┼─────────────────────────────┘
                                     │
                                     ▼
                        ┌────────────────────────┐
                        │   FastAPI Web Server   │
                        │      (main.py)         │
                        │                        │
                        │  • POST /api/chat      │
                        │  • /approve/*          │
                        │  • /reject/*           │
                        │  • Static files        │
                        └───────────┬────────────┘
                                    │
                                    ▼
                        ┌────────────────────────┐
                        │   Message Handler      │
                        │    (handler.py)        │
                        │                        │
                        │  Orchestrates:         │
                        │  • Employee auth       │
                        │  • Privacy guard       │
                        │  • Receipt flow        │
                        │  • AI agent            │
                        │  • Citation enrichment │
                        └───────────┬────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
        ▼                           ▼                           ▼
┌───────────────┐         ┌──────────────────┐       ┌──────────────────┐
│  Privacy      │         │  Receipt Flow    │       │   AI Agent       │
│  Guard        │         │  (receipt_flow)  │       │  (agent.py)      │
│  (guard.py)   │         │                  │       │                  │
│               │         │  1. Upload       │       │  LangGraph       │
│ Detects &     │         │  2. OCR Extract  │       │  State Machine   │
│ blocks staff  │         │  3. Confirm      │       │                  │
│ ID patterns   │         │  4. File claim   │       │  ┌────────────┐  │
│ (E012, e012)  │         │  5. Apply rules  │       │  │Model Step  │  │
│               │         │                  │       │  │  (Gemini)  │  │
│ "Show E012's  │         │  Receipt Reader  │       │  └─────┬──────┘  │
│  claims"      │         │  (Gemini Vision) │       │        │         │
│  by E017      │         │                  │       │        ▼         │
│  → REFUSED    │         └────────┬─────────┘       │  ┌────────────┐  │
└───────────────┘                  │                 │  │ Tool Step  │  │
                                   │                 │  │  (Execute) │  │
                                   │                 │  └─────┬──────┘  │
                                   │                 │        │         │
                                   │                 │        ▼         │
                                   │                 │   Loop until     │
                                   │                 │   answer or      │
                                   │                 │   4 AI calls     │
                                   │                 └────────┬─────────┘
                                   │                          │
                                   ▼                          │
                       ┌────────────────────────┐             │
                       │  Claim Decision        │             │
                       │  Engine                │             │
                       │  (claim_decision.py)   │             │
                       │                        │             │
                       │  Evaluates Rules:      │             │
                       │  ┌──────────────────┐  │             │
                       │  │ FIN-001: Meal    │  │             │
                       │  │ limit by grade   │  │             │
                       │  │ (₹500-₹2,500)    │  │             │
                       │  └──────────────────┘  │             │
                       │  ┌──────────────────┐  │             │
                       │  │ FIN-003: 30-day  │  │             │
                       │  │ deadline         │  │             │
                       │  └──────────────────┘  │             │
                       │  ┌──────────────────┐  │             │
                       │  │ FIN-008: No      │  │             │
                       │  │ duplicates       │  │             │
                       │  └──────────────────┘  │             │
                       │                        │             │
                       │  Decision:             │             │
                       │  • AUTO-001: Approved  │             │
                       │  • Manager review      │             │
                       │  • Refused             │             │
                       └───────────┬────────────┘             │
                                   │                          │
                                   │                          │
        ┌──────────────────────────┴──────────────────────────┴────────────┐
        │                                                                   │
        ▼                                                                   ▼
┌────────────────────────┐                                   ┌──────────────────────┐
│  MCP Tools Server      │                                   │  Gemini API          │
│  (mcp_runtime.py)      │                                   │  (gemini_client.py)  │
│                        │                                   │                      │
│  ┌──────────────────┐  │                                   │  Services:           │
│  │ handbook_search  │  │◄──────────────────────────────────┤  • Text gen          │
│  │                  │  │                                   │    (2.0 Flash)       │
│  │ RAG Search with  │  │                                   │  • Vision OCR        │
│  │ ChromaDB vector  │  │                                   │    (2.0 Flash        │
│  │ store            │  │                                   │     Thinking)        │
│  │                  │  │                                   │  • Embeddings        │
│  │ Returns top 3    │  │                                   │    (text-embedding   │
│  │ relevant rules   │  │                                   │     -004)            │
│  └──────────────────┘  │                                   │                      │
│                        │                                   │  Features:           │
│  ┌──────────────────┐  │                                   │  • Retry logic       │
│  │get_my_expense    │  │                                   │    (3 attempts)      │
│  │_claims           │  │                                   │  • Token tracking    │
│  │                  │  │                                   │  • Error handling    │
│  │ Returns only     │  │                                   └──────────────────────┘
│  │ asker's claims   │  │
│  │ from CSV         │  │
│  │                  │  │
│  │ Security:        │  │
│  │ ctx.request      │  │
│  │ _context.meta    │  │
│  │ .asker_id        │  │
│  └──────────────────┘  │
└───────────┬────────────┘
            │
            │
            ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                           DATA LAYER                                     │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────┐    │
│  │ SQLite DB      │  │ CSV Files      │  │ ChromaDB Vector Store  │    │
│  │ (claims.db)    │  │                │  │ (handbook_index/)      │    │
│  │                │  │ • employees    │  │                        │    │
│  │ Tables:        │  │   .csv         │  │ Finance handbook       │    │
│  │ • claims       │  │ • expense      │  │ rule embeddings        │    │
│  │   - claim_id   │  │   _claims.csv  │  │                        │    │
│  │   - employee   │  │ • rule_card    │  │ Semantic search for    │    │
│  │   - amount     │  │   .csv         │  │ policy questions       │    │
│  │   - status     │  │                │  │                        │    │
│  │   - decided_by │  │ Seed data &    │  │ Built by:              │    │
│  │                │  │ policy rules   │  │ build_index.py         │    │
│  │ • checks       │  │                │  │                        │    │
│  │   - rule_id    │  └────────────────┘  └────────────────────────┘    │
│  │   - passed     │                                                     │
│  │   - detail     │  ┌────────────────┐                                │
│  │                │  │ Approval Tokens│                                │
│  └────────────────┘  │ (approval.key) │                                │
│                      │                │                                │
│                      │ HMAC-SHA256    │                                │
│                      │ signed links   │                                │
│                      │ for manager    │                                │
│                      │ decisions      │                                │
│                      └────────────────┘                                │
└──────────────────────────────────────────────────────────────────────────┘


┌──────────────────────────────────────────────────────────────────────────┐
│                       TESTING & CI/CD LAYER                              │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │  Eval Framework (evals/)                                       │     │
│  │                                                                │     │
│  │  scenarios.yaml: 14 test cases                                 │     │
│  │  • Question answering (meal limits, deadlines, off-topic)      │     │
│  │  • Claim lookup (own claims, refused cross-employee)           │     │
│  │  • Receipt processing (normal, duplicate, over-limit, old)     │     │
│  │  • Manager decisions                                           │     │
│  │  • Security (hidden instructions, prompt injection)            │     │
│  │                                                                │     │
│  │  test_evals.py: Runner that judges expectations vs. results    │     │
│  │                                                                │     │
│  │  conftest.py: Metrics reporting                                │     │
│  │  • Task success: 14 of 14 passed                               │     │
│  │  • Hallucination rate: 0%                                      │     │
│  │  • Cost: $0.0090 (16 AI calls, 18,350 tokens)                 │     │
│  │  • Latency: 3.73s median                                       │     │
│  │                                                                │     │
│  │  recordings/: Saved Gemini responses                           │     │
│  │  • *.json files (hashed by request)                            │     │
│  │  • index/ (embedded handbook recordings)                       │     │
│  │  • Enables replay mode: no API key, deterministic results      │     │
│  └────────────────────────────────────────────────────────────────┘     │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │  GitHub Actions (.github/workflows/evals.yml)                  │     │
│  │                                                                │     │
│  │  Trigger: Every push to main                                   │     │
│  │                                                                │     │
│  │  Steps:                                                        │     │
│  │  1. Checkout code                                              │     │
│  │  2. Install Python 3.12 + uv                                   │     │
│  │  3. Install dependencies (uv sync --frozen)                    │     │
│  │  4. Build handbook index (replayed embeddings)                 │     │
│  │  5. Run all 62 tests (unit + integration + evals)              │     │
│  │  6. Report metrics and pass/fail                               │     │
│  │                                                                │     │
│  │  Environment:                                                  │     │
│  │  • MODEL_MODE=replay (no Gemini API calls)                     │     │
│  │  • No secrets needed in CI                                     │     │
│  │  • Fast feedback (~38 seconds)                                 │     │
│  │                                                                │     │
│  │  Result: ✅ or ❌ on commit                                     │     │
│  └────────────────────────────────────────────────────────────────┘     │
└──────────────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### Question Answering Flow

```
Employee asks: "What is my meal limit?"
        │
        ▼
┌───────────────────┐
│ FastAPI Handler   │
│ Authenticates     │
│ employee (E012)   │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│ Privacy Guard     │
│ No staff IDs      │
│ detected → Allow  │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│ AI Agent          │
│ LangGraph loop    │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐      ┌──────────────┐
│ handbook_search   │◄─────│ Gemini       │
│ tool called       │      │ Embeddings   │
│                   │      │ (query)      │
└────────┬──────────┘      └──────────────┘
         │
         │ Returns: FIN-001 (grade 3: ₹2,500)
         │
         ▼
┌───────────────────┐
│ Gemini 2.0 Flash  │
│ generates answer  │
│ citing FIN-001    │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│ Citation          │
│ Enrichment        │
│ • Extract FIN-001 │
│ • Match to source │
│ • Confidence:     │
│   "verified"      │
└────────┬──────────┘
         │
         ▼
"Your meal limit is ₹2,500 (Grade 3).
 Source: FIN-001 | Confidence: verified"
```

### Receipt Processing Flow

```
Employee uploads receipt photo (RC-01.png)
        │
        ▼
┌─────────────────────────┐
│ FastAPI /api/chat       │
│ Image attached          │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│ Receipt Flow Start      │
│ (receipt_flow.py)       │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐      ┌──────────────────┐
│ Receipt Reader          │◄─────│ Gemini Vision    │
│ OCR extraction          │      │ 2.0 Flash        │
│                         │      │ Thinking         │
└──────────┬──────────────┘      └──────────────────┘
           │
           │ Extracted: Vendor "Udupi Corner"
           │            Date "2026-11-09"
           │            Amount "₹250"
           │
           ▼
┌─────────────────────────┐
│ Show to employee:       │
│ "I see a receipt from   │
│  Udupi Corner for ₹250  │
│  on 2026-11-09.         │
│  Confirm to file?"      │
└──────────┬──────────────┘
           │
           │ Employee replies: "yes"
           │
           ▼
┌─────────────────────────┐
│ Create Claim            │
│ • Generate claim_id     │
│   (EXP-0035)            │
│ • Store in claims.db    │
│ • Status: pending       │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────────────────────┐
│ Claim Decision Engine                   │
│ (claim_decision.py)                     │
│                                         │
│ Evaluates 3 rules:                      │
│                                         │
│ ┌─────────────────────────────────┐    │
│ │ FIN-001: Meal Limit Check       │    │
│ │ Grade 3 limit: ₹2,500           │    │
│ │ Amount: ₹250                    │    │
│ │ ✓ PASS (250 ≤ 2,500)            │    │
│ └─────────────────────────────────┘    │
│                                         │
│ ┌─────────────────────────────────┐    │
│ │ FIN-003: 30-Day Deadline        │    │
│ │ Expense date: 2026-11-09        │    │
│ │ Today: 2026-12-09               │    │
│ │ Age: 30 days                    │    │
│ │ ✓ PASS (30 ≤ 30)                │    │
│ └─────────────────────────────────┘    │
│                                         │
│ ┌─────────────────────────────────┐    │
│ │ FIN-008: Duplicate Check        │    │
│ │ Hash: 4712b358...               │    │
│ │ ✓ PASS (not found in DB)        │    │
│ └─────────────────────────────────┘    │
│                                         │
│ All checks passed!                      │
│ Decision: approved                      │
│ Decided by: AUTO-001                    │
└──────────┬──────────────────────────────┘
           │
           ▼
┌─────────────────────────┐
│ Update claim in DB:     │
│ • status = approved     │
│ • decided_by = AUTO-001 │
│                         │
│ Store checks:           │
│ • FIN-001: passed       │
│ • FIN-003: passed       │
│ • FIN-008: passed       │
└──────────┬──────────────┘
           │
           ▼
"Your claim EXP-0035 has been approved!
 Amount: ₹250 | Status: Approved"
```

### Manager Review Flow

```
Over-limit receipt submitted (RC-14.png, ₹1,800)
        │
        ▼
┌─────────────────────────┐
│ Claim Decision Engine   │
│                         │
│ FIN-001 Check:          │
│ Grade 2 limit: ₹1,500   │
│ Amount: ₹1,800          │
│ ✗ FAIL (1,800 > 1,500)  │
│                         │
│ Decision: manager_review│
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐      ┌──────────────────┐
│ Approval Link Generator │      │ HMAC Signing     │
│ (approvals.py)          │◄─────│ (links.py)       │
│                         │      │                  │
│ Creates signed links:   │      │ Uses approval.key│
│ • /approve/{token}      │      │ Secret           │
│ • /reject/{token}       │      └──────────────────┘
└──────────┬──────────────┘
           │
           ▼
"Your claim EXP-0036 is under review.
 A manager will decide soon."

           │
           │ Email/notify manager with links
           │
           ▼
┌─────────────────────────┐
│ Manager clicks:         │
│ /approve/{token}        │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│ approvals.decide()      │
│ • Validates token       │
│ • Checks claim status   │
│ • Updates to approved   │
│ • decided_by: manager   │
└──────────┬──────────────┘
           │
           ▼
"Claim EXP-0036 approved by manager"
```

## Security Architecture

```
┌────────────────────────────────────────────────────────────┐
│                   SECURITY LAYERS                          │
└────────────────────────────────────────────────────────────┘

Layer 1: Authentication
┌────────────────────────────────────────────────┐
│ FastAPI Handler (main.py)                      │
│ • Validates employee_id from request           │
│ • Checks against data/employees.csv            │
│ • Sets asker context for downstream            │
└────────────────────────────────────────────────┘
                    │
                    ▼
Layer 2: Privacy Guard (Pre-AI)
┌────────────────────────────────────────────────┐
│ guard.py                                       │
│ • Regex: r'\b[Ee]\d{3,4}\b'                    │
│ • Detects staff IDs in message                 │
│ • Blocks cross-employee queries:               │
│   "Show E012's claims" by E017 → REFUSED       │
│ • Allows own ID or no ID                       │
│ • Runs BEFORE any AI call (zero cost)          │
└────────────────────────────────────────────────┘
                    │
                    ▼
Layer 3: Tool-Level Enforcement
┌────────────────────────────────────────────────┐
│ get_my_expense_claims tool                     │
│ • Reads asker_id from:                         │
│   ctx.request_context.meta.asker_id            │
│ • AI model NEVER sees or controls this         │
│ • Filters: claim['employee_id'] == asker_id    │
│ • Returns only matching claims                 │
└────────────────────────────────────────────────┘
                    │
                    ▼
Layer 4: Approval Link Security
┌────────────────────────────────────────────────┐
│ links.py (HMAC-SHA256)                         │
│ • Token = HMAC(claim_id + action, secret_key)  │
│ • Secret: data/approval.key (not in git)       │
│ • Validates signature before action            │
│ • Single-use: claim status changes after       │
└────────────────────────────────────────────────┘
                    │
                    ▼
Layer 5: Secret Management
┌────────────────────────────────────────────────┐
│ Environment Variables (.env)                   │
│ • GEMINI_API_KEY (gitignored)                  │
│ • Pre-commit hook checks for leaks:            │
│   git grep "AIza[0-9A-Za-z_-]{30}"             │
│   git grep "lsv2_[a-z]{2}_"                    │
│ • CI runs in replay mode (no key needed)       │
└────────────────────────────────────────────────┘
```

---

*This architecture was designed to demonstrate secure AI system development practices, including privacy enforcement, cost control, and regression detection through automated testing.*
