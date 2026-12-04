---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
  - docs
---

# Verified debt and uncertainties

Priorities below are audit suggestions, not an approved schedule. None blocks this documentation bootstrap. “Public use blocker” means a future public service needs resolution first.

| ID / priority | Description and evidence | Impact / risk | Suggested remediation / scope |
|---|---|---|---|
| D01 High, public use blocker | No auth/roles/tenant keys in [routes](../../backend/app/main.py), [voice](../../backend/app/voice.py), [store](../../backend/app/store.py) | Anyone reaching API can read/mutate all data | Keep loopback; design authentication/isolation before public hosting |
| D02 High, investigation | `git ls-files` includes frontend/.env; historical plan records an exposed credential, revocation unknown; values not inspected | Ignore rules do not protect already tracked data; possible historical exposure not confirmed in this audit | Redacting secret scan/account review, rotate if needed, separately review untracking/history actions; never paste values |
| D03 Medium | Single strict-priority worker scans JSON tables; unhandled DB/loop errors can end task; health is static metadata in main.py | Queue starvation/stalls can be invisible; repeated inference after crash | Test worker-failure visibility; consider fairness/leases only with chosen reliability requirements |
| D04 Medium | Store CREATE IF NOT EXISTS, JSON documents; no migrations/checkpointer | Compatibility/rollback uncertain for future record changes | Version records/schema and prove migration on copies before changing storage |
| D05 Medium | Voice stores original reviews, discards inference metadata; no retention/deletion controls | Privacy retention and auditability gaps | Define retention and metadata policy; keep synthetic test inputs; avoid implying automatic anonymization |
| D06 Medium | `app = create_app()` executes on import | Test/tool imports can initialize normal DB before fixtures | Override DATABASE_PATH for tests; static docs generator avoids imports; consider separate app construction when selected |
| D07 Medium | Legacy run request keys unprefixed while other features use `research:`, `voice:`, etc. in shared requests | Deliberately overlapping caller keys can collide across domains | Namespace all creation keys with backward-compatible handling and collision tests |
| D08 Low, simulation only | Scenario injection route has no mode guard | Historical “demo-only” restriction is not enforced, even with live inference | Decide intended API contract; no real commerce occurs; add guard/test only after scope decision |
| D09 Low | launch_date API accepts any valid date; browser requires today/future | API-created past plans differ from browser restrictions | Decide whether backdated plans are valid, align validation/UI and test |
| D10 Low | domain.money uses HALF_UP; performance.rounded uses Decimal default rounding | Half-cent boundary results can differ across features | Choose explicit policy with business examples and focused rounding tests |
| D11 Medium, validation gap | Mocked provider tests, no fresh clean install/browser run/live provider/restore in bootstrap; pinned direct Python deps not full transitive lock | Local success does not prove full reproducibility or operational recovery | Run selected isolated checks in controlled environment; record evidence and warnings |
| D12 Low | main.py coordinates most domains; frontend API helpers duplicated | Cross-feature contracts can diverge | Prefer focused changes; extract shared behavior only when a concrete task warrants it |

Documentation contradictions resolved by status/routing, not code changes: old USD/Gemini/demo-default/separate-worker/SQLAlchemy/checkpointer claims are historical; performance/catalogue are not visible navigation; Product lab removed from README example. The old error envelope/request-ID design is not implemented; actual API uses FastAPI detail.

Open decisions: owner/team, next product priority, public deployment intent, backup location/retention/recovery target, credential revocation status and live model account availability. No current approved ADR answers these. The working tree contains extensive pre-existing untracked product work; preserving it is essential for reproducible handoff.
