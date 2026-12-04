# Definition of done

A task is complete when its requested behavior is reviewable, applicable existing tests/checks have run, and another agent can resume from repository state.

- Explain the concrete behavior and preserve intended compatibility (including saved JSON/currency and legacy routes).
- Test the changed invariant/failure path where meaningful; record exact commands/results and distinguish source inspection, mocks and live checks.
- Assess security/privacy, observable errors/status, configuration, API/schema and integration effects. Do not introduce real side effects under simulation labels.
- For storage changes, document migration/backward compatibility and recovery using a disposable database. No migration framework currently exists.
- For operational changes, document deployment constraints and rollback; never claim a public deployment or backup restore was tested without performing it.
- Update the affected canonical product/architecture/engineering/runbook/debt documents; refresh generated references and pass context validation/drift.
- Update the execution plan throughout work. Complete/move it only when criteria are satisfied; otherwise leave remaining work and exact next action active.
- Preserve unrelated working tree changes and inspect final diff. Report changes/reason/decisions, affected areas, performed and omitted validation, documentation, limitations/risks and plan status.

For this bootstrap, product behavior is unchanged; context tooling and evidence are the deliverable. The repository was dirty before work began, so no assumption of a clean checkout or pre-approved commit should be made.
