# SHEA — Architecture Document

> **ET AI Hackathon 2026 — Problem Statement 2: Agentic AI for Autonomous Enterprise Workflows**

---

## System Overview

SHEA (Self-Healing Enterprise Agent) is a **9-agent autonomous system** that executes an enterprise hiring pipeline, detects performance failures in real-time, and self-corrects without human intervention — while maintaining a complete audit trail and enforcing regulatory compliance at every step.

---

## Agent Roster

| # | Agent | Responsibility | LLM-Powered |
|---|-------|----------------|:-----------:|
| 1 | **Orchestrator** | State machine, workflow control, audit trail, WebSocket streaming | No |
| 2 | **Retrieval** | Semantic candidate matching from a pool of 10+ diverse profiles | Yes |
| 3 | **Decision** | Scores candidates 0-100 against job description with normalization | Yes |
| 4 | **Compliance** | EEOC, bias, and professional standards review on scoring and outreach | Yes |
| 5 | **Execution** | Multi-channel outreach: Email, LinkedIn, Referral — content per channel | Yes |
| 6 | **Critic** | Evaluates execution metrics against success thresholds | Yes |
| 7 | **Diagnosis** | Root-cause analysis with memory context from past failures | Yes |
| 8 | **Strategy** | Generates corrective fix and new approach for re-execution | Yes |
| 9 | **Memory** | Stores and retrieves past cases via ChromaDB vector search | No |

---

## Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR                                 │
│   State Machine · Audit Trail · WebSocket Logs · Compliance Gates    │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌───────────┐   ┌───────────┐   ┌────────────┐   ┌───────────┐      │
│  │ RETRIEVAL │──>│ DECISION  │──>│ COMPLIANCE │──>│ EXECUTION │──┐   │
│  │   Agent   │   │   Agent   │   │   Agent    │   │   Agent   │  │   │
│  └───────────┘   └───────────┘   └────────────┘   └───────────┘  │   │
│  Semantic match   Score & rank   EEOC/bias gate    Multi-channel │   │
│  via LLM          candidates     on scores+email   Email/LI/Ref  │   │
│                                                                  │   │
│                                                    ┌──────────┐  │   │
│                                                    │  CRITIC  │<─┘   │
│                                                    │  Agent   │      │
│                                                    └────┬─────┘      │
│                                                         │            │
│                              ┌──────────────────────────┤            │
│                         FAIL?│                     PASS?│            │
│                    ┌─────────▼──┐              ┌────────▼────┐       │
│                    │ DIAGNOSIS  │              │VERIFICATION │       │
│                    │   Agent    │              │   (check)   │       │
│                    └─────┬──────┘              └──────┬──────┘       │
│                          │                           │               │
│                    ┌─────▼──────┐              ┌─────▼──────┐        │
│                    │  STRATEGY  │              │   MEMORY   │        │
│                    │   Agent    │              │   (store)  │        │
│                    └─────┬──────┘              └────────────┘        │
│                          │                                           │
│                          └──> Re-Execute with new strategy ──>       │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

---

## The Autonomous Lifecycle

The pipeline runs through **5 phases**:

| Phase | Name | Agents Involved | Purpose |
|-------|------|-----------------|---------|
| 1 | **Intelligence** | Retrieval, Decision | Semantic matching and qualitative scoring of candidates |
| 2 | **Governance** | Compliance | Review scoring fairness and outreach content for bias/EEOC |
| 3 | **Action & Healing** | Execution, Critic, Diagnosis, Strategy | Send outreach; if metrics fail, diagnose and self-correct |
| 4 | **Validation** | Verification | Post-success checks to confirm metrics meet enterprise bars |
| 5 | **Evolution** | Memory | Store the full case (failure + fix) for future reference |

---

## Multi-Channel Escalation

When initial outreach fails to meet conversion thresholds, the system automatically escalates:

| Attempt | Channel | Strategy |
|---------|---------|----------|
| 1 | Email | Standard professional outreach |
| 2 | LinkedIn | Personalized InMail referencing candidate profile |
| 3+ | Referral | Warm introduction via mutual connection |

Each channel uses a different LLM prompt tuned for that medium.

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend | Python / FastAPI | Async API server |
| LLM | Groq API (LLaMA 3 8B/70B) | Agent reasoning and content generation |
| Vector DB | ChromaDB + SentenceTransformer | Long-term agentic memory |
| Real-time | WebSocket | Live event streaming to frontend |
| Frontend | Next.js 16 + TailwindCSS | Dashboard UI |
| Icons | Lucide React | Professional iconography |
| Environment | uv | Python dependency management |

---

## Error Handling

- **LLM failures**: Retry logic (2 attempts) with fallback to deterministic defaults
- **Agent failures**: Try-catch in orchestrator with error state logging
- **WebSocket failures**: Auto-reconnect with 2s retry on frontend
- **Pipeline failures**: Maximum 3 healing attempts, then graceful exit with full audit
- **Deterministic guardrails**: Response rate and scoring thresholds enforce correct behavior even if the LLM returns unexpected values

---

## Auditability

Every agent decision is tracked with:
- **Timestamp** (UTC ISO 8601)
- **Agent name** (step identifier)
- **Status** (info / success / failure / warning)
- **Message** (human-readable description)
- **Data payload** (structured JSON with metrics, email content, reasoning)
- **Structured audit trail** exposed via `/audit/{workflow_id}` endpoint
