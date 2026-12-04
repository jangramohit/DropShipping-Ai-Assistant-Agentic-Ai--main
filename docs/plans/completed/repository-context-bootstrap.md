---
status: completed
owner: unknown
created: 2026-10-15
last_updated: 2026-10-15
related_areas:
  - docs
  - scripts/context
---

# Repository context bootstrap

## Objective
Make the working DropFlow repository sufficient for an agent to understand, validate and resume work without conversation history.

## Background
Standalone context request; no separate product implementation requested. Meaningful implementation exists, much of it untracked. Preserve all pre-existing work.

## Current Behaviour
React 19/CRA frontend, FastAPI API, SQLite JSON records, one in-process worker, Groq inference and public India RSS. Legacy LangGraph commerce simulation remains reachable through the API. Three existing docs mix roadmap proposals with chronological implementation notes. No agent entry point, context scripts, migrations, CI or deployment manifest was found.

## Desired Behaviour
Concise canonical entry points, evidence-based product/architecture/operational references, generated inventories, executable context checks and honest validation history.

## Scope
Documentation, thin agent adapters and dependency-free context tooling only.

## Out of Scope
Product changes, dependency upgrades, remote publishing, live inference, customer data inspection, deployment, database mutation and history rewriting.

## Relevant Context
- [Current code](../../../backend/app/main.py), [frontend shell](../../../frontend/src/App.js), [tests](../../../backend/tests).
- [Existing roadmap](../../implementation-plan.md), [chronological status](../../implementation-status.md), [research](../../dropshipping-orchestrator-research.md).

## Constraints
Do not overwrite uncommitted changes. Do not read or reproduce secret values. Importing app.main creates a database, so context generation must use static analysis. Tests need an explicit disposable DATABASE_PATH even when fixtures use temporary files.

## Assumptions
This checkout is the intended project. Local single-user scope is evidenced in README and application lifespan comments. No new product priorities are inferred from historical milestones.

## Open Questions
Who owns the documentation? Is public deployment intended? Are earlier credentials revoked? Live provider access and operational backup procedures have not been verified.

## Proposed Approach
Audit code/tests/config/history; retain historical docs with explicit status; document current boundaries; generate static references; validate links/metadata/plans/drift; record checks and complete handoff.

## Milestones
- [x] Inspect product, routes, storage, schemas, worker, UI, tests, configuration and history.
- [x] Add canonical documentation and adapters.
- [x] Add static context generation and validation.
- [x] Run checks, record limits and complete handoff.

## Progress Log
### 2026-10-15
- Inspected all backend modules, frontend entry/routing and feature data flows, six backend test files, five browser scenarios, manifests, env example and three existing docs.
- No existing AGENTS/CLAUDE/Copilot/Cursor rules, migration framework, CI workflows or deployment manifests found.
- git status shows extensive pre-existing modified/untracked application work. Saved initial status and hashes outside the repository for preservation checks.
- Recent commits say “Daily contribution”; activity helper scripts generate dated artifacts. These are not evidence of product decisions or completed issues.
- Started backend pytest with disposable import DB and empty provider key; started frontend production build.
- Backend completed: 58 passed, two warnings. Frontend production build compiled successfully with a Node deprecation warning.
- Added product/architecture/engineering/runbooks, a routed index, nested instructions, thin adapters and four generated static inventories. Preserved original historical text with classification banners.
- Initial tooling run: six regression tests passed; validation correctly reported links to the not-yet-moved completion plan and a placeholder path false positive. Excluded angle-bracket placeholders and added malformed-frontmatter/ADR/adapter fixtures.
- Compared baseline hashes: no inspected application, test or dependency file changed. Only README and the three original docs were edited in the captured baseline; frontend README received a separate routing preface.
- Seven final tooling regression tests pass. Generated API inventory matches all 28 runtime OpenAPI operations in an isolated temporary database with no lifespan worker or provider calls.
- Drift check also passes when invoked from /private/tmp, confirming scripts resolve repository paths independently of the caller's working directory.
- Historical document body hash checks pass: banners preserve the original text verbatim. Final completion move resolves the intentional pending completion links.

## Decisions
### Canonical documentation
- Choice: Add a routed context tree and preserve older documents in place with historical banners.
- Reason: Existing roadmap rationale is useful but conflicts with current behavior.
- Alternatives: Replacing the old material would erase useful history.
- Consequences: Agents must use docs/index.md to distinguish current and historical sources.
### Static generation
- Choice: Python standard library AST/text inspection, with no application imports.
- Reason: Avoid runtime data writes, secrets, network calls and extra dependencies.
- Alternatives: Live OpenAPI imports have database initialization side effects.
- Consequences: Generated API inventory is not a full OpenAPI contract; live /docs remains the schema reference.

