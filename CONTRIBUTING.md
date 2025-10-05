# Contributing to AgentX

Thank you for your interest in contributing! 🎉

## Development Setup
1. Fork the repo and clone your fork.
2. (Optional) Create a virtual environment.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a feature branch: `git checkout -b feature/your-feature`.

## Code Guidelines
- Keep functions small and purposeful.
- Prefer explicit over clever.
- Add or update tests for any user-facing behavior changes.
- Avoid introducing heavy dependencies without discussion.

## Tests
Run tests locally:
```bash
pytest -q
```
Add tests in the `tests/` directory.

## Commit Messages
Use conventional style when possible:
```
feat: add semantic memory layer
fix: handle websocket disconnect edge case
refactor: simplify orchestrator state transitions
```

## Pull Requests
- Ensure CI (if configured) passes.
- Update README / docs when adding new endpoints or config.
- Describe the motivation and approach clearly.

## Adding a New Agent
1. Create a file in `agentx/agents/` (e.g. `compliance_agent.py`).
2. Subclass `BaseAgent` and implement `run()`.
3. Register it in `agent_manager.py`.
4. Add documentation + example query.

## Reporting Issues
Include:
- Reproduction steps
- Expected vs actual behavior
- Environment (OS, Python version)
- Relevant logs / stack trace

## Roadmap Ideas (Open to PRs)
- LangGraph DAG workflow
- Vector / semantic memory
- Authentication & rate limiting
- Rich UI (progress + streaming tokens)

Happy hacking!
