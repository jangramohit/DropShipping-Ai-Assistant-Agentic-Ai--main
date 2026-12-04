---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
  - frontend/src
---

# Troubleshooting

| Symptom | Inspect and act | Recovery evidence |
|---|---|---|
| Frontend cannot reach API | Check intended process/port, browser network status, build-time REACT_APP_API_URL and exact FRONTEND_ORIGIN; restart frontend after env changes | Health accessible at intended API URL; saved list request succeeds |
| Live request rejected / safe unavailable message | Check health mode and llm_configured; inspect server config privately without printing key. Confirm key/model access in provider account | A specifically authorized successful live request is proof; mocked tests are not |
| Invalid model response | Inspect saved sanitized error; citation/budget/platform validation may have rejected output after parsing. Use retry only on FAILED | New saved successful result passes feature validators; never fabricate replacement evidence |
| RSS unavailable/empty | Inspect /trends status, timestamps and source; failures cached for ten minutes; retry after cache expires | New available snapshot, or explicit unavailable hypothesis output; do not invent signals |
| QUEUED/RUNNING stuck | Ensure one backend, inspect terminal error and DB path; queue priority may delay later domains. Health alone cannot prove worker is alive | Stop/restart owned service once; RUNNING should requeue and progress. Repeat provider calls may incur cost in live mode |
| database locked | Check duplicate service processes and long transactions; stop only duplicate processes you own; inspect filesystem access | Single service progresses; do not remove WAL files or delete data |
| Approval returns 409 | Read latest run; expired/changed proposal requires new hash/version; repeated conflicting decision is rejected | Review current proposal; do not blindly replay old approval |
| Unfinished old run cannot retry | legacy_input marks pre-india-v2 input | Create a new INR run with reviewed inputs; keep old record's currency |
| Voice CSV rejected | Require `review` column, matching row shape, valid quoting, 3–100 unique nonempty trimmed reviews, per-review/payload limits | Synthetic CSV passes parser test; do not log actual uploaded text |
| Old Performance bookmark opens launch | Intentional alias; measurements API remains but component is not mounted | Use current launch UI; discuss new product scope before restoring old navigation |

Reproduce using synthetic inputs and temporary databases. Record unexplained behavior and exact failing command in an active plan; retain safe artifacts without secrets/customer data.
