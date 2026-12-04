# DropFlow repository contract

DropFlow India is a local, single-user research and selling workspace: product hypotheses, ad drafts, customer-review analysis and launch checklists. Legacy commerce APIs are simulations. The repository is durable project memory; conversations and vendor-specific memories are not authoritative.

## Before implementation
1. Read this file and [docs/index.md](docs/index.md).
2. Load the relevant product, architecture and engineering documents.
3. Check [active plans](docs/plans/active/README.md); read any relevant plan.
4. Read nested AGENTS.md files along every directory path you will modify. They add local rules; root rules still apply. For new nested files, include only meaningful local guidance.
5. Inspect actual implementation and relevant tests; check `git status` and useful recent commits. Preserve unrelated/uncommitted work.
6. Identify contradictions, assumptions and missing information. Investigate instead of silently selecting a convenient source.
7. Create/update an execution plan for substantial, architectural or cross-module work before implementing it; use the [plan protocol](docs/plans/README.md).

## Sources of truth, in order
1. Executable code, tests, schemas and configuration.
2. Approved architecture decisions.
3. Approved product specifications/business rules.
4. Active execution plans.
5. Engineering and operational documentation.
6. General repository documentation.
7. Assumptions and temporary notes.

Observed code can contain bugs. Record conflicts and uncertainty, and resolve intent before changing behavior. Current docs describe inspected behavior, not proof of product approval. Historical roadmaps are not implementation instructions. No historical architecture rationale should be invented.

## Engineering contract
- Read [architecture](docs/architecture/overview.md), [business rules](docs/product/business-rules.md), [commands](docs/engineering/commands.md) and [security](docs/engineering/security.md) for affected work.
- Keep one backend process per SQLite file; no real commerce, messaging or publishing is implemented. Preserve simulated/evidence/hypothesis labels and original record currency.
- Keep provider credentials server-side. Never store secrets, real customer data or raw provider payloads in docs, fixtures, logs or commits. Do not read local `.env` values merely to document configuration.
- Do not run activity-generation helpers, destructive database commands or deployment commands as routine validation.
- Use focused existing checks; report only checks actually executed. A mocked provider test does not prove live inference. See [testing](docs/engineering/testing.md).
- Generated context is refreshed with `python3 scripts/context/refresh-generated-context`; never edit generated files manually.

## Writeback and handoff
For every meaningful change, assess product rules/journeys, architecture, APIs/schema, integrations, security/permissions, configuration, tests, operations/observability, debt and plans. Update the affected canonical document in the same task; link instead of duplicating. Record decisions with evidence and distinguish proposed from accepted ADRs.

Run `python3 scripts/context/validate-context` and `python3 scripts/context/check-documentation-drift`, plus relevant application checks. See [definition of done](docs/engineering/definition-of-done.md) and [context gardening](docs/engineering/context-maintenance.md).

Keep plans current during work. When complete, record results and limitations, change status to completed and move the plan to `docs/plans/completed/`. If unfinished, leave a precise next action in the active plan.

The final handoff must state: what changed and why; important decisions; affected files/systems; validation performed and not performed; documentation updated; limitations, risks and remaining work; and whether the execution plan is complete or still active. Never claim unexecuted validation or completion without enough repository context for another agent to resume.
