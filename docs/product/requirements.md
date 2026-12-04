---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
  - frontend/src
---

# Requirements and observed acceptance evidence

These are reconstructed behavior contracts, not newly approved business specifications. “Implemented” means source and relevant tests were inspected; it does not mean live inference was exercised.

| Capability | Current implementation and acceptance evidence | Boundary / missing work |
|---|---|---|
| India discovery | [discovery.py](../../backend/app/discovery.py), [research tests](../../backend/tests/test_research.py): validated brief, 3–6 ideas, source-ID membership and retail-cap checks, saved queue/results/retry | Relevance and truth are not independently verified; demo ideas are fixed |
| Search context | [trends.py](../../backend/app/trends.py): dated India RSS snapshot, explicit empty/unavailable result, 600-second cache | General attention, not product sales; no regional measurement |
| Selling drafts | [selling.py](../../backend/app/selling.py), [selling tests](../../backend/tests/test_selling.py): exactly requested platforms, three stages, deterministic contribution, saved results | Claims remain human-reviewed; no ad account access |
| Customer Voice | [voice.py](../../backend/app/voice.py), [voice tests](../../backend/tests/test_voice.py): 3–100 unique reviews, CSV parsing, citation/count validation, repeat-safe launch handoff | No authenticity or semantic citation verification; no automatic PII removal |
| Launch planning | [launch.py](../../backend/app/launch.py), [launch tests](../../backend/tests/test_launch.py): nine relative deadlines, saved status/notes, task filters in UI | API accepts past dates although browser creation constrains dates; checklist is advisory |
| Persistence and retry | [main.py](../../backend/app/main.py), [store.py](../../backend/app/store.py): committed queued records, startup requeue of RUNNING | One process only; no lease, separate job service, migrations or graph checkpoints |
| Commerce simulation | [engine.py](../../backend/app/engine.py), [workflow tests](../../backend/tests/test_workflows.py): margin/variant gating, expiring version/hash approval, one order per run | Retained API, absent from navigation; no independent supplier ledger |
| Performance measurements | [performance.py](../../backend/app/performance.py), [tests](../../backend/tests/test_performance.py): manual dated snapshots, return-adjusted metrics, undefined ratios null | API retained; component not mounted; no ads integration |
| Responsive presentation | [browser tests](../../frontend/e2e/workflow.spec.js): saved report/campaign, launch/voice journeys and selected mobile width checks | Historical browser results are not fresh validation; no current frontend unit suites found |

Non-functional contracts supported in code: server-only provider key, sanitized provider errors, bounded schema repair, Decimal economics, transactional idempotency and local persistence. No measured availability/latency SLO, coverage threshold, access control, retention policy or deployment SLA exists.

Proposed capabilities and priority questions belong in [backlog](../plans/backlog.md). Verified weaknesses belong in [technical debt](../plans/technical-debt.md); the earlier USD/Gemini roadmap is historical.
