---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - docs
  - scripts/context
---

# Context gardening

After each meaningful change and before handing work to another agent:

1. Read git status/diff, active plans and the affected code/tests. Resolve contradictions or mark them explicitly; do not copy conversation transcripts into project memory.
2. Update one canonical document for each changed behavior, API, schema, configuration, operation or product rule. Keep current/proposed/historical status honest and last_verified tied to real inspection.
3. Run `python3 scripts/context/refresh-generated-context`, then `python3 scripts/context/validate-context --audit`. Inspect generated diffs before accepting them; a regenerated inventory does not explain behavior changes automatically.
4. Run tooling regression tests when changing scripts. Apply the [application test matrix](testing.md) for implementation changes.
5. Review active plans for complete sections, stale blockers, unknown owners and completed work; move finished plans to completed and correct links. Review backlog separately from verified technical debt.

Periodically (suggested at feature/release boundaries; no scheduler exists), inspect stale verification dates, duplicated guidance, oversized entry files, obsolete commands/runbooks, missing decisions/plans, deleted paths, unsupported claims and assumptions promoted to facts. Assign an owner when known; “unknown” is intentional, not approval. New ADRs need evidence; observed behavior with unknown rationale must say so. No retrospective accepted ADR was warranted during bootstrap.

Automation scope is described in [scripts README](../../scripts/context/README.md). It excludes historical external links and generated activity artifacts; it cannot prove prose accuracy, command safety or freshness. Recommended next automation is a small CI job invoking audit and tooling tests once CI ownership/runtime are selected, followed by existing backend/build checks. No deployment CI was invented in this task.
