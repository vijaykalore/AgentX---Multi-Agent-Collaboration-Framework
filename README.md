# AgentX – Multi-Agent Collaboration Framework

AgentX is an open-source framework for coordinated collaboration among specialized AI agents focused (initially) on legal domain analysis: contract review, case synthesis, and risk assessment. It is designed to be portfolio-quality: clean architecture, resilience, observability, and a minimal interactive UI.

<p align="left">
  <img src="https://img.shields.io/badge/Framework-FastAPI-009688?logo=fastapi" />
  <img src="https://img.shields.io/badge/Orchestration-Multi--Agent-blue" />
  <img src="https://img.shields.io/badge/LLM-Fallback%20Stub-orange" />
  <img src="https://img.shields.io/badge/License-MIT-green" />
</p>

## ✨ Highlights

- Real-time multi-agent orchestration (primary → conditional chained risk analysis)
- WebSocket live streaming of evolving task state to a lightweight UI
- Background & synchronous execution modes (POST /tasks?mode=background)
- Pluggable agent architecture (add new domain agents quickly)
- Memory persistence (JSON) + task history export + search endpoint
- Resilient: automatic local stub model when no OpenAI key is configured
- Observability: metrics endpoint, structured logging (optional), task history
- Configurable via environment variables (Pydantic Settings)
- Docker-ready + basic pytest suite

Roadmap extensions (see below) include LangGraph DAG workflows, semantic memory, authentication, and vector search.

## 🚀 Quick Start

1. Clone the repository:
```bash
git clone https://github.com/vijaykalore/AgentX---Multi-Agent-Collaboration-Framework.git
cd AgentX---Multi-Agent-Collaboration-Framework
```
2. (Optional) Create and activate a virtual environment.
3. Install dependencies:
```bash
pip install -r requirements.txt
```
4. Create a `.env` file:
```
OPENAI_API_KEY=your_real_key_here
```
If you leave it blank, the app will fall back to an internal stub model (no external calls).

### Run

```bash
python main.py
```

If port 8000 is busy the app auto-increments (8001, 8002, ...).

Navigate to: http://localhost:8000 (or the printed fallback port) for the interactive UI.

Interactive API docs: http://localhost:8000/docs

## 📡 Core API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | / | Minimal HTML UI + WebSocket bootstrap |
| POST | /tasks | Submit a task (mode=sync|background) |
| GET | /tasks | List tasks (in-memory + hydrated persisted) |
| GET | /tasks/{task_id} | Inspect task state & history |
| GET | /tasks/{task_id}/export | Export task JSON (optional history) |
| GET | /agents | List registered agents |
| GET | /logs/{task_id} | Convenience access to history list |
| GET | /metrics | Simple counters (submitted, completed, failed) |
| GET | /search?q=... | Search tasks + memory (substring) |
| WS | /ws | Live streaming of state updates |

## Usage Examples

### Submit a Task
Use a tool like curl, Postman, or Python requests to POST to `/tasks`.

Example with curl:
```bash
curl -X POST "http://localhost:8000/tasks" \
     -H "Content-Type: application/json" \
     -d '{
       "task_id": "task1",
       "input_data": {"query": "Analyze contract X for risks"},
       "metadata": {}
     }'
```

The orchestrator routes the task to the appropriate agent based on keywords (e.g., "contract" -> ContractReviewAgent).

### Get Task Status
```bash
curl "http://localhost:8000/tasks/task1"
```

### List Agents
```bash
curl "http://localhost:8000/agents"
```

### View Logs
```bash
curl "http://localhost:8000/logs/task1"
```

## Agents

- **ContractReviewAgent**: Reviews contracts for legal risks
- **CaseAnalysisAgent**: Analyzes legal cases
- **RiskAnalysisAgent**: Assesses risks in legal scenarios

Agents use OpenAI for reasoning and maintain memory for context.

## 🛡 Error Handling & Resilience

- Global exception handler returns a generic 500 plus internal message (not leaking stack traces to UI)
- Each agent wraps LLM calls; on failure it returns an error payload instead of raising
- Orchestrator marks task failed and preserves error text
- If no OpenAI key (or model init fails), a lightweight local stub model produces deterministic placeholder outputs for development

## 💻 Interactive Web UI

Navigate to `http://localhost:8000/`:

| Section | Purpose |
|---------|---------|
| Query Form | Submit new legal analysis tasks |
| Status | Immediate submission acknowledgment |
| Live Result | Real-time streaming of evolving agent state via WebSocket |
| All Tasks | Snapshot of all tasks with status & history length |

The UI auto-updates without manual refresh once a WebSocket connection is established.

## 🔐 Security & Production Notes

- Do NOT commit real API keys; `.env` is ignored.
- Add auth & rate limiting (e.g., FastAPI dependencies + Redis) before public deployment.
- Replace in-memory state & memory store with durable backend (PostgreSQL/Redis/Vector DB) for multi-instance scaling.
 - Review logging (PII stripping) if processing sensitive legal content.

## 🧪 Testing

Run the existing tests:
```bash
pytest -q
```

Add new tests under `tests/` (recommend: WebSocket event flow, agent error path, search indexing edge cases).

## 🐳 Docker

Build & run:
```bash
docker build -t agentx .
docker run -p 8000:8000 --env-file .env agentx
```

## ⚙️ Configuration Reference

| Variable | Default | Description |
|----------|---------|-------------|
| OPENAI_API_KEY | (unset) | Real key enables OpenAI via LangChain |
| ENABLE_STUB_IF_NO_KEY | true | Use deterministic local stub if key missing |
| LOG_LEVEL | INFO | Logging verbosity |
| PORT | 8000 | Base port to attempt |
| PORT_AUTO_INCREMENT | true | Increment port if in use |
| AUTO_DEMO_ENABLED | false | Enable background auto task generation |
| AUTO_DEMO_INTERVAL_SECONDS | 90 | Interval for auto demo batch |
| AUTO_DEMO_BATCH_SIZE | 1 | Tasks per batch |
| ENABLE_PERSISTENCE | true | Persist tasks + memory to JSON |
| PERSISTENCE_PATH | storage/agentx.db | Persistence file path |
| STRUCTURED_LOGGING | false | Output logs as JSON lines |

## 🧱 Project Structure
```
agentx/
  api/            # FastAPI app + routes & websocket
  agents/         # Agent definitions + manager
  orchestrator/   # Task orchestration & chaining
  memory/         # Memory store abstraction
  utils/          # WebSocket manager, persistence helpers
  models/         # Pydantic models
tests/            # Pytest suite
storage/          # JSON persistence file (git-ignored if desired)
```

## 🗺 Roadmap
- Formal LangGraph DAG rather than heuristic routing
- Semantic / vector memory + retrieval augmentation
- Authentication (API key / JWT) & rate limiting
- Retry and circuit-breaker wrappers for external LLM calls
- Rich UI (progress bars, diff view, streaming partial token output)
- Switch JSON persistence to SQLite / Postgres or Redis for scale
- Pluggable agent auto-discovery via entry points or module scanning

## 🤝 Contributing
PRs welcome! Please open an issue describing proposed changes before large refactors. For new agents, follow existing pattern in `agentx/agents/*` and update documentation.

## 📝 License
MIT – see `LICENSE`.

---
If you showcase or extend AgentX, feel free to reference the original repository. Build something awesome.