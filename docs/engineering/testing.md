---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/tests
  - frontend/e2e
  - scripts/context
---

# Testing and evidence

Backend tests are six files under [backend/tests](../../backend/tests). They combine pure calculations/validation, TestClient API calls, temporary SQLite persistence, restart recovery and concurrent duplicate approvals. Provider tests mock httpx or generate; RSS tests patch snapshot/network and use dated XML. Fixtures normally construct `create_app(tmp_path / 'test.db', mode='demo', worker=False)` and advance work through `app.state.process_one()`.

Important: importing app.main also creates its module-level app before fixtures run. Override DATABASE_PATH before pytest to avoid touching normal state; an empty GROQ_API_KEY prevents dotenv overriding it. A collision-free variant (source-verified shell recipe) is:

```sh
# From backend/; keep this temporary folder until diagnostic work is complete.
context_test_dir=$(mktemp -d /tmp/dropflow-tests.XXXXXX)
DATABASE_PATH="$context_test_dir/import.db" MODEL_MODE=demo GROQ_API_KEY= venv/bin/python -m pytest -q
```

Change-specific checks:

| Change | Required evidence |
|---|---|
| Money, approval, stock/expiry, idempotency | Focused domain/workflow tests including changed invariant and replay/conflict paths |
| Provider/schema/citations | Mock valid and invalid output, bounded repair, safe errors; real inference only as an explicitly scoped account check |
| Queue/persistence | Temporary-file round trip, failure/retry and restart behavior; no normal DB |
| UI/routing | Production build; relevant browser journey and mobile/focus behavior for changed flows |
| Context tooling | unittest fixtures, refresh, validate and drift; do not use context checks as proof of application behavior |
| Documentation only | Links/paths/metadata/drift and source inspection; application regression checks can establish a baseline without implying live validation |

Five [Playwright scenarios](../../frontend/e2e/workflow.spec.js) cover discovery → selling handoff, safe provider-error presentation, campaign persistence, launch updates and CSV voice → launch checks. [Configuration](../../frontend/playwright.config.js) uses one worker, 45-second test timeout, 1440×1080 default viewport, traces/screenshots on failure, and E2E_BASE_URL. It does not start servers. Use the [isolated service recipe](../runbooks/local-development.md) before tests. Demo discovery still contacts public RSS unless mocked, so tests are not entirely network-free by default.

No current frontend unit test files, deployed integration environment, 30-scenario evaluator, live account test or coverage threshold was found. Historical test counts describe earlier runs, not a standing guarantee. Bootstrap results are in the [completed plan](../plans/completed/repository-context-bootstrap.md).
