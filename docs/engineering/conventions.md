---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
  - frontend/src
---

# Observed engineering conventions

Backend feature code uses flat snake_case Python modules; Pydantic input/output models sit beside domain behavior. FastAPI handlers are mostly closures in create_app, with a feature APIRouter for voice. Store and mode are passed into factories/services; there is no dependency-injection framework. JSON documents are plain dictionaries, timestamps are UTC ISO strings, and IDs are normally UUIDs. Use Decimal for economics and explicit string serialization; rounding differs in performance calculations (recorded debt).

Routes return records directly. HTTPException errors use FastAPI's `detail`, and validation returns FastAPI's structured detail list. The historical `error.code/request_id` envelope is not implemented. Report/campaign/voice queues use QUEUED/RUNNING/SUCCEEDED/FAILED; legacy runs add policy/approval states. Domain-specific errors are sanitized before persistence. Creation handlers record an idempotency fingerprint with the object in one transaction.

Frontend filenames are PascalCase feature components with local hook state and feature-local API helpers. App.js routes via hashes; there is no global state container, client router or generated types. Saved artifact IDs, rather than browser storage, restore report/campaign views. CSS is layered: index.css, App.css, minimal.css, selling.css and bauhaus.css; LandingPage adds landing.css. Keep changes focused; formatting varies substantially and a wholesale reformat would obscure the existing work.

Tests use pytest functions/fixtures and TestClient, monkeypatch for providers, temporary SQLite and deterministic process_one calls. Browser scenarios use Playwright semantic locators and explicit sample mode. No code coverage threshold or formatter policy is configured.

Documentation: canonical current pages under docs/product, architecture, engineering and runbooks; plans have lifecycle metadata; generated files are machine-owned; old chronological notes are historical. Use repository-relative Markdown links for code evidence so context validation can catch deletions. Owner remains unknown unless an actual owner is identified. Comments should explain invariants and limitations, not invent rationale or repeat syntax.
