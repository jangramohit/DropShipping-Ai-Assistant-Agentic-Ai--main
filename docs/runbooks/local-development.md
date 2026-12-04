---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
---

# Local development

Prerequisites: Python/npm environments compatible with the observed [versions/commands](../engineering/commands.md). Installation commands are source-verified, not a fresh-install guarantee. Existing local dependencies were reused for bootstrap validation.

From backend/, create `venv` if absent and install requirements. Copy `.env.example` to `.env` only if no local configuration exists; do not overwrite it. Set MODEL_MODE=live plus server-side key/model for real inference, or MODEL_MODE=demo for explicit examples. Never put the provider key in a React variable. Run `venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000` with one process. From frontend/, run `npm ci` if needed and `npm start`. Visit http://localhost:3000; runtime API schema is http://127.0.0.1:8000/docs.

Default storage is backend/data/dropflow.db; DATABASE_PATH selects another file. Relative paths resolve from the backend process working directory. dotenv does not override existing environment variables. Health is configuration/status metadata, not an inference or worker probe.

For browser testing, use disposable services (source-verified recipe; not executed during bootstrap):

```sh
# Terminal 1, backend/. Use the printed path only for this test session.
context_e2e_dir=$(mktemp -d /tmp/dropflow-e2e.XXXXXX)
MODEL_MODE=demo GROQ_API_KEY= DATABASE_PATH="$context_e2e_dir/app.db" FRONTEND_ORIGIN=http://localhost:3001 venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

```sh
# Terminal 2, frontend/
PORT=3001 REACT_APP_API_URL=http://127.0.0.1:8001/api/v1 BROWSER=none npm start
```

```sh
# Terminal 3, frontend/; install Chromium only if unavailable.
npx playwright install chromium
E2E_BASE_URL=http://localhost:3001 npm run test:e2e
```

Stop only the processes you started, using Ctrl-C in their terminals. Keep test databases until debugging is done; never delete the normal DB as cleanup. Demo discovery still fetches public RSS and displays unavailable when the feed fails; no Groq call is made in demo. For safe backend testing use the disposable import path in [testing](../engineering/testing.md).
