---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
---

# Deployment boundary and local release

No production host, deployment manifest, container setup, automated pipeline or TLS/auth proxy is specified. The supported operating assumption is one local operator and one API process per SQLite file. Do not use multiple uvicorn workers or expose the API publicly on the strength of a successful build.

To prepare a local release: inspect the intended diff and relevant plan; run backend tests on a disposable database, frontend build, and applicable browser journeys; set the API URL at frontend build time; stop the local API before replacing code or restoring data; preserve a consistent database backup before any storage change. Restart the single process and inspect health plus a permitted saved record. Local source assets are frontend/build and the Python service; no actual upload/deploy command exists.

Rollback: use the previous reviewed code artifact together with a compatible saved database, retaining the current file for diagnosis. No versioned migration/downgrade system exists, so rolling code back after a schema/document change is not automatically safe. Prove compatibility on a copy first; do not reset the working tree or overwrite live records as a release shortcut. See [incident/recovery](incident-response.md).

Before a future public release, choose authentication/isolation, TLS hosting, durable worker/backup policy, retention and operational ownership in a dedicated execution plan. These are open design decisions, not already implemented infrastructure.