## Files Changed
- Added root AGENTS.md and scoped backend/frontend AGENTS.md; CLAUDE.md and .github/copilot-instructions.md are thin adapters.
- Added docs/index.md; five product documents; seven architecture documents; eight engineering documents; four runbooks; plan protocol/active-work index/backlog/debt and this completed plan. The index maps each document's status and scope.
- Added docs/generated/README.md plus generated API, schema, environment and dependency references.
- Added scripts/context/README.md, context_os.py, three command wrappers and test_context.py; no extra dependencies or CI/deployment changes.
- Updated root README navigation, obsolete Product lab guidance, safe pytest command and current-scope links; added a project-specific preface to frontend README.
- Added historical metadata/banners to the three existing docs without changing their original bodies. All pre-existing application implementation, tests, manifests, unrelated artifacts and working tree changes retained.

## Validation
Executed on 2026-10-15 with Python 3.13.5, Node v24.7.0 and npm 11.5.1:

| Command / check | Result |
|---|---|
| backend: `DATABASE_PATH=/tmp/dropflow-context-import.db MODEL_MODE=demo GROQ_API_KEY= venv/bin/python -m pytest -q` | 58 passed in 1.22s; AnyIO BlockingPortal deprecation and Pydantic Ad.copy shadowing warnings |
| frontend: `npm run build` | Compiled successfully; Node fs.F_OK deprecation warning |
| root: `python3 scripts/context/refresh-generated-context` | Four static references written; no app import, network or runtime DB access |
| root: `python3 -m unittest discover -s scripts/context -p 'test_*.py'` | Seven passed; deterministic generation and source-drift tests use disposable input copies |
| root: `python3 scripts/context/validate-context --audit` | Final links/anchors/paths/frontmatter/plans/adapters/boundaries and generated comparison pass |
| root: `python3 scripts/context/check-documentation-drift` | Pass; also invoked successfully by absolute path from /private/tmp |
| Isolated OpenAPI comparison via backend/venv/bin/python heredoc | Generated method/path pairs exactly match 28 runtime operations; temporary DB, demo mode, empty key, no worker started |
| SHA-256 comparison to pre-edit baseline | Captured code/tests/manifests unchanged; historical bodies byte-for-byte preserved beneath added banners |
| `git diff --check` and explicit added-file whitespace inspection | Pass; final working tree retains pre-existing modified/untracked application files |

Initial validator run failed for expected links to the not-yet-moved completed plan and one placeholder-path false positive. The plan was moved and placeholder parsing fixed; these are resolved, not suppressed. No application check failed. Warnings above remain pre-existing implementation/toolchain issues.

Not executed: clean dependency installs, browser E2E, paid/live inference, live RSS probing, public deployment, credential scanning/rotation, backup restoration, external documentation-link checks. Older browser/live-source claims remain historical only. These omissions do not block a documentation/tooling bootstrap; operational follow-up must be scoped separately.

## Discoveries
Historical Gemini/demo/USD/separate-worker/checkpointer/SQLAlchemy descriptions are not the current application. README still mentions a removed Product lab. frontend/.env is tracked despite ignore rules; no values inspected. Scenario injection is available in live mode as well as demo, although commerce remains simulated.

## Risks
Live inference, deployability, actual credential revocation and user data recovery cannot be established from source alone. Record gaps without changing product behavior.

## Remaining Work
No bootstrap implementation remains. No separate product task was supplied, so no active product plan is invented. Unselected future capabilities and operational questions are recorded in backlog/debt.

Exact next step for the next project agent: read root AGENTS.md and docs/index.md, inspect git status, establish the next requested feature/maintenance objective, and create its active plan if substantial. Before a clean-checkout handoff, review inclusion of the pre-existing untracked application files. Suggested future automation: CI for context audit/tool tests, then isolated pytest/build checks once ownership/runtime are agreed.

## Completion Criteria
Root entry and index route to verified context; adapters agree; generated references are reproducible; context validation passes; existing work is preserved; checks and unresolved limits are recorded.

## Final Outcome
Existing-repository mode completed. The repository now has canonical context entry/routing, scoped agent guidance, current product/architecture/engineering/runbooks, honest historical classification, reproducible static references and executable context maintenance. Code behavior and user work were preserved. No secrets, real customer data, guessed architecture rationale or unexecuted validation claims were added.

Open decisions remain explicit: operational/documentation owner, public hosting intent, next product priority, live account access, credential revocation and backup policy. There is no unresolved context-writing task requiring an active maintenance plan. Application readiness gaps remain in technical debt, not hidden behind bootstrap completion.
