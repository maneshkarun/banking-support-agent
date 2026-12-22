# Agent instructions

## Stack and commands

- Python >=3.12,<3.15, uv, FastAPI, Pydantic v2, synchronous SQLAlchemy 2, Alembic, psycopg 3, PostgreSQL (ledger target; current default SQLite).
- LangChain/LangGraph, ChatOpenAI against local OpenAI-compatible Qwen; pytest; React 19/TypeScript/Vite frontend.
- Install: `uv sync`
- Run API: `uv run uvicorn app.main:app --reload`
- Migrate: `uv run alembic upgrade head`
- Generate migration: `uv run alembic revision --autogenerate -m "description"`
- Check schema: `uv run alembic current` and `uv run alembic check`
- Tests: `uv run pytest tests`
- Evals (planned command once suite exists): `uv run pytest evals` (Langfuse/Arize Phoenix integration pending).
- Frontend (from `frontend/`): `npm run dev`

## Non-negotiable invariants

- Money MUST use NUMERIC(18,2) / Python Decimal — never float.
- Balance changes MUST be immutable two-party double-entry transfers (`transfers` + `ledger_entries`) with ordered row locking (`SELECT ... FOR UPDATE` ascending by account_id) and `idempotency_key` enforcement.
- `customer_id` MUST come from authenticated request/LangGraph runtime config — NEVER from LLM tool arguments. Scope account access to that identity.
- No unsolicited refactors outside the active ticket scope.

## Token discipline

- In new sessions, read `docs/ARCHITECTURE.md` before exploring.
- During code reviews, inspect `git diff` only unless a called symbol's signature is unclear.

## Definition of Done

- Run relevant pytest suites.
- Update `docs/ARCHITECTURE.md` or `docs/DECISIONS.md` by 1–3 lines ONLY if routes, DB tables, graph nodes, or core invariants changed.

## Pointers

- `docs/ARCHITECTURE.md` — current system map.
- `docs/DECISIONS.md` — architectural decisions and invariants.
- `docs/AUDIT_DAY1.md` — prioritized baseline findings.
- `FRICTION_LOG.md` — real framework friction.
