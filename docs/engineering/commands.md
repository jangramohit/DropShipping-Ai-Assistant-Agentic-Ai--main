---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
  - scripts/context
---

# Commands and verification status

Verification date: 2026-10-15. Available environment: Python 3.13.5, Node v24.7.0, npm 11.5.1. These are observed versions, not a tested compatibility range. Commands marked source-verified are supported by manifests/code but were not executed in this bootstrap.

| Purpose | Working directory and command | Status |
|---|---|---|
| Python installation | backend: `python3 -m venv venv`, then `venv/bin/python -m pip install -r requirements.txt` | Source-verified; existing environment reused, clean install not tested |
| Frontend installation | frontend: `npm ci` | Source-verified package/lock present; not rerun |
| API development | backend: `venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000` | Source-verified; uses local dotenv/default DB, not executed during bootstrap |
| Frontend development | frontend: `npm start` | Source-verified; see isolated setup in runbook |
| Backend tests | backend: `DATABASE_PATH=/tmp/dropflow-context-import.db MODEL_MODE=demo GROQ_API_KEY= venv/bin/python -m pytest -q` | Executed: 58 passed, two warnings; use unique temporary path for concurrent runs |
| Production frontend bundle | frontend: `npm run build` | Executed: compiled successfully; Node deprecation warning |
| Browser tests | frontend: `E2E_BASE_URL=http://localhost:3001 npm run test:e2e` | Source-verified; five scenarios; needs isolated demo services; not run during bootstrap |
| Browser runtime install | frontend: `npx playwright install chromium` | Source-verified setup command; downloads not run |
| CRA test runner | frontend: `CI=true npm test -- --watchAll=false` | Script exists; no frontend unit test files found, not a claimed passing gate |
| Context refresh | root: `python3 scripts/context/refresh-generated-context` | Regenerates static references; see bootstrap validation record |
| Context validation | root: `python3 scripts/context/validate-context` | Links, metadata, plans, adapters and selected boundary checks |
| Documentation drift | root: `python3 scripts/context/check-documentation-drift` | Read-only comparison of generated output to sources |
| Context tool tests | root: `python3 -m unittest discover -s scripts/context -p 'test_*.py'` | Fixtures verify meaningful failure cases |
| Context audit | root: `python3 scripts/context/validate-context --audit` | Validation + drift; human gardening still required |

No standalone formatting, linting or type-check command is configured. CRA build includes its existing checks; JavaScript has no TypeScript project. No database migration/seed/code-generation/deployment command is implemented: Store creates tables on startup and catalogue fixtures are Python constants. Do not run historical Alembic/app.worker/app.evaluate commands as though they exist. [Local runbook](../runbooks/local-development.md) covers setup and [testing](testing.md) describes safety/limits.
