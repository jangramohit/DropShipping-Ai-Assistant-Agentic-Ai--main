---
status: proposed
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
---

# Unselected future work

These are options from inspected gaps and the [historical roadmap](../implementation-plan.md), not promises or active implementation assignments. Product owner and priority are unknown.

| Candidate | Why it may matter | Decision/acceptance evidence needed |
|---|---|---|
| Authorized live Groq smoke check | Mocked validation does not establish current account/model access | Select an allowed synthetic brief, provider/key access and usage scope; record sanitized status/model, never key values |
| Public-service readiness | Current API has no auth/isolation/operational ownership | Confirm whether hosting is intended; define users/roles, data retention, auth/TLS and acceptance tests before implementation |
| Durable leased jobs/checkpoints | Serial worker scans and restart replay limit reliability/scale | Confirm workload and recovery target; test crash/replay fairness before replacing simple queue |
| Versioned storage migrations | Saved JSON shapes and SQL tables lack a migration ledger | Define supported old records, copy-based migration tests and rollback procedure |
| Independent supplier simulator | Historical roadmap wanted accept-then-timeout reconciliation | Confirm educational scope; implement separately durable synthetic ledger and idempotency tests without real purchases |
| Versioned evaluation suite | Historical 30-scenario/baseline report absent | Select measurable correctness/recovery cases and derive results from actual runs |
| Context/application CI | No CI workflow exists | Choose supported runtime/owner; run context audit/tests, pytest and frontend build without secrets |
| Worker/queue diagnostics | Health does not expose stuck worker | Add observable queue age/liveness/failure indicators with tests and no private payloads |

Real supplier/payment/carrier/ad integrations and restoring removed navigation require new product direction. Do not assume earlier roadmap priority still applies. Unknown documentation ownership, actual backup policy and credential revocation require operational follow-up, recorded in [debt](technical-debt.md).
