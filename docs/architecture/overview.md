---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
---

# Current architecture

One React 19 application built with react-scripts 5 calls a FastAPI application over JSON HTTP. Python uses Pydantic 2 schemas, httpx for Groq/RSS, python-dotenv for server configuration and stdlib sqlite3 for persistence. [Manifests and imports](../generated/dependency-graph.md) are generated from this checkout.

The entry `backend/main.py` re-exports the module-level app in [app/main.py](../../backend/app/main.py). `create_app` constructs Store and Engine, registers routes/CORS, and starts one asyncio lifespan task. That task runs blocking processing via `asyncio.to_thread`, one item at a time, with a 0.3-second sleep. There is no external job broker or separate worker process.

Current discovery, campaign and voice flows call feature services directly. LangGraph is used only by the retained catalogue-run research → source → propose pipeline. Its graph is compiled without a checkpointer. SQLite saved JSON documents own durable queue, result, approval and order state; graph internals are not persisted.

[Store](../../backend/app/store.py) creates nine tables on initialization, enables WAL, and uses BEGIN IMMEDIATE with a 15-second connection timeout even for reads. Most tables contain id/body JSON; orders adds unique run_id; requests/events store idempotency fingerprints. No SQLAlchemy, Alembic, foreign-key relationships or migration version ledger is present. See [schema](../generated/database-schema.md).

The frontend uses manual hash routes, feature-local React hooks, fetch and polling; no router library, shared state store or generated API client was found. CSS layers preserve existing styles with the current Bauhaus theme imported last in App.js. No Node backend is needed for a static production bundle.

Deployment is presently local: API on loopback, one process per database, frontend dev server or locally served bundle. No CI/CD workflow, container manifest, hosting target, auth gateway or production monitoring was found. [Deployment runbook](../runbooks/deployment.md) records the boundary.

Trade-offs observed in code: small, inspectable local state and simple restart behavior; whole-table JSON scans and serial queue priority constrain scale; long model calls delay later work; no worker health monitor; browser reload restores saved artifacts, not arbitrary unsaved form state. Original selection rationale is only partly captured in the historical roadmap, so no retrospective accepted ADR is fabricated.
