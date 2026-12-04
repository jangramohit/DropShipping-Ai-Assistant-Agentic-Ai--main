---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
  - docs
  - scripts/context
---

# DropFlow context index

Start with [AGENTS.md](../AGENTS.md), then read the rows relevant to your task and [active work](plans/active/README.md). This is an existing local React/FastAPI application, not the unimplemented architecture in its older roadmap. Code/tests/config take precedence for observed behavior; investigate conflicting intent. “Current” below means inspected against this checkout on 2026-10-15, not a guarantee of live service operation or product approval.

| Document | Contains / when to read | Status and scope |
|---|---|---|
| [Product vision](product/vision.md) | Purpose, users, maturity, non-goals; before choosing scope | Current observed product; whole app |
| [Requirements](product/requirements.md) | Behavior/acceptance evidence and incomplete capabilities | Current reconstruction; API/UI |
| [User journeys](product/user-journeys.md) | Main flows, alternate/failure paths and saved states | Current; visible UI and legacy API distinction |
| [Business rules](product/business-rules.md) | Economic, evidence, approval, review and launch invariants | Current observed enforcement, gaps explicit; feature services |
| [Glossary](product/glossary.md) | Domain terms and overloaded plan/run/report meanings | Current reference; whole app |
| [Architecture overview](architecture/overview.md) | Stack, runtimes, persistence and trade-offs | Current; backend/frontend |
| [Repository map](architecture/repository-map.md) | Directory responsibilities and non-runtime artifacts | Current; repository |
| [System context](architecture/system-context.md) | Inputs/outputs and trust boundaries | Current; operator/browser/server/providers |
| [Domains](architecture/domains.md) | Ownership of entities, interfaces and coupling | Current; backend feature modules |
| [Data flow](architecture/data-flow.md) | Queue ordering, recovery, approvals and handoff | Current; worker/storage/API |
| [Integrations](architecture/integrations.md) | Endpoints/config/auth/retry/local testing | Current code-derived; Groq/RSS/browser; vendor availability unverified |
| [Security model](architecture/security-model.md) | Missing auth/isolation, sensitive data and known gaps | Current; all runtimes |
| [Commands](engineering/commands.md) | Working directories, executed versus source-verified commands | Current command catalog; tooling/app |
| [Conventions](engineering/conventions.md) | Actual module/state/error/test patterns | Current; Python/React/docs |
| [Testing](engineering/testing.md) | Change-specific checks, fixtures, isolation and limits | Authoritative contribution guidance + current test inventory |
| [Engineering security](engineering/security.md) | Secrets, input/provider/SQL rules | Authoritative contribution guidance; all changes |
| [Observability](engineering/observability.md) | Available signals, health limits and absent monitoring | Current; backend operations |
| [Dependency rules](engineering/dependency-rules.md) | Observed boundaries and automated checks | Current map + contribution rules; source modules |
| [Definition of done](engineering/definition-of-done.md) | Completion, writeback, recovery and handoff requirements | Authoritative task protocol; all work |
| [Context gardening](engineering/context-maintenance.md) | Repeatable audit and human review | Authoritative maintenance protocol; docs/tooling |
| [Plan protocol](plans/README.md) / [active work](plans/active/README.md) | Required plan structure and resume point | Authoritative lifecycle; no active product assignment |
| [Bootstrap record](plans/completed/repository-context-bootstrap.md) | Inspection, changes, checks and handoff limits | Completed task evidence; 2026-10-15 |
| [Backlog](plans/backlog.md) | Candidate capabilities, decisions needed | Proposed, unselected; future scope |
| [Technical debt](plans/technical-debt.md) | Verified weaknesses, evidence, impact, priority and remedies | Current findings; priorities suggested, owners unknown |
| [Local development](runbooks/local-development.md) | Setup, dotenv and isolated demo services | Current source-informed recipe; execution limits labeled |
| [Deployment](runbooks/deployment.md) | Local release/rollback and absent public infrastructure | Current boundary; deployment not exercised |
| [Troubleshooting](runbooks/troubleshooting.md) | Symptom → inspection → recovery evidence | Current source-informed operations |
| [Incident response](runbooks/incident-response.md) | Exposure, rotation and SQLite recovery procedure | Current guidance; restore/rotation not rehearsed |
| [Generated guide](generated/README.md) | Refresh rules and limitations | Authoritative generator workflow |
| [API inventory](generated/api-reference.md) | Static HTTP handler/parameter catalogue | Generated; main.py/voice.py, not full OpenAPI |
| [Schema inventory](generated/database-schema.md) | SQL table definitions | Generated; Store initialization |
| [Environment reference](generated/environment-reference.md) | Variable names and source locations, no values | Generated; app, browser and Playwright |
| [Dependencies](generated/dependency-graph.md) | Direct versions and static imports | Generated; app modules/manifests |
| [Context scripts](../scripts/context/README.md) | Commands, validator coverage and exclusions | Current tooling contract |
| [Backend instructions](../backend/AGENTS.md) / [frontend instructions](../frontend/AGENTS.md) | Local architecture, safeguards and validation | Authoritative scoped guidance |
| [Implementation roadmap](implementation-plan.md) | Original college-demo target architecture and milestones | Historical proposals; do not execute its planned commands |
| [Implementation chronology](implementation-status.md) | Successive feature shifts and earlier check claims | Historical evidence, internally chronological; not a current checklist |
| [Research roadmap](dropshipping-orchestrator-research.md) | Earlier product research/options and scope reasoning | Historical; external claims not reverified in bootstrap |

No approved ADRs or active product execution plans were discovered. No ADR is invented to explain choices retrospectively; the plan protocol describes how to record a future evidenced decision. Unknown operational owners, live access, credential revocation and deployment intent are listed in debt/backlog. Vendor adapters [Claude](../CLAUDE.md) and [Copilot](../.github/copilot-instructions.md) defer to AGENTS.md.
