# SHEA — Self-Healing Enterprise Agent

> **ET AI Hackathon 2026 — Problem Statement 2: Agentic AI for Autonomous Enterprise Workflows**

SHEA is a 9-agent autonomous system that executes an enterprise hiring pipeline, detects performance failures in real-time, and self-corrects without human intervention.

---

## The Self-Healing Loop

```
Execute → Evaluate → Detect Failure → Diagnose → Generate Fix → Re-Execute
```

When outreach fails (3-7% response rate), the Critic Agent catches it, the Diagnosis Agent identifies the root cause, the Strategy Agent generates a fix, and the system re-executes with a new strategy and channel — achieving 22-35% response rates autonomously.

---

## Key Features

- **9 Specialized Agents**: Retrieval, Decision, Compliance, Execution, Critic, Diagnosis, Strategy, Verification, Memory
- **Compliance-as-Code**: Built-in EEOC, bias, and professional standards review on every outreach
- **Multi-Channel Escalation**: Automatic Email → LinkedIn → Referral escalation on failure
- **Autonomous Healing**: Detects low response rates and self-corrects content and channel
- **Agentic Memory**: ChromaDB vector store for long-term learning from past failures
- **Real-Time Dashboard**: WebSocket-powered UI with live event streaming and audit trail
- **Enterprise Analytics**: Aggregate metrics across all pipeline runs via `/analytics` endpoint
- **Full Auditability**: Every decision timestamped with structured JSON data

---

## Architecture

```
Match → Score → Comply → Execute → Review → [Fail? → Diagnose → Fix → Heal] → Verify → Learn
```

9 agents coordinated by a state-machine Orchestrator. Each agent uses Groq LLaMA 3 for reasoning, with deterministic guardrails enforcing metric thresholds.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full technical breakdown.

---

## Impact

- **+400-700% conversion improvement** via autonomous strategy shifts
- **$270,000+ estimated annual savings** per hiring department
- **99.9% reduction** in failure correction time (days → seconds)
- **100% automated compliance** review on every outreach

See [IMPACT_MODEL.md](IMPACT_MODEL.md) for full quantification.

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, FastAPI, async architecture |
| LLM | Groq API (LLaMA 3 8B/70B) |
| Vector DB | ChromaDB + SentenceTransformer |
| Real-time | WebSocket (live event streaming) |
| Frontend | Next.js 16, TailwindCSS, Lucide React |
| Environment | uv (Python package manager) |

---

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- [Groq API Key](https://console.groq.com/)

### Backend

```bash
cd backend
echo "GROQ_API_KEY=your_key_here" > .env
uv sync
uv run uvicorn main:app --port 8000 --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000** and click **Run Pipeline**.

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/start-workflow` | POST | Start a new hiring pipeline (accepts optional `job_description` in body) |
| `/status/{id}` | GET | Check workflow status |
| `/logs/{id}` | GET | Get all workflow events |
| `/metrics/{id}` | GET | Get before/after performance metrics |
| `/audit/{id}` | GET | Get structured audit trail |
| `/analytics` | GET | Aggregate stats across all runs |
| `/ws` | WebSocket | Real-time event stream |

---

## Project Structure

```
SHEA/
├── backend/
│   ├── agents/
│   │   ├── orchestrator.py    # State machine + self-healing loop
│   │   ├── retrieval.py       # Semantic candidate matching (10+ profiles)
│   │   ├── decision.py        # Candidate scoring with normalization
│   │   ├── compliance.py      # EEOC/bias review on scoring and outreach
│   │   ├── execution.py       # Multi-channel outreach (Email/LinkedIn/Referral)
│   │   ├── critic.py          # Output evaluation against thresholds
│   │   ├── diagnosis.py       # Root-cause analysis with memory context
│   │   ├── strategy.py        # Fix generation
│   │   └── memory.py          # ChromaDB vector interface
│   ├── api/routes.py          # REST + analytics endpoints
│   ├── memory/
│   │   ├── redis_client.py    # Short-term state
│   │   └── vector_db.py       # ChromaDB long-term memory
│   ├── utils/
│   │   ├── llm.py             # Groq client with retry logic
│   │   └── ws_manager.py      # WebSocket connection manager
│   └── main.py                # FastAPI entry point
├── frontend/
│   └── src/
│       ├── app/page.tsx        # Main dashboard
│       ├── components/         # 8 UI components
│       └── hooks/useWebSocket.ts
├── ARCHITECTURE.md             # System architecture (9 agents, lifecycle)
├── IMPACT_MODEL.md             # Quantified business impact
└── README.md                   # This file
```
