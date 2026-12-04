---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
---

# Observability and diagnosis

Current signals: Uvicorn console/access logs; persisted status/error on queued objects; UTC timestamps; legacy run events with sequence/title/detail/kind; simulated order events; research source status/retrieval time; provider/model/token usage on successful discovery, campaigns and live legacy research. Voice discards provider metadata. Do not infer monetary cost from token counts without verified rates.

`GET /api/v1/health` (also `/`) returns status, mode, provider/model, key-present boolean, commerce/dataset/currency/country. It does **not** test a database query, provider reachability or worker liveness. A healthy HTTP response with stuck QUEUED records is possible. Query saved object status and inspect the local process output to distinguish service availability from task progress.

No dedicated logging configuration, metrics, tracing, correlation/request IDs, external error reporting, dashboards, alerts or tamper-resistant audit sink was found. Avoid describing legacy events as identity audit logs. Failure details are intentionally sanitized for UI; investigate with synthetic reproduction and tests rather than printing provider payloads.

[Troubleshooting](../runbooks/troubleshooting.md) covers symptoms. A worker heartbeat plus queue age/failure metrics is proposed in [backlog](../plans/backlog.md); no SLO is currently defined.
